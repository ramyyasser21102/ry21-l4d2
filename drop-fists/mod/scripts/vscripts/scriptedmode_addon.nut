Ry21DropFists_previousModeInit <- ScriptMode_Init;

function ScriptMode_Init(modename, mapname)
{
	if (Ry21DropFists_previousModeInit(modename, mapname))
		return true;

	MergeSessionSpawnTables();
	MergeSessionStateTables();
	SessionState.MapName <- mapname;
	SessionState.ModeName <- modename;
	if (!("StartActive" in SessionState))
		SessionState.StartActive <- true;
	if (SessionState.StartActive)
		MergeSessionOptionTables();
	EntSpawn_DoIncludes(::SessionSpawns);
	IncludeScript("sm_stages", g_MapScript);
	ScriptedPrecache();
	ScriptMode_SystemCall("Precache");
	printl("[RY21] script mode turned on for " + modename);
	return true;
}
