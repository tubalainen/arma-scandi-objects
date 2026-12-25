// Samlat speltest: öppnar -wbbWorld och går till spelläget. Själva testet är SO_SpeltestGame.c.
[WorkbenchPluginAttribute(name: "SO: samlat speltest", wbModules: {"WorldEditor"})]
class SO_SpeltestPlugin : WorkbenchPlugin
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
