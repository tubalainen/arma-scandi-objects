// Open the world given by -wbbWorld, report which entities from the parent world stand where our
// houses stand, put the editor camera at the houses, and switch to Play (Game Master). Does not
// exit: Workbench stays open for the person who tests. wb.py run --stay-open waits for "[WBB] ready".
//
// $profile:cam.txt (optional): "x y z|dx dy dz" for the editor camera before Play.
// Output $profile:near.txt: entities of other layers inside the houses' area.

[WorkbenchPluginAttribute(name: "SO: play GM", wbModules: {"WorldEditor"})]
class SO_PlayGMPlugin : WorkbenchPlugin
{
	protected ref array<IEntity> m_aFound = {};

	protected bool Collect(IEntity e)
	{
		m_aFound.Insert(e);
		return true;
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
		WorldEditorAPI api = we.GetApi();

		// What else stands in the area of our row (x 1430..1720, z 2825..2880)?
		BaseWorld world = api.GetWorld();
		FileHandle near = FileIO.OpenFile("$profile:near.txt", FileMode.WRITE);
		if (world && near)
		{
			world.QueryEntitiesByAABB("1430 0 2825", "1720 200 2880", Collect);
			foreach (IEntity e : m_aFound)
			{
				if (!e.GetPrefabData())
					continue;
				string pref = e.GetPrefabData().GetPrefabName();
				if (pref.Contains("Nordic") || pref == "")
					continue;
				vector p = e.GetOrigin();
				near.WriteLine(e.ClassName() + "|" + pref + "|" + p.ToString());
			}
			near.Close();
		}

		FileHandle cam = FileIO.OpenFile("$profile:cam.txt", FileMode.READ);
		if (cam)
		{
			string line;
			cam.ReadLine(line);
			cam.Close();
			array<string> parts = {};
			line.Split("|", parts, true);
			if (parts.Count() == 2)
				api.SetCamera(parts[0].ToVector(), parts[1].ToVector());
		}

		we.SwitchToGameMode();
		Print("[WBB] ready");
	}
}
