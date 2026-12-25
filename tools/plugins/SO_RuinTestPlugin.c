// Test of the lamellhus destruction in Play (2026-12-22). Lives in tools\plugins, never in the mod:
// wb.py run copies it into a throw-away wrapper (Scripts/WorkbenchGame).
//
// The plugin opens the world from -wbbWorld and switches to Play. In Play, the modded
// SCR_DestructibleBuildingComponent below notices the lamellhus (only when $profile:ruintest.txt
// exists) and runs, on the game call queue:
//   +15 s  Game Master camera to the house                    "[SO] RT cam"
//   +30 s  picture moment                                    "[SO] RT before"
//   +35 s  the real damage path: HandleDamage with TRUE damage = max health x 2
//          (same SCR_DamageContext as DestroyChildDestructibles in vanilla)   "[SO] RT boom"
//   +45/+60/+80 s picture moments                            "[SO] RT t=N"
//   +85 s  what stands in the house's box now                "[SO] RT after ..." , "[SO] RT done"
// The runner (run_gm_test2.py, step ruintest) grabs the window at each marker.

[WorkbenchPluginAttribute(name: "SO: ruin test", wbModules: {"WorldEditor"})]
class SO_RuinTestPlugin : WorkbenchPlugin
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

class SO_RuinTest
{
	static ref array<IEntity> s_aFound = {};
	static ref array<IEntity> s_aHouses = {};
	static ref array<vector> s_aMins = {};
	static ref array<vector> s_aMaxs = {};
	static ref array<string> s_aNames = {};
	static int s_iDone;

	static bool Collect(IEntity e)
	{
		s_aFound.Insert(e);
		return true;
	}

	// an instance inside another prefab has no name of its own (NOTES.md, Radhus)
	static string Name(IEntity e)
	{
		if (!e || !e.GetPrefabData())
			return "";
		return SCR_BaseContainerTools.GetPrefabResourceName(e.GetPrefabData().GetPrefab());
	}

	static void Cam(int i)
	{
		vector c = (s_aMins[i] + s_aMaxs[i]) * 0.5;
		SCR_ManualCamera mc = SCR_ManualCamera.Cast(GetGame().GetCameraManager().CurrentCamera());
		if (!mc)
		{
			Print("[SO] RT cam: no manual camera", LogLevel.WARNING);
			return;
		}
		SCR_TeleportToCursorManualCameraComponent tc = SCR_TeleportToCursorManualCameraComponent.Cast(mc.FindCameraComponent(SCR_TeleportToCursorManualCameraComponent));
		if (tc)
			tc.TeleportCamera(c, false, true, false, false, 45, true);
		else
			mc.SetOrigin(c + Vector(0, 25, -45));
		vector cam[4];
		GetGame().GetWorld().GetCurrentCamera(cam);
		Print("[SO] RT cam " + s_aNames[i] + " " + cam[3].ToString());
		Count(i, "before", false);
	}

	static void Mark(string what)
	{
		Print("[SO] RT " + what);
	}

	static void Boom(int i)
	{
		IEntity owner = s_aHouses[i];
		if (!owner)
		{
			Print("[SO] RT boom: house already gone", LogLevel.WARNING);
			return;
		}
		SCR_DestructibleBuildingComponent comp = SCR_DestructibleBuildingComponent.Cast(owner.FindComponent(SCR_DestructibleBuildingComponent));
		HitZone hz = comp.GetDefaultHitZone();
		vector hitPosDirNorm[3];
		SCR_DamageContext ctx = new SCR_DamageContext(EDamageType.TRUE, hz.GetMaxHealth() * 2, hitPosDirNorm, null, hz, Instigator.CreateInstigator(null), null, -1, -1);
		ctx.hitEntity = owner;
		comp.HandleDamage(ctx);
		Print("[SO] RT boom " + s_aNames[i] + " health " + hz.GetHealth().ToString() + " of " + hz.GetMaxHealth().ToString());
	}

	static void Count(int i, string when, bool list)
	{
		s_aFound.Clear();
		GetGame().GetWorld().QueryEntitiesByAABB(s_aMins[i] - "0 15 0", s_aMaxs[i], Collect);
		int ruin, house, debris, win, door, furn, other;
		float ruinY = -1000;
		foreach (IEntity e : s_aFound)
		{
			string p = Name(e);
			if (p.IsEmpty())
				continue;
			bool left = true;
			if (p.Contains("Ruin"))
			{
				ruin++;
				ruinY = e.GetOrigin()[1];
				left = false;
			}
			else if (p.Contains("Debris"))
			{
				debris++;
				left = false;
			}
			else if (p.Contains("Houses/Nordic/SO_"))
				house++;
			else if (p.Contains("Windows/"))
				win++;
			else if (p.Contains("Doors/"))
				door++;
			else if (p.Contains("Props/") || p.Contains("Furniture") || p.Contains("Ladder") || p.Contains("Decorations"))
				furn++;
			else
			{
				other++;
				left = false;
			}
			if (list && left)
				Print("[SO] RT left " + s_aNames[i] + " " + p + " y " + e.GetOrigin()[1].ToString());
		}
		Print(string.Format("[SO] RT count %1 %2 ruin=%3 ruin_y=%4 house=%5 windows=%6 doors=%7 props_furniture=%8 debris=%9", when, s_aNames[i], ruin, ruinY, house, win, door, furn, debris) + " other=" + other.ToString() + " of " + s_aFound.Count().ToString());
	}

	static void After(int i)
	{
		Count(i, "after", true);
		s_iDone++;
		if (s_iDone == s_aHouses.Count())
			Print("[SO] RT done");
	}

	static void Add(IEntity owner, string name)
	{
		int i = s_aHouses.Insert(owner);
		vector mn, mx;
		owner.GetWorldBounds(mn, mx);
		s_aMins.Insert(mn);
		s_aMaxs.Insert(mx);
		s_aNames.Insert(name);
		Print("[SO] RT found " + name + " at " + owner.GetOrigin().ToString() + " bounds " + mn.ToString() + " " + mx.ToString());
		int t = 15000 + i * 75000;
		ScriptCallQueue q = GetGame().GetCallqueue();
		q.CallLater(Cam, t, false, i);
		q.CallLater(Mark, t + 15000, false, "before " + name);
		q.CallLater(Boom, t + 20000, false, i);
		q.CallLater(Mark, t + 30000, false, "t=10 " + name);
		q.CallLater(Mark, t + 45000, false, "t=25 " + name);
		q.CallLater(Mark, t + 65000, false, "t=45 " + name);
		q.CallLater(After, t + 70000, false, i);
	}
}

modded class SCR_DestructibleBuildingComponent
{
	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);
		if (!GetGame().InPlayMode() || !owner.GetPrefabData())
			return;
		string p = owner.GetPrefabData().GetPrefabName();
		string name;
		if (p.Contains("SO_Lamellhus_3van.et"))
			name = "lamellhus";
		else if (p.Contains("SO_House_Wooden_E_1I01_Falu.et"))
			name = "trahus";
		else if (p.Contains("SO_FarmHouse_E_1L01_Falu.et"))
			name = "bondgard";
		else
			return;
		if (!FileIO.FileExists("$profile:ruintest.txt"))
			return;
		SO_RuinTest.Add(owner, name);
	}
}
