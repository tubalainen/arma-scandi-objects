// Speldelen av ladugårdens spelprov: läggs i ett tillfälligt addon (Scripts/Game) av run_ladugard.py.
// En modded spelklass kompilerar inte i modulen WorkbenchGame (Unknown type).

class SO_LadugardTest
{
	static IEntity s_House;
	static ref array<string> s_aLines = {};
	static ref array<IEntity> s_aDoors = {};
	static vector s_vMins;
	static vector s_vMaxs;
	static ref array<IEntity> s_aFound = {};

	static bool Collect(IEntity e)
	{
		s_aFound.Insert(e);
		return true;
	}

	static void Load()
	{
		FileHandle f = FileIO.OpenFile("$profile:ladugardtest.txt", FileMode.READ);
		string r;
		while (f && !f.IsEOF())
		{
			r = "";
			f.ReadLine(r);
			if (r.Length() > 0)
				s_aLines.Insert(r);
		}
		if (f)
			f.Close();
	}

	static vector Mid(IEntity e)
	{
		vector mn, mx;
		e.GetBounds(mn, mx);
		return e.CoordToParent((mn + mx) * 0.5);
	}

	static void FindDoors(IEntity e)
	{
		IEntity c = e.GetChildren();
		while (c)
		{
			if (DoorComponent.Cast(c.FindComponent(DoorComponent)))
			{
				s_aDoors.Insert(c);


			}
			FindDoors(c);
			c = c.GetSibling();
		}
	}

	static void Open()
	{
		FindDoors(s_House);
		foreach (IEntity d : s_aDoors)
			DoorComponent.Cast(d.FindComponent(DoorComponent)).SetControlValue(1, RplId.Invalid());
		Print("[SO] LAD doors " + s_aDoors.Count().ToString());
	}

	// hinge and leaf middle, local to the house: tells which way the leaf went
	static void Report()
	{
		foreach (int i, IEntity d : s_aDoors)
		{
			DoorComponent dc = DoorComponent.Cast(d.FindComponent(DoorComponent));
			vector h = s_House.CoordToLocal(d.GetOrigin());
			vector m = s_House.CoordToLocal(Mid(d));
			string line = "[SO] LAD door " + i.ToString() + " | hinge " + h.ToString() + " | mid " + m.ToString();
			line += " | state " + dc.GetNormalizedDoorState().ToString() + " | range " + dc.GetAngleRange().ToString();
			line += " | pass " + dc.CanCharacterPass(0.6).ToString();
			Print(line);
		}
	}

	static vector Vec(array<string> v, int i)
	{
		return Vector(v[i].ToFloat(), v[i + 1].ToFloat(), v[i + 2].ToFloat());
	}

	static void Walk()
	{
		foreach (string r : s_aLines)
		{
			array<string> v = {};
			r.Split(" ", v, true);
			if (v[0] != "W")
				continue;
			TraceSphere tp = new TraceSphere();
			tp.Radius = 0.30;
			if (v.Count() > 8)
				tp.Radius = v[8].ToFloat();
			tp.Start = s_House.CoordToParent(Vec(v, 2));
			tp.End = s_House.CoordToParent(Vec(v, 5));
			tp.Flags = TraceFlags.ENTS;
			tp.LayerMask = EPhysicsLayerPresets.Character;
			float f = GetGame().GetWorld().TraceMove(tp, null);
			string hit = "";
			if (f < 1 && tp.TraceEnt)
			{
				hit = tp.TraceEnt.ClassName();
				if (tp.TraceEnt.GetPrefabData())
					hit = tp.TraceEnt.GetPrefabData().GetPrefabName();
			}
			string ok = "OK";
			if (f < 1)
				ok = "STOP";
			Print("[SO] LAD walk " + ok + " " + v[1] + " " + f.ToString() + " " + hit);
		}
	}

	static void Cam(string r)
	{
		array<string> v = {};
		r.Split(" ", v, true);
		SCR_ManualCamera mc = SCR_ManualCamera.Cast(GetGame().GetCameraManager().CurrentCamera());
		if (!mc)
		{
			Print("[SO] LAD no manual camera", LogLevel.WARNING);
			return;
		}
		vector m[4];
		Math3D.DirectionAndUpMatrix(s_House.VectorToParent(Vec(v, 5)), "0 1 0", m);
		m[3] = s_House.CoordToParent(Vec(v, 2));
		mc.SetWorldTransform(m);
		mc.SetDirty(true);
	}

	static void Mark(string what)
	{
		Print("[SO] LAD " + what);
	}

	static void Boom()
	{
		SCR_DestructibleBuildingComponent comp = SCR_DestructibleBuildingComponent.Cast(s_House.FindComponent(SCR_DestructibleBuildingComponent));
		HitZone hz = comp.GetDefaultHitZone();
		vector hp[3];
		SCR_DamageContext ctx = new SCR_DamageContext(EDamageType.TRUE, hz.GetMaxHealth() * 2, hp, null, hz, Instigator.CreateInstigator(null), null, -1, -1);
		ctx.hitEntity = s_House;
		comp.HandleDamage(ctx);
		Print("[SO] LAD boom");
	}

	static string Name(IEntity e)
	{
		if (!e || !e.GetPrefabData())
			return "";
		return SCR_BaseContainerTools.GetPrefabResourceName(e.GetPrefabData().GetPrefab());
	}

	static void After()
	{
		s_aFound.Clear();
		GetGame().GetWorld().QueryEntitiesByAABB(s_vMins - "0 15 0", s_vMaxs, Collect);
		int kids;
		foreach (IEntity e : s_aFound)
		{
			string p = Name(e);
			if (p.IsEmpty())
				continue;
			if (p.Contains("Windows/") || p.Contains("Doors/") || p.Contains("Ruin") || p.Contains("Props/") || p.Contains("Ladugard"))
			{
				kids++;
				Print("[SO] LAD left " + p + " y " + e.GetOrigin()[1].ToString());
			}
		}
		Print("[SO] LAD after left=" + kids.ToString() + " of " + s_aFound.Count().ToString() + " entities");
	}

	static void Start(IEntity owner)
	{
		s_House = owner;
		owner.GetWorldBounds(s_vMins, s_vMaxs);
		Print("[SO] LAD house at " + owner.GetOrigin().ToString() + " bounds " + s_vMins.ToString() + " " + s_vMaxs.ToString());
		Load();
		ScriptCallQueue q = GetGame().GetCallqueue();
		q.CallLater(Open, 15000);
		q.CallLater(Report, 22000);
		q.CallLater(Walk, 23000);
		int t = 25000;
		bool boom = false;
		foreach (string r : s_aLines)
		{
			if (r.StartsWith("B"))
				boom = true;
			if (!r.StartsWith("C"))
				continue;
			array<string> v = {};
			r.Split(" ", v, true);
			q.CallLater(Cam, t, false, r);
			q.CallLater(Mark, t + 5000, false, "shot " + v[1]);
			t += 8000;
		}
		if (boom)
		{
			q.CallLater(Boom, t);
			q.CallLater(Mark, t + 1500, false, "shot ruin1");
			q.CallLater(Mark, t + 12000, false, "shot ruin");
			q.CallLater(Mark, t + 30000, false, "shot ruin30");
			q.CallLater(After, t + 46000);
			t += 47000;
		}
		q.CallLater(Mark, t + 1000, false, "done");
	}
}

modded class SCR_DestructibleBuildingComponent
{
	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);
		if (!GetGame().InPlayMode() || !owner.GetPrefabData())
			return;
		if (!owner.GetPrefabData().GetPrefabName().Contains("SO_Ladugard_01.et"))
			return;
		if (!FileIO.FileExists("$profile:ladugardtest.txt"))
			return;
		SO_LadugardTest.Start(owner);
	}
}
