if (!("Ry21DropFists" in getroottable()))
{
	::Ry21DropFists <- {
		version = "1.0"
		fistsName = "fists_backup"
		thinkerName = "ry21_drop_fists_thinker"
		settings = {}
		existingMelee = {}
		giveFistsAfter = {}
		lastDrop = {}
		pendingStaggers = {}
		command = null
		previousCommand = null
		isForwardingCommand = false
		damageHook = null
		previousDamageHook = null
		isForwardingDamage = false
		modeStart = null
		previousModeStart = null
	};
}

IncludeScript("ry21_drop_fists/settings", getroottable());
IncludeScript("ry21_drop_fists/fists", getroottable());
IncludeScript("ry21_drop_fists/damage", getroottable());
IncludeScript("ry21_drop_fists/drop", getroottable());

::Ry21DropFists.hasScript <- function(name)
{
	return (name in getroottable()) && getroottable()[name] != null;
}

::Ry21DropFists.think <- function()
{
	try
	{
		::Ry21DropFists.removeLooseFists();
		::Ry21DropFists.replaceFistsOnMap();
		::Ry21DropFists.giveMissingFists();
	}
	catch (error)
	{
		printl("[RY21] ERROR in the loop: " + error);
		return 1.0;
	}
	return 0.1;
}

::Ry21DropFists.startLoop <- function()
{
	if (Entities.FindByName(null, ::Ry21DropFists.thinkerName) != null)
		return;
	local thinker = SpawnEntityFromTable("info_target", { targetname = ::Ry21DropFists.thinkerName });
	thinker.ValidateScriptScope();
	thinker.GetScriptScope().Think <- ::Ry21DropFists.think;
	AddThinkToEnt(thinker, "Think");
}

if (::Ry21DropFists.modeStart == null)
{
	::Ry21DropFists.modeStart = function(modename, mapname)
	{
		if (::Ry21DropFists.previousModeStart != null)
			::Ry21DropFists.previousModeStart.call(g_MapScript, modename, mapname);
		::Ry21DropFists.connectCommand();
		::Ry21DropFists.connectDamage();
	};
}

::Ry21DropFists.connectModeStart <- function()
{
	if (!::Ry21DropFists.hasScript("g_MapScript"))
		return;
	local current = null;
	if ("ScriptMode_OnActivate" in g_MapScript)
		current = g_MapScript.ScriptMode_OnActivate;
	if (current == ::Ry21DropFists.modeStart)
		return;
	::Ry21DropFists.previousModeStart = current;
	g_MapScript.ScriptMode_OnActivate <- ::Ry21DropFists.modeStart;
}

::Ry21DropFists.events <- {
	function OnGameEvent_round_start(event) { ::Ry21DropFists.startLoop(); }
	function OnGameEvent_player_transitioned(event) { ::Ry21DropFists.startLoop(); }
	function OnGameEvent_item_pickup(event) { ::Ry21DropFists.startLoop(); }
	function OnGameEvent_player_left_start_area(event) { ::Ry21DropFists.startLoop(); }
	function OnGameEvent_player_spawn(event)
	{
		::Ry21DropFists.startLoop();
		local player = GetPlayerFromUserID(event.userid);
		if (player != null)
			::Ry21DropFists.giveFistsAfter[player.GetEntityIndex()] <- Time() + 1.0;
	}
};

::Ry21DropFists.existingMelee = {};
::Ry21DropFists.loadSettings();
PrecacheEntityFromTable({ classname = "weapon_melee", melee_script_name = ::Ry21DropFists.fistsName });
__CollectEventCallbacks(::Ry21DropFists.events, "OnGameEvent_", "GameEventCallbacks", RegisterScriptGameEventListener);
::Ry21DropFists.connectCommand();
::Ry21DropFists.connectModeStart();
::Ry21DropFists.startLoop();
printl("[RY21] Drop & Fists " + ::Ry21DropFists.version + " loaded");
