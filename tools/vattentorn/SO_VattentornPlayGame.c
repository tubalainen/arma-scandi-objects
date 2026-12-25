// Game-script half of the water tower play test. run_vattentorn.py puts it in a throw-away addon under .tmp (Scripts/Game):
// a modded game class does not compile in the WorkbenchGame module (Unknown type).

class SO_VtTest
{
	static ref map<string, IEntity> s_mHouses = new map<string, IEntity>();
	static ref array<string> s_aLines = {};
	static ref array<IEntity> s_aDoors = {};
	static ref array<IEntity> s_aDoorHouse = {};
	static bool s_bStarted;

	static void Load()
	{
		FileHandle f = FileIO.OpenFile("$profile:vtorntest.txt", FileMode.READ);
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

	static void FindDoors(IEntity e, IEntity house)
	{
		IEntity c = e.GetChildren();
		while (c)
		{
			if (DoorComponent.Cast(c.FindComponent(DoorComponent)))
			{
				s_aDoors.Insert(c);
				s_aDoorHouse.Insert(house);
			}
			FindDoors(c, house);
			c = c.GetSibling();
		}
	}

	static void Open()
	{
		foreach (string n, IEntity h : s_mHouses)
			FindDoors(h, h);
		foreach (IEntity d : s_aDoors)
			DoorComponent.Cast(d.FindComponent(DoorComponent)).SetControlValue(1, RplId.Invalid());
		Print("[SO] VT doors " + s_aDoors.Count().ToString());
	}

	// hinge and leaf middle, local to the house: tells which way the leaf went
	static void Report()
	{
		foreach (int i, IEntity d : s_aDoors)
		{
			DoorComponent dc = DoorComponent.Cast(d.FindComponent(DoorComponent));
			IEntity house = s_aDoorHouse[i];
			vector h = house.CoordToLocal(d.GetOrigin());
			vector m = house.CoordToLocal(Mid(d));
			string line = "[SO] VT door " + i.ToString() + " | hinge " + h.ToString() + " | mid " + m.ToString();
			line += " | state " + dc.GetNormalizedDoorState().ToString() + " | range " + dc.GetAngleRange().ToString();
			Print(line);
		}
	}

	static vector Vec(array<string> v, int i)
	{
		return Vector(v[i].ToFloat(), v[i + 1].ToFloat(), v[i + 2].ToFloat());
	}

	static void Walk()
	{
		IEntity house;
		int good, bad;
		foreach (string r : s_aLines)
		{
			array<string> v = {};
			r.Split(" ", v, true);
			if (v[0] == "H")
			{
				house = s_mHouses.Get(v[1]);
				Print("[SO] VT walk house " + v[1]);
			}
			if (v[0] != "W" || !house)
				continue;
			TraceSphere tp = new TraceSphere();
			tp.Radius = 0.30;
			tp.Start = house.CoordToParent(Vec(v, 2));
			tp.End = house.CoordToParent(Vec(v, 5));
			tp.Flags = TraceFlags.ENTS;
			tp.LayerMask = EPhysicsLayerPresets.Character;
			float f = GetGame().GetWorld().TraceMove(tp, null);
			// ground under the end point: the step must be there, about 0.95 m down
			TraceParam dn = new TraceParam();
			dn.Start = tp.End;
			dn.End = tp.End - "0 2.5 0";
			dn.Flags = TraceFlags.ENTS | TraceFlags.WORLD;
			dn.LayerMask = EPhysicsLayerPresets.Character;
			float g = GetGame().GetWorld().TraceMove(dn, null) * 2.5;
			if (f >= 1 && g > 0.75 && g < 1.25)
			{
				good++;
				continue;
			}
			bad++;
			string hit = "";
			if (tp.TraceEnt)
			{
				hit = tp.TraceEnt.ClassName();
				if (tp.TraceEnt.GetPrefabData())
					hit = tp.TraceEnt.GetPrefabData().GetPrefabName();
			}
			Print("[SO] VT walk STOP " + v[1] + " free " + f.ToString() + " ground " + g.ToString() + " " + hit);
		}
		Print("[SO] VT walk sum ok " + good.ToString() + " stop " + bad.ToString());
	}

	static void Cam(string name, string r)
	{
		array<string> v = {};
		r.Split(" ", v, true);
		IEntity house = s_mHouses.Get(name);
		SCR_ManualCamera mc = SCR_ManualCamera.Cast(GetGame().GetCameraManager().CurrentCamera());
		if (!mc || !house)
		{
			Print("[SO] VT no manual camera or house", LogLevel.WARNING);
			return;
		}
		vector m[4];
		Math3D.DirectionAndUpMatrix(house.VectorToParent(Vec(v, 5)), "0 1 0", m);
		m[3] = house.CoordToParent(Vec(v, 2));
		mc.SetWorldTransform(m);
		mc.SetDirty(true);
	}

	static ref array<IEntity> s_aFound = {};

	static bool Collect(IEntity e)
	{
		s_aFound.Insert(e);
		return true;
	}

	static void Bounds()
	{
		foreach (string n, IEntity h : s_mHouses)
		{
			vector mn, mx;
			h.GetWorldBounds(mn, mx);
			s_mMins.Set(n, mn - "1 15 1");
			s_mMaxs.Set(n, mx + "1 1 1");
			s_mMats.Set(n, h.GetOrigin());
		}
	}

	static ref map<string, vector> s_mMins = new map<string, vector>();
	static ref map<string, vector> s_mMaxs = new map<string, vector>();
	static ref map<string, vector> s_mMats = new map<string, vector>();

	static void Boom()
	{
		foreach (string n, IEntity h : s_mHouses)
		{
			SCR_DestructibleBuildingComponent comp = SCR_DestructibleBuildingComponent.Cast(h.FindComponent(SCR_DestructibleBuildingComponent));
			HitZone hz = comp.GetDefaultHitZone();
			vector hp[3];
			SCR_DamageContext ctx = new SCR_DamageContext(EDamageType.TRUE, hz.GetMaxHealth() * 2, hp, null, hz, Instigator.CreateInstigator(null), null, -1, -1);
			ctx.hitEntity = h;
			comp.HandleDamage(ctx);
			Print("[SO] VT boom " + n);
		}
	}

	// what is left inside the tower's box (from 15 m below ground to the top)
	static void Left(string when)
	{
		foreach (string n, vector mn : s_mMins)
		{
			s_aFound.Clear();
			GetGame().GetWorld().QueryEntitiesByAABB(mn, s_mMaxs.Get(n), Collect);
			int ruin, rest;
			foreach (IEntity e : s_aFound)
			{
				if (!e.GetPrefabData())
					continue;
				string p = SCR_BaseContainerTools.GetPrefabResourceName(e.GetPrefabData().GetPrefab());
				if (p.Contains("_Ruin.et"))
					ruin++;
				else if (p.Contains("SO_") || p.Contains("Windows/") || p.Contains("Doors/") || p.Contains("Props/") || p.Contains("Decals/") || p.Contains("BuildingParts/"))
				{
					rest++;
					if (rest <= 12 && when != "before")
						Print("[SO] VT left " + n + " " + p + " " + e.GetOrigin().ToString());
				}
			}
			Print(string.Format("[SO] VT %1 %2: ruin %3 rest %4", when, n, ruin, rest));
		}
	}

	static void RuinCam(string n)
	{
		SCR_ManualCamera mc = SCR_ManualCamera.Cast(GetGame().GetCameraManager().CurrentCamera());
		if (!mc)
			return;
		vector m[4];
		vector o = s_mMats.Get(n);
		vector c = o + "-15 7 -20";
		Math3D.DirectionAndUpMatrix(o + "0 2 0" - c, "0 1 0", m);
		m[3] = c;
		mc.SetWorldTransform(m);
		mc.SetDirty(true);
	}

	static void Mark(string what)
	{
		Print("[SO] VT " + what);
	}

	static void Start(IEntity owner, string name)
	{
		s_mHouses.Set(name, owner);
		Print("[SO] VT house " + name + " at " + owner.GetOrigin().ToString());
		if (s_bStarted)
			return;
		s_bStarted = true;
		Load();
		ScriptCallQueue q = GetGame().GetCallqueue();
		q.CallLater(Open, 15000);
		q.CallLater(Report, 22000);
		q.CallLater(Walk, 23000);
		int t = 25000;
		string house;
		foreach (string r : s_aLines)
		{
			array<string> v = {};
			r.Split(" ", v, true);
			if (v[0] == "H")
				house = v[1];
			if (v[0] != "C")
				continue;
			q.CallLater(Cam, t, false, house, r);
			q.CallLater(Mark, t + 5000, false, "shot " + v[1]);
			t += 8000;
		}
		q.CallLater(Bounds, t - 1000);
		q.CallLater(Left, t - 500, false, "before");
		q.CallLater(RuinCam, t, false, "SO_Vattentorn_Svamp.et");
		q.CallLater(Boom, t + 1000);
		q.CallLater(Mark, t + 4000, false, "shot rivning_3s");
		q.CallLater(Mark, t + 30000, false, "shot ruin_svamp");
		q.CallLater(RuinCam, t + 33000, false, "SO_Vattentorn_Tegel.et");
		q.CallLater(Mark, t + 38000, false, "shot ruin_tegel");
		q.CallLater(Left, t + 47000, false, "after");
		q.CallLater(Mark, t + 48000, false, "done");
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
		int i = p.IndexOf("SO_Vattentorn_");
		if (i < 0 || !FileIO.FileExists("$profile:vtorntest.txt"))
			return;
		SO_VtTest.Start(owner, p.Substring(i, p.Length() - i));
	}
}
