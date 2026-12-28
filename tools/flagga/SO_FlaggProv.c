// Prov av flaggstången vid polishusen (tools\flagga\flagga.py lägger filen i ett tillfälligt addon, aldrig i modden).
// Logg: "[SO] FL <sida> ...". Lägen är i husets egna koordinater, så att server och klient kan jämföras rakt av.
class SO_FlaggProv
{
	static const ResourceName GUBBE = "{26A9756790131354}Prefabs/Characters/Factions/BLUFOR/US_Army/Character_US_Rifleman.et";
	static const ref array<string> HUS = {@HUS@};		// "namn läge resurs x z vridning kx ky kz tx ty tz": K = i kartan, S = sätts ut vridet, R = sätts ut rakt och vrids
	static const ref array<string> GANG = {@GANG@};		// "husnamnets början namn x y z x y z"
	static bool s_bStart;
	static ref array<IEntity> s_aFunna = {};
	static ref array<IEntity> s_aHus = {};
	static ref map<int, int> s_mFas = new map<int, int>();
	static int s_iSteg, s_iNasta, s_iId;
	static bool s_bKlar, s_bRivet;
	static ref array<string> s_aPlan = {};
	static vector s_vLo, s_vHi;

	static string V(vector v)
	{
		return v[0].ToString(-1, 2) + " " + v[1].ToString(-1, 2) + " " + v[2].ToString(-1, 2);
	}

	static bool Samla(IEntity e)
	{
		s_aFunna.Insert(e);
		return true;
	}

	static string Namn(IEntity e)
	{
		if (!e || !e.GetPrefabData())
			return "";
		return SCR_BaseContainerTools.GetPrefabResourceName(e.GetPrefabData().GetPrefab());
	}

	static string Modell(IEntity e)
	{
		if (!e || !e.GetVObject())
			return "";
		return e.GetVObject().GetResourceName();
	}

	static void Rad(int i, out array<string> v, out vector p)
	{
		v = {};
		HUS[i].Split(" ", v, true);
		p = Vector(v[3].ToFloat(), 0, v[4].ToFloat());
		p[1] = GetGame().GetWorld().GetSurfaceY(p[0], p[2]);
	}

	static vector Vec(array<string> v, int i)
	{
		return Vector(v[i].ToFloat(), v[i + 1].ToFloat(), v[i + 2].ToFloat());
	}

	static IEntity Hus(int i)
	{
		array<string> v;
		vector p;
		Rad(i, v, p);
		s_aFunna.Clear();
		GetGame().GetWorld().QueryEntitiesBySphere(p, 8, Samla);
		foreach (IEntity e : s_aFunna)
		{
			if (!e.GetParent() && vector.DistanceXZ(e.GetOrigin(), p) < 0.5 && (SCR_DestructibleBuildingEntity.Cast(e) || Modell(e).Contains("SO_Flaggstang")))
				return e;
		}
		return null;
	}

	static IEntity Barn(IEntity e, string modell)
	{
		if (Modell(e).Contains(modell))
			return e;
		IEntity c = e.GetChildren();
		while (c)
		{
			IEntity r = Barn(c, modell);
			if (r)
				return r;
			c = c.GetSibling();
		}
		return null;
	}

	// dukens ben: utbredning i husets koordinater
	static void Duk(IEntity h, IEntity d, out vector lo, out vector hi, out int antal)
	{
		array<string> n = {};
		d.GetAnimation().GetBoneNames(n);
		lo = "999 999 999";
		hi = "-999 -999 -999";
		antal = n.Count();
		foreach (string b : n)
		{
			vector m[4];
			d.GetAnimation().GetBoneMatrix(d.GetAnimation().GetBoneIndex(b), m);
			vector p = h.CoordToLocal(d.CoordToParent(m[3]));
			for (int k = 0; k < 3; k++)
			{
				lo[k] = Math.Min(lo[k], p[k]);
				hi[k] = Math.Max(hi[k], p[k]);
			}
		}
	}

	static void Logga(string sida, string nar)
	{
		for (int i = 0; i < HUS.Count(); i++)
		{
			array<string> v;
			vector p;
			Rad(i, v, p);
			IEntity h = Hus(i);
			string r = "[SO] FL " + sida + " " + nar + " " + v[0] + " ";
			if (!h)
			{
				Print(r + "huset saknas");
				continue;
			}
			IEntity s = Barn(h, "SO_Flaggstang.xob");
			IEntity d = Barn(h, "Flag_1_2.xob");
			if (!s || !d)
			{
				Print(r + "stang " + (s != null).ToString() + " duk " + (d != null).ToString());
				continue;
			}
			RplComponent rpl = RplComponent.Cast(s.FindComponent(RplComponent));
			vector lo, hi;
			int n;
			Duk(h, d, lo, hi, n);
			r += "stang " + V(h.CoordToLocal(s.GetOrigin())) + " x " + V(h.VectorToLocal(s.VectorToParent("1 0 0")));
			r += " duk " + V(h.CoordToLocal(d.GetOrigin()));
			r += " ben " + n.ToString() + " " + V(lo) + " till " + V(hi);
			r += " rpl " + (rpl != null).ToString();
			Print(r);
		}
	}

	static IEntity Ny(ResourceName res, vector p, float yaw)
	{
		Resource r = Resource.Load(res);
		if (!r || !r.IsValid())
			return null;
		EntitySpawnParams sp = new EntitySpawnParams();
		sp.TransformMode = ETransformMode.WORLD;
		vector m[4];
		Math3D.AnglesToMatrix(Vector(yaw, 0, 0), m);
		m[3] = p;
		sp.Transform = m;
		return GetGame().SpawnEntityPrefab(r, GetGame().GetWorld(), sp);
	}

	static void SattUt()
	{
		for (int i = 0; i < HUS.Count(); i++)
		{
			array<string> v;
			vector p;
			Rad(i, v, p);
			if (v[1] == "S")
				Ny(v[2], p, v[5].ToFloat());
			else if (v[1] == "R")
				Ny(v[2], p, 0);
			Print("[SO] FL SERVER satt " + v[0] + " " + (Hus(i) != null).ToString());
		}
	}

	static void Vrid()
	{
		for (int i = 0; i < HUS.Count(); i++)
		{
			array<string> v;
			vector p;
			Rad(i, v, p);
			IEntity h = Hus(i);
			if (v[1] != "R" || !h)
				continue;
			SCR_EditableEntityComponent ed = SCR_EditableEntityComponent.GetEditableEntity(h);
			vector m[4];
			Math3D.AnglesToMatrix(Vector(v[5].ToFloat(), 0, 0), m);
			m[3] = p;
			if (ed)
				ed.SetTransform(m, true);
			Print("[SO] FL SERVER vred " + v[0] + " " + (ed != null).ToString());
		}
	}

	static void Riv(int i)
	{
		IEntity h = Hus(i);
		if (!h)
			return;
		SCR_DamageManagerComponent c = SCR_DamageManagerComponent.Cast(h.FindComponent(SCR_DestructibleBuildingComponent));
		if (!c)
			return;
		HitZone hz = c.GetDefaultHitZone();
		vector hp[3];
		SCR_DamageContext ctx = new SCR_DamageContext(EDamageType.TRUE, hz.GetMaxHealth() * 2, hp, null, hz, Instigator.CreateInstigator(null), null, -1, -1);
		ctx.hitEntity = h;
		c.HandleDamage(ctx);
	}

	// flaggdelar kvar inom 25 m från husets plats, även utanför husets egen låda
	static void Kvar(string sida, string nar)
	{
		for (int i = 0; i < HUS.Count(); i++)
		{
			array<string> v;
			vector p;
			Rad(i, v, p);
			s_aFunna.Clear();
			GetGame().GetWorld().QueryEntitiesBySphere(p, 25, Samla);
			int stang, duk, skylt;
			foreach (IEntity e : s_aFunna)
			{
				string m = Modell(e);
				if (m.Contains("SO_Flaggstang"))
					stang++;
				else if (m.Contains("Flag_1_2"))
					duk++;
				else if (m.Contains("SO_Polis_"))
					skylt++;
			}
			Print("[SO] FL " + sida + " kvar " + nar + " " + v[0] + " hus " + (Hus(i) != null).ToString() + " stang " + stang.ToString() + " duk " + duk.ToString() + " polissaker " + skylt.ToString());
		}
	}

	static void Vind(float grader, float fart)
	{
		ChimeraWorld w = GetGame().GetWorld();
		TimeAndWeatherManagerEntity t = w.GetTimeAndWeatherManager();
		if (!t)
			return;
		t.SetWindSpeedOverride(true, fart);
		t.SetWindDirectionOverride(true, grader);
	}

	// ---------------------------------------------------------------- Workbench: allt i en process
	static void Kamera(int i, vector fran, vector till)
	{
		IEntity h = Hus(i);
		SCR_ManualCamera mc = SCR_ManualCamera.Cast(GetGame().GetCameraManager().CurrentCamera());
		if (!mc)
			return;
		vector hm[4];
		array<string> v;
		vector p;
		Rad(i, v, p);
		Math3D.AnglesToMatrix(Vector(v[5].ToFloat(), 0, 0), hm);
		hm[3] = p;
		vector a = fran.Multiply4(hm);
		vector b = till.Multiply4(hm);
		vector m[4];
		Math3D.DirectionAndUpMatrix((b - a).Normalized(), "0 1 0", m);
		m[3] = a;
		mc.SetWorldTransform(m);
		mc.SetDirty(true);
	}

	static float Spar(IEntity h, vector a, vector b, float r, IEntity utom, out string traff)
	{
		TraceSphere t = new TraceSphere();
		t.Radius = r;
		t.Start = h.CoordToParent(a);
		t.End = h.CoordToParent(b);
		t.Flags = TraceFlags.ENTS;
		t.LayerMask = EPhysicsLayerPresets.Character;
		if (utom)
			t.Exclude = utom;
		float f = GetGame().GetWorld().TraceMove(t, null);
		traff = "-";
		if (f < 1 && t.TraceEnt)
			traff = Modell(t.TraceEnt);
		return f;
	}

	static void Gangar()
	{
		for (int i = 0; i < HUS.Count(); i++)
		{
			array<string> v;
			vector p;
			Rad(i, v, p);
			IEntity h = Hus(i);
			if (!h)
				continue;
			string traff;
			IEntity s = Barn(h, "SO_Flaggstang.xob");
			if (s)
			{
				vector q = h.CoordToLocal(s.GetOrigin());
				float f = Spar(h, q + "0 0.8 0", q + "0 10.3 0", 0.15, s, traff);
				Print("[SO] FL WB stang fri " + v[0] + " " + f.ToString(-1, 3) + " " + traff);
				f = Spar(h, q + "2 1.2 0", q + "-2 1.2 0", 0.3, null, traff);		// negativ kontroll: ska stoppas av stången
				Print("[SO] FL WB kontroll " + v[0] + " " + f.ToString(-1, 3) + " " + traff);
			}
			foreach (string g : GANG)
			{
				array<string> w = {};
				g.Split(" ", w, true);
				if (!v[0].StartsWith(w[0]))
					continue;
				float f2 = Spar(h, Vec(w, 2), Vec(w, 5), 0.3, null, traff);
				Print("[SO] FL WB gang " + v[0] + " " + w[1] + " " + f2.ToString(-1, 3) + " " + traff);
			}
		}
	}

	static void OppnaDorrar(IEntity e)
	{
		DoorComponent d = DoorComponent.Cast(e.FindComponent(DoorComponent));
		if (d)
			d.SetControlValue(1, RplId.Invalid());
		IEntity c = e.GetChildren();
		while (c)
		{
			OppnaDorrar(c);
			c = c.GetSibling();
		}
	}

	static void Wb()
	{
		int nu = System.GetTickCount();
		if (nu < s_iNasta || s_bKlar)
			return;
		if (s_iSteg == 0 && !SCR_ManualCamera.Cast(GetGame().GetCameraManager().CurrentCamera()) && nu < s_iNasta + 60000)
			return;
		if (s_iSteg >= s_aPlan.Count())
		{
			s_bKlar = true;
			Print("[SO] FL klar");
			return;
		}
		array<string> v = {};
		s_aPlan[s_iSteg].Split(" ", v, true);
		s_iSteg++;
		s_iNasta = nu + v[0].ToInt();
		if (v[1] == "ut")
			SattUt();
		else if (v[1] == "vrid")
			Vrid();
		else if (v[1] == "vind")
			Vind(v[2].ToFloat(), v[3].ToFloat());
		else if (v[1] == "logg")
			Logga("WB", v[2]);
		else if (v[1] == "kam")
			Kamera(v[2].ToInt(), Vec(v, 3), Vec(v, 6));
		else if (v[1] == "bild")
			Print("[SO] FL shot " + v[2]);
		else if (v[1] == "oppna")
		{
			for (int i = 0; i < HUS.Count(); i++)
			{
				if (Hus(i))
					OppnaDorrar(Hus(i));
			}
		}
		else if (v[1] == "gang")
			Gangar();
		else if (v[1] == "riv")
			Riv(v[2].ToInt());
		else if (v[1] == "radera")
			SCR_EntityHelper.DeleteEntityAndChildren(Hus(v[2].ToInt()));
		else if (v[1] == "kvar")
			Kvar("WB", v[2]);
	}

	// ---------------------------------------------------------------- server och klient
	static void Server()
	{
		array<int> sp = {};
		GetGame().GetPlayerManager().GetPlayers(sp);
		PlayerController lokal = GetGame().GetPlayerController();
		foreach (int id : sp)
		{
			if (lokal && lokal.GetPlayerId() == id)
				continue;
			int f = s_mFas.Get(id) + 1;
			s_mFas.Set(id, f);
			if (f == 5)
				Vrid();
			if (f != 8)
				continue;
			vector p = "@GUBBPLATS@";
			p[1] = GetGame().GetWorld().GetSurfaceY(p[0], p[2]) + 0.1;
			IEntity g = Ny(GUBBE, p, 0);
			SCR_PlayerController pc = SCR_PlayerController.Cast(GetGame().GetPlayerManager().GetPlayerController(id));
			if (pc && g)
				pc.SetInitialMainEntity(g);
			SCR_EditorManagerCore core = SCR_EditorManagerCore.Cast(SCR_EditorManagerCore.GetInstance(SCR_EditorManagerCore));
			if (core && core.GetEditorManager(id))
				core.GetEditorManager(id).Close(true, false);
			Print("[SO] FL SERVER gav spelare " + id.ToString() + " en figur " + (g != null).ToString());
		}
	}

	static void Flytta(IEntity e, int i)
	{
		array<string> v;
		vector p;
		Rad(i, v, p);
		vector hm[4];
		Math3D.AnglesToMatrix(Vector(v[5].ToFloat(), 0, 0), hm);
		hm[3] = p;
		vector a = Vec(v, 6);
		vector b = Vec(v, 9);
		a = a.Multiply4(hm);
		b = b.Multiply4(hm);
		a[1] = GetGame().GetWorld().GetSurfaceY(a[0], a[2]) + 0.05;
		vector d = b - a;
		d[1] = 0;
		vector m[4];
		Math3D.DirectionAndUpMatrix(d.Normalized(), "0 1 0", m);
		m[3] = a;
		BaseGameEntity g = BaseGameEntity.Cast(e);
		if (g)
			g.Teleport(m);
	}

	static void Klient()
	{
		int nu = System.GetTickCount();
		if (nu < s_iNasta || s_bKlar)
			return;
		SCR_PlayerController pc = SCR_PlayerController.Cast(GetGame().GetPlayerController());
		if (!pc || !ChimeraCharacter.Cast(pc.GetControlledEntity()))
			return;
		if (s_iId == 0)
		{
			s_iId = pc.GetPlayerId();
			s_iNasta = nu + 9000;
			return;
		}
		int n = HUS.Count();
		if (s_iSteg < n * 3)
		{
			int i = s_iSteg / 3;
			int del = s_iSteg % 3;
			if (del == 0)
			{
				pc.SO_FlStall(i);
				s_iNasta = nu + 5000;
			}
			else
			{
				Logga("KLIENT" + s_iId.ToString(), "steg" + s_iSteg.ToString());
				pc.SO_FlLogg(s_iSteg);
				Print("[SO] FL shot klient" + s_iId.ToString() + "_" + i.ToString() + "_" + del.ToString());
				s_iNasta = nu + 2500;
			}
			s_iSteg++;
			return;
		}
		if (System.IsCLIParam("soRiv") && !s_bRivet)
		{
			s_bRivet = true;
			pc.SO_FlRiv();
			s_iNasta = nu + 50000;
			return;
		}
		if (s_bRivet)
			Kvar("KLIENT" + s_iId.ToString(), "rivet");
		s_bKlar = true;
		Print("[SO] FL KLIENT klar");
	}

	static void Starta()
	{
		if (s_bStart)
			return;
		bool mp = System.IsCLIParam("soFlaggMp");
		s_bStart = true;
		if (!mp)
		{
			FileHandle f = FileIO.OpenFile("$profile:plan.txt", FileMode.READ);
			string r;
			while (f && !f.IsEOF())
			{
				r = "";
				f.ReadLine(r);
				if (!r.IsEmpty())
					s_aPlan.Insert(r);
			}
			if (f)
				f.Close();
			s_iNasta = System.GetTickCount() + 12000;
			GetGame().GetCallqueue().CallLater(Wb, 100, true);
		}
		else if (Replication.IsServer())
		{
			GetGame().GetCallqueue().CallLater(SattUt, 4000, false);
			GetGame().GetCallqueue().CallLater(Server, 1000, true);
		}
		else
			GetGame().GetCallqueue().CallLater(Klient, 100, true);
		Print("[SO] FL start mp " + mp.ToString() + " server " + Replication.IsServer().ToString() + " plan " + s_aPlan.Count().ToString());
	}
}

modded class SCR_PlayerController
{
	void SO_FlStall(int i)
	{
		SO_FlaggProv.Flytta(GetControlledEntity(), i);
		Rpc(SO_RpcFlStall, i);
	}

	void SO_FlLogg(int steg)
	{
		Rpc(SO_RpcFlLogg, steg);
	}

	void SO_FlRiv()
	{
		Rpc(SO_RpcFlRiv);
	}

	[RplRpc(RplChannel.Reliable, RplRcver.Server)]
	protected void SO_RpcFlStall(int i)
	{
		SO_FlaggProv.Flytta(GetControlledEntity(), i);
	}

	[RplRpc(RplChannel.Reliable, RplRcver.Server)]
	protected void SO_RpcFlLogg(int steg)
	{
		SO_FlaggProv.Logga("SERVER", "steg" + steg.ToString());
	}

	[RplRpc(RplChannel.Reliable, RplRcver.Server)]
	protected void SO_RpcFlRiv()
	{
		for (int i = 0; i < SO_FlaggProv.HUS.Count(); i++)
			SO_FlaggProv.Riv(i);
	}
}

modded class SCR_BaseGameMode
{
	override void EOnInit(IEntity owner)
	{
		super.EOnInit(owner);
		if (GetGame().InPlayMode())
			SO_FlaggProv.Starta();
	}
}
