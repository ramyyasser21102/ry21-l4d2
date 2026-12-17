::Ry21DropFists.dropOnePistol <- function(player, pair)
{
	local rounds = NetProps.GetPropInt(pair, "m_iClip1");
	NetProps.SetPropInt(pair, "m_hasDualWeapons", 0);
	NetProps.SetPropInt(pair, "m_isDualWielding", 0);
	player.DropItem("weapon_pistol");
	NetProps.SetPropInt(pair, "m_iClip1", rounds / 2);
	player.GiveItem("pistol");
	local kept = ::Ry21DropFists.secondary(player);
	if (kept != null)
		NetProps.SetPropInt(kept, "m_iClip1", rounds - rounds / 2);
	player.SwitchToItem("weapon_pistol");
}

::Ry21DropFists.showDroppedDefibrillator <- function(defibrillator)
{
	local model = NetProps.GetPropInt(defibrillator, "m_nModelIndex");
	NetProps.SetPropInt(defibrillator, "m_iWorldModelIndex", model);
}

::Ry21DropFists.dropHeldItem <- function(player)
{
	if (!::Ry21DropFists.isLivingHumanSurvivor(player) || ::Ry21DropFists.isBusy(player))
		return;
	local id = player.GetEntityIndex();
	if ((id in ::Ry21DropFists.lastDrop) && ::Ry21DropFists.lastDrop[id] == Time())
		return;
	::Ry21DropFists.lastDrop[id] <- Time();

	local weapon = player.GetActiveWeapon();
	if (weapon == null || !weapon.IsValid() || ::Ry21DropFists.isFists(weapon))
		return;
	local isSecondary = weapon == ::Ry21DropFists.secondary(player);
	if (isSecondary && !::Ry21DropFists.meleeExists(::Ry21DropFists.fistsName))
		return;

	local classname = weapon.GetClassname();
	::Ry21DropFists.log("dropping " + classname);
	if (classname == "weapon_pistol" && NetProps.GetPropInt(weapon, "m_hasDualWeapons") > 0)
	{
		::Ry21DropFists.dropOnePistol(player, weapon);
		return;
	}
	player.DropItem(classname);
	if (classname == "weapon_defibrillator" && weapon.IsValid())
		::Ry21DropFists.showDroppedDefibrillator(weapon);
	if (isSecondary)
		::Ry21DropFists.giveFists(player);
}

if (::Ry21DropFists.command == null)
{
	::Ry21DropFists.command = function(player, argument)
	{
		if (argument == "drop_held")
		{
			::Ry21DropFists.dropHeldItem(player);
			return;
		}
		if (::Ry21DropFists.previousCommand == null || ::Ry21DropFists.isForwardingCommand)
			return;
		::Ry21DropFists.isForwardingCommand = true;
		try { ::Ry21DropFists.previousCommand.call(g_ModeScript, player, argument); }
		catch (error) { printl("[RY21] another add-on's command failed: " + error); }
		::Ry21DropFists.isForwardingCommand = false;
	};
}

::Ry21DropFists.connectCommand <- function()
{
	if (!::Ry21DropFists.hasScript("g_ModeScript"))
		return;
	local current = null;
	if ("UserConsoleCommand" in g_ModeScript)
		current = g_ModeScript.UserConsoleCommand;
	if (current == ::Ry21DropFists.command)
		return;
	::Ry21DropFists.previousCommand = current;
	g_ModeScript.UserConsoleCommand <- ::Ry21DropFists.command;
}
