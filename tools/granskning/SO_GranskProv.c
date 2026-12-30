// Prov av granskningskartan med riktig server och klient. Ligger bara i ett tillfälligt provaddon (run_granskning.py), aldrig i kartmodden.
// Klienten går den vanliga vägen in: fraktion (-soFrakt), utrustning, startplats. Sedan dörrprovet (SO_DorrMp) och en rundtur som mäter bildfrekvensen.
class SO_GranskProv
{
	static bool s_bStart, s_bInne;
	static int s_iTick, s_iPlats, s_iSek, s_iSumma, s_iMin = 9999, s_iT0;
	static vector s_vStart;
	static const ref array<vector> PLATSER = {@PLATSER@};

	// servern: byt till uppdraget med kartmoddens egen mission header, en gång
	static void Byt()
	{
		if (FileIO.FileExists("$profile:bytt.txt"))
		{
			SCR_MissionHeader h = SCR_MissionHeader.Cast(GetGame().GetMissionHeader());
			string n = "ingen";
			if (h)
				n = h.m_sName;
			Print("[SO] GP SERVER header " + n + " startplatser " + SCR_SpawnPoint.GetSpawnPointsForFaction("CIV").Count().ToString() + " US " + SCR_SpawnPoint.GetSpawnPointsForFaction("US").Count().ToString());
			if (System.IsCLIParam("soGm"))
				GetGame().GetCallqueue().CallLater(Admin, 1000, true);
			return;
		}
		FileHandle f = FileIO.OpenFile("$profile:bytt.txt", FileMode.WRITE);
		f.WriteLine("1");
		f.Close();
		bool ok = GameStateTransitions.RequestScenarioChangeTransition("@MISSION@", "{8DDC2A311929D52F}Configs/Systems/GameMasterSystems.conf", "");
		Print("[SO] GP SERVER byter uppdrag " + ok.ToString());
		s_bStart = false;                             // statiska värden lever kvar över bytet
	}

	static void Klient()
	{
		s_iTick++;
		SCR_PlayerController pc = SCR_PlayerController.Cast(GetGame().GetPlayerController());
		if (!pc)
			return;
		if (!s_bInne)
		{
			SCR_ChimeraCharacter c = SCR_ChimeraCharacter.Cast(pc.GetControlledEntity());
			if (c)
			{
				s_bInne = true;
				Print("[SO] GP KLIENT fick figur " + c.GetPrefabData().GetPrefabName() + " vid " + c.GetOrigin().ToString() + " efter " + s_iTick.ToString() + " s, fraktion " + c.GetFactionKey() + ", " + vector.DistanceXZ(c.GetOrigin(), s_vStart).ToString(-1, 1) + " m fran startplatsen");
				return;
			}
			In(pc);
			return;
		}
		if (System.IsCLIParam("soGm"))
		{
			GM();
			return;
		}
		if (System.IsCLIParam("soBaraIn"))
		{
			if (s_iPlats == 0)
				Print("[SO] GP KLIENT klar");
			s_iPlats++;
			return;
		}
		if (!SO_DorrMp.Klar() || s_iPlats > PLATSER.Count())
			return;
		if (s_iPlats == PLATSER.Count())
		{
			s_iPlats++;
			Print("[SO] GP KLIENT klar");
			return;
		}
		if (s_iSek == 0)
			pc.SO_Stall(PLATSER[s_iPlats], "@RIKT@");
		s_iSek++;
		if (s_iSek > 5)
		{
			int fps = System.GetFPS();
			s_iSumma += fps;
			s_iMin = Math.Min(s_iMin, fps);
		}
		if (s_iSek == 11)
		{
			Print("[SO] GP KLIENT plats " + (s_iPlats + 1).ToString() + " fps " + (s_iSumma / 6).ToString() + " lagst " + s_iMin.ToString());
			s_iSek = 0;
			s_iSumma = 0;
			s_iMin = 9999;
			s_iPlats++;
		}
	}

	// klienten: samma väg som pausmenyns Game Master-knapp, före och efter att servern gjort spelaren till admin
	static void GM()
	{
		s_iSek++;
		SCR_EditorManagerEntity m = SCR_EditorManagerEntity.GetInstance();
		if (s_iSek == 10 || s_iSek == 45)
		{
			if (!m)
				Print("[SO] GP KLIENT fel: ingen editor");
			else
				Print("[SO] GP KLIENT gm admin " + SCR_Global.IsAdmin().ToString() + " redigera " + m.HasMode(EEditorMode.EDIT).ToString() + " begransad " + m.IsLimited().ToString() + " kan oppnas " + m.CanOpen().ToString());
		}
		if (s_iSek == 47)
			Print("[SO] GP KLIENT gm oppnar " + SCR_EditorManagerEntity.OpenInstance().ToString());
		SCR_ContentBrowserEditorComponent cb = SCR_ContentBrowserEditorComponent.Cast(SCR_ContentBrowserEditorComponent.GetInstance(SCR_ContentBrowserEditorComponent, false));
		if (s_iSek == 60)
		{
			Print("[SO] GP KLIENT gm oppen " + SCR_EditorManagerEntity.IsOpenedInstance(false).ToString() + " lista " + (cb != null).ToString());
			if (cb)
				Print("[SO] GP KLIENT gm flik nr " + cb.SO_GetTabIndex().ToString() + " oppnas " + SCR_ContentBrowserEditorComponent.OpenBrowserInstance(cb.SO_GetTabIndex()).ToString());
		}
		if (s_iSek == 72)
		{
			int n = -1;
			if (cb)
				n = cb.GetFilteredPrefabCount();
			Print("[SO] GP KLIENT gm objekt i fliken " + n.ToString());
			Print("[SO] GP KLIENT klar");
		}
	}

	// servern: spelaren blir admin 25 s efter att den fått en figur (den roll en framröstad admin får; Game Master frågar bara om någon av adminrollerna finns)
	static void Admin()
	{
		array<int> ids = {};
		GetGame().GetPlayerManager().GetPlayers(ids);
		if (ids.IsEmpty() || !GetGame().GetPlayerManager().GetPlayerControlledEntity(ids[0]))
			return;
		s_iSek++;
		if (s_iSek == 25)
		{
			GetGame().GetPlayerManager().GivePlayerRole(ids[0], EPlayerRole.SESSION_ADMINISTRATOR);
			Print("[SO] GP SERVER spelaren ar admin " + SCR_Global.IsAdmin(ids[0]).ToString());
		}
	}

	static void In(SCR_PlayerController pc)
	{
		if (s_iTick == 8)
		{
			array<Faction> alla = {};
			GetGame().GetFactionManager().GetFactionsList(alla);
			string syns;
			foreach (Faction af : alla)
			{
				SCR_Faction sf = SCR_Faction.Cast(af);                // samma villkor som startmenyns knappar (SCR_FactionRequestUIComponent)
				if (sf && sf.IsPlayable() && sf.IsAvailableForPlayer() && sf.ShowInWelcomeScreenOverride() != EOverrideWelcomeScreenFactionDisplay.NEVERSHOW)
					syns += " " + sf.GetFactionKey();
			}
			Print("[SO] GP KLIENT meny visar:" + syns);
		}
		if (s_iTick < 16 || s_iTick % 4 != 0)
			return;
		string nyckel;
		System.GetCLIParam("soFrakt", nyckel);
		SCR_Faction f = SCR_Faction.Cast(GetGame().GetFactionManager().GetFactionByKey(nyckel));
		SCR_PlayerFactionAffiliationComponent fc = SCR_PlayerFactionAffiliationComponent.Cast(pc.FindComponent(SCR_PlayerFactionAffiliationComponent));
		SCR_PlayerLoadoutComponent lc = SCR_PlayerLoadoutComponent.Cast(pc.FindComponent(SCR_PlayerLoadoutComponent));
		SCR_RespawnComponent rc = SCR_RespawnComponent.Cast(pc.GetRespawnComponent());
		SCR_LoadoutManager lm = GetGame().GetLoadoutManager();
		if (!f || !fc || !lc || !rc || !lm)
		{
			Print("[SO] GP KLIENT fel: saknar komponent");
			return;
		}
		if (fc.GetAffiliatedFaction() != f)
		{
			Print("[SO] GP KLIENT ber om fraktion " + nyckel + " valbar " + f.IsPlayable().ToString() + " skickat " + fc.RequestFaction(f).ToString());
			return;
		}
		array<ref SCR_BasePlayerLoadout> l = {};
		lm.GetPlayerLoadoutsByFaction(f, l);
		if (l.IsEmpty())
		{
			Print("[SO] GP KLIENT fel: ingen utrustning for fraktionen");
			return;
		}
		if (!lc.GetLoadout())
		{
			Print("[SO] GP KLIENT ber om utrustning " + lc.RequestLoadout(l[0]).ToString() + " av " + l.Count().ToString());
			return;
		}
		string vill;
		System.GetCLIParam("soPlats", vill);
		array<SCR_SpawnPoint> sp = SCR_SpawnPoint.GetSpawnPointsForFaction(nyckel);
		foreach (SCR_SpawnPoint p : sp)
		{
			if (!p.GetSpawnPointName().StartsWith(vill))
				continue;
			s_vStart = p.GetOrigin();
			SCR_SpawnPointSpawnData d = new SCR_SpawnPointSpawnData(lc.GetLoadout().GetLoadoutResource(), p.GetRplId());
			Print("[SO] GP KLIENT ber om start vid " + p.GetSpawnPointName() + " " + rc.RequestSpawn(d).ToString() + " av " + sp.Count().ToString());
			return;
		}
		Print("[SO] GP KLIENT fel: hittar inte startplats " + vill + " av " + sp.Count().ToString());
	}

	static void Starta()
	{
		if (s_bStart || !System.IsCLIParam("soDorrMp"))
			return;
		s_bStart = true;
		if (Replication.IsServer())
			GetGame().GetCallqueue().CallLater(Byt, 5000, false);
		else
			GetGame().GetCallqueue().CallLater(Klient, 1000, true);
	}
}

modded class SCR_BaseGameMode
{
	override void EOnInit(IEntity owner)
	{
		super.EOnInit(owner);
		if (GetGame().InPlayMode())
			SO_GranskProv.Starta();
	}
}
