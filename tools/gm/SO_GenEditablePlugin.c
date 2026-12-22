// Makes/updates the Game Master variant (PrefabsEditable/Auto/.../E_*.et) of each listed prefab with
// the game's own EditablePrefabsConfig, and measures each prefab. The world is not saved.
// Run on a private copy of the addon (tools\gm\run_gm.py), never on mod\ directly.
// Input  $profile:gm_prefabs.txt : one {GUID}path per line
// Output $profile:gm_out.txt     : E|prefab|{GUID}E_path|has RplComponent
//                                  M|prefab|class|relative y|mins|maxs     G|x|z|terrain height

// The attributes must be repeated, or the game's .conf files cannot be read ("Unknown class").
[BaseContainerProps(configRoot: true)]
modded class EditablePrefabsConfig
{
	// Furniture and doors must not become separate Game Master objects (the game would link every child
	// that has an editable variant of its own). With empty link maps they stay plain children.
	override protected bool UpdateChildPrefabs(WorldEditorAPI api, IEntitySource entitySource, array<ref SCR_EditorLinkEntry> links, bool forceDisable = false, map<string, SCR_EEditablePrefabResult> results = null, int depth = 0)
	{
		if (depth > 0)
			return super.UpdateChildPrefabs(api, entitySource, links, forceDisable, results, depth);
		ref map<string, string> a = m_mLinksFromSource;
		ref map<string, string> b = m_mLinksFromTarget;
		m_mLinksFromSource = new map<string, string>();
		m_mLinksFromTarget = new map<string, string>();
		bool ok = super.UpdateChildPrefabs(api, entitySource, links, forceDisable, null, depth);
		m_mLinksFromSource = a;
		m_mLinksFromTarget = b;
		return ok;
	}
}

[BaseContainerProps(), SCR_BaseContainerCustomTitleResourceName("m_Component", true)]
modded class EditablePrefabsComponent_EditableEntity
{
	// No placeholder pictures: run_gm.py makes real ones and writes m_Image.
	override protected bool GetImagePath(EditablePrefabsConfig config, out string prefabPath)
	{
		return false;
	}
}

[WorkbenchPluginAttribute(name: "SO: editable prefabs", wbModules: {"WorldEditor"})]
class SO_GenEditablePlugin : WorkbenchPlugin
{
	protected vector m_Min;
	protected vector m_Max;

	protected void Grow(IEntity e, int depth)
	{
		if (e.GetVObject())
		{
			vector a, b;
			e.GetWorldBounds(a, b);
			for (int i = 0; i < 3; i++)
			{
				if (a[i] < m_Min[i])
					m_Min[i] = a[i];
				if (b[i] > m_Max[i])
					m_Max[i] = b[i];
			}
		}
		if (depth > 1)
			return;
		IEntity c = e.GetChildren();
		while (c)
		{
			Grow(c, depth + 1);
			c = c.GetSibling();
		}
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
		FileHandle inp = FileIO.OpenFile("$profile:gm_prefabs.txt", FileMode.READ);
		FileHandle outp = FileIO.OpenFile("$profile:gm_out.txt", FileMode.WRITE);
		EditablePrefabsConfig cfg = EditablePrefabsConfig.GetConfig("{90B4D95CF3610F3D}Configs/Workbench/EditablePrefabs/EditablePrefabsConfig.conf");
		if (!api || !inp || !outp || !cfg || !cfg.IsValid())
		{
			Print("[SO] no api, input or config", LogLevel.ERROR);
			Workbench.Exit(5);
			return;
		}
		cfg.GetLinks();
		int layer = api.GetCurrentEntityLayerId();
		for (int gx = 1430; gx <= 1720; gx += 5)
		{
			float gy = api.GetTerrainSurfaceY(gx, 2852);
			outp.WriteLine("G|" + gx.ToString() + "|2852|" + gy.ToString(-1, 3));
		}

		array<ResourceName> list = {};
		string r;
		while (!inp.IsEOF())
		{
			r = "";
			inp.ReadLine(r);
			if (r.Length() > 1)
				list.Insert(r);
		}
		inp.Close();

		map<string, SCR_EEditablePrefabResult> results = new map<string, SCR_EEditablePrefabResult>();
		foreach (ResourceName prefab : list)
		{
			api.BeginEntityAction("SO editable");
			cfg.CreateEditablePrefab(api, prefab, false, results);
			api.EndEntityAction("SO editable");

			vector pos = Vector(1575, 0, 2852);
			api.BeginEntityAction("SO measure");
			IEntitySource src = api.CreateEntity(prefab, "", layer, null, pos, vector.Zero);
			api.EndEntityAction("SO measure");
			if (!src)
			{
				outp.WriteLine("FAIL|" + prefab);
				continue;
			}
			IEntity e = api.SourceToEntity(src);
			vector org = e.GetOrigin();
			m_Min = org;
			m_Max = org;
			Grow(e, 0);
			int rel = 0;
			if (e.GetFlags() & EntityFlags.RELATIVE_Y)
				rel = 1;
			vector a = m_Min - org;
			vector b = m_Max - org;
			outp.WriteLine("M|" + prefab + "|" + e.ClassName() + "|" + rel.ToString() + "|" + a.ToString(false) + "|" + b.ToString(false));
			api.BeginEntityAction("SO delete");
			api.DeleteEntity(src);
			api.EndEntityAction("SO delete");
		}

		cfg.GetLinks(true);
		foreach (ResourceName source : list)
		{
			ResourceName ed;
			if (!cfg.GetLinkFromSource(SCR_ConfigHelper.GetGUID(source, true), ed))
			{
				outp.WriteLine("NOE|" + source);
				continue;
			}
			int rpl = 0;
			Resource res = Resource.Load(ed);
			if (res && res.IsValid())
			{
				IEntitySource es = res.GetResource().ToEntitySource();
				if (es && SCR_BaseContainerTools.FindComponentSource(es, RplComponent))
					rpl = 1;
			}
			outp.WriteLine("E|" + source + "|" + ed + "|" + rpl.ToString());
		}
		outp.Close();
		cfg.LogResults(results);
		Print("[SO] editable prefabs done " + list.Count().ToString());
		Workbench.Exit(0);
	}
}
