// Game Master test in Play (wrapper only, never in the mod). The test itself is SO_GMTest.c.
// Input $profile:gm_test.txt: one {GUID}E_*.et per line, in the order of the registry.
// Opens the editor and our tab, then places every object, moves it, checks that its children
// followed, deletes it and checks that nothing is left. Log: "[SO] GMT ...".

[WorkbenchPluginAttribute(name: "SO: GM test", wbModules: {"WorldEditor"})]
class SO_GMTestPlugin : WorkbenchPlugin
{
	protected ref array<ResourceName> m_aFound = {};

	protected void OnFound(ResourceName res, string filePath = "")
	{
		m_aFound.Insert(res);
	}

	// Projektet här är ett annat än modden och har den bara som beroende: hittar och placerar World Editor alla prefabs?
	protected void Beroende(WorldEditor we)
	{
		Workbench.SearchResources(OnFound, {"et"}, null, "$SkandinaviskaObjekt:Prefabs");
		WorldEditorAPI api = we.GetApi();
		int ok = 0;
		api.BeginEntityAction();
		foreach (ResourceName r : m_aFound)
		{
			IEntitySource e = api.CreateEntity(r, "", api.GetCurrentEntityLayerId(), null, "1600 40 2852", "0 0 0");
			if (!e)
			{
				Print("[SO] BERO FEL " + r);
				continue;
			}
			ok++;
			api.DeleteEntity(e);
		}
		api.EndEntityAction();
		Print("[SO] BERO hittade " + m_aFound.Count().ToString() + " placerade " + ok.ToString());
	}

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
		Beroende(we);
		we.SwitchToGameMode();
		Print("[WBB] ready");
	}
}
