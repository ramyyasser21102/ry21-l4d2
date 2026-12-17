::Ry21DropFists.officialMelee <- [
	"fireaxe", "frying_pan", "machete", "baseball_bat", "crowbar", "cricket_bat", "tonfa",
	"katana", "electric_guitar", "knife", "golfclub", "shovel", "pitchfork"
];

::Ry21DropFists.isFists <- function(weapon)
{
	return weapon != null && weapon.IsValid() && weapon.GetClassname() == "weapon_melee"
		&& NetProps.GetPropString(weapon, "m_strMapSetScriptName") == ::Ry21DropFists.fistsName;
}

::Ry21DropFists.meleeExists <- function(name)
{
	if (!(name in ::Ry21DropFists.existingMelee))
	{
		local sample = SpawnEntityFromTable("weapon_melee", { melee_script_name = name });
		local exists = false;
		if (sample != null && sample.IsValid())
		{
			local model = sample.GetModelName();
			exists = model != "" && model.find("claw_hunter") == null;
			sample.Kill();
		}
		::Ry21DropFists.existingMelee[name] <- exists;
		if (!exists && name == ::Ry21DropFists.fistsName)
			printl("[RY21] this campaign has no fists, so the secondary cannot be dropped");
	}
	return ::Ry21DropFists.existingMelee[name];
}

::Ry21DropFists.secondary <- function(player)
{
	local inventory = {};
	GetInvTable(player, inventory);
	if ("slot1" in inventory)
		return inventory.slot1;
	return null;
}

::Ry21DropFists.isBusy <- function(player)
{
	return player.IsIncapacitated() || player.IsHangingFromLedge() || player.IsDominatedBySpecialInfected()
		|| NetProps.GetPropInt(player, "m_iCurrentUseAction") != 0
		|| NetProps.GetPropEntity(player, "m_reviveTarget") != null;
}

::Ry21DropFists.isLivingHumanSurvivor <- function(player)
{
	return player != null && player.IsValid() && player.IsSurvivor()
		&& !player.IsDead() && !player.IsDying() && !IsPlayerABot(player);
}

::Ry21DropFists.giveFists <- function(player)
{
	player.GiveItem(::Ry21DropFists.fistsName);
	player.SwitchToItem("weapon_melee");
}

::Ry21DropFists.giveMissingFists <- function()
{
	if (!::Ry21DropFists.meleeExists(::Ry21DropFists.fistsName))
		return;
	local now = Time();
	local player = null;
	while ((player = Entities.FindByClassname(player, "player")) != null)
	{
		if (!::Ry21DropFists.isLivingHumanSurvivor(player))
			continue;
		local id = player.GetEntityIndex();
		if (!(id in ::Ry21DropFists.giveFistsAfter))
			::Ry21DropFists.giveFistsAfter[id] <- now + 1.0;
		if (now < ::Ry21DropFists.giveFistsAfter[id] || ::Ry21DropFists.secondary(player) != null || ::Ry21DropFists.isBusy(player))
			continue;
		::Ry21DropFists.giveFistsAfter[id] <- now + 1.0;
		::Ry21DropFists.giveFists(player);
	}
}

::Ry21DropFists.removeLooseFists <- function()
{
	local loose = [];
	local weapon = null;
	while ((weapon = Entities.FindByClassname(weapon, "weapon_melee")) != null)
	{
		if (weapon.GetOwnerEntity() == null && ::Ry21DropFists.isFists(weapon))
			loose.append(weapon);
	}
	foreach (fists in loose)
		fists.Kill();
}

::Ry21DropFists.replaceFistsOnMap <- function()
{
	local wrong = [];
	local spawn = null;
	while ((spawn = Entities.FindByClassname(spawn, "weapon_melee_spawn")) != null)
	{
		if (spawn.GetModelName().find(::Ry21DropFists.fistsName) != null)
			wrong.append(spawn);
	}
	if (wrong.len() == 0)
		return;
	local names = [];
	foreach (name in ::Ry21DropFists.officialMelee)
	{
		if (::Ry21DropFists.meleeExists(name))
			names.append(name);
	}
	foreach (fists in wrong)
	{
		local replacement = {
			origin = fists.GetOrigin()
			angles = fists.GetAngles().ToKVString()
			spawnflags = NetProps.GetPropInt(fists, "m_spawnflags") | 2
			count = 1
		};
		fists.Kill();
		if (names.len() == 0)
			continue;
		replacement.melee_weapon <- names[RandomInt(0, names.len() - 1)];
		SpawnEntityFromTable("weapon_melee_spawn", replacement);
		::Ry21DropFists.log("fists on the map replaced with " + replacement.melee_weapon);
	}
}
