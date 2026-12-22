// Smaobjekt play test (GM Play). Lives in tools\smaobjekt, never in the mod: wb.py run copies it into a wrapper.
// Input $profile:smatest.txt, positions local to the korvkiosk (yaw 0):
//   W name sx sy sz ex ey ez       sphere r 0.30 (a person's width with margin) must pass from s to e
//   C name x y z dx dy dz          camera picture, one every 7 s
//   B                              after the pictures: destroy kiosk, phone booth, letter boxes and milk stand through the real damage path
// Log: "[SO] SMA ...". The runner grabs the window at "[SO] SMA shot <name>".

[WorkbenchPluginAttribute(name: "SO: smaobjekt play", wbModules: {"WorldEditor"})]
class SO_SmaPlayPlugin : WorkbenchPlugin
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
