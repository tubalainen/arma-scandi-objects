// Station play test (GM Play). Lives in tools\station, never in the mod: wb.py run copies it into a wrapper.
// Input $profile:stationtest.txt, positions local to the house (yaw 0):
//   W name sx sy sz ex ey ez       sphere r 0.30 (a person's width with margin) must pass from s to e
//   C name x y z dx dy dz          camera picture, one every 7 s
//   B                              after the pictures: destroy the house through the real damage path
// Log: "[SO] STN ...". The runner grabs the window at "[SO] STN shot <name>".

[WorkbenchPluginAttribute(name: "SO: station play", wbModules: {"WorldEditor"})]
class SO_StationPlayPlugin : WorkbenchPlugin
{
	override void RunCommandline()
	{
		string worldPath;
		System.GetCLIParam("wbbWorld", worldPath);
		Workbench.OpenModule(WorldEditor);
		WorldEditor we = Workbench.GetModule(WorldEditor);
		if (!we || !we.SetOpenedResource(worldPath))
		{
			Print("[SO] cannot open world " + worldPath, LogLevel.ERROR);
			Workbench.Exit(4);
			return;
		}
		we.SwitchToGameMode();
		Print("[WBB] ready");
	}
}
