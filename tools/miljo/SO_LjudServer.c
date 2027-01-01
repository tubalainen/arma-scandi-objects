// Bara i provet (ärende 50): kyrkan på server. Spelaren står still, kyrkan flyttas 150 m bort och tillbaka och tas bort.
// Besök 1: ställs ut och flyttas medan spelaren är inne. Besök 2: sen anslutning, flytt och borttagning. Besök 3: grundfilen, sen anslutning och borttagning.
class SO_MiljoProv
{
	static const ResourceName GUBBE = "{26A9756790131354}Prefabs/Characters/Factions/BLUFOR/US_Army/Character_US_Rifleman.et";
	static const ResourceName GM = "@GM@";
	static const ResourceName GRUND = "@GRUND@";
	static const ref array<vector> PLATS = {"1475 0 2885", "1625 0 2885", "1475 0 2881"};		// här, borta, tillbaka
	static const ref array<string> FAS = {"har", "borta", "tillbaka", "ingen"};
	static bool s_bStart;
	static bool s_bKlar;
	static bool s_bSett;
	static int s_iFas;
	static int s_iBesok;
	static int s_iNu = -1;
	static int s_iSedan;
	static IEntity s_Kyrka;
	static ref array<IEntity> s_aFunna = {};

	static void Say(string s)
	{
		Print("[SO] MI " + s);
	}

	static vector P(int i)
	{
		vector p = PLATS[i];
		p[1] = GetGame().GetWorld().GetSurfaceY(p[0], p[2]);
		return p;
	}

	static bool Samla(IEntity e)
	{
		if (e.GetVObject() && !GenericTerrainEntity.Cast(e) && !ChimeraCharacter.Cast(e.GetRootParent()))
			s_aFunna.Insert(e);
		return true;
	}

	static void Lista(string sida, string nar, int i)		// alla modeller inom 25 m, namn*antal, tolv namn per rad
	{
		s_aFunna.Clear();
		GetGame().GetWorld().QueryEntitiesBySphere(P(i), 25, Samla);
		map<string, int> m = new map<string, int>();
		foreach (IEntity e : s_aFunna)
		{
			string n = FilePath.StripPath(e.GetVObject().GetResourceName());
			n.Replace(" ", "_");
			int a = 0;
			m.Find(n, a);
			m.Set(n, a + 1);
		}
		string r;
		int rad;
		for (int k = 0; k < m.Count(); k++)
		{
			r += " " + m.GetKey(k) + "*" + m.GetElement(k).ToString();
			if (k - k / 12 * 12 == 11)
			{
				Say("LISTA " + sida + " " + nar + " " + rad.ToString() + r);
				rad++;
				r = "";
			}
		}
		if (r != "" || rad == 0)
			Say("LISTA " + sida + " " + nar + " " + rad.ToString() + r);
	}

	static int Var()
	{
		for (int i = 0; i < 3; i++)
		{
			s_aFunna.Clear();
			GetGame().GetWorld().QueryEntitiesBySphere(P(i), 3, Samla);
			foreach (IEntity e : s_aFunna)
			{
				if (vector.DistanceXZ(e.GetRootParent().GetOrigin(), P(i)) < 0.3 && SCR_DestructibleBuildingEntity.Cast(e.GetRootParent()))
					return i;
			}
		}
		return 3;
	}

	static void Rakna(string sida)
	{
		int v = Var();
		string b = "_" + s_iBesok.ToString();
		if (sida != "SERVER")
			b = "_" + sida.Substring(6, 1);
		if (v == 3)
			Lista(sida, "borttagen" + b, 0);
		else
			Lista(sida, "ute" + b, v);
		if (v == 1)
			Lista(sida, "gamla" + b, 0);
	}

	static void StallUt(ResourceName res)
	{
		EntitySpawnParams ep = new EntitySpawnParams();
		ep.TransformMode = ETransformMode.WORLD;
		Math3D.AnglesToMatrix("0 0 0", ep.Transform);
		ep.Transform[3] = P(0);
		s_Kyrka = GetGame().SpawnEntityPrefab(Resource.Load(res), GetGame().GetWorld(), ep);
		Say("SERVER staller ut " + FilePath.StripPath(res) + " " + (s_Kyrka != null).ToString());
	}

	static void Flytta(int i)
	{
		SCR_EditableEntityComponent ed = SCR_EditableEntityComponent.GetEditableEntity(s_Kyrka);
		if (!ed)
		{
			Say("FEL gar inte att flytta");
			return;
		}
		vector t[4];
		s_Kyrka.GetWorldTransform(t);
		t[3] = P(i);
		Say("SERVER flyttar till " + FAS[i] + " " + ed.SetTransform(t, true).ToString());
	}

	static void Server()
	{
		array<int> sp = {};
		GetGame().GetPlayerManager().GetPlayers(sp);
		if (sp.IsEmpty() && s_iFas > 0)
		{
			s_iFas = 0;
			Say("SERVER tom efter besok " + s_iBesok.ToString());
			if (s_iBesok == 2)
				StallUt(GRUND);
		}
		if (sp.IsEmpty())
			return;
		if (s_iFas == 0)
			s_iBesok++;
		s_iFas++;
		if (s_iFas == 4 && s_iBesok == 1)
			Lista("SERVER", "tomt", 0);
		else if (s_iFas == 5 && s_iBesok == 1)
			StallUt(GM);
		else if (s_iFas == 12)
			Gubbe(sp[0]);
		else if (s_iFas == 60 && s_iBesok < 3)
			Flytta(1);
		else if (s_iFas == 90 && s_iBesok < 3)
			Flytta(2 - 2 * (s_iBesok - 1));
		else if (s_iFas == 120 && s_iBesok == 2)
		{
			SCR_EditableEntityComponent ed = SCR_EditableEntityComponent.GetEditableEntity(s_Kyrka);
			Say("SERVER tar bort som Game Master " + (ed && ed.Delete(true)).ToString());
		}
		else if (s_iFas == 60 && s_iBesok == 3)
		{
			SCR_EntityHelper.DeleteEntityAndChildren(s_Kyrka);
			Say("SERVER tar bort med skript");
		}
		if (s_iFas > 20 && s_iFas - s_iFas / 30 * 30 == 10)		// mitt i varje läge
			Rakna("SERVER");
	}

	static void Gubbe(int id)
	{
		ChimeraWorld cw = ChimeraWorld.CastFrom(GetGame().GetWorld());
		if (cw && cw.GetTimeAndWeatherManager())
		{
			cw.GetTimeAndWeatherManager().ForceWeatherTo(true, "Clear");
			cw.GetTimeAndWeatherManager().SetWindSpeedOverride(true, 0);
		}
		EntitySpawnParams ep = new EntitySpawnParams();
		ep.TransformMode = ETransformMode.WORLD;
		Math3D.AnglesToMatrix("180 0 0", ep.Transform);
		vector p = PLATS[0];
		p = p + "3 0 18";
		p[1] = GetGame().GetWorld().GetSurfaceY(p[0], p[2]) + 0.1;
		ep.Transform[3] = p;
		IEntity g = GetGame().SpawnEntityPrefab(Resource.Load(GUBBE), GetGame().GetWorld(), ep);
		SCR_PlayerController pc = SCR_PlayerController.Cast(GetGame().GetPlayerManager().GetPlayerController(id));
		if (pc && g)
			pc.SetInitialMainEntity(g);
		SCR_EditorManagerCore core = SCR_EditorManagerCore.Cast(SCR_EditorManagerCore.GetInstance(SCR_EditorManagerCore));
		if (core && core.GetEditorManager(id))
			core.GetEditorManager(id).Close(true, false);
		Say("SERVER gav spelare " + id.ToString() + " en figur " + (g != null).ToString());
	}

	static void Klient()
	{
		SCR_PlayerController pc = SCR_PlayerController.Cast(GetGame().GetPlayerController());
		if (s_bKlar || !pc || !ChimeraCharacter.Cast(pc.GetControlledEntity()))
			return;
		string jag = "KLIENT1";
		if (System.IsCLIParam("soRiv"))
			jag = "KLIENT2";
		if (System.IsCLIParam("soEfter"))
			jag = "KLIENT3";
		int v = Var();
		int nu = System.GetTickCount();
		if (v != s_iNu)
		{
			s_iNu = v;
			s_iSedan = nu;
			Say("FAS " + jag + " " + FAS[v]);
			if (v != 3 || s_bSett)
				GetGame().GetCallqueue().CallLater(Rakna, 4000, false, jag);
			s_bSett = s_bSett || v != 3;
			GetGame().GetCallqueue().CallLater(Say, 5000, false, "shot " + jag + "_" + FAS[v]);
			return;
		}
		int sist = 3;
		if (jag == "KLIENT1")
			sist = 2;
		if (v == sist && nu - s_iSedan > 24000)
		{
			s_bKlar = true;
			Say("FAS " + jag + " slut");
			Say("KLIENT klar");
		}
	}

	static void Starta()
	{
		if (s_bStart)
			return;
		s_bStart = true;
		if (Replication.IsServer())
			GetGame().GetCallqueue().CallLater(Server, 1000, true);
		else
			GetGame().GetCallqueue().CallLater(Klient, 250, true);
		Say("start server " + Replication.IsServer().ToString());
	}
}

modded class SCR_BaseGameMode
{
	override void EOnInit(IEntity owner)
	{
		super.EOnInit(owner);
		if (GetGame().InPlayMode() && System.IsCLIParam("soMiljoMp"))
			SO_MiljoProv.Starta();
	}
}
