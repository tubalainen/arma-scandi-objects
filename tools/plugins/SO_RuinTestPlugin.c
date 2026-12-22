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
	static vector s_vCenter;
	static vector s_vMins;
	static vector s_vMaxs;
	static ref array<IEntity> s_aFound = {};

	static bool Collect(IEntity e)
	{
		s_aFound.Insert(e);
		return true;
	}

	static void Cam()
	{
		SCR_ManualCamera mc = SCR_ManualCamera.Cast(GetGame().GetCameraManager().CurrentCamera());
		if (!mc)
		{
			Print("[SO] RT cam: no manual camera", LogLevel.WARNING);
			return;
		}
		SCR_TeleportToCursorManualCameraComponent tc = SCR_TeleportToCursorManualCameraComponent.Cast(mc.FindCameraComponent(SCR_TeleportToCursorManualCameraComponent));
		if (tc)
			tc.TeleportCamera(s_vCenter, false, true, false, false, 55, true);
		else
			mc.SetOrigin(s_vCenter + Vector(0, 25, -45));
		vector cam[4];
		GetGame().GetWorld().GetCurrentCamera(cam);
		Print("[SO] RT cam " + cam[3].ToString());
	}

	static void Mark(string what)
	{
		Print("[SO] RT " + what);
	}

	static void Boom(IEntity owner)
	{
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
		Print("[SO] RT boom health " + hz.GetHealth().ToString() + " of " + hz.GetMaxHealth().ToString());
	}

	static void After()
	{
		s_aFound.Clear();
		GetGame().GetWorld().QueryEntitiesByAABB(s_vMins, s_vMaxs, Collect);
		int ruin, house, kids, debris, other;
		foreach (IEntity e : s_aFound)
		{
			if (!e.GetPrefabData())
				continue;
			string p = e.GetPrefabData().GetPrefabName();
			if (p.Contains("SO_Lamellhus_3van_Ruin"))
				ruin++;
			else if (p.Contains("SO_Lamellhus_3van.et"))
				house++;
			else if (p.Contains("DebrisPile"))
				debris++;
			else if (p.Contains("Windows/") || p.Contains("Doors/") || p.Contains("Props/") || p.Contains("Ladders/"))
				kids++;
			else
				other++;
		}
		Print(string.Format("[SO] RT after ruin=%1 house=%2 debris=%3 windows_doors_props=%4 other=%5", ruin, house, debris, kids, other));
		Print("[SO] RT done");
	}
}

modded class SCR_DestructibleBuildingComponent
{
	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);
		if (!GetGame().InPlayMode() || !owner.GetPrefabData())
			return;
		if (!owner.GetPrefabData().GetPrefabName().Contains("SO_Lamellhus_3van.et"))
			return;
		if (!FileIO.FileExists("$profile:ruintest.txt"))
			return;
		owner.GetWorldBounds(SO_RuinTest.s_vMins, SO_RuinTest.s_vMaxs);
		SO_RuinTest.s_vCenter = (SO_RuinTest.s_vMins + SO_RuinTest.s_vMaxs) * 0.5;
		Print("[SO] RT found house at " + owner.GetOrigin().ToString());
		ScriptCallQueue q = GetGame().GetCallqueue();
		q.CallLater(SO_RuinTest.Cam, 15000);
		q.CallLater(SO_RuinTest.Mark, 30000, false, "before");
		q.CallLater(SO_RuinTest.Boom, 35000, false, owner);
		q.CallLater(SO_RuinTest.Mark, 45000, false, "t=10");
		q.CallLater(SO_RuinTest.Mark, 60000, false, "t=25");
		q.CallLater(SO_RuinTest.Mark, 80000, false, "t=45");
		q.CallLater(SO_RuinTest.After, 85000);
	}
}
