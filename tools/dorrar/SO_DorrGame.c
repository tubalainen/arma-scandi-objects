// Dörrmätning, speldelen. dorrar.py lägger filen i ett tillfälligt addon, aldrig i modden.
// $profile:dorrar.txt: ett hus per rad, "namn {GUID}prefab". Huset sätts ut i luften utan vridning, så husets axlar är världens.
// Utdata $profile:dorr_<namn>.txt:
//   D nr prefab angle | stängd: origo, X-axel, Z-axel | öppen: origo, X-axel, Z-axel | bladets låda min max | läge
//   P golv x0 z0 nx nz, sedan nz rader "höjd i cm*10+kod" (kod 0 = 0,9 m fritt, 1 = 0,6 m fritt, 2 = spärrat; 99999 = inget golv). Dörrbladen är borttagna.
class SO_Dorrar
{
	static const float RUTA = 0.1;
	static bool s_bIgang;
	static ref array<string> s_aHus = {};
	static int s_iHus, s_iFas, s_iNasta, s_iStart, s_iPlan, s_iRad;
	static IEntity s_Hus;
	static vector s_vBas;
	static ref array<IEntity> s_aDorr = {};
	static ref array<string> s_aText = {};
	static ref array<float> s_aGolv = {};
	static ref array<string> s_aMitt = {};
	static ref array<string> s_aMittStangd = {};
	static ref FileHandle s_Fil;
	static float s_fX0, s_fZ0;
	static int s_iNx, s_iNz;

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
		return V(m[3] - s_vBas) + " " + V(m[0]) + " " + V(m[2]);
	}

	static void HittaDorrar(IEntity e)
	{
		IEntity c = e.GetChildren();
		while (c)
		{
			if (DoorComponent.Cast(c.FindComponent(DoorComponent)))
				s_aDorr.Insert(c);
			HittaDorrar(c);
			c = c.GetSibling();
		}
	}

	static void Kamera()
	{
		SCR_ManualCamera mc = SCR_ManualCamera.Cast(GetGame().GetCameraManager().CurrentCamera());
		if (!mc)
			return;
		vector m[4];
		Math3D.DirectionAndUpMatrix(vector.Forward, "0 1 0", m);
		m[3] = s_vBas + "0 4 -25";
		mc.SetWorldTransform(m);
		mc.SetDirty(true);
	}

	static void SattUt()
	{
		// egen plats för varje hus: husen lämnar kvar tusentals lösa saker när de tas bort
		int radnr = s_iHus / 8;
		int kol = s_iHus - radnr * 8;
		s_vBas = Vector(600 + kol * 150, 500, 1800 + radnr * 150);
		array<string> v = {};
		s_aHus[s_iHus].Split(" ", v, true);
		s_aDorr.Clear();
		s_aText.Clear();
		s_aGolv.Clear();
		s_aMitt.Clear();
		s_aMittStangd.Clear();
		s_Hus = null;
		Kamera();
		Resource r = Resource.Load(v[1]);
		if (!r || !r.IsValid())
		{
			Print("[SO] DM saknas " + v[0]);
			return;
		}
		EntitySpawnParams p = new EntitySpawnParams();
		p.TransformMode = ETransformMode.WORLD;
		vector m[4];
		Math3D.MatrixIdentity4(m);
		m[3] = s_vBas;
		p.Transform = m;
		s_Hus = GetGame().SpawnEntityPrefab(r, GetGame().GetWorld(), p);
	}

	static void Stangda()
	{
		HittaDorrar(s_Hus);
		foreach (IEntity d : s_aDorr)
		{
			DoorComponent dc = DoorComponent.Cast(d.FindComponent(DoorComponent));
			vector a, b;
			d.GetBounds(a, b);
			vector c = (a + b) * 0.5;
			c[1] = a[1];
			c = d.CoordToParent(c);
			s_aMittStangd.Insert(c[0].ToString() + " " + c[1].ToString() + " " + c[2].ToString());
			s_aText.Insert(dc.GetAngleRange().ToString() + " | " + Lage(d));
			dc.SetControlValue(1, RplId.Invalid());
		}
	}

	static void Oppna()
	{
		array<string> v = {};
		s_aHus[s_iHus].Split(" ", v, true);
		s_Fil = FileIO.OpenFile("$profile:dorr_" + v[0] + ".txt", FileMode.WRITE);
		vector lo, hi, a, b;
		s_Hus.GetBounds(lo, hi);
		foreach (int i, IEntity d : s_aDorr)
		{
			d.GetBounds(a, b);
			DoorComponent dc = DoorComponent.Cast(d.FindComponent(DoorComponent));
			s_Fil.WriteLine("D " + i.ToString() + " " + Namn(d) + " " + s_aText[i] + " | " + Lage(d) + " | " + V(a) + " " + V(b) + " | " + dc.GetNormalizedDoorState().ToString());
			if (Namn(d).Contains("Windows"))
				continue;
			vector o = d.GetOrigin() - s_vBas;
			s_aMitt.Insert(s_aMittStangd[i]);
			float y = o[1] + a[1];
			bool ny = true;
			foreach (float g : s_aGolv)
			{
				if (Math.AbsFloat(g - y) < 0.35)
					ny = false;
			}
			if (ny)
				s_aGolv.Insert(y);
			for (int k = 0; k < 3; k += 2)
			{
				lo[k] = Math.Min(lo[k], o[k] - 1.5);
				hi[k] = Math.Max(hi[k], o[k] + 1.5);
			}
		}
		foreach (IEntity e : s_aDorr)
			SCR_EntityHelper.DeleteEntityAndChildren(e);
		s_fX0 = Math.Floor(lo[0] - 1.5);
		s_fZ0 = Math.Floor(lo[2] - 1.5);
		s_iNx = Math.Ceil((hi[0] + 1.5 - s_fX0) / RUTA);
		s_iNz = Math.Ceil((hi[2] + 1.5 - s_fZ0) / RUTA);
		s_iPlan = 0;
		s_iRad = 0;
		Print("[SO] DM " + v[0] + " dorrar " + s_aDorr.Count().ToString() + " plan " + s_aGolv.Count().ToString() + " rutor " + (s_iNx * s_iNz).ToString());
	}

	// vad står i dörröppningen när bladet är borta: mitten, 0,75 1,1 och 1,4 m upp
	static void Oppning(BaseWorld w, TraceSphere t)
	{
		foreach (string rad : s_aMitt)
		{
			vector c = rad.ToVector();
			for (int k = 0; k < 3; k++)
			{
				vector p = c;
				p[1] = p[1] + 0.75 + k * 0.33;
				t.Radius = 0.3;
				t.Start = p;
				t.End = p;
				t.TraceEnt = null;
				if (w.TracePosition(t, null) >= 0)
					continue;
				string n = "-";
				if (t.TraceEnt)
				{
					n = t.TraceEnt.ClassName() + " " + t.TraceEnt.GetOrigin().ToString() + " slapp " + s_aDorr.Contains(t.TraceEnt).ToString();
					if (t.TraceEnt.GetPrefabData())
						n += " " + Namn(t.TraceEnt);
				}
				s_Fil.WriteLine("H " + V(c - s_vBas) + " " + k.ToString() + " " + n);
			}
		}
	}

	static bool Fri(BaseWorld w, TraceSphere t, vector p, float r)
	{
		t.Radius = r;
		t.Start = p;
		t.End = p;
		return w.TracePosition(t, null) >= 0;
	}

	// en rad i rutnätet
	static void Rad(BaseWorld w, TraceParam ray, TraceSphere kula)
	{
		float g = s_aGolv[s_iPlan];
		if (s_iRad == 0)
			s_Fil.WriteLine("P " + g.ToString() + " " + s_fX0.ToString() + " " + s_fZ0.ToString() + " " + s_iNx.ToString() + " " + s_iNz.ToString());
		string l = "";
		for (int i = 0; i < s_iNx; i++)
		{
			vector p = s_vBas + Vector(s_fX0 + (i + 0.5) * RUTA, g + 1.9, s_fZ0 + (s_iRad + 0.5) * RUTA);
			ray.Start = p;
			ray.End = p - "0 3.6 0";
			float f = w.TraceMove(ray, null);
			float h = 1.9 - f * 3.6;
			if (f >= 1)
			{
				if (p[1] - 3.6 > s_vBas[1])		// marken ligger på husets nollnivå
				{
					l += "99999 ";
					continue;
				}
				h = -g;
			}
			vector q = p;
			q[1] = s_vBas[1] + g + h;
			int kod = 2;
			if (Fri(w, kula, q + "0 0.75 0", 0.3) && Fri(w, kula, q + "0 1.4 0", 0.3))
			{
				kod = 1;
				if (Fri(w, kula, q + "0 1.1 0", 0.45))
					kod = 0;
			}
			int cm = Math.Round(h * 100);
			l += (cm * 10 + kod).ToString() + " ";
		}
		s_Fil.WriteLine(l);
	}

	static void Mat()
	{
		BaseWorld w = GetGame().GetWorld();
		TraceParam ray = new TraceParam();
		ray.Flags = TraceFlags.ENTS;
		ray.LayerMask = EPhysicsLayerPresets.Character;
		TraceSphere kula = new TraceSphere();
		kula.Flags = TraceFlags.ENTS;
		kula.LayerMask = EPhysicsLayerPresets.Character;
		if (s_iPlan == 0 && s_iRad == 0)
			Oppning(w, kula);
		int t0 = System.GetTickCount();
		while (System.GetTickCount() - t0 < 150)
		{
			if (s_iPlan >= s_aGolv.Count())
			{
				s_iFas = 3;
				return;
			}
			Rad(w, ray, kula);
			s_iRad++;
			if (s_iRad >= s_iNz)
			{
				s_iRad = 0;
				s_iPlan++;
			}
		}
	}

	static void Tick()
	{
		int nu = System.GetTickCount();
		if (nu < s_iNasta || s_iHus > s_aHus.Count())
			return;
		if (s_iFas == 0 && s_iHus == 0 && !SCR_ManualCamera.Cast(GetGame().GetCameraManager().CurrentCamera()) && nu - s_iStart < 90000)
			return;
		if (s_iHus == s_aHus.Count())
		{
			s_iHus++;
			Print("[SO] DM done");
			return;
		}
		int fas = s_iFas;
		s_iFas++;								// före utförandet: ett fel får inte upprepas
		if (fas == 0)
		{
			SattUt();
			s_iNasta = nu + 1500;
			if (!s_Hus)
				s_iFas = 3;
		}
		else if (fas == 1)
		{
			Stangda();
			s_iNasta = nu + 4000;
		}
		else if (fas == 2)
		{
			Oppna();
			s_iFas = 4;
			s_iNasta = System.GetTickCount() + 300;
		}
		else if (fas == 4)
		{
			s_iFas = 4;
			Mat();
		}
		else
		{
			if (s_Fil)
				s_Fil.Close();
			s_Fil = null;
			if (s_Hus)
				SCR_EntityHelper.DeleteEntityAndChildren(s_Hus);
			s_iHus++;
			s_iFas = 0;
			s_iNasta = nu + 500;
		}
	}

	static void Starta()
	{
		if (s_bIgang || !FileIO.FileExists("$profile:dorrar.txt"))
			return;
		s_bIgang = true;
		s_vBas = "1300 500 2700";
		FileHandle f = FileIO.OpenFile("$profile:dorrar.txt", FileMode.READ);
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
		Print("[SO] DM start " + s_aHus.Count().ToString());
		s_iStart = System.GetTickCount();
		s_iNasta = s_iStart + 15000;
		GetGame().GetCallqueue().CallLater(Tick, 30, true);
	}
}

modded class SCR_DestructibleBuildingComponent
{
	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);
		if (GetGame().InPlayMode())
			SO_Dorrar.Starta();
	}
}
