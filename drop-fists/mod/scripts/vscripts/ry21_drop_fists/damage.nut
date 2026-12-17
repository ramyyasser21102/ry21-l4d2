const RY21_DAMAGE_PUNCH = 128;
const RY21_DAMAGE_STUMBLE = 33554432;
const RY21_DAMAGE_BLAST = 64;
const RY21_ZOMBIE_CHARGER = 6;
const RY21_ZOMBIE_TANK = 8;

::Ry21DropFists.kindOfInfected <- function(victim)
{
	local classname = victim.GetClassname();
	if (classname == "infected")
		return "common";
	if (classname == "witch")
		return "witch";
	if (classname != "player" || victim.IsSurvivor())
		return null;
	local type = victim.GetZombieType();
	if (type == RY21_ZOMBIE_TANK)
		return "tank";
	if (type == RY21_ZOMBIE_CHARGER)
		return "charger";
	return "special";
}

::Ry21DropFists.punchDamage <- function(kind, fullHealth)
{
	if (kind == "common")
		return ::Ry21DropFists.settings.common_damage;
	return ceil(fullHealth * ::Ry21DropFists.settings[kind + "_damage_percent"] / 100.0);
}

::Ry21DropFists.changePunch <- function(hit)
{
	local attacker = hit.Attacker;
	local victim = hit.Victim;
	if (attacker == null || victim == null || !attacker.IsValid() || !victim.IsValid())
		return;
	if (attacker.GetClassname() != "player" || !attacker.IsSurvivor() || !::Ry21DropFists.isFists(attacker.GetActiveWeapon()))
		return;
	if ((hit.DamageType & RY21_DAMAGE_PUNCH) == 0 || hit.DamageDone <= 0)
		return;
	local kind = ::Ry21DropFists.kindOfInfected(victim);
	if (kind == null)
		return;

	local before = hit.DamageDone;
	local damage = ::Ry21DropFists.punchDamage(kind, victim.GetMaxHealth());
	if (damage > before)
		damage = before;
	local staggers = ::Ry21DropFists.settings[kind + "_stagger"] > 0;
	if (staggers && damage > 1 && (kind == "common" || kind == "witch"))
		damage -= 1;
	hit.DamageDone = damage;
	::Ry21DropFists.log("punch on " + kind + ": " + before + " -> " + damage + ", health " + victim.GetHealth() + " of " + victim.GetMaxHealth());

	if (staggers)
	{
		::Ry21DropFists.pendingStaggers[victim.GetEntityIndex()] <- { attacker = attacker, kind = kind };
		DoEntFire("!self", "RunScriptCode", "::Ry21DropFists.stagger(self)", 0, null, victim);
	}
}

::Ry21DropFists.stagger <- function(victim)
{
	local id = victim.GetEntityIndex();
	if (!(id in ::Ry21DropFists.pendingStaggers))
		return;
	local punch = delete ::Ry21DropFists.pendingStaggers[id];
	if (!punch.attacker.IsValid() || victim.GetHealth() <= 0)
		return;
	if (punch.kind == "common")
	{
		victim.TakeDamage(1, RY21_DAMAGE_STUMBLE, punch.attacker);
		return;
	}
	if (punch.kind == "witch")
	{
		victim.TakeDamage(1, RY21_DAMAGE_BLAST, punch.attacker);
		return;
	}
	if (victim.IsDead() || victim.IsDying())
		return;
	local origin = punch.attacker.GetOrigin();
	victim.Stagger(origin);
	if (::Ry21DropFists.settings.push_strength > 0)
	{
		local direction = victim.GetOrigin() - origin;
		direction.z = 0;
		direction.Norm();
		victim.ApplyAbsVelocityImpulse(direction * ::Ry21DropFists.settings.push_strength);
	}
}

if (::Ry21DropFists.damageHook == null)
{
	::Ry21DropFists.damageHook = function(hit)
	{
		if (::Ry21DropFists.isForwardingDamage)
			return true;
		local allowed = true;
		if (::Ry21DropFists.previousDamageHook != null)
		{
			::Ry21DropFists.isForwardingDamage = true;
			try { allowed = ::Ry21DropFists.previousDamageHook.call(g_ModeScript, hit); }
			catch (error) { printl("[RY21] another add-on's damage script failed: " + error); }
			::Ry21DropFists.isForwardingDamage = false;
		}
		if (allowed == false)
			return false;
		try { ::Ry21DropFists.changePunch(hit); }
		catch (error) { printl("[RY21] ERROR in the fists damage: " + error); }
		return allowed;
	};
}

::Ry21DropFists.connectDamage <- function()
{
	if (!::Ry21DropFists.hasScript("g_ModeScript"))
		return;
	local current = null;
	if ("AllowTakeDamage" in g_ModeScript)
		current = g_ModeScript.AllowTakeDamage;
	if (current == ::Ry21DropFists.damageHook)
		return;
	::Ry21DropFists.previousDamageHook = current;
	g_ModeScript.AllowTakeDamage <- ::Ry21DropFists.damageHook;
	printl("[RY21] fists damage connected");
}
