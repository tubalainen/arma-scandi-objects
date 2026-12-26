// Prov av cellåsen, bara i ett tillfälligt testaddon (run_celler.py). Aldrig i modden.
// Läge WB: $profile:celltest.txt finns: "H prefab x z" per hus. Läge MP: argumentet -soCellMp på server och klient.
// Logg: "[SO] CT ..." med OK eller FEL.
class SO_CellTest
{
	static bool s_bStart;
	static ref array<IEntity> s_aBlad = {};			// celldörrarnas blad
	static ref array<string> s_aNamn = {};
	static ref array<IEntity> s_aFunna = {};
	static IEntity s_Vanlig;						// en vanlig innerdörr
	static IEntity s_Gubbe;
	static ref array<IEntity> s_aInne = {};		// en gubbe i varje cell och en utanför: en flyttad gubbe byter plats först nästa bildruta
	static ref array<IEntity> s_aUte = {};
	static int s_iT0;
	static int s_iFas;
	static const ResourceName GUBBE = "@GUBBE@";
	static const ResourceName DORR = "@HUS@";

	static void Kolla(string vad, bool ok)
	{
		string r = "FEL";
		if (ok)
			r = "OK";
		Print("[SO] CT " + r + " " + vad);
	}

	static bool Samla(IEntity e)
	{
		s_aFunna.Insert(e);
		return true;
	}

	static void Leta(IEntity e, string namn)
	{
		IEntity c = e.GetChildren();
		while (c)
		{
			if (SO_CellLockComponent.Find(c))
			{
				s_aBlad.Insert(c);
				s_aNamn.Insert(namn);
			}
			else if (!s_Vanlig && DoorComponent.Cast(c.FindComponent(DoorComponent)) && Oppna(c) && !SCR_BaseContainerTools.GetPrefabResourceName(c.GetPrefabData().GetPrefab()).Contains("Windows"))
				s_Vanlig = c;
			Leta(c, namn);
			c = c.GetSibling();
		}
	}

	static BaseUserAction Atgard(IEntity blad, typename t)
	{
		ActionsManagerComponent am = ActionsManagerComponent.Cast(blad.FindComponent(ActionsManagerComponent));
		if (!am)
			return null;
		array<BaseUserAction> l = {};
		am.GetActionsList(l);
		foreach (BaseUserAction a : l)
		{
			if (a.Type() == t)
				return a;
		}
		return null;
	}

	// gubben ställs 0,8 m från handtaget, inne i cellen eller ute i korridoren, vänd mot dörren
	static void Plats(IEntity blad, bool inne, float avst, out vector m[4])
	{
		vector k[4], b[4];
		blad.GetParent().GetWorldTransform(k);
		blad.GetWorldTransform(b);
		vector ut = k[2];
		if (!inne)
			ut = -k[2];
		vector h = Vector(1.1778, 0, 0).Multiply4(b);
		Math3D.DirectionAndUpMatrix(-ut, "0 1 0", m);
		m[3] = h + ut * avst;
		m[3][1] = k[3][1] + 0.02;
	}

	static void Stall(IEntity blad, IEntity vem, bool inne)
	{
		vector m[4];
		Plats(blad, inne, 0.8, m);
		BaseGameEntity g = BaseGameEntity.Cast(vem);
		if (g)
			g.Teleport(m);
		else
			vem.SetWorldTransform(m);
		vem.Update();
	}

	static IEntity Ny(ResourceName res, vector m[4])
	{
		EntitySpawnParams p = new EntitySpawnParams();
		p.TransformMode = ETransformMode.WORLD;
		p.Transform = m;
		return GetGame().SpawnEntityPrefab(Resource.Load(res), GetGame().GetWorld(), p);
	}

	static float Lage(IEntity blad)
	{
		return Math.AbsFloat(DoorComponent.Cast(blad.FindComponent(DoorComponent)).GetNormalizedDoorState());
	}

	static ScriptedUserAction Oppna(IEntity blad)
	{
		return ScriptedUserAction.Cast(SCR_AIOpenDoor.FindDoorUserAction(blad));
	}

	// ---------------------------------------------------------------- Workbench: husen i testvärlden
	static void WbStart()
	{
		FileHandle f = FileIO.OpenFile("$profile:celltest.txt", FileMode.READ);
		string r;
		BaseWorld w = GetGame().GetWorld();
		while (f && !f.IsEOF())
		{
			r = "";
			f.ReadLine(r);
			array<string> v = {};
			r.Split(" ", v, true);
			if (v.Count() < 4)
				continue;
			float x = v[2].ToFloat();
			float z = v[3].ToFloat();
			s_aFunna.Clear();
			w.QueryEntitiesBySphere(Vector(x, w.GetSurfaceY(x, z), z), 4, Samla);
			int n = s_aBlad.Count();
			IEntity hus;
			foreach (IEntity e : s_aFunna)
			{
				if (!hus && SCR_DestructibleBuildingEntity.Cast(e) && vector.DistanceXZ(e.GetOrigin(), Vector(x, 0, z)) < 0.5)
					hus = e;
			}
			if (hus)
				Leta(hus, v[1]);
			Kolla(v[1] + " celldorrar med las: " + (s_aBlad.Count() - n).ToString(), s_aBlad.Count() - n == v[4].ToInt());
			for (int i = n; i < s_aBlad.Count(); i++)
			{
				// cellen ligger på +Z i husets egna koordinater, dörrväggen på z 2 (de fyra egna husen)
				vector m[4];
				s_aBlad[i].GetParent().GetWorldTransform(m);
				vector inne = hus.CoordToLocal(m[3] + m[2]);
				vector kant = hus.CoordToLocal(m[3]);
				Print("[SO] CT info " + v[1] + " karm " + kant.ToString() + " +Z-sidan " + inne.ToString());
				if (v.Count() > 5)
					Kolla(v[1] + " cellen pa karmens +Z", inne[2] > kant[2]);
			}
		}
		if (f)
			f.Close();
		Kolla("vanlig dorr hittad", s_Vanlig != null);
		if (s_aBlad.IsEmpty())
		{
			Klar();
			return;
		}
		foreach (IEntity bl : s_aBlad)
		{
			vector g[4];
			Plats(bl, true, 1.8, g);
			s_aInne.Insert(Ny(GUBBE, g));
			Plats(bl, false, 1.5, g);
			s_aUte.Insert(Ny(GUBBE, g));
		}
		s_Gubbe = s_aInne[0];
		Kolla("gubbe", s_Gubbe != null);
		GetGame().GetCallqueue().CallLater(Fas1, 1500, false);
	}

	static void Fas1()
	{
		foreach (int i, IEntity b : s_aBlad)
		{
			string n = s_aNamn[i] + " dorr " + i.ToString() + ": ";
			SO_CellLockComponent l = SO_CellLockComponent.Find(b);
			ScriptedUserAction las = ScriptedUserAction.Cast(Atgard(b, SO_CellLockAction));
			ScriptedUserAction dyrk = ScriptedUserAction.Cast(Atgard(b, SO_CellPickLockAction));
			ScriptedUserAction opp = Oppna(b);
			if (!las || !dyrk || !opp)
			{
				Kolla(n + "alla tre atgarderna finns", false);
				continue;
			}
			Kolla(n + "olast och stangd fran borjan", !l.IsLocked() && l.IsClosed());
			Kolla(n + "inne, olast: oppna ja, las nej, dyrka nej", opp.CanBePerformed(s_aInne[i]) && !las.CanBeShown(s_aInne[i]) && !dyrk.CanBeShown(s_aInne[i]));
			las.PerformAction(b, s_aInne[i]);
			Kolla(n + "kan inte lasas inifran", !l.IsLocked());
			Kolla(n + "ute, olast: las ja, dyrka nej", las.CanBePerformed(s_aUte[i]) && las.CanBeShown(s_aUte[i]) && !dyrk.CanBeShown(s_aUte[i]));
			las.PerformAction(b, s_aUte[i]);
			Kolla(n + "last utifran", l.IsLocked());
			Kolla(n + "ute, last: oppna nej, las upp ja, dyrka nej", !opp.CanBePerformed(s_aUte[i]) && !opp.CanBeShown(s_aUte[i]) && las.CanBePerformed(s_aUte[i]) && !dyrk.CanBePerformed(s_aUte[i]));
			dyrk.PerformAction(b, s_aUte[i]);
			Kolla(n + "kan inte dyrkas utifran", l.IsLocked());
			Kolla(n + "inne, last: oppna nej, las upp nej, dyrka ja", !opp.CanBePerformed(s_aInne[i]) && !las.CanBeShown(s_aInne[i]) && dyrk.CanBePerformed(s_aInne[i]) && dyrk.CanBeShown(s_aInne[i]));
			Kolla(n + "dyrkningen tar " + dyrk.GetActionDuration().ToString() + " s", dyrk.GetActionDuration() == 20);
			opp.PerformAction(b, s_aInne[i]);
		}
		if (s_Vanlig)
			Oppna(s_Vanlig).PerformAction(s_Vanlig, s_Gubbe);
		GetGame().GetCallqueue().CallLater(Fas2, 4000, false);
	}

	static void Fas2()
	{
		if (s_Vanlig)
			Kolla("vanlig dorr gar upp, lage " + Lage(s_Vanlig).ToString(), Lage(s_Vanlig) > 0.9);
		foreach (int i, IEntity b : s_aBlad)
		{
			string n = s_aNamn[i] + " dorr " + i.ToString() + ": ";
			Kolla(n + "last dorr haller, lage " + Lage(b).ToString(), Lage(b) < 0.02);
			ScriptedUserAction dyrk = ScriptedUserAction.Cast(Atgard(b, SO_CellPickLockAction));
			if (!dyrk)
				continue;
			dyrk.PerformAction(b, s_aInne[i]);
			Kolla(n + "uppdyrkad", !SO_CellLockComponent.Find(b).IsLocked());
			Oppna(b).PerformAction(b, s_aInne[i]);
		}
		GetGame().GetCallqueue().CallLater(Fas3, 4000, false);
	}

	static void Fas3()
	{
		foreach (int i, IEntity b : s_aBlad)
		{
			string n = s_aNamn[i] + " dorr " + i.ToString() + ": ";
			Kolla(n + "uppdyrkad dorr gar upp, lage " + Lage(b).ToString(), Lage(b) > 0.9);
			ScriptedUserAction las = ScriptedUserAction.Cast(Atgard(b, SO_CellLockAction));
			Kolla(n + "oppen dorr kan inte lasas", las && !las.CanBePerformed(s_aUte[i]));
			Oppna(b).PerformAction(b, s_aUte[i]);
		}
		GetGame().GetCallqueue().CallLater(Fas4, 4000, false);
	}

	// ---- som spelare: ta över gubben inne i en låst cell och håll in åtgärdsknappen
	static void Fas4()
	{
		SO_CellLockComponent.Find(s_aBlad[0]).SetLocked(true);
		Stall(s_aBlad[0], s_Gubbe, true);
		SCR_PlayerController pc = SCR_PlayerController.Cast(GetGame().GetPlayerController());
		pc.SetPossessedEntity(s_Gubbe);
		SCR_EditorManagerEntity ed = SCR_EditorManagerEntity.GetInstance();
		if (ed)
			ed.Close(true, false);
		GetGame().GetCallqueue().CallLater(HallStart, 5000, false);
	}

	static SCR_InteractionHandlerComponent Hanterare()
	{
		return SCR_InteractionHandlerComponent.Cast(GetGame().GetPlayerController().FindComponent(SCR_InteractionHandlerComponent));
	}

	static void HallStart()
	{
		ChimeraCharacter c = ChimeraCharacter.Cast(GetGame().GetPlayerController().GetControlledEntity());
		Kolla("styr gubben", c != null);
		if (!c)
		{
			Klar();
			return;
		}
		c.GetCharacterController().SetStanceChange(2);
		GetGame().GetCallqueue().CallLater(HallTryck, 2500, false);
	}

	static void HallTryck()
	{
		BaseUserAction a = Hanterare().GetSelectedAction();
		string n = "ingen";
		if (a)
			n = a.GetActionName();
		Kolla("spelaren ser atgarden: " + n, SO_CellPickLockAction.Cast(a) != null);
		Print("[SO] CT shot dyrka_fore");
		s_iT0 = System.GetTickCount();
		Hanterare().ActionPerform(1, EActionTrigger.DOWN);
		GetGame().GetCallqueue().CallLater(HallMitt, 8000, false);
		GetGame().GetCallqueue().CallLater(HallVakt, 200, true);
	}

	static void HallMitt()
	{
		Kolla("fortfarande last efter 8 s", SO_CellLockComponent.Find(s_aBlad[0]).IsLocked());
		Print("[SO] CT shot dyrka_mitt");
	}

	static void HallVakt()
	{
		int ms = System.GetTickCount() - s_iT0;
		bool last = SO_CellLockComponent.Find(s_aBlad[0]).IsLocked();
		if (last && ms < 30000)
			return;
		GetGame().GetCallqueue().Remove(HallVakt);
		Hanterare().ActionPerform(0, EActionTrigger.UP);
		Kolla("spelaren dyrkade upp med inhallen knapp efter " + (ms / 1000).ToString() + " s", !last);
		GetGame().GetCallqueue().CallLater(HallOppna, 1500, false);
	}

	static void HallOppna()
	{
		BaseUserAction a = Hanterare().GetSelectedAction();
		Kolla("sedan syns Oppna", SCR_DoorUserAction.Cast(a) != null);
		Hanterare().ActionPerform(1, EActionTrigger.DOWN);
		GetGame().GetCallqueue().CallLater(HallBacka, 700, false);
		GetGame().GetCallqueue().CallLater(HallSlut, 6000, false);
	}

	// dörren går inåt mot den som öppnar inifrån: spelaren tar ett steg tillbaka, annars tar bladet emot
	static void HallBacka()
	{
		Hanterare().ActionPerform(0, EActionTrigger.UP);
		vector m[4];
		Plats(s_aBlad[0], true, 1.9, m);
		BaseGameEntity.Cast(GetGame().GetPlayerController().GetControlledEntity()).Teleport(m);
	}

	static void HallSlut()
	{
		Hanterare().ActionPerform(0, EActionTrigger.UP);
		Kolla("spelaren oppnade dorren, lage " + Lage(s_aBlad[0]).ToString(), Lage(s_aBlad[0]) > 0.9);
		Print("[SO] CT shot dyrka_oppen");
		GetGame().GetCallqueue().CallLater(Klar, 2000, false);
	}

	static void Klar()
	{
		Print("[SO] CT done");
	}

	// ---------------------------------------------------------------- server och klient var för sig
	static string Sida()
	{
		if (Replication.IsServer())
			return "SERVER";
		return "KLIENT";
	}

	// dörr 0 och 1 ligger i kartan, dörr 2 sätts ut av servern i spelet
	static void MpHitta()
	{
		s_aFunna.Clear();
		s_aBlad.Clear();
		vector p = "@PLATS@";
		p[1] = GetGame().GetWorld().GetSurfaceY(p[0], p[2]);
		GetGame().GetWorld().QueryEntitiesBySphere(p, 12, Samla);
		array<IEntity> l = {null, null, null};
		array<IEntity> alla = {};
		foreach (IEntity e : s_aFunna)
		{
			alla.Insert(e);
			IEntity c = e.GetChildren();
			while (c)
			{
				alla.Insert(c);
				if (c.GetChildren())
					alla.Insert(c.GetChildren());
				c = c.GetSibling();
			}
		}
		foreach (IEntity b : alla)
		{
			if (!SO_CellLockComponent.Find(b))
				continue;
			if (!b.GetParent())
				Print("[SO] CT " + Sida() + " FEL: dorr utan karm");
			int nr = Math.Round((b.GetOrigin()[0] + 0.65 - p[0]) / 4);
			if (nr >= 0 && nr < 3)
				l[nr] = b;
		}
		foreach (IEntity b2 : l)
			s_aBlad.Insert(b2);
	}

	static void MpRapport()
	{
		MpHitta();
		string r = "[SO] CT " + Sida();
		foreach (int i, IEntity b : s_aBlad)
		{
			r += " d" + i.ToString() + "=";
			if (!b)
				r += "saknas";
			else
			{
				r += "last" + SO_CellLockComponent.Find(b).IsLocked().ToString();
				r += "/lage" + Lage(b).ToString(-1, 1);
				if (Sida() == "KLIENT" && GetGame().GetPlayerController() && GetGame().GetPlayerController().GetControlledEntity())
					r += "/inne" + SO_CellLockComponent.Find(b).IsInsideCell(GetGame().GetPlayerController().GetControlledEntity()).ToString();
			}
		}
		Print(r);
	}

	static IEntity s_Hus;

	static void Trad(IEntity e, int djup)
	{
		string n = "-";
		if (e.GetPrefabData())
			n = SCR_BaseContainerTools.GetPrefabResourceName(e.GetPrefabData().GetPrefab());
		Print("[SO] CT trad " + djup.ToString() + " " + e.ClassName() + " " + n + " " + e.GetOrigin().ToString() + " las " + (SO_CellLockComponent.Find(e) != null).ToString());
		IEntity c = e.GetChildren();
		while (c && djup < 4)
		{
			Trad(c, djup + 1);
			c = c.GetSibling();
		}
	}

	static void MpServer()
	{
		vector p = "@PLATS@";
		vector m[4];
		Math3D.MatrixIdentity4(m);
		m[3] = p + "8 0 0";
		m[3][1] = GetGame().GetWorld().GetSurfaceY(m[3][0], m[3][2]);
		IEntity hus = Ny(DORR, m);
		s_Hus = hus;
		if (hus)
			Print("[SO] CT SERVER satte ut hus " + hus.GetOrigin().ToString() + " vill " + m[3].ToString() + " barn " + (hus.GetChildren() != null).ToString());
		else
			Print("[SO] CT SERVER FEL: huset kunde inte sattas ut");
		Trad(hus, 0);
		MpHitta();
		// ändras innan klienten finns: en sen spelare ska få rätt läge
		if (s_aBlad[0])
			SO_CellLockComponent.Find(s_aBlad[0]).SetLocked(true);
		if (s_aBlad[2])
			SO_CellLockComponent.Find(s_aBlad[2]).SetLocked(true);
		GetGame().GetCallqueue().CallLater(MpVantaSpelare, 1000, true);
	}

	static void MpVantaSpelare()
	{
		array<int> sp = {};
		GetGame().GetPlayerManager().GetPlayers(sp);
		// provservern är själv ett spel med en egen spelare: vänta på klientens
		int klient = -1;
		foreach (int id : sp)
		{
			PlayerController lokal = GetGame().GetPlayerController();
			if (!lokal || lokal.GetPlayerId() != id)
				klient = id;
		}
		if (klient < 0)
			return;
		s_iFas++;
		MpHitta();
		if (s_iFas == 15)
		{
			// i spel: dörr 1 låses medan klienten är inne
			SO_CellLockComponent.Find(s_aBlad[1]).SetLocked(true);
			Print("[SO] CT SERVER laste d1");
			vector m[4];
			s_aBlad[0].GetParent().GetWorldTransform(m);
			s_Gubbe = Ny(GUBBE, m);
			Stall(s_aBlad[0], s_Gubbe, true);
		}
		// huset som sattes ut under spelet: låstes innan klienten kom och låses upp när klienten hunnit se det låst
		if (s_iFas == 34 && s_aBlad[2])
		{
			SO_CellLockComponent.Find(s_aBlad[2]).SetLocked(false);
			Print("[SO] CT SERVER laste upp d2");
		}
		if (s_iFas == 18)
		{
			SCR_PlayerController pc = SCR_PlayerController.Cast(GetGame().GetPlayerManager().GetPlayerController(klient));
			pc.SetInitialMainEntity(s_Gubbe);
			SCR_EditorManagerCore core = SCR_EditorManagerCore.Cast(SCR_EditorManagerCore.GetInstance(SCR_EditorManagerCore));
			if (core && core.GetEditorManager(klient))
				core.GetEditorManager(klient).Close(true, false);
			Print("[SO] CT SERVER gav spelaren gubben");
		}
		if (s_iFas == 19)
			Stall(s_aBlad[0], s_Gubbe, true);
	}

	// klienten: när den styr en gubbe håller den in knappen, precis som en spelare
	static void MpKlient()
	{
		PlayerController pc = GetGame().GetPlayerController();
		if (!pc || !ChimeraCharacter.Cast(pc.GetControlledEntity()))
			return;
		s_iFas++;
		if (s_iFas == 3)
			ChimeraCharacter.Cast(pc.GetControlledEntity()).GetCharacterController().SetStanceChange(2);
		if (s_iFas < 7 || !Hanterare())
			return;
		if (s_iFas == 7)
		{
			BaseUserAction a = Hanterare().GetSelectedAction();
			string n = "ingen";
			if (a)
				n = a.GetActionName();
			Print("[SO] CT KLIENT ser " + n);
			Hanterare().ActionPerform(1, EActionTrigger.DOWN);
			Print("[SO] CT KLIENT haller knappen");
		}
		if (s_iFas == 32)
		{
			Hanterare().ActionPerform(0, EActionTrigger.UP);
			Print("[SO] CT KLIENT slapper");
		}
		if (s_iFas == 34)
			Hanterare().ActionPerform(1, EActionTrigger.DOWN);
		if (s_iFas == 40)
		{
			Hanterare().ActionPerform(0, EActionTrigger.UP);
			Print("[SO] CT done");
		}
	}

	static void Starta()
	{
		if (s_bStart)
			return;
		s_bStart = true;
		if (System.IsCLIParam("soCellMp"))
		{
			GetGame().GetCallqueue().CallLater(MpRapport, 3000, true);
			if (Replication.IsServer())
				GetGame().GetCallqueue().CallLater(MpServer, 5000, false);
			else
				GetGame().GetCallqueue().CallLater(MpKlient, 1000, true);
			Print("[SO] CT start " + Sida());
		}
		else if (FileIO.FileExists("$profile:celltest.txt"))
		{
			Print("[SO] CT start WB");
			GetGame().GetCallqueue().CallLater(WbStart, 20000, false);
		}
	}
}

modded class SCR_BaseGameMode
{
	override void EOnInit(IEntity owner)
	{
		super.EOnInit(owner);
		if (GetGame().InPlayMode())
			SO_CellTest.Starta();
	}
}
