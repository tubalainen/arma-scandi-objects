// Game-script half of the bensin play test. run_radhus.py puts it in a throw-away addon under .tmp (Scripts/Game):
// a modded game class does not compile in the WorkbenchGame module (Unknown type).

class SO_RadTest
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
		FileHandle f = FileIO.OpenFile("$profile:radtest.txt", FileMode.READ);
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
		Print("[SO] RAD doors " + s_aDoors.Count().ToString());
	}

	// hinge and leaf middle, local to the house: tells which way the leaf went
	static void Report()
	{
		foreach (int i, IEntity d : s_aDoors)
		{
			DoorComponent dc = DoorComponent.Cast(d.FindComponent(DoorComponent));
			vector h = s_House.CoordToLocal(d.GetOrigin());
			vector m = s_House.CoordToLocal(Mid(d));
			string line = "[SO] RAD door " + i.ToString() + " | hinge " + h.ToString() + " | mid " + m.ToString();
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
			Print("[SO] RAD walk " + ok + " " + v[1] + " " + f.ToString() + " " + hit);
		}
	}

	static void Cam(string r)
	{
		array<string> v = {};
		r.Split(" ", v, true);
		SCR_ManualCamera mc = SCR_ManualCamera.Cast(GetGame().GetCameraManager().CurrentCamera());
		if (!mc)
		{
			Print("[SO] RAD no manual camera", LogLevel.WARNING);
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
		Print("[SO] RAD " + what);
	}

	static void Boom()
	{
		SCR_DestructibleBuildingComponent comp = SCR_DestructibleBuildingComponent.Cast(s_House.FindComponent(SCR_DestructibleBuildingComponent));
		HitZone hz = comp.GetDefaultHitZone();
		vector hp[3];
		SCR_DamageContext ctx = new SCR_DamageContext(EDamageType.TRUE, hz.GetMaxHealth() * 2, hp, null, hz, Instigator.CreateInstigator(null), null, -1, -1);
		ctx.hitEntity = s_House;
		comp.HandleDamage(ctx);
		Print("[SO] RAD boom");
	}

	static IEntity s_Ref;

	static bool FindRef(IEntity e)
	{
		if (e.GetPrefabData() && Name(e).Contains("SO_Bensinstation_Skarmtak.et") && e.FindComponent(SCR_DestructibleBuildingComponent))
			s_Ref = e;
		return true;
	}

	static IEntity s_Sign;

	static bool FindSign(IEntity e)
	{
		if (e.GetPrefabData() && Name(e).Contains("SO_Bensinstation_Prisskylt.et") && e.FindComponent(SCR_DestructibleBuildingComponent))
			s_Sign = e;
		return true;
	}

	static ref array<IEntity> s_aTrack = {};

	// follow windows/doors/props of the house and of a vanilla-mesh villa (reference) while they sink
	static void TrackStart()
	{
		GetGame().GetWorld().QueryEntitiesBySphere(s_House.GetOrigin(), 260, FindRef);
		GetGame().GetWorld().QueryEntitiesBySphere(s_House.GetOrigin(), 60, FindSign);
		TrackKids(s_House, 0);
		if (s_Ref)
		{
			TrackKids(s_Ref, 0);
			Print("[SO] RAD ref " + s_Ref.GetPrefabData().GetPrefabName());
		}
		foreach (int i, IEntity e : s_aTrack)
			Print("[SO] RAD track " + i.ToString() + " " + e.ClassName() + " " + Name(e));
	}

	static void TrackKids(IEntity owner, int depth)
	{
		int win, door, prop;
		IEntity c = owner.GetChildren();
		while (c)
		{
			if (c.GetPrefabData())
			{
				string p = Name(c);
				if (p.Contains("Windows/") && win < 3)
				{
					win++;
					s_aTrack.Insert(c);
				}
				else if ((p.Contains("Doors/") || p.Contains("Innerdorr")) && door < 2)
				{
					door++;
					s_aTrack.Insert(c);
				}
				else if (p.Contains("urniture") && prop < 1 && c.GetChildren())
				{
					prop++;
					s_aTrack.Insert(c);
					s_aTrack.Insert(c.GetChildren());
				}
			}
			c = c.GetSibling();
		}
	}

	static void Track(int ms)
	{
		string l = "[SO] RAD y t=" + ms.ToString();
		if (s_House)
			l += " house " + s_House.GetOrigin()[1].ToString();
		if (s_Ref)
			l += " ref " + s_Ref.GetOrigin()[1].ToString();
		foreach (int i, IEntity e : s_aTrack)
		{
			if (e)
			{
				vector m[4];
				e.GetWorldTransform(m);
				l += " | " + i.ToString() + ":" + m[3][1].ToString(-1, 1);
				if (!e.GetParent())
					l += "loose";
			}
			else
				l += " | " + i.ToString() + ":-";
		}
		Print(l);
	}

	static void BoomRef()
	{
		if (!s_Ref)
			return;
		IEntity h = s_House;
		s_House = s_Ref;
		Boom();
		if (s_Sign)
		{
			s_House = s_Sign;
			Boom();
		}
		s_House = h;
	}

	// an instance inside another prefab has no name of its own: ask for the nearest named ancestor
	static string Name(IEntity e)
	{
		if (!e || !e.GetPrefabData())
			return "";
		return SCR_BaseContainerTools.GetPrefabResourceName(e.GetPrefabData().GetPrefab());
	}

	static void Count()
	{
		s_aFound.Clear();
		GetGame().GetWorld().QueryEntitiesByAABB(s_vMins, s_vMaxs, Collect);
		int win, other;
		foreach (IEntity e : s_aFound)
		{
			if (Name(e).Contains("Windows/"))
				win++;
			else if (Name(e).Contains("Props/"))
				other++;
		}
		Print("[SO] RAD before windows=" + win.ToString() + " props=" + other.ToString());
	}

	// everything left in the house's box, from 15 m below the ground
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
			if (p.Contains("Windows/") || p.Contains("Doors/") || p.Contains("Innerdorr") || p.Contains("Props/") || p.Contains("Bensin"))
			{
				kids++;
				Print("[SO] RAD left " + p + " y " + e.GetOrigin()[1].ToString());
			}
		}
		Print("[SO] RAD after left=" + kids.ToString() + " of " + s_aFound.Count().ToString() + " entities");
	}

	static void Start(IEntity owner)
	{
		s_House = owner;
		owner.GetWorldBounds(s_vMins, s_vMaxs);
		Print("[SO] RAD house at " + owner.GetOrigin().ToString() + " bounds " + s_vMins.ToString() + " " + s_vMaxs.ToString());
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
			q.CallLater(TrackStart, t - 1000);
			q.CallLater(Count, t - 500);
			q.CallLater(Boom, t);
			q.CallLater(BoomRef, t + 200);
			array<int> at = {500, 2000, 4000, 6000, 9000, 12000, 16000, 22000, 30000, 45000};
			foreach (int a : at)
			{
				q.CallLater(Track, t + a, false, a);
				q.CallLater(Mark, t + a + 50, false, "shot riv_" + a.ToString());
			}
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
		if (!SO_RadTest.Name(owner).Contains("SO_Bensinstation_Butik.et"))
			return;
		if (!FileIO.FileExists("$profile:radtest.txt"))
			return;
		SO_RadTest.Start(owner);
	}
}
