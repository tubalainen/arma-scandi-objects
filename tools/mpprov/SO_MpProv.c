// Server- och klientprov av hus som sätts ut under spelet. Bara i ett tillfälligt provaddon (run_mpprov.py), aldrig i modden.
// Argument: -soMpHus <resurs> på servern, -soMpProv på båda. Logg: "[SO] MP ...".
class SO_MpProv
{
	static bool s_bStart;
	static int s_iTick;
	static int s_iKlientTick;
	static int s_iKlient;
	static int s_iForsta;
	static bool s_bSist;
	static IEntity s_Hus;
	static ref array<IEntity> s_aFunna = {};
	static const ResourceName GUBBE = "@GUBBE@";
	static const vector PLATS = "@PLATS@";

	static bool Samla(IEntity e)
	{
		s_aFunna.Insert(e);
		return true;
	}

	static IEntity Ny(ResourceName res, vector p)
	{
		Resource r = Resource.Load(res);
		if (!r || !r.IsValid())
			return null;
		EntitySpawnParams sp = new EntitySpawnParams();
		sp.TransformMode = ETransformMode.WORLD;
		Math3D.MatrixIdentity4(sp.Transform);
		p[1] = GetGame().GetWorld().GetSurfaceY(p[0], p[2]);
		sp.Transform[3] = p;
		return GetGame().SpawnEntityPrefab(r, GetGame().GetWorld(), sp);
	}

	static void Rakna(IEntity e, out int alla, out int dorrar)
	{
		alla++;
		if (e.FindComponent(DoorComponent))
			dorrar++;
		IEntity c = e.GetChildren();
		while (c)
		{
			Rakna(c, alla, dorrar);
			c = c.GetSibling();
		}
	}

	// hissdörrar med aktiv dörrkomponent: höjd över huset
	static void Hissar(IEntity e, vector bas)
	{
		VObject vo = e.GetVObject();
		if (vo && e.FindComponent(DoorComponent) && vo.GetResourceName().Contains("elevator"))
		{
			vector h = e.GetOrigin() - bas;
			Print("[SO] MP SERVER HISS " + h[1].ToString());
		}
		IEntity c = e.GetChildren();
		while (c)
		{
			Hissar(c, bas);
			c = c.GetSibling();
		}
	}

	static void Server()
	{
		s_iTick++;
		array<int> sp = {};
		GetGame().GetPlayerManager().GetPlayers(sp);
		PlayerController lokal = GetGame().GetPlayerController();
		int klient = -1;
		foreach (int id : sp)
		{
			if (!lokal || lokal.GetPlayerId() != id)
				klient = id;
		}
		if (klient < 0)
		{
			s_iKlientTick = 0;
			return;
		}
		s_iKlientTick++;
		s_iKlient = klient;
		if (s_iForsta == 0)
			s_iForsta = klient;
		Server2();
		// gubben ger klienten en plats att ladda husen från
		if (s_iKlientTick == 4)
		{
			IEntity g = Ny(GUBBE, PLATS + "0 0 -55");
			SCR_PlayerController pc = SCR_PlayerController.Cast(GetGame().GetPlayerManager().GetPlayerController(klient));
			if (pc && g)
				pc.SetInitialMainEntity(g);
			Print("[SO] MP SERVER gav spelare " + klient.ToString() + " en gubbe " + (g != null).ToString());
		}
		if (s_iKlientTick == 9 && !s_Hus)
		{
			string hus;
			System.GetCLIParam("soMpHus", hus);
			s_Hus = Ny(hus, PLATS);
			int alla, dorrar;
			if (s_Hus)
				Rakna(s_Hus, alla, dorrar);
			if (s_Hus && !SCR_DestructibleBuildingEntity.Cast(s_Hus))
				dorrar = alla;
			if (s_Hus)
				Hissar(s_Hus, s_Hus.GetOrigin());
			Print("[SO] MP SERVER satte ut " + hus + " " + (s_Hus != null).ToString() + " entiteter " + alla.ToString() + " dorrar " + dorrar.ToString());
		}
	}

	// ett hus till, utsatt medan den andra klienten har Game Master öppet
	static void Server2()
	{
		if (s_iKlientTick != 34 || !s_Hus || s_bSist || s_iForsta == s_iKlient)
			return;
		s_bSist = true;
		string hus;
		System.GetCLIParam("soMpHus", hus);
		IEntity h = Ny(hus, PLATS + "0 0 -110");
		Print("[SO] MP SERVER satte ut hus 2 " + (h != null).ToString());
	}

	// huset vid p bland s_aFunna. Föremål som inte är hus (lekplatsen) saknar dörrar: då räknas alla delar i stället, här och på servern
	static void Funnet(vector p, out int alla, out int dorrar)
	{
		foreach (IEntity e : s_aFunna)
		{
			if (!e.GetParent() && SCR_DestructibleBuildingEntity.Cast(e) && vector.DistanceXZ(e.GetOrigin(), p) < 0.5)
			{
				Rakna(e, alla, dorrar);
				return;
			}
		}
		foreach (IEntity d : s_aFunna)
		{
			IEntity rot = d.GetRootParent();
			if (!rot || ChimeraCharacter.Cast(rot) || !rot.FindComponent(SCR_EditableEntityComponent) || vector.DistanceXZ(rot.GetOrigin(), p) > 0.5)
				continue;
			Rakna(rot, alla, dorrar);
			dorrar = alla;
			return;
		}
	}

	static int Hus2()
	{
		s_aFunna.Clear();
		vector p = PLATS + "0 0 -110";
		p[1] = GetGame().GetWorld().GetSurfaceY(p[0], p[2]);
		GetGame().GetWorld().QueryEntitiesBySphere(p, 6, Samla);
		int alla, dorrar;
		Funnet(p, alla, dorrar);
		return dorrar;
	}

	static void Klient()
	{
		s_iTick++;
		s_aFunna.Clear();
		vector p = PLATS;
		p[1] = GetGame().GetWorld().GetSurfaceY(p[0], p[2]);
		GetGame().GetWorld().QueryEntitiesBySphere(p, 6, Samla);
		int alla, dorrar;
		Funnet(p, alla, dorrar);
		SCR_EditorManagerEntity ed = SCR_EditorManagerEntity.GetInstance();
		string oppen = "saknas";
		if (ed)
			oppen = ed.IsOpened().ToString();
		int h2 = Hus2();
		Print("[SO] MP KLIENT " + s_iTick.ToString() + " hus entiteter " + alla.ToString() + " dorrar " + dorrar.ToString() + " GM oppen " + oppen + " hus2 " + h2.ToString());
		if (!ed)
			return;
		// öppna och stäng Game Master två gånger
		if (s_iTick == 7 || s_iTick == 17)
			ed.Close(false);
		if (s_iTick == 12 || s_iTick == 20)
			ed.Open(false);
		if (s_iTick == 45)
			Print("[SO] MP KLIENT klar");
	}

	static void Starta()
	{
		if (s_bStart || !System.IsCLIParam("soMpProv"))
			return;
		s_bStart = true;
		if (Replication.IsServer())
			GetGame().GetCallqueue().CallLater(Server, 1000, true);
		else
			GetGame().GetCallqueue().CallLater(Klient, 1000, true);
		Print("[SO] MP start server " + Replication.IsServer().ToString());
	}
}

modded class SCR_BaseGameMode
{
	override void EOnInit(IEntity owner)
	{
		super.EOnInit(owner);
		if (GetGame().InPlayMode())
			SO_MpProv.Starta();
	}
}
