// Dörrprov som en spelare gör: en spelfigur ställs på vardera sidan om varje dörr och kör dörrens egen handling (SCR_DoorUserAction).
// dorrprov.py lägger filen i ett tillfälligt addon, aldrig i modden. $profile:dorrprov.txt: "namn {GUID}prefab [läge vridning]" per rad.
// Läge S = sätts ut vriden, R = sätts ut rakt och vrids sedan som i Game Master, O = vrids så medan dörrarna är öppna.
// Alla lägen skrivs i husets egna axlar, så samma hus ska ge samma rader oavsett vridning.
// Steg: A öppnar, B stänger, A öppnar, A stänger, B öppnar, B stänger. A = bladets stängda +Z-sida.
// Utdata $profile:prov_<namn>.txt: "D nr prefab range | stängt läge | låda" och "S steg nr sida control läge X-axel".
class SO_DorrSpelare
{
	static const ResourceName GUBBE = "{26A9756790131354}Prefabs/Characters/Factions/BLUFOR/US_Army/Character_US_Rifleman.et";
	static const string STEG = "ABAABB";
	static bool s_bIgang;
	static ref array<string> s_aHus = {};
	static ref array<IEntity> s_aDorr = {};
	static ref array<vector> s_aMitt = {};
	static ref array<vector> s_aZ = {};
	static ref FileHandle s_Fil;
	static IEntity s_Hus, s_Gubbe;
	static vector s_vBas;
	static int s_iHus, s_iSteg = -1, s_iDorr, s_iNasta, s_iStart;
	static bool s_bStalld;
	static string s_sLage;
	static float s_fVrid;

	static string Namn(IEntity e)
	{
		string n = e.GetPrefabData().GetPrefabName();
		if (n.IsEmpty())
			n = SCR_BaseContainerTools.GetPrefabResourceName(e.GetPrefabData().GetPrefab());
		return n;
	}

	static string V(vector v)
	{
		return v[0].ToString(-1, 3) + " " + v[1].ToString(-1, 3) + " " + v[2].ToString(-1, 3);
	}

	static string Lage(IEntity e)
	{
		vector m[4];
		e.GetWorldTransform(m);
		return V(s_Hus.CoordToLocal(m[3])) + " " + V(s_Hus.VectorToLocal(m[0])) + " " + V(s_Hus.VectorToLocal(m[2]));
	}

	static void Hitta(IEntity e)
	{
		IEntity c = e.GetChildren();
		while (c)
		{
			if (DoorComponent.Cast(c.FindComponent(DoorComponent)) && !Namn(c).Contains("/Windows/"))
				s_aDorr.Insert(c);
			Hitta(c);
			c = c.GetSibling();
		}
	}

	static IEntity Ny(ResourceName res, vector pos, float yaw = 0)
	{
		Resource r = Resource.Load(res);
		if (!r || !r.IsValid())
			return null;
		EntitySpawnParams p = new EntitySpawnParams();
		p.TransformMode = ETransformMode.WORLD;
		vector m[4];
		Math3D.AnglesToMatrix(Vector(yaw, 0, 0), m);
		m[3] = pos;
		p.Transform = m;
		return GetGame().SpawnEntityPrefab(r, GetGame().GetWorld(), p);
	}

	static void NyttHus()
	{
		array<string> v = {};
		s_aHus[s_iHus].Split(" ", v, true);
		int rad = s_iHus / 8;
		s_vBas = Vector(600 + (s_iHus - rad * 8) * 150, 500, 1500 + rad * 150);
		SCR_ManualCamera mc = SCR_ManualCamera.Cast(GetGame().GetCameraManager().CurrentCamera());
		if (mc)
		{
			vector m[4];
			Math3D.MatrixIdentity4(m);
			m[3] = s_vBas + "0 4 -25";
			mc.SetWorldTransform(m);
			mc.SetDirty(true);
		}
		s_aDorr.Clear();
		s_aMitt.Clear();
		s_aZ.Clear();
		s_sLage = "S";
		s_fVrid = 0;
		if (v.Count() > 3)
		{
			s_sLage = v[2];
			s_fVrid = v[3].ToFloat();
		}
		if (s_sLage == "S")
			s_Hus = Ny(v[1], s_vBas, s_fVrid);
		else
			s_Hus = Ny(v[1], s_vBas);
		if (!s_Hus)
			Print("[SO] DS saknas " + v[0]);
	}

	static void Vrid()
	{
		vector m[4];
		Math3D.AnglesToMatrix(Vector(s_fVrid, 0, 0), m);
		m[3] = s_vBas;
		SCR_EditableEntityComponent ed = SCR_EditableEntityComponent.GetEditableEntity(s_Hus);
		if (ed)
			ed.SetTransform(m, true);
		else
			s_Hus.SetWorldTransform(m);
		s_Hus.Update();
		Print("[SO] DS vrid " + (ed != null).ToString() + " " + s_fVrid.ToString() + " " + s_Hus.GetYawPitchRoll().ToString());
	}

	// 1,2 m ut från dörren: avstånd till tak (upp till 12 m) och golv (ner till 4 m), 1.0 av sträckan = inget där
	static string Ute(vector mitt, vector z)
	{
		string s;
		vector p = s_Hus.CoordToParent(mitt) + s_Hus.VectorToParent(z) * 1.2 + "0 1 0";
		array<float> d = {12, -4};
		foreach (float h : d)
		{
			TraceParam tp = new TraceParam();
			tp.Start = p;
			tp.End = p + Vector(0, h, 0);
			tp.Flags = TraceFlags.ENTS;
			tp.LayerMask = EPhysicsLayerDefs.Projectile;
			s += " " + (GetGame().GetWorld().TraceMove(tp, null) * Math.AbsFloat(h)).ToString(-1, 2);
		}
		return s;
	}

	static void Forbered()
	{
		array<string> v = {};
		s_aHus[s_iHus].Split(" ", v, true);
		s_Fil = FileIO.OpenFile("$profile:prov_" + v[0] + ".txt", FileMode.WRITE);
		if (s_Hus)
			Hitta(s_Hus);
		foreach (int i, IEntity d : s_aDorr)
		{
			vector a, b, m[4];
			d.GetBounds(a, b);
			d.GetWorldTransform(m);
			vector c = (a + b) * 0.5;
			c[1] = a[1] + 0.02;
			s_aMitt.Insert(s_Hus.CoordToLocal(d.CoordToParent(c)));
			s_aZ.Insert(s_Hus.VectorToLocal(m[2]));
			DoorComponent dc = DoorComponent.Cast(d.FindComponent(DoorComponent));
			s_Fil.WriteLine("U " + i.ToString() + " " + Ute(s_aMitt[i], s_aZ[i]) + " " + Ute(s_aMitt[i], -s_aZ[i]));
			s_Fil.WriteLine("D " + i.ToString() + " " + Namn(d) + " " + dc.GetAngleRange().ToString() + " " + dc.GetControlValue().ToString() + " | " + Lage(d) + " | " + V(a) + " " + V(b));
		}
		Print("[SO] DS " + v[0] + " dorrar " + s_aDorr.Count().ToString());
	}

	static void Stall(int i, bool a)
	{
		float s = -0.9;
		if (a)
			s = 0.9;
		vector m[4];
		vector z = s_Hus.VectorToParent(s_aZ[i]);
		Math3D.DirectionAndUpMatrix(z * -s, "0 1 0", m);
		m[3] = s_Hus.CoordToParent(s_aMitt[i]) + z * s;
		BaseGameEntity g = BaseGameEntity.Cast(s_Gubbe);
		g.Teleport(m);
		g.Update();
	}

	static void Logga()
	{
		foreach (int i, IEntity d : s_aDorr)
		{
			if (!d)
				continue;
			DoorComponent dc = DoorComponent.Cast(d.FindComponent(DoorComponent));
			vector m[4];
			d.GetWorldTransform(m);
			s_Fil.WriteLine("S " + s_iSteg.ToString() + " " + i.ToString() + " " + STEG[s_iSteg] + " " + dc.GetControlValue().ToString(-1, 2) + " " + dc.GetNormalizedDoorState().ToString(-1, 2) + " " + V(s_Hus.VectorToLocal(m[0])));
		}
	}

	static void Tick()
	{
		int nu = System.GetTickCount();
		if (nu < s_iNasta || s_iHus > s_aHus.Count())
			return;
		if (s_iHus == s_aHus.Count())
		{
			s_iHus++;
			Print("[SO] DS done");
			return;
		}
		if (s_iHus == 0 && s_iSteg == -1 && !SCR_ManualCamera.Cast(GetGame().GetCameraManager().CurrentCamera()) && nu - s_iStart < 90000)
			return;
		if (s_iSteg == -1)						// nytt hus
		{
			s_iSteg = -2;
			NyttHus();
			s_iNasta = nu + 1200;
			return;
		}
		if (s_iSteg == -2)
		{
			if (s_sLage == "R" && s_Hus)
			{
				s_sLage = "RK";
				Vrid();
				s_iNasta = nu + 800;
				return;
			}
			s_iSteg = 0;
			s_iDorr = 0;
			Forbered();
			return;
		}
		if (s_iSteg >= STEG.Length() || s_aDorr.IsEmpty())
		{
			if (s_Fil)
				s_Fil.Close();
			s_Fil = null;
			if (s_Hus)
				SCR_EntityHelper.DeleteEntityAndChildren(s_Hus);
			s_iHus++;
			s_iSteg = -1;
			return;
		}
		if (!s_Gubbe)							// en ny figur per steg, så att ett fall inte spelar någon roll
		{
			s_Gubbe = Ny(GUBBE, s_Hus.CoordToParent(s_aMitt[0] + s_aZ[0] * 0.9));
			s_bStalld = false;
			return;
		}
		if (s_iDorr < s_aDorr.Count())
		{
			if (!s_bStalld)
			{
				Stall(s_iDorr, STEG[s_iSteg] == "A");
				s_bStalld = true;				// figuren byter plats först nästa bildruta
				return;
			}
			s_bStalld = false;
			IEntity d = s_aDorr[s_iDorr];
			s_iDorr++;
			SCR_DoorUserAction h = SCR_AIOpenDoor.FindDoorUserAction(d);
			if (h)
				h.PerformAction(d, s_Gubbe);
			else
				s_Fil.WriteLine("X " + (s_iDorr - 1).ToString() + " ingen handling");
			if (s_iDorr == s_aDorr.Count())
				s_iNasta = nu + 2600;
			return;
		}
		Logga();
		SCR_EntityHelper.DeleteEntityAndChildren(s_Gubbe);
		s_Gubbe = null;
		s_iDorr = 0;
		if (s_iSteg == 0 && s_sLage == "O")
		{
			Vrid();
			s_iNasta = nu + 800;
		}
		s_iSteg++;
	}

	static void Starta()
	{
		if (s_bIgang || !FileIO.FileExists("$profile:dorrprov.txt"))
			return;
		s_bIgang = true;
		FileHandle f = FileIO.OpenFile("$profile:dorrprov.txt", FileMode.READ);
		string r;
		while (f && !f.IsEOF())
		{
			r = "";
			f.ReadLine(r);
			if (!r.IsEmpty())
				s_aHus.Insert(r);
		}
		if (f)
			f.Close();
		Print("[SO] DS start " + s_aHus.Count().ToString());
		s_iStart = System.GetTickCount();
		s_iNasta = s_iStart + 15000;
		GetGame().GetCallqueue().CallLater(Tick, 40, true);
	}
}

modded class SCR_DestructibleBuildingComponent
{
	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);
		if (GetGame().InPlayMode())
			SO_DorrSpelare.Starta();
	}
}
