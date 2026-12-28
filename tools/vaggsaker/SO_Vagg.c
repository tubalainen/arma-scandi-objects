// Mäter och fotograferar allt som hänger på väggarna i spelläget. vagg.py lägger filen i ett tillfälligt addon, aldrig i modden.
// $profile:vagg.txt: rad 1 = mönster åtskilda av |, sedan "namn {GUID}prefab [nr,nr,...]" per hus; med nummer fotas och söks fria platser bara för dem. Husen sätts ut i luften utan vridning, ett i taget.
// Utdata $profile:vagg_<hus>.txt:
//   T nr namn
//   S nr prefabnummer | origo | X | Y | Z (skalade axlar) | låda min max
//   R nr läge(0 stängda dörrar, 1 öppna) startavstånd rader kolumner, sedan tal*namn per punkt: träffens läge i m framför saken (minus = bakom), * nummer ur T
//   F nr väggens läge, sedan dx:dy:vägg för varje fri plats på samma vägg (alla dörrar öppna, m åt sakens +X och +Y)
// Bilder $profile:vagg_<hus>_<nr>, för utpekade saker även vagg_<hus>_s<nr> snett längs väggen (glapp mellan sak och vägg syns)
class SO_Vagg
{
	static const int N = 9;
	static bool s_bIgang;
	static ref array<string> s_aMonster = {};
	static ref array<string> s_aHus = {};
	static bool s_bSida;
	static int s_iHus, s_iFas, s_iNasta, s_iStart, s_iSak, s_iLage;
	static IEntity s_Hus;
	static vector s_vBas, s_vLo, s_vHi;
	static ref array<IEntity> s_aSak = {};
	static ref array<IEntity> s_aDorr = {};
	static ref array<IEntity> s_aFunna = {};
	static ref array<string> s_aNamn = {};
	static ref FileHandle s_Fil;
	static string s_sHus, s_sVal;

	static bool Vald(int i)
	{
		return s_sVal.IsEmpty() || s_sVal.Contains(",alla,") || s_sVal.Contains("," + i.ToString() + ",");
	}

	static bool Utpekad(int i)							// "alla,3,7": alla fotograferas, 3 och 7 även snett, inga fria platser
	{
		return s_sVal.Contains("," + i.ToString() + ",");
	}

	static string Namn(IEntity e)
	{
		if (!e)
			return "-";
		if (!e.GetPrefabData())
			return e.ClassName();
		string n = e.GetPrefabData().GetPrefabName();
		if (n.IsEmpty())
			n = SCR_BaseContainerTools.GetPrefabResourceName(e.GetPrefabData().GetPrefab());
		if (n.IsEmpty())
		{
			n = e.ClassName();
			VObject v = e.GetVObject();
			if (v)
				n = v.GetResourceName();
		}
		return n;
	}

	static int Nr(string n)
	{
		int i = s_aNamn.Find(n);
		if (i < 0)
		{
			i = s_aNamn.Insert(n);
			s_Fil.WriteLine("T " + i.ToString() + " " + n);
		}
		return i;
	}

	static string V(vector v)
	{
		string r = v[0].ToString(-1, 4);
		r += " " + v[1].ToString(-1, 4);
		r += " " + v[2].ToString(-1, 4);
		return r;
	}

	// skalan ligger ibland redan i matrisen
	static float Skala(IEntity e, vector x)
	{
		if (Math.AbsFloat(x.Length() - e.GetScale()) < 0.01)
			return 1;
		return e.GetScale();
	}

	static bool Samla(IEntity e)
	{
		if (!s_aFunna.Contains(e))
			s_aFunna.Insert(e);
		return true;
	}

	static void Barn(IEntity e, notnull array<IEntity> ut)
	{
		IEntity c = e.GetChildren();
		while (c)
		{
			ut.Insert(c);
			Barn(c, ut);
			c = c.GetSibling();
		}
	}

	static void Kamera(vector pos, vector rikt)
	{
		SCR_ManualCamera mc = SCR_ManualCamera.Cast(GetGame().GetCameraManager().CurrentCamera());
		if (!mc)
			return;
		vector m[4];
		Math3D.DirectionAndUpMatrix(rikt, "0 1 0", m);
		m[3] = pos;
		mc.SetInputEnabled(false);
		mc.SetWorldTransform(m);
		mc.SetDirty(true);
	}

	static void Dolj()
	{
		Widget w = GetGame().GetWorkspace().GetChildren();
		while (w)
		{
			w.SetVisible(false);
			w = w.GetSibling();
		}
	}

	static void SattUt()
	{
		int radnr = s_iHus / 8;
		int kol = s_iHus - radnr * 8;
		s_vBas = Vector(600 + kol * 150, 500, 1500 + radnr * 150);
		array<string> v = {};
		s_aHus[s_iHus].Split(" ", v, true);
		s_sHus = v[0];
		s_sVal = "";
		if (v.Count() > 2)
			s_sVal = "," + v[2] + ",";
		s_aSak.Clear();
		s_aDorr.Clear();
		s_aNamn.Clear();
		s_Hus = null;
		Kamera(s_vBas + "0 4 -25", vector.Forward);
		Resource r = Resource.Load(v[1]);
		if (!r || !r.IsValid())
		{
			Print("[SO] VA saknas " + v[0]);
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

	static void Hitta()
	{
		s_Fil = FileIO.OpenFile("$profile:vagg_" + s_sHus + ".txt", FileMode.WRITE);
		s_aFunna.Clear();
		Barn(s_Hus, s_aFunna);
		s_Hus.GetWorldBounds(s_vLo, s_vHi);
		GetGame().GetWorld().QueryEntitiesByAABB(s_vLo - "2 2 2", s_vHi + "2 2 2", Samla);
		foreach (IEntity e : s_aFunna)
		{
			if (DoorComponent.Cast(e.FindComponent(DoorComponent)))
				s_aDorr.Insert(e);
			string n = Namn(e);
			foreach (string p : s_aMonster)
			{
				if (n.Contains(p) && !n.Contains("/Dst/"))
				{
					s_aSak.Insert(e);
					break;
				}
			}
		}
		foreach (int i, IEntity s : s_aSak)
		{
			vector m[4], a, b;
			s.GetWorldTransform(m);
			s.GetBounds(a, b);
			float sk = s.GetScale();
			int tnr = Nr(Namn(s));
			string rad = "S " + i.ToString() + " " + tnr.ToString();
			rad += " | " + V(m[3] - s_vBas);
			rad += " | " + V(m[0]);
			rad += " | " + V(m[1]);
			rad += " | " + V(m[2]);
			rad += " | " + V(a) + " " + V(b);
			rad += " | " + sk.ToString();
			s_Fil.WriteLine(rad);
		}
		string res = "[SO] VA " + s_sHus + " delar " + s_aFunna.Count().ToString();
		res += " saker " + s_aSak.Count().ToString();
		res += " dorrar " + s_aDorr.Count().ToString();
		Print("" + res);
	}

	static void Mat(IEntity s, int nr)
	{
		BaseWorld w = GetGame().GetWorld();
		array<IEntity> ute = {};
		ute.Insert(s);
		Barn(s, ute);
		TraceParam t = new TraceParam();
		t.Flags = TraceFlags.ENTS;
		t.LayerMask = EPhysicsLayerPresets.Projectile;
		t.ExcludeArray = ute;
		vector a, b, m[4];
		s.GetBounds(a, b);
		s.GetWorldTransform(m);
		vector fram = m[2].Normalized();
		float sk = Skala(s, m[0]);
		for (int d = 0; d < 3; d++)
		{
			float sta = 0.9;
			if (d == 1)
				sta = 0.3;
			if (d == 2)
				sta = 0.03;
			string l = "R " + nr.ToString() + " " + s_iLage.ToString();
			l += " " + sta.ToString();
			for (int j = 0; j < N; j++)
			{
				for (int i = 0; i < N; i++)
				{
					vector p;
					p[0] = a[0] + (b[0] - a[0]) * (0.02 + 0.96 * i / (N - 1));
					p[1] = a[1] + (b[1] - a[1]) * (0.02 + 0.96 * j / (N - 1));
					p[2] = b[2];
					p = (p * sk).Multiply4(m);
					t.Start = p + fram * sta;
					t.End = p - fram * 0.35;
					t.TraceEnt = null;
					float f = w.TraceMove(t, null);
					if (f >= 1)
					{
						l += " x";
						continue;
					}
					float lage = sta - f * (sta + 0.35);
					int traff = Nr(Namn(t.TraceEnt));
					l += " " + lage.ToString(-1, 3) + "*" + traff.ToString();
				}
			}
			s_Fil.WriteLine(l);
		}
	}

	// Fria platser på samma vägg: hela ytan ska träffa slät vägg i samma plan, inget framför. Räknas med öppna dörrar.
	static void Fria(IEntity s, int nr)
	{
		BaseWorld w = GetGame().GetWorld();
		array<IEntity> ute = {};
		ute.Insert(s);
		Barn(s, ute);
		TraceParam t = new TraceParam();
		t.Flags = TraceFlags.ENTS;
		t.LayerMask = EPhysicsLayerPresets.Projectile;
		t.ExcludeArray = ute;
		vector a, b, m[4];
		s.GetBounds(a, b);
		s.GetWorldTransform(m);
		float sk = Skala(s, m[0]);
		vector fram = m[2].Normalized();
		vector hoger = m[0].Normalized();
		vector upp = m[1].Normalized();
		array<float> z = {};
		for (int q = 0; q < 25; q++)
		{
			int qj = q / 5;
			vector p0;
			p0[0] = a[0] + (b[0] - a[0]) * (q - qj * 5) * 0.25;
			p0[1] = a[1] + (b[1] - a[1]) * qj * 0.25;
			p0[2] = b[2];
			p0 = (p0 * sk).Multiply4(m);
			t.Start = p0 + fram * 0.03;
			t.End = p0 - fram * 0.35;
			float f0 = w.TraceMove(t, null);
			if (f0 < 1)
				z.Insert(0.03 - f0 * 0.38);
		}
		z.Sort();
		float vagg = 0;
		if (z.Count() > 0)
			vagg = z[z.Count() / 2];
		string l = "F " + nr.ToString() + " " + vagg.ToString(-1, 3);
		for (int iy = -2; iy < 3; iy++)
		{
			for (int ix = -30; ix < 31; ix++)
			{
				vector flytt = hoger * (ix * 0.15) + upp * (iy * 0.15);
				bool ok = true;
				float lo = 9;
				float hi = -9;
				for (int k = 0; k < 25 && ok; k++)
				{
					int kj = k / 5;
					vector p;
					p[0] = b[0] - a[0] + 0.08;
					p[0] = a[0] - 0.04 + p[0] * (k - kj * 5) * 0.25;
					p[1] = b[1] - a[1] + 0.08;
					p[1] = a[1] - 0.04 + p[1] * kj * 0.25;
					p[2] = b[2];
					p = (p * sk).Multiply4(m) + flytt;
					t.Start = p + fram * 0.6;
					t.End = p - fram * 0.35;
					float f = w.TraceMove(t, null);
					float h = 0.6 - f * 0.95;
					lo = Math.Min(lo, h);
					hi = Math.Max(hi, h);
					if (f >= 1 || hi - lo > 0.02 || Math.AbsFloat(h - vagg) > 0.06)
						ok = false;
				}
				if (!ok)
					continue;
				float dx = ix * 0.15;
				float dy = iy * 0.15;
				l += " " + dx.ToString(-1, 2) + ":" + dy.ToString(-1, 2);
				l += ":" + hi.ToString(-1, 3);
			}
		}
		s_Fil.WriteLine(l);
	}

	// rakt framifrån, så långt bort som rummet tillåter
	static void Sikta(IEntity s)
	{
		vector a, b, m[4];
		s.GetBounds(a, b);
		s.GetWorldTransform(m);
		float sk = Skala(s, m[0]);
		vector c = (a + b) * 0.5 * sk;
		c = c.Multiply4(m);
		vector fram = m[2].Normalized();
		float storst = Math.Max((b[0] - a[0]), (b[1] - a[1])) * s.GetScale();
		float vill = 1.1 + storst;
		TraceParam t = new TraceParam();
		t.Flags = TraceFlags.ENTS;
		t.LayerMask = EPhysicsLayerPresets.Projectile;
		array<IEntity> ute = {};
		ute.Insert(s);
		Barn(s, ute);
		t.ExcludeArray = ute;
		t.Start = c + fram * 0.12;
		t.End = c + fram * (vill + 0.2);
		float f = GetGame().GetWorld().TraceMove(t, null);
		float d = Math.Max(0.12 + f * (vill + 0.08) - 0.2, 0.45);
		if (f >= 1)
			d = vill;
		s_Fil.WriteLine("K " + s_iSak.ToString() + " " + d.ToString());
		if (!s_bSida)
		{
			Kamera(c + fram * d, -fram);
			return;
		}
		vector hoger = m[0].Normalized();
		float ut = (b[0] - a[0]) * 0.5 * sk + 0.45;
		t.Start = c + fram * 0.2;
		t.End = t.Start + hoger * (ut + 0.1);
		t.TraceEnt = null;
		if (GetGame().GetWorld().TraceMove(t, null) < 1)
			hoger = -hoger;
		vector sida = hoger * ut;
		sida = c + sida + fram * 0.16;
		vector blick = c - sida;
		Kamera(sida, blick.Normalized());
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
			Print("[SO] VA klar");
			return;
		}
		if (s_iFas == 0 && s_iHus == 0)
		{
			TimeAndWeatherManagerEntity tw = ChimeraWorld.CastFrom(GetGame().GetWorld()).GetTimeAndWeatherManager();
			tw.SetIsDayAutoAdvanced(false);
			tw.ForceWeatherTo(true, "Clear");
			tw.SetTimeOfTheDay(11, true);
		}
		Dolj();
		int fas = s_iFas;
		s_iFas++;									// före utförandet: ett fel får inte upprepas
		s_iNasta = nu + 100;
		if (fas == 0)
		{
			SattUt();
			s_iNasta = nu + 3500;
			if (!s_Hus)
				s_iFas = 9;
		}
		else if (fas == 1)
		{
			Hitta();
			s_iSak = 0;
			s_iLage = 0;
		}
		else if (fas == 2 || fas == 6 || fas == 7)				// strålar, några saker per bildruta
		{
			for (int k = 0; k < 4 && s_iSak < s_aSak.Count(); k++)
			{
				s_iSak++;
				if (fas == 7)
				{
					if (Vald(s_iSak - 1) && !s_sVal.Contains(",alla,"))
						Fria(s_aSak[s_iSak - 1], s_iSak - 1);
				}
				else
					Mat(s_aSak[s_iSak - 1], s_iSak - 1);
			}
			if (s_iSak < s_aSak.Count())
				s_iFas = fas;
			else
			{
				s_iSak = 0;
				Print("[SO] VA fas " + fas.ToString());
			}
			s_iNasta = nu;
		}
		else if (fas == 3)
		{
			while (s_iSak < s_aSak.Count() && !Vald(s_iSak))
				s_iSak++;
			if (s_iSak >= s_aSak.Count())
			{
				s_iFas = 5;
				return;
			}
			Sikta(s_aSak[s_iSak]);
			s_iNasta = nu + 700;
			if (s_iSak == 0)
				s_iNasta = nu + 4000;
		}
		else if (fas == 4)
		{
			string bild = "$profile:vagg_" + s_sHus + "_";
			if (s_bSida)
				bild += "s";
			System.MakeScreenshot(bild + s_iSak.ToString());
			if (Utpekad(s_iSak) && !s_bSida)
				s_bSida = true;
			else
			{
				s_bSida = false;
				s_iSak++;
			}
			s_iFas = 3;
			s_iNasta = nu + 250;
		}
		else if (fas == 5)
		{
			foreach (IEntity d : s_aDorr)
			{
				if (d)
					DoorComponent.Cast(d.FindComponent(DoorComponent)).SetControlValue(1, RplId.Invalid());
			}
			s_iSak = 0;
			s_iLage = 1;
			s_iNasta = nu + 4500;
		}
		else
		{
			if (s_Fil)
			{
				s_Fil.WriteLine("SLUT");
				s_Fil.Close();
			}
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
		if (s_bIgang || !FileIO.FileExists("$profile:vagg.txt"))
			return;
		s_bIgang = true;
		FileHandle f = FileIO.OpenFile("$profile:vagg.txt", FileMode.READ);
		string r;
		f.ReadLine(r);
		r.Split("|", s_aMonster, true);
		while (!f.IsEOF())
		{
			r = "";
			f.ReadLine(r);
			if (!r.IsEmpty())
				s_aHus.Insert(r);
		}
		f.Close();
		Print("[SO] VA start " + s_aHus.Count().ToString());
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
			SO_Vagg.Starta();
	}
}
