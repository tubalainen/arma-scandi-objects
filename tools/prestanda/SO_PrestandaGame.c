// Prestandatest, speldelen. prestanda.py lägger filen i ett tillfälligt addon, aldrig i modden.
// $profile:prestanda.txt körs rad för rad: S sätt ut, D ta bort allt utsatt, K kamera, M mät, T räkna, B bild, W vänta.
// Utdata i loggen: "[SO] PR ...". Minnet mäts av prestanda.py när raden "T" kommer.
class SO_Prestanda
{
	static bool s_bIgang;
	static ref array<string> s_aRad = {};
	static ref array<IEntity> s_aUt = {};
	static int s_iRad, s_iNasta, s_iAntal, s_iFunna;
	static string s_sMat;
	static int s_iMatSlut, s_iProv;
	static float s_fFps, s_fBild, s_fRita, s_fGpu, s_fSim, s_fMax;
	static int s_iSpawnMs, s_iSpawnMax, s_iSpawnAntal;

	static ref set<IEntity> s_aGrund = new set<IEntity>();
	static ref array<IEntity> s_aRest = {};
	static vector s_vMin, s_vMax;

	static bool Rakna(IEntity e)
	{
		s_iFunna++;
		return true;
	}

	static bool Grund(IEntity e)
	{
		s_aGrund.Insert(e);
		return true;
	}

	static bool Rest(IEntity e)
	{
		if (!s_aGrund.Contains(e))
			s_aRest.Insert(e);
		return true;
	}

	// saker som husen har satt ut utan att vara deras barn: allt med strukturprefab som inte fanns från början
	static void Stada()
	{
		if (s_aGrund.IsEmpty())
			return;
		s_aRest.Clear();
		GetGame().GetWorld().QueryEntitiesByAABB(s_vMin, s_vMax, Rest);
		int n;
		foreach (IEntity e : s_aRest)
		{
			if (!e || e.IsDeleted() || e.GetParent())
				continue;
			EntityPrefabData pd = e.GetPrefabData();
			if (!pd)
				continue;
			string p = pd.GetPrefabName();
			if (p.IsEmpty())
				p = SCR_BaseContainerTools.GetPrefabResourceName(pd.GetPrefab());
			if (!p.Contains("Prefabs/Structures/") && !p.Contains("Prefabs/Props/") && !p.Contains("Prefabs/Items/"))
				continue;
			SCR_EntityHelper.DeleteEntityAndChildren(e);
			n++;
		}
		Print("[SO] PR stadat " + n.ToString() + " av " + s_aRest.Count().ToString());
	}

	static vector Vec(array<string> v, int i)
	{
		return Vector(v[i].ToFloat(), v[i + 1].ToFloat(), v[i + 2].ToFloat());
	}

	static void Satt(vector pos, vector rikt)
	{
		SCR_ManualCamera mc = SCR_ManualCamera.Cast(GetGame().GetCameraManager().CurrentCamera());
		if (!mc)
		{
			Print("[SO] PR kamera saknas", LogLevel.WARNING);
			return;
		}
		vector m[4];
		Math3D.DirectionAndUpMatrix(rikt.Normalized(), "0 1 0", m);
		m[3] = pos;
		mc.SetWorldTransform(m);
		mc.SetDirty(true);
	}

	static void SattUt(array<string> v)
	{
		int t0 = System.GetTickCount();
		Resource r = Resource.Load(v[1]);
		if (!r || !r.IsValid())
		{
			Print("[SO] PR saknas " + v[1]);
			return;
		}
		EntitySpawnParams p = new EntitySpawnParams();
		p.TransformMode = ETransformMode.WORLD;
		vector m[4];
		Math3D.AnglesToMatrix(Vector(v[5].ToFloat(), 0, 0), m);
		m[3] = Vec(v, 2);
		p.Transform = m;
		IEntity e = GetGame().SpawnEntityPrefab(r, GetGame().GetWorld(), p);
		int ms = System.GetTickCount() - t0;
		s_iSpawnMs += ms;
		s_iSpawnAntal++;
		if (ms > s_iSpawnMax)
			s_iSpawnMax = ms;
		if (e)
			s_aUt.Insert(e);
		else
			Print("[SO] PR gick_ej " + v[1]);
	}

	static void Prov()
	{
		ProfileData d = System.GetProfileData();
		if (!d)
			return;
		s_iProv++;
		s_fFps += d.FPS;
		s_fBild += d.FrameTimeMs;
		s_fRita += d.RenderTimeMs;
		s_fGpu += d.GPUTimeMs;
		s_fSim += d.SimulationTimeMs;
		if (d.FrameTimeMs > s_fMax)
			s_fMax = d.FrameTimeMs;
	}

	static void Tick()
	{
		int nu = System.GetTickCount();
		if (!s_sMat.IsEmpty())
		{
			Prov();
			if (nu < s_iMatSlut)
				return;
			float n = Math.Max(1, s_iProv);
			Print("[SO] PR mat " + s_sMat + " fps " + (s_fFps / n).ToString(-1, 1) + " bild " + (s_fBild / n).ToString(-1, 3) + " rita " + (s_fRita / n).ToString(-1, 3)
				+ " gpu " + (s_fGpu / n).ToString(-1, 3) + " sim " + (s_fSim / n).ToString(-1, 3) + " max " + s_fMax.ToString(-1, 2) + " prov " + s_iProv.ToString());
			s_sMat = "";
		}
		if (nu < s_iNasta)
			return;
		while (s_iRad < s_aRad.Count())
		{
			array<string> v = {};
			s_aRad[s_iRad].Split(" ", v, true);
			s_iRad++;
			if (v[0] == "S")
			{
				SattUt(v);
				if (System.GetTickCount() - nu > 25)
					return;
			}
			else if (v[0] == "D")
			{
				foreach (IEntity e : s_aUt)
				{
					if (e)
						SCR_EntityHelper.DeleteEntityAndChildren(e);
				}
				s_aUt.Clear();
				Stada();
				s_iNasta = System.GetTickCount() + 2500;
				return;
			}
			else if (v[0] == "K")
			{
				Satt(Vec(v, 1), Vec(v, 4));
			}
			else if (v[0] == "W")
			{
				s_iNasta = System.GetTickCount() + v[1].ToInt();
				return;
			}
			else if (v[0] == "M")
			{
				s_sMat = v[1];
				s_iMatSlut = System.GetTickCount() + v[2].ToInt();
				s_iProv = 0;
				s_fFps = 0;
				s_fBild = 0;
				s_fRita = 0;
				s_fGpu = 0;
				s_fSim = 0;
				s_fMax = 0;
				return;
			}
			else if (v[0] == "G")
			{
				s_vMin = Vec(v, 1);
				s_vMax = Vec(v, 4);
				GetGame().GetWorld().QueryEntitiesByAABB(s_vMin, s_vMax, Grund);
			}
			else if (v[0] == "T")
			{
				s_iFunna = 0;
				GetGame().GetWorld().QueryEntitiesByAABB(Vec(v, 2), Vec(v, 5), Rakna);
				Print("[SO] PR antal " + v[1] + " entiteter " + s_iFunna.ToString() + " utsatta " + s_aUt.Count().ToString() + " motorminne_kb " + System.MemoryAllocationKB().ToString()
					+ " spawn_ms " + s_iSpawnMs.ToString() + " spawn_max " + s_iSpawnMax.ToString() + " spawn_antal " + s_iSpawnAntal.ToString());
				s_iSpawnMs = 0;
				s_iSpawnMax = 0;
				s_iSpawnAntal = 0;
				s_iNasta = System.GetTickCount() + 600;
				return;
			}
			else if (v[0] == "B")
			{
				Print("[SO] PR shot " + v[1]);
				s_iNasta = System.GetTickCount() + 900;
				return;
			}
		}
		Print("[SO] PR done");
		GetGame().GetCallqueue().Remove(Tick);
	}

	static void Starta()
	{
		if (s_bIgang || !FileIO.FileExists("$profile:prestanda.txt"))
			return;
		s_bIgang = true;
		FileHandle f = FileIO.OpenFile("$profile:prestanda.txt", FileMode.READ);
		string r;
		while (f.ReadLine(r) >= 0)
		{
			if (!r.IsEmpty())
				s_aRad.Insert(r);
		}
		f.Close();
		Print("[SO] PR start rader " + s_aRad.Count().ToString());
		s_iNasta = System.GetTickCount() + 20000;
		GetGame().GetCallqueue().CallLater(Tick, 0, true);
	}
}

modded class SCR_DestructibleBuildingComponent
{
	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);
		if (GetGame().InPlayMode())
			SO_Prestanda.Starta();
	}
}
