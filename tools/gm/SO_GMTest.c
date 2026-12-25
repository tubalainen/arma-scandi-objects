// The Game Master test itself. A modded game class must be in Scripts/Game, so run_gm.py puts this file in the
// private copy during the step "spel" and takes it away again. Never in the mod.

class SO_GMTest
{
	static ref array<ResourceName> s_aList = {};
	static int s_iNow;
	static int s_iFlik;
	static int s_iBad;
	static int s_iTab;						// how many of the list belong to our tab; the rest are the game's own, for comparison
	static ref array<IEntity> s_aOld = {};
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
		GetGame().GetWorld().QueryEntitiesByAABB(SPOT - Vector(60, 0, 60), SPOT + Vector(60, 120, 60), Collect);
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
			if (r.Length() < 2)
				continue;
			if (r.StartsWith("="))					// kort prov: antalet i fliken när bara några objekt placeras
			{
				s_iFlik = r.Substring(1, r.Length() - 1).ToInt();
				continue;
			}
			if (r.StartsWith("+"))
				r = r.Substring(1, r.Length() - 1);
			else
				s_iTab++;
			s_aList.Insert(r);
		}
		if (f)
			f.Close();
		if (s_iFlik > 0)
			s_iTab = s_iFlik;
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
		if (n != s_iTab)
			ok = "FEL";
		Say("tab count " + ok + " " + n.ToString() + " of " + s_iTab.ToString());
		Say("shot flik");
		Q().CallLater(Next, 5000, false);
	}

	static void Next()
	{
		if (s_iNow >= s_aList.Count())
		{
			Say("resultat " + (s_aList.Count() - s_iBad).ToString() + " av " + s_aList.Count().ToString() + " godkanda");
			Q().CallLater(Say, 32000, false, "done");		// före klockorna: ett fel där får inte hålla kvar låset
			Klockor();
			return;
		}
		s_iBefore = Around();
		s_aOld.Copy(s_aFound);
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

	// Moraklockan bredvid spelets golvklocka vid två olika tider: visarna ska stå lika. Bild och benens lägen i loggen.
	static void Klockor()
	{
		GetGame().GetMenuManager().CloseMenuByPreset(ChimeraMenuPreset.EditorBrowserDialog);	// bara listan, inte Game Master
		s_aOld.Clear();
		Klocka("{108B2B2A04700231}Prefabs/Props/Furniture/ClockFloor_01.et", 0.4);
		Klocka("{D70A13BA282645E5}Prefabs/Props/Nordic/Moraklocka/SO_Moraklocka_Bla.et", -0.4);
		Tid(15.6667);
		Q().CallLater(Las, 8000, false, "klocka_1540");
		Q().CallLater(Tid, 14000, false, 9.1667);
		Q().CallLater(Las, 22000, false, "klocka_0910");
	}

	static void Klocka(ResourceName r, float dx)
	{
		EntitySpawnParams p = new EntitySpawnParams();
		p.TransformMode = ETransformMode.WORLD;
		Math3D.MatrixIdentity4(p.Transform);
		vector pos = SPOT + Vector(dx, 0, 0);
		pos[1] = GetGame().GetWorld().GetSurfaceY(pos[0], pos[2]);
		p.Transform[3] = pos;
		Resource res = Resource.Load(r);
		IEntity e = GetGame().SpawnEntityPrefab(res, GetGame().GetWorld(), p);
		if (e)
			s_aOld.Insert(e);
		else
			Say("KLOCKA FEL " + r);
	}

	static void Tid(float h)
	{
		ChimeraWorld w = ChimeraWorld.CastFrom(GetGame().GetWorld());
		TimeAndWeatherManagerEntity tw = w.GetTimeAndWeatherManager();
		if (!tw)
		{
			Say("KLOCKA FEL ingen tid");
			return;
		}
		tw.SetIsDayAutoAdvanced(false);
		bool ok = tw.SetTimeOfTheDay(h, true);
		Say("KLOCKA tid " + ok.ToString() + " " + tw.GetTimeOfTheDay().ToString());
		SCR_ManualCamera mc = SCR_ManualCamera.Cast(GetGame().GetCameraManager().CurrentCamera());
		if (!mc)
		{
			Say("KLOCKA FEL ingen kamera");
			return;
		}
		vector m[4];
		Math3D.DirectionAndUpMatrix("0 0 -1", "0 1 0", m);
		vector pos = SPOT + "0 0 1.5";
		pos[1] = GetGame().GetWorld().GetSurfaceY(SPOT[0], SPOT[2]) + 1.75;
		m[3] = pos;
		mc.SetWorldTransform(m);
		mc.SetDirty(true);
	}

	static void Las(string bild)
	{
		array<string> ben = {"HourHand", "MinuteHand"};
		foreach (IEntity e : s_aOld)
		{
			if (!e || !e.GetAnimation())
				continue;
			foreach (string b : ben)
			{
				vector m[4];
				TNodeId id = e.GetAnimation().GetBoneIndex(b);
				bool ok = e.GetAnimation().GetBoneMatrix(id, m);
				vector v0 = m[0];
				vector v1 = m[1];
				vector v2 = m[2];
				Say("KLOCKA " + bild + " " + FilePath.StripPath(e.GetPrefabData().GetPrefabName()) + " " + b + " " + ok.ToString() + " " + v0.ToString() + " | " + v1.ToString() + " | " + v2.ToString());
			}
		}
		Say("shot " + bild);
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
		Math3D.AnglesToMatrix(Vector(37, 0, 0), t);
		t[3] = o.GetOrigin() + Vector(12, 0, 6);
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
		{
			s_iBad++;
			Say("REST " + FilePath.StripPath(s_aList[s_iNow]) + " " + s_iBefore.ToString() + " -> " + now.ToString());
			foreach (IEntity e : s_aFound)
			{
				if (!e || s_aOld.Contains(e))
					continue;
				string who = e.ClassName();
				if (e.GetPrefabData())
					who += " " + e.GetPrefabData().GetPrefabName();
				if (e.GetParent())
					who += " parent " + e.GetParent().ClassName();
				Say("  kvar " + who);
			}
		}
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
