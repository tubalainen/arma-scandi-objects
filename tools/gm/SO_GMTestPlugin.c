// Game Master test in Play (wrapper only, never in the mod).
// Input $profile:gm_test.txt: one {GUID}E_*.et per line, in the order of the registry.
// Opens the editor and our tab, then places every object, moves it, checks that its children
// followed, deletes it and checks that nothing is left. Log: "[SO] GMT ...".

[WorkbenchPluginAttribute(name: "SO: GM test", wbModules: {"WorldEditor"})]
class SO_GMTestPlugin : WorkbenchPlugin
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

class SO_GMTest
{
	static ref array<ResourceName> s_aList = {};
	static int s_iNow;
	static int s_iBad;
	static SCR_EditableEntityComponent s_Ent;
	static ref array<IEntity> s_aKids = {};
	static ref array<vector> s_aLocal = {};
	static ref array<IEntity> s_aFound = {};
	static int s_iBefore;
	static const vector SPOT = "1575 0 2852";

	static void Say(string s)
	{
		Print("[SO] GMT " + s);
	}

	static ScriptCallQueue Q()
	{
		return GetGame().GetCallqueue();
	}

	static bool Collect(IEntity e)
	{
		s_aFound.Insert(e);
		return true;
	}

	static int Around()
	{
		s_aFound.Clear();
		GetGame().GetWorld().QueryEntitiesByAABB(SPOT - "60 0 60", SPOT + "60 120 60", Collect);
		return s_aFound.Count();
	}

	static void Kids(IEntity e, IEntity root, int depth)
	{
		IEntity c = e.GetChildren();
		while (c)
		{
			s_aKids.Insert(c);
			s_aLocal.Insert(root.CoordToLocal(c.GetOrigin()));
			if (depth < 6)
				Kids(c, root, depth + 1);
			c = c.GetSibling();
		}
	}

	static void Start()
	{
		FileHandle f = FileIO.OpenFile("$profile:gm_test.txt", FileMode.READ);
		string r;
		while (f && !f.IsEOF())
		{
			r = "";
			f.ReadLine(r);
			if (r.Length() > 1)
				s_aList.Insert(r);
		}
		if (f)
			f.Close();
		Say("start " + s_aList.Count().ToString());
		if (!SCR_EditorManagerEntity.IsOpenedInstance())
			Say("open editor " + SCR_EditorManagerEntity.OpenInstance().ToString());
		Q().CallLater(Browser, 12000, false);
	}

	static void Browser()
	{
		SCR_ContentBrowserEditorComponent cb = SCR_ContentBrowserEditorComponent.Cast(SCR_ContentBrowserEditorComponent.GetInstance(SCR_ContentBrowserEditorComponent, true));
		if (!cb)
		{
			Say("FEL no content browser");
			Q().CallLater(Next, 1000, false);
			return;
		}
		int ix = cb.SO_GetTabIndex();
		Say("tab index " + ix.ToString() + " open " + SCR_ContentBrowserEditorComponent.OpenBrowserInstance(ix).ToString());
		Q().CallLater(Count, 9000, false);
	}

	static void Count()
	{
		SCR_ContentBrowserEditorComponent cb = SCR_ContentBrowserEditorComponent.Cast(SCR_ContentBrowserEditorComponent.GetInstance(SCR_ContentBrowserEditorComponent, true));
		int n = cb.GetFilteredPrefabCount();
		string ok = "OK";
		if (n != s_aList.Count())
			ok = "FEL";
		Say("tab count " + ok + " " + n.ToString() + " of " + s_aList.Count().ToString());
		Say("shot flik");
		Q().CallLater(Next, 5000, false);
	}

	static void Next()
	{
		if (s_iNow >= s_aList.Count())
		{
			Say("resultat " + (s_aList.Count() - s_iBad).ToString() + " av " + s_aList.Count().ToString() + " godkanda");
			Say("done");
			return;
		}
		s_iBefore = Around();
		vector t[4];
		Math3D.MatrixIdentity4(t);
		t[3] = SPOT;
		t[3][1] = GetGame().GetWorld().GetSurfaceY(SPOT[0], SPOT[2]);
		s_Ent = SCR_PlacingEditorComponent.SpawnEntityResource(s_aList[s_iNow], t);
		if (!s_Ent)
		{
			Bad("not placed");
			return;
		}
		Q().CallLater(Move, 700, false);
	}

	static void Bad(string why)
	{
		s_iBad++;
		Say("FEL " + s_aList[s_iNow] + " " + why);
		s_iNow++;
		Q().CallLater(Next, 100, false);
	}

	static void Move()
	{
		IEntity o = s_Ent.GetOwner();
		s_aKids.Clear();
		s_aLocal.Clear();
		Kids(o, o, 0);
		vector t[4];
		Math3D.AnglesToMatrix("37 0 0", t);
		t[3] = o.GetOrigin() + "12 0 6";
		s_Ent.SetTransform(t, true);
		Q().CallLater(Check, 500, false);
	}

	static void Check()
	{
		IEntity o = s_Ent.GetOwner();
		int behind = 0;
		float worst = 0;
		string who = "";
		foreach (int i, IEntity k : s_aKids)
		{
			if (!k)
				continue;
			float d = vector.Distance(o.CoordToLocal(k.GetOrigin()), s_aLocal[i]);
			if (d > 0.05)
			{
				behind++;
				if (d > worst)
				{
					worst = d;
					who = k.ClassName();
					if (k.GetPrefabData())
						who = k.GetPrefabData().GetPrefabName();
				}
			}
		}
		string moved = vector.DistanceXZ(o.GetOrigin(), SPOT).ToString(-1, 1);
		string line = FilePath.StripPath(s_aList[s_iNow]) + " kids " + s_aKids.Count().ToString() + " behind " + behind.ToString() + " " + worst.ToString(-1, 2) + " " + who + " moved " + moved;
		if (behind > 0)
		{
			s_iBad++;
			Say("KVAR " + line);
		}
		else
			Say("flytt " + line);
		s_Ent.Delete(true);
		Q().CallLater(After, 900, false);
	}

	static void After()
	{
		int now = Around();
		if (now > s_iBefore)
			Say("REST " + FilePath.StripPath(s_aList[s_iNow]) + " " + s_iBefore.ToString() + " -> " + now.ToString());
		s_iNow++;
		Next();
	}
}

modded class SCR_BaseGameMode
{
	override void OnGameStart()
	{
		super.OnGameStart();
		if (FileIO.FileExists("$profile:gm_test.txt"))
			GetGame().GetCallqueue().CallLater(SO_GMTest.Start, 15000, false);
	}
}
