// Dörrprov med server och klient (dorrmp.py lägger filen i ett tillfälligt addon, aldrig i modden).
// Klienten styr en spelfigur, ställs på sida A (+Z av stängt blad) eller B om varje dörr och kör dörrens handling samma väg som
// spelets åtgärdsknapp (ChimeraCharacter.DoPerformObjectAction). Klient och server skriver var sin rad per dörr och steg:
// "[SO] DM <sida> <spelare> <hus> <steg> <A/B> <gångjärn i husets axlar> <control> <läge> <bladets X-axel i husets axlar> <figurens avstånd längs Z>"
// Hus: "namn läge resurs x y z vridning", läge K = ligger i kartan, S = sätts ut vridet, R = sätts ut rakt och vrids som i Game Master.
class SO_DorrMp
{
	static const ResourceName GUBBE = "{26A9756790131354}Prefabs/Characters/Factions/BLUFOR/US_Army/Character_US_Rifleman.et";
	static const ref array<string> HUS = {@HUS@};
	static const int MAX = 8;
	static bool s_bStart, s_bVridna;
	static ref array<IEntity> s_aFunna = {};
	static ref array<IEntity> s_aDorr = {};
	static ref array<vector> s_aMitt = {};
	static ref array<vector> s_aZ = {};
	static ref map<int, int> s_mFas = new map<int, int>();
	static int s_iHus, s_iSteg = -1, s_iDorr, s_iNasta, s_iId;
	static bool s_bStalld, s_bRaderat;
	static int s_iKvar;
	static string s_sSteg = "ABAABBA";

	static string V(vector v)
	{
		return v[0].ToString(-1, 2) + " " + v[1].ToString(-1, 2) + " " + v[2].ToString(-1, 2);
	}

	static bool Samla(IEntity e)
	{
		if (!e.GetParent() && SCR_DestructibleBuildingEntity.Cast(e))
			s_aFunna.Insert(e);
		return true;
	}

	static void Rad(int i, out array<string> v, out vector p)
	{
		v = {};
		HUS[i].Split(" ", v, true);
		p = Vector(v[3].ToFloat(), v[4].ToFloat(), v[5].ToFloat());
	}

	static IEntity Hus(int i)
	{
		array<string> v;
		vector p;
		Rad(i, v, p);
		if (v[1] == "K")
			return GetGame().GetWorld().FindEntityByName("SO_K_" + v[0]);
		s_aFunna.Clear();
		GetGame().GetWorld().QueryEntitiesBySphere(p, 8, Samla);
		foreach (IEntity e : s_aFunna)
		{
			if (vector.DistanceXZ(e.GetOrigin(), p) < 0.5)
				return e;
		}
		return null;
	}

	static void Hitta(IEntity e, array<IEntity> ut)
	{
		IEntity c = e.GetChildren();
		while (c)
		{
			if (DoorComponent.Cast(c.FindComponent(DoorComponent)) && SCR_AIOpenDoor.FindDoorUserAction(c))
				ut.Insert(c);
			Hitta(c, ut);
			c = c.GetSibling();
		}
	}

	static void Logga(string sida, int spelare, int hus, int steg, IEntity figur)
	{
		IEntity h = Hus(hus);
		if (!h)
		{
			Print("[SO] DM " + sida + " " + spelare.ToString() + " " + hus.ToString() + " saknas");
			return;
		}
		array<IEntity> l = {};
		Hitta(h, l);
		string st = "-";
		if (steg >= 0 && steg < s_sSteg.Length())
			st = s_sSteg[steg];
		foreach (IEntity d : l)
		{
			DoorComponent dc = DoorComponent.Cast(d.FindComponent(DoorComponent));
			vector m[4];
			d.GetWorldTransform(m);
			Print("[SO] DM " + sida + " " + spelare.ToString() + " " + hus.ToString() + " " + steg.ToString() + " " + st + " " + V(h.CoordToLocal(m[3])) + " " + dc.GetControlValue().ToString(-1, 2) + " " + dc.GetNormalizedDoorState().ToString(-1, 2) + " " + V(h.VectorToLocal(m[0])));
		}
	}

	// kedjan uppåt från bladet: klass, prefab och läge mot föräldern
	static void Kedja(string sida, int hus)
	{
		IEntity h = Hus(hus);
		array<IEntity> l = {};
		if (h)
			Hitta(h, l);
		foreach (IEntity d : l)
		{
			DoorComponent dc = DoorComponent.Cast(d.FindComponent(DoorComponent));
			vector w[4];
			d.GetWorldTransform(w);
			Print("[SO] DA " + sida + " " + hus.ToString() + " " + V(h.CoordToLocal(w[3])) + " " + dc.GetAngleRange().ToString(-1, 2));
			string r;
			IEntity e = d;
			while (e && e != h)
			{
				vector m[4];
				e.GetLocalTransform(m);
				r += " < " + e.ClassName() + " " + V(m[3]) + " x " + V(m[0]) + " vinkel " + V(e.GetLocalYawPitchRoll());
				e = e.GetParent();
			}
			Print("[SO] DK " + sida + " " + hus.ToString() + r);
		}
	}

	static void Flytta(IEntity e, vector pos, vector dir)
	{
		vector m[4];
		Math3D.DirectionAndUpMatrix(dir, "0 1 0", m);
		m[3] = pos;
		BaseGameEntity g = BaseGameEntity.Cast(e);
		if (g)
			g.Teleport(m);
	}

	// ---------------------------------------------------------------- servern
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
				Ny(v[2], p, v[6].ToFloat());
			else if (v[1] == "R")
				Ny(v[2], p, 0);
			Kedja("SERVER", i);
			Print("[SO] DM SERVER hus " + i.ToString() + " " + v[0] + " " + (Hus(i) != null).ToString());
		}
	}

	static void VridAlla()
	{
		for (int i = 0; i < HUS.Count(); i++)
		{
			array<string> v;
			vector p;
			Rad(i, v, p);
			if (v[1] != "R")
				continue;
			IEntity h = Hus(i);
			SCR_EditableEntityComponent ed;
			if (h)
				ed = SCR_EditableEntityComponent.GetEditableEntity(h);
			vector m[4];
			Math3D.AnglesToMatrix(Vector(v[6].ToFloat(), 0, 0), m);
			m[3] = p;
			if (ed)
				ed.SetTransform(m, true);
			Print("[SO] DM SERVER vred " + v[0] + " " + (ed != null).ToString());
		}
	}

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
			if (f == 6 && !s_bVridna)
			{
				s_bVridna = true;
				VridAlla();
			}
			if (f != 10)
				continue;
			array<string> v;
			vector p;
			Rad(0, v, p);
			IEntity g = Ny(GUBBE, p + "0 0.1 24", 0);
			SCR_DamageManagerComponent dm;
			if (g)
				dm = SCR_DamageManagerComponent.Cast(g.FindComponent(SCR_DamageManagerComponent));
			if (dm)
				dm.EnableDamageHandling(false);
			SCR_PlayerController pc = SCR_PlayerController.Cast(GetGame().GetPlayerManager().GetPlayerController(id));
			if (pc && g)
				pc.SetInitialMainEntity(g);
			SCR_EditorManagerCore core = SCR_EditorManagerCore.Cast(SCR_EditorManagerCore.GetInstance(SCR_EditorManagerCore));
			if (core && core.GetEditorManager(id))
				core.GetEditorManager(id).Close(true, false);
			Print("[SO] DM SERVER gav spelare " + id.ToString() + " en figur " + (g != null).ToString());
		}
	}

	static bool Rakna(IEntity e)
	{
		if (e.FindComponent(DoorComponent))
			s_iKvar++;
		return true;
	}

	static int Kvar()
	{
		s_iKvar = 0;
		for (int i = 0; i < HUS.Count(); i++)
		{
			array<string> v;
			vector p;
			Rad(i, v, p);
			if (v[1] != "K")
				GetGame().GetWorld().QueryEntitiesBySphere(p, 18, Rakna);
		}
		return s_iKvar;
	}

	static void Radera()
	{
		int fore = Kvar();
		for (int i = 0; i < HUS.Count(); i++)
		{
			array<string> v;
			vector p;
			Rad(i, v, p);
			if (v[1] != "K")
				SCR_EntityHelper.DeleteEntityAndChildren(Hus(i));
		}
		Print("[SO] DM SERVER raderade husen, blad fore " + fore.ToString() + " efter " + Kvar().ToString());
	}

	// ---------------------------------------------------------------- klienten
	static void Forbered()
	{
		s_aDorr.Clear();
		s_aMitt.Clear();
		s_aZ.Clear();
		IEntity h = Hus(s_iHus);
		if (!h)
			return;
		array<IEntity> l = {};
		Hitta(h, l);
		foreach (IEntity d : l)
		{
			if (s_aDorr.Count() >= MAX)
				break;
			// den som ansluter sent möter öppna dörrar: utgå från karmen (stängt blad ligger i karmens axlar)
			vector a, b, m[4], k[4];
			d.GetBounds(a, b);
			d.GetWorldTransform(m);
			d.GetParent().GetWorldTransform(k);
			vector x = k[0];
			if (vector.Dot(k[3] - m[3], x) < 0)
				x = -k[0];
			vector z = k[2];
			s_aDorr.Insert(d);
			s_aMitt.Insert(m[3] + x * (b[0] - a[0]) * 0.5 + Vector(0, a[1] + 0.05, 0));
			s_aZ.Insert(z);
		}
	}

	static void Klient()
	{
		int nu = System.GetTickCount();
		if (nu < s_iNasta)
			return;
		SCR_PlayerController pc = SCR_PlayerController.Cast(GetGame().GetPlayerController());
		if (!pc)
			return;
		ChimeraCharacter c = ChimeraCharacter.Cast(pc.GetControlledEntity());
		if (!c || s_iHus > HUS.Count())
			return;
		if (s_iId == 0)
		{
			s_iId = pc.GetPlayerId();
			s_iNasta = nu + 6000;
			return;
		}
		if (s_iSteg == -1 && s_iHus == 0)			// läget den som ansluter får se, före egna handlingar
		{
			for (int i = 0; i < HUS.Count(); i++)
			{
				Logga("KLIENT", s_iId, i, 90, c);
				Kedja("KLIENT fore", i);
				pc.SO_Logg(i, 90);
			}
		}
		if (s_iHus == HUS.Count())
		{
			// till sist raderar servern de utsatta husen: inga blad får bli kvar hos klienten och spelet ska fortsätta
			if (System.IsCLIParam("soRadera") && !s_bRaderat)
			{
				s_bRaderat = true;
				pc.SO_Radera();
				s_iNasta = nu + 8000;
				return;
			}
			if (s_bRaderat)
				Print("[SO] DM KLIENT efter radering, blad kvar " + Kvar().ToString());
			s_iHus++;
			Print("[SO] DM KLIENT klar");
			return;
		}
		if (s_iSteg == -1)
		{
			Forbered();
			array<string> v;
			vector p;
			Rad(s_iHus, v, p);
			pc.SO_Stall(p + "0 0.1 24", "0 0 1");
			Print("[SO] DM KLIENT hus " + s_iHus.ToString() + " " + v[0] + " dorrar " + s_aDorr.Count().ToString());
			s_iSteg = 0;
			s_iDorr = 0;
			s_iNasta = nu + 1500;
			return;
		}
		if (s_iSteg >= s_sSteg.Length() || s_aDorr.IsEmpty())
		{
			s_iHus++;
			s_iSteg = -1;
			return;
		}
		if (s_iDorr < s_aDorr.Count())
		{
			float s = -0.9;
			if (s_sSteg[s_iSteg] == "A")
				s = 0.9;
			if (!s_bStalld)
			{
				pc.SO_Stall(s_aMitt[s_iDorr] + s_aZ[s_iDorr] * s, s_aZ[s_iDorr] * -s);
				s_bStalld = true;
				s_iNasta = nu + 500;
				return;
			}
			s_bStalld = false;
			IEntity d = s_aDorr[s_iDorr];
			if (!d)								// bladet har försvunnit hos klienten: fel att visa i loggen, inte i en felruta
			{
				Print("[SO] DM KLIENT fel blad borta " + s_iHus.ToString() + " " + s_iDorr.ToString());
				s_iDorr++;
				return;
			}
			SCR_DoorUserAction h = SCR_AIOpenDoor.FindDoorUserAction(d);
			float av = vector.Dot(c.GetOrigin() - s_aMitt[s_iDorr], s_aZ[s_iDorr]);
			if (av * s < 0.2)
				Print("[SO] DM KLIENT fel sida " + s_iHus.ToString() + " " + s_iSteg.ToString() + " " + s_iDorr.ToString() + " " + av.ToString());
			c.DoPerformObjectAction(h);
			s_iDorr++;
			s_iNasta = nu + 150;
			if (s_iDorr == s_aDorr.Count())
				s_iNasta = nu + 300;
			return;
		}
		if (s_iDorr == s_aDorr.Count())				// bort från sista dörren, så att figuren inte tar emot bladet
		{
			array<string> v2;
			vector p2;
			Rad(s_iHus, v2, p2);
			pc.SO_Stall(p2 + "0 0.1 24", "0 0 1");
			s_iDorr++;
			s_iNasta = nu + 2600;
			return;
		}
		Logga("KLIENT", s_iId, s_iHus, s_iSteg, c);
		if (s_iSteg == 1)
			Kedja("KLIENT efter", s_iHus);
		pc.SO_Logg(s_iHus, s_iSteg);
		s_iDorr = 0;
		s_iSteg++;
		s_iNasta = nu + 200;
	}

	static void Starta()
	{
		if (s_bStart || !System.IsCLIParam("soDorrMp"))
			return;
		s_bStart = true;
		if (Replication.IsServer())
		{
			GetGame().GetCallqueue().CallLater(SattUt, 4000, false);
			GetGame().GetCallqueue().CallLater(Server, 1000, true);
		}
		else
			GetGame().GetCallqueue().CallLater(Klient, 50, true);
		Print("[SO] DM start server " + Replication.IsServer().ToString());
	}
}

modded class SCR_PlayerController
{
	void SO_Stall(vector pos, vector dir)
	{
		SO_DorrMp.Flytta(GetControlledEntity(), pos, dir);
		Rpc(SO_RpcStall, pos, dir);
	}

	void SO_Logg(int hus, int steg)
	{
		Rpc(SO_RpcLogg, hus, steg);
	}

	void SO_Radera()
	{
		Rpc(SO_RpcRadera);
	}

	[RplRpc(RplChannel.Reliable, RplRcver.Server)]
	protected void SO_RpcRadera()
	{
		SO_DorrMp.Radera();
	}

	[RplRpc(RplChannel.Reliable, RplRcver.Server)]
	protected void SO_RpcStall(vector pos, vector dir)
	{
		SO_DorrMp.Flytta(GetControlledEntity(), pos, dir);
	}

	[RplRpc(RplChannel.Reliable, RplRcver.Server)]
	protected void SO_RpcLogg(int hus, int steg)
	{
		SO_DorrMp.Logga("SERVER", GetPlayerId(), hus, steg, GetControlledEntity());
	}
}

modded class SCR_BaseGameMode
{
	override void EOnInit(IEntity owner)
	{
		super.EOnInit(owner);
		if (GetGame().InPlayMode())
			SO_DorrMp.Starta();
	}
}
