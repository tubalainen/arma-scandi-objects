// Samlat speltest, speldelen. speltest.py lägger filen i ett tillfälligt addon (Scripts/Game), aldrig i modden.
// Indata $profile:speltest.txt: "H nr prefab x z", sedan husets rader W/X/C/B (se NOTES.md "Samlat speltest").
// Varje steg i listan körs för sig: ett skriptfel i ett steg stoppar bara det steget, inte resten av husen.
// Utdata i loggen: "[SO] ST <husnummer> ...".

class SO_StHus
{
	int nr;
	string prefab;
	float x, z;
	ref array<string> rader = {};
	bool riv;
	bool rivet;
	bool foremal;				// rivs med spelets föremålsrivning, lämnar ingen ruin
	IEntity ent;
	vector m[4];
	vector mins, maxs;			// husets låda i husets egna koordinater
	vector wmins, wmaxs;
	ref array<IEntity> dorrar = {};
	ref array<IEntity> andra = {};		// fanns i lådan före rivningen men hör inte till huset
}

class SO_StSteg
{
	int hus;
	string vad;
	string rad;
	int vanta;

	void SO_StSteg(int h, string v, string r, int ms)
	{
		hus = h;
		vad = v;
		rad = r;
		vanta = ms;
	}
}

class SO_Speltest
{
	static bool s_bIgang;
	static ref array<ref SO_StHus> s_aHus = {};
	static ref array<ref SO_StSteg> s_aSteg = {};
	static int s_iSteg;
	static int s_iNasta;
	static int s_iStart;
	static ref array<IEntity> s_aFunna = {};

	static bool Samla(IEntity e)
	{
		s_aFunna.Insert(e);
		return true;
	}

	static void Logg(SO_StHus h, string t)
	{
		Print("[SO] ST " + h.nr.ToString() + " " + t);
	}

	static string Namn(IEntity e)
	{
		if (!e || !e.GetPrefabData())
			return "";
		string n = e.GetPrefabData().GetPrefabName();
		if (n.IsEmpty())
			n = SCR_BaseContainerTools.GetPrefabResourceName(e.GetPrefabData().GetPrefab());
		return n;
	}

	static vector Vec(array<string> v, int i)
	{
		return Vector(v[i].ToFloat(), v[i + 1].ToFloat(), v[i + 2].ToFloat());
	}

	static void Steg(int hus, string vad, string rad, int ms)
	{
		s_aSteg.Insert(new SO_StSteg(hus, vad, rad, ms));
	}

	static void Las()
	{
		FileHandle f = FileIO.OpenFile("$profile:speltest.txt", FileMode.READ);
		SO_StHus h;
		string r;
		while (f && !f.IsEOF())
		{
			r = "";
			f.ReadLine(r);
			if (r.IsEmpty())
				continue;
			array<string> v = {};
			r.Split(" ", v, true);
			if (v[0] == "H")
			{
				h = new SO_StHus();
				h.nr = v[1].ToInt();
				h.prefab = v[2];
				h.x = v[3].ToFloat();
				h.z = v[4].ToFloat();
				s_aHus.Insert(h);
			}
			else if (v[0] == "B")
				h.riv = true;
			else
				h.rader.Insert(r);
		}
		if (f)
			f.Close();
	}

	static void Planera()
	{
		foreach (int i, SO_StHus h : s_aHus)
		{
			Steg(i, "hitta", "", 1500);
			Steg(i, "oppna", "", 5000);
			Steg(i, "dorrar", "", 300);
			foreach (string r : h.rader)
			{
				if (r.StartsWith("W ") || r.StartsWith("X "))
					Steg(i, "gang", r, 0);
			}
			foreach (string r2 : h.rader)
			{
				if (!r2.StartsWith("C "))
					continue;
				Steg(i, "kamera", r2, 3000);
				Steg(i, "bild", r2, 2000);
			}
		}
		// rivningen sist: alla hus tätt efter varandra, sedan en gemensam väntan
		bool nagot = false;
		foreach (int j, SO_StHus h2 : s_aHus)
		{
			if (!h2.riv)
				continue;
			nagot = true;
			Steg(j, "fore", "", 300);
			Steg(j, "riv", "", 1200);
		}
		if (!nagot)
			return;
		Steg(0, "vanta", "", 46000);
		foreach (int k, SO_StHus h3 : s_aHus)
		{
			if (!h3.riv)
				continue;
			Steg(k, "ruinkamera", "", 3000);
			Steg(k, "efter", "", 200);
			Steg(k, "ruinbild", "", 2000);
		}
	}

	static void Tick()
	{
		int nu = System.GetTickCount();
		if (nu < s_iNasta)
			return;
		if (s_iSteg == 0 && !SCR_ManualCamera.Cast(GetGame().GetCameraManager().CurrentCamera()) && nu - s_iStart < 90000)
			return;							// Game Masters kamera är inte igång än
		if (s_iSteg > s_aSteg.Count())
			return;
		if (s_iSteg == s_aSteg.Count())
		{
			s_iSteg++;
			Print("[SO] ST done");
			return;
		}
		SO_StSteg s = s_aSteg[s_iSteg];
		s_iSteg++;							// före utförandet: ett fel här får inte upprepas
		s_iNasta = nu + s.vanta;
		SO_StHus h = s_aHus[s.hus];
		if (s.vad == "hitta")
			Hitta(h);
		else if (!h.ent && !h.rivet)
			s_iNasta = nu;						// huset saknas, redan loggat
		else if (s.vad == "oppna")
			Oppna(h);
		else if (s.vad == "dorrar")
			Dorrar(h);
		else if (s.vad == "gang")
			Gang(h, s.rad);
		else if (s.vad == "kamera")
			Kamera(h, s.rad);
		else if (s.vad == "bild")
			Bild(h, s.rad);
		else if (s.vad == "fore")
			Fore(h);
		else if (s.vad == "riv")
			Riv(h);
		else if (s.vad == "ruinkamera")
			Oversikt(h);
		else if (s.vad == "efter")
			Efter(h);
		else if (s.vad == "ruinbild")
			Logg(h, "shot ruin");
	}

	static void Hitta(SO_StHus h)
	{
		BaseWorld w = GetGame().GetWorld();
		float y = w.GetSurfaceY(h.x, h.z);
		s_aFunna.Clear();
		w.QueryEntitiesBySphere(Vector(h.x, y, h.z), 4, Samla);
		foreach (IEntity e : s_aFunna)
		{
			vector p = e.GetOrigin();
			if (Math.AbsFloat(p[0] - h.x) < 0.3 && Math.AbsFloat(p[2] - h.z) < 0.3 && Namn(e).EndsWith("/" + h.prefab))
				h.ent = e;
		}
		if (!h.ent)
		{
			Logg(h, "saknas");
			return;
		}
		h.ent.GetWorldTransform(h.m);
		h.ent.GetBounds(h.mins, h.maxs);
		h.ent.GetWorldBounds(h.wmins, h.wmaxs);
		Logg(h, "hus " + h.m[3].ToString() + " | " + h.mins.ToString() + " | " + h.maxs.ToString());
		Oversikt(h);
	}

	static void HittaDorrar(IEntity e, notnull array<IEntity> ut)
	{
		IEntity c = e.GetChildren();
		while (c)
		{
			if (DoorComponent.Cast(c.FindComponent(DoorComponent)))
				ut.Insert(c);
			HittaDorrar(c, ut);
			c = c.GetSibling();
		}
	}

	static void Oppna(SO_StHus h)
	{
		HittaDorrar(h.ent, h.dorrar);
		foreach (IEntity d : h.dorrar)
			DoorComponent.Cast(d.FindComponent(DoorComponent)).SetControlValue(1, RplId.Invalid());
	}

	static void Dorrar(SO_StHus h)
	{
		Logg(h, "dorrar " + h.dorrar.Count().ToString());
		foreach (int i, IEntity d : h.dorrar)
		{
			DoorComponent dc = DoorComponent.Cast(d.FindComponent(DoorComponent));
			vector p = h.ent.CoordToLocal(d.GetOrigin());
			string l = "dorr " + i.ToString() + " " + p[0].ToString(-1, 2) + " " + p[1].ToString(-1, 2) + " " + p[2].ToString(-1, 2);
			l += " lage " + dc.GetNormalizedDoorState().ToString(-1, 2) + " fri " + dc.CanCharacterPass(0.6).ToString() + " " + Namn(d);
			Logg(h, l);
		}
	}

	static void Gang(SO_StHus h, string r)
	{
		array<string> v = {};
		r.Split(" ", v, true);
		TraceSphere tp = new TraceSphere();
		tp.Radius = 0.30;
		tp.Start = h.ent.CoordToParent(Vec(v, 2));
		tp.End = h.ent.CoordToParent(Vec(v, 5));
		tp.Flags = TraceFlags.ENTS;
		tp.LayerMask = EPhysicsLayerPresets.Character;
		float f = GetGame().GetWorld().TraceMove(tp, null);
		string hit = "-";
		if (f < 1 && tp.TraceEnt)
		{
			hit = Namn(tp.TraceEnt);
			if (hit.IsEmpty())
				hit = tp.TraceEnt.ClassName();
		}
		Logg(h, "gang " + v[0] + " " + v[1] + " " + f.ToString(-1, 3) + " " + hit);
	}

	static void Satt(vector pos, vector rikt)
	{
		SCR_ManualCamera mc = SCR_ManualCamera.Cast(GetGame().GetCameraManager().CurrentCamera());
		if (!mc)
		{
			Print("[SO] ST kamera saknas", LogLevel.WARNING);
			return;
		}
		vector m[4];
		Math3D.DirectionAndUpMatrix(rikt, "0 1 0", m);
		m[3] = pos;
		mc.SetWorldTransform(m);
		mc.SetDirty(true);
	}

	static void Kamera(SO_StHus h, string r)
	{
		array<string> v = {};
		r.Split(" ", v, true);
		Satt(h.ent.CoordToParent(Vec(v, 2)), h.ent.VectorToParent(Vec(v, 5)));
	}

	static void Bild(SO_StHus h, string r)
	{
		array<string> v = {};
		r.Split(" ", v, true);
		Logg(h, "shot " + v[1]);
	}

	// snett framifrån (husets -Z), hela huset i bild; går även när huset är borta
	static void Oversikt(SO_StHus h)
	{
		float b = h.maxs[0] - h.mins[0];
		vector fran = Vector(h.maxs[0] - b * 0.2, h.maxs[1] * 0.6 + 3, h.mins[2] - 8 - b * 0.35);
		vector till = Vector((h.mins[0] + h.maxs[0]) * 0.5, h.maxs[1] * 0.25, (h.mins[2] + h.maxs[2]) * 0.5);
		vector a = fran.Multiply4(h.m);
		vector c = till.Multiply4(h.m);
		Satt(a, (c - a).Normalized());
	}

	static void Fore(SO_StHus h)
	{
		s_aFunna.Clear();
		GetGame().GetWorld().QueryEntitiesByAABB(h.wmins - "1 15 1", h.wmaxs + "1 1 1", Samla);
		foreach (IEntity e : s_aFunna)
		{
			if (e.GetRootParent() != h.ent)
				h.andra.Insert(e);
		}
	}

	static void Riv(SO_StHus h)
	{
		SCR_DamageManagerComponent comp = SCR_DamageManagerComponent.Cast(h.ent.FindComponent(SCR_DestructibleBuildingComponent));
		if (!comp)
		{
			comp = SCR_DamageManagerComponent.Cast(h.ent.FindComponent(SCR_DestructionMultiPhaseComponent));
			h.foremal = comp != null;
		}
		if (!comp)
		{
			Logg(h, "rivs_ej ingen_rivningskomponent");
			return;
		}
		HitZone hz = comp.GetDefaultHitZone();
		if (!hz)
		{
			Logg(h, "rivs_ej ingen_hitzone");
			return;
		}
		vector hp[3];
		SCR_DamageContext ctx = new SCR_DamageContext(EDamageType.TRUE, hz.GetMaxHealth() * 2, hp, null, hz, Instigator.CreateInstigator(null), null, -1, -1);
		ctx.hitEntity = h.ent;
		h.rivet = true;
		Logg(h, "rivs");
		comp.HandleDamage(ctx);
	}

	// allt med prefabnamn som ligger i husets egen låda, från 15 m under marken, utom det som inte hörde till huset
	static void Efter(SO_StHus h)
	{
		if (!h.rivet)
			return;
		if (h.foremal)
		{
			int fas = -1;
			if (h.ent && !h.ent.IsDeleted())
			{
				SCR_DestructionMultiPhaseComponent mp = SCR_DestructionMultiPhaseComponent.Cast(h.ent.FindComponent(SCR_DestructionMultiPhaseComponent));
				if (mp)
					fas = mp.GetDamagePhase();
				Logg(h, "foremal_kvar " + fas.ToString());
			}
			else
				Logg(h, "foremal_borta");
			return;
		}
		s_aFunna.Clear();
		GetGame().GetWorld().QueryEntitiesByAABB(h.wmins - "1 15 1", h.wmaxs + "1 1 1", Samla);
		int n;
		foreach (IEntity e : s_aFunna)
		{
			if (!e || h.andra.Contains(e))
				continue;
			string p = Namn(e);
			if (p.IsEmpty())
				continue;
			vector l = e.GetOrigin().InvMultiply4(h.m);
			if (l[0] < h.mins[0] - 0.5 || l[0] > h.maxs[0] + 0.5 || l[2] < h.mins[2] - 0.5 || l[2] > h.maxs[2] + 0.5)
				continue;
			n++;
			if (n <= 60)
				Logg(h, "kvar " + l[0].ToString(-1, 1) + " " + l[1].ToString(-1, 1) + " " + l[2].ToString(-1, 1) + " " + p);
		}
		Logg(h, "efter " + n.ToString());
	}

	static void Starta()
	{
		if (s_bIgang || !FileIO.FileExists("$profile:speltest.txt"))
			return;
		s_bIgang = true;
		Las();
		Planera();
		Print("[SO] ST start hus " + s_aHus.Count().ToString() + " steg " + s_aSteg.Count().ToString());
		s_iStart = System.GetTickCount();
		s_iNasta = s_iStart + 15000;
		GetGame().GetCallqueue().CallLater(Tick, 100, true);
	}
}

modded class SCR_DestructibleBuildingComponent
{
	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);
		if (GetGame().InPlayMode())
			SO_Speltest.Starta();
	}
}
