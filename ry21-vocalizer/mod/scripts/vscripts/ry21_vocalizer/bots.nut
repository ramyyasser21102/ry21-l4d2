const RY21_TEAM_SURVIVORS = 2;
const RY21_TEAM_L4D1_SURVIVORS = 4;
const RY21_LAST_MAP_CHARACTER = 3;
const RY21_SECONDS_TO_JOIN = 1.0;
const RY21_SECONDS_BETWEEN_BOTS = 1.5;

if (!("Ry21Bots" in getroottable()))
{
	::Ry21Bots <- {
		lastAdd = 0
		addSurvivor = null
		guardedAddSurvivor = null
	};
}

::Ry21Bots.lastAdd = -RY21_SECONDS_TO_JOIN;

::Ry21Bots.survivors <- {
	nick = { game = 2, model = "gambler", number = 0 }
	rochelle = { game = 2, model = "producer", number = 1 }
	coach = { game = 2, model = "coach", number = 2 }
	ellis = { game = 2, model = "mechanic", number = 3 }
	bill = { game = 1, model = "namvet", number = 0 }
	zoey = { game = 1, model = "teenangst", number = 1 }
	francis = { game = 1, model = "biker", number = 3 }
	louis = { game = 1, model = "manager", number = 2 }
};

::Ry21Bots.belongsHere <- function(name)
{
	return name == null || !(name in ::Ry21Bots.survivors) || ::Ry21Bots.survivors[name].game == Director.GetSurvivorSet();
}

::Ry21Bots.forgetBotsThatNeverJoined <- function()
{
	::AdminSystem.ConvertL4D2Survivor = [];
	::AdminSystem.L4D2SurvivorsData = {};
	foreach (changed in ::AdminSystem.RealL4D1SurvivorsData)
		changed.Survivor.SetNetProp("m_survivorCharacter", changed.SurvivorCharacter);
	::AdminSystem.RealL4D1SurvivorsData = {};
}

if (::Ry21Bots.guardedAddSurvivor == null)
{
	::Ry21Bots.guardedAddSurvivor = function(player, args)
	{
		if (!::AdminSystem.IsPrivileged(player))
			return;
		local name = ::GetArgument(1);
		if (name != null)
			name = name.tolower();
		if (!::Ry21Bots.belongsHere(name))
		{
			::AdminSystem.PrintClientMessage(player, name + " does not belong to this map, so no bot was added.");
			return;
		}
		if (::Ry21Bots.isStillJoining(player))
			return;
		::Ry21Bots.lastAdd = Time();
		::Ry21Bots.add(player, args, name);
	};
}

::Ry21Bots.nameOf <- function(survivor)
{
	foreach (name, details in ::Ry21Bots.survivors)
	{
		if (survivor.GetModelName().find("survivor_" + details.model) != null)
			return name;
	}
	return null;
}

::Ry21Bots.team <- function()
{
	local members = [];
	local member = null;
	while ((member = Entities.FindByClassname(member, "player")) != null)
	{
		if (NetProps.GetPropInt(member, "m_iTeamNum") == RY21_TEAM_SURVIVORS)
			members.append(member);
	}
	return members;
}

::Ry21Bots.isFreeBot <- function(survivor)
{
	return IsPlayerABot(survivor) && NetProps.GetPropInt(survivor, "m_humanSpectatorUserID") < 1;
}

::Ry21Bots.isAdded <- function(survivor)
{
	return NetProps.GetPropInt(survivor, "m_survivorCharacter") > RY21_LAST_MAP_CHARACTER;
}

::Ry21Bots.kickBot <- function(bot)
{
	if (::Ry21Bots.isAdded(bot))
		NetProps.SetPropInt(bot, "m_iTeamNum", RY21_TEAM_L4D1_SURVIVORS);
	SendToServerConsole("kickid " + bot.GetPlayerUserId());
}

::Ry21Bots.kick <- function(player, name)
{
	if (name == "all")
	{
		::Ry21Bots.kickAll(player);
		return;
	}
	if (name == null || !(name in ::Ry21Bots.survivors))
		return;
	foreach (survivor in ::Ry21Bots.team())
	{
		if (::Ry21Bots.isFreeBot(survivor) && ::Ry21Bots.nameOf(survivor) == name)
		{
			::Ry21Bots.kickBot(survivor);
			return;
		}
	}
	::AdminSystem.PrintClientMessage(player, "There is no bot playing " + name + ".");
}

::Ry21Bots.isStillJoining <- function(player)
{
	if (Time() - ::Ry21Bots.lastAdd >= RY21_SECONDS_TO_JOIN)
		return false;
	::AdminSystem.PrintClientMessage(player, "The last bot is still joining, try again.");
	return true;
}

::Ry21Bots.takeRealPlace <- function(name)
{
	local number = ::Ry21Bots.survivors[name].number;
	local newcomer = null;
	foreach (survivor in ::Ry21Bots.team())
	{
		if (NetProps.GetPropInt(survivor, "m_survivorCharacter") == number)
			return;
		if (::Ry21Bots.isAdded(survivor) && ::Ry21Bots.nameOf(survivor) == name)
			newcomer = survivor;
	}
	if (newcomer == null)
		return;
	NetProps.SetPropInt(newcomer, "m_survivorCharacter", number);
	newcomer.SetContext("DistToClosestSurvivor", "-1", 0.1);
	printl("[RY21] " + name + " took the real place on the team");
}

::Ry21Bots.add <- function(player, args, name)
{
	::Ry21Bots.forgetBotsThatNeverJoined();
	::Ry21Bots.addSurvivor.call(::AdminSystem, player, args);
	if (name != null && (name in ::Ry21Bots.survivors))
		::VSLib.Timers.AddTimer(RY21_SECONDS_TO_JOIN, false, ::Ry21Bots.takeRealPlace, name);
}

::Ry21Bots.bringBack <- function(missing)
{
	foreach (survivor in ::Ry21Bots.team())
	{
		if (::Ry21Bots.nameOf(survivor) == missing.name)
			return;
	}
	::VSLib.EasyLogic.LastArgs <- { [-1] = "survivor", [0] = missing.name };
	::Ry21Bots.add(missing.player, { [0] = missing.name }, missing.name);
}

::Ry21Bots.bringBackMissing <- function(player)
{
	if (::Ry21Bots.isStillJoining(player))
		return;
	local present = {};
	foreach (survivor in ::Ry21Bots.team())
	{
		local name = ::Ry21Bots.nameOf(survivor);
		if (name != null)
			present[name] <- true;
	}
	local added = 0;
	foreach (name, details in ::Ry21Bots.survivors)
	{
		if ((name in present) || !::Ry21Bots.belongsHere(name))
			continue;
		added++;
		::VSLib.Timers.AddTimer(added * RY21_SECONDS_BETWEEN_BOTS, false, ::Ry21Bots.bringBack, { player = player, name = name });
	}
	if (added > 0)
		::Ry21Bots.lastAdd = Time() + added * RY21_SECONDS_BETWEEN_BOTS;
	::AdminSystem.PrintClientMessage(player, added + " missing bots coming back.");
}

::Ry21Bots.kickAll <- function(player)
{
	if (::Ry21Bots.isStillJoining(player))
		return;
	local kicked = 0;
	foreach (survivor in ::Ry21Bots.team())
	{
		if (!::Ry21Bots.isFreeBot(survivor))
			continue;
		::Ry21Bots.kickBot(survivor);
		kicked++;
	}
	::AdminSystem.PrintClientMessage(player, kicked + " bots kicked.");
}

::Ry21Bots.answerCommand <- function(player, args, text)
{
	local command = ::GetArgument(0);
	if (command == "kick_bot" && ::AdminSystem.IsPrivileged(player))
		::Ry21Bots.kick(player, ::GetArgument(1));
	else if (command == "missing_bots" && ::AdminSystem.IsPrivileged(player))
		::Ry21Bots.bringBackMissing(player);
}

::Ry21Bots.connect <- function()
{
	if (!("AdminSystem" in getroottable()) || !("SurvivorCmd" in ::AdminSystem) || !("VSLib" in getroottable()))
		return;
	::VSLib.EasyLogic.OnUserCommand.Ry21Bots <- ::Ry21Bots.answerCommand;
	if (::AdminSystem.SurvivorCmd == ::Ry21Bots.guardedAddSurvivor)
		return;
	::Ry21Bots.addSurvivor = ::AdminSystem.SurvivorCmd;
	::AdminSystem.SurvivorCmd <- ::Ry21Bots.guardedAddSurvivor;
	printl("[RY21] bot menus connected to Admin System");
}

::Ry21Bots.events <- {
	function OnGameEvent_round_start(event) { ::Ry21Bots.connect(); }
};

__CollectEventCallbacks(::Ry21Bots.events, "OnGameEvent_", "GameEventCallbacks", RegisterScriptGameEventListener);
::Ry21Bots.connect();
