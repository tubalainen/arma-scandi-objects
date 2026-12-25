[WorkbenchPluginAttribute(name: "SO: foto", wbModules: {"WorldEditor"})]
class SO_FotoPlugin : WorkbenchPlugin
{
	override void RunCommandline()
	{
		string v;
		System.GetCLIParam("wbbWorld", v);
		Workbench.OpenModule(WorldEditor);
		WorldEditor we = Workbench.GetModule(WorldEditor);
		if (!we || !we.SetOpenedResource(v))
		{
			Print("[SO] cannot open world " + v, LogLevel.ERROR);
			Workbench.Exit(4);
			return;
		}
		we.SwitchToGameMode();
		Print("[WBB] ready");
	}
}
