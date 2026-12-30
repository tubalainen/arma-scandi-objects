// Tankningsprov med server och klient. tankprov.py lägger filen i ett tillfälligt addon, aldrig i modden.
// Servern mäter varje pump för sig: stationens eget besked (IsValid), bränslet i fordonet och i pumpen före och efter spelets egen tankåtgärd.
// Klienten ställer sig vid tanklocket och håller in åtgärden på samma väg som spelets knapp (SCR_InteractionHandlerComponent).
// Riggar: "namn läge resurs x z vridning klientbilar". Läge K = ligger i kartan, S = sätts ut vridet, R = sätts ut rakt och vrids som i Game Master, L = sluttning som skriptet letar upp.
class SO_TankRigg
{
	string namn, lage, klient;
	ResourceName res;
	vector p;
	float yaw;
	IEntity rot;
	ref array<IEntity> pumpar = {};
	IEntity gubbe, bil;
	int steg, nasta;
	bool klar;
}

class SO_Tank
{
	static const ResourceName GUBBE = "{26A9756790131354}Prefabs/Characters/Factions/BLUFOR/US_Army/Character_US_Rifleman.et";
	static const ref array<ResourceName> BILAR = {"{F649585ABB3706C4}Prefabs/Vehicles/Wheeled/M151A2/M151A2.et", "{4597626AF36C0858}Prefabs/Vehicles/Wheeled/Ural4320/Ural4320.et"};
	static const ref array<string> RIGGAR = {@RIGGAR@};
	static ref array<ref SO_TankRigg> s_aR = {};
	static ref array<IEntity> s_aFunna = {};
	static ref array<IEntity> s_aBilar = {};
	static ref map<int, int> s_mFas = new map<int, int>();
	static bool s_bStart, s_bServerKlar, s_bHall;
	static int s_iBil = -1, s_iSteg, s_iNasta, s_iForra, s_iRigg;

	static string V(vector v)
	{
		return v[0].ToString(-1, 2) + " " + v[1].ToString(-1, 2) + " " + v[2].ToString(-1, 2);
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

	static float Tecken(float f)
	{
		if (f < 0)
			return -1;
		return 1;
	}

	static float Mark(float x, float z)
	{
		return GetGame().GetWorld().GetSurfaceY(x, z);
	}

	static bool Samla(IEntity e)
	{
		s_aFunna.Insert(e);
		return true;
	}

	static void Pumpar(IEntity e, array<IEntity> ut)
	{
		if (SCR_FuelSupportStationComponent.Cast(e.FindComponent(SCR_FuelSupportStationComponent)))
			ut.Insert(e);
		IEntity c = e.GetChildren();
		while (c)
		{
			Pumpar(c, ut);
			c = c.GetSibling();
		}
	}

	static float Bransle(IEntity e)
	{
		SCR_FuelManagerComponent f;
		if (e)
			f = SCR_FuelManagerComponent.Cast(e.FindComponent(SCR_FuelManagerComponent));
		if (!f)
			return -1;
		array<BaseFuelNode> n = {};
		f.GetFuelNodesList(n);
		float s;
		foreach (BaseFuelNode b : n)
			s += b.GetFuel();
		return s;
	}

	static void Tom(IEntity e)
	{
		array<BaseFuelNode> n = {};
		SCR_FuelManagerComponent.Cast(e.FindComponent(SCR_FuelManagerComponent)).GetFuelNodesList(n);
		foreach (BaseFuelNode b : n)
			b.SetFuel(b.GetMaxFuel() * 0.2);
	}

	static SCR_RefuelAtSupportStationAction Atgard(IEntity bil)
	{
		array<BaseUserAction> l = {};
		ActionsManagerComponent a = ActionsManagerComponent.Cast(bil.FindComponent(ActionsManagerComponent));
		if (a)
			a.GetActionsList(l);
		foreach (BaseUserAction u : l)
		{
			SCR_RefuelAtSupportStationAction r = SCR_RefuelAtSupportStationAction.Cast(u);
			if (r)
				return r;
		}
		return null;
	}

	// tanklockets plats i världen
	static vector Lock(IEntity bil)
	{
		array<BaseFuelNode> n = {};
		SCR_FuelManagerComponent.Cast(bil.FindComponent(SCR_FuelManagerComponent)).GetFuelNodesList(n);
		PointInfo pi = n[0].GetFuelCapPointInfo();
		if (!pi)
			return bil.GetOrigin();
		vector m[4];
		pi.GetWorldTransform(m);
		return m[3];
	}

	// ------------------------------------------------------------ servern
	// första lediga sluttningen, 7 till 16 procent, utan fasta föremål inom fritt meter
	static vector Sluttning(float fritt)
	{
		for (int x = 600; x < 2600; x += 25)
		{
			for (int z = 1200; z < 3000; z += 25)
			{
				float y = Mark(x, z);
				if (y < 8)
					continue;
				float gx = (Mark(x + 12, z) - Mark(x - 12, z)) / 24;
				float gz = (Mark(x, z + 12) - Mark(x, z - 12)) / 24;
				float g = Math.Sqrt(gx * gx + gz * gz);
				if (g < 0.07 || g > 0.16 || Math.AbsFloat((Mark(x + 12, z) + Mark(x - 12, z)) * 0.5 - y) > 0.3 || Math.AbsFloat((Mark(x, z + 12) + Mark(x, z - 12)) * 0.5 - y) > 0.3)
					continue;
				s_aFunna.Clear();
				GetGame().GetWorld().QueryEntitiesBySphere(Vector(x, y, z), fritt, Samla);
				int fasta = 0;
				foreach (IEntity e : s_aFunna)
				{
					if (e.GetPhysics() && !GenericTerrainEntity.Cast(e))
						fasta++;
				}
				if (fasta > 0)
					continue;
				Print("[SO] TK sluttning " + (g * 100).ToString(-1, 1) + " procent " + V(Vector(x, y, z)));
				return Vector(x, y, z);
			}
		}
		return vector.Zero;
	}

	static void SattUt()
	{
		foreach (string t : RIGGAR)
		{
			array<string> v = {};
			t.Split(" ", v, true);
			SO_TankRigg r = new SO_TankRigg();
			r.namn = v[0];
			r.lage = v[1];
			r.res = v[2];
			r.yaw = v[5].ToFloat();
			r.klient = v[6];
			r.p = Vector(v[3].ToFloat(), 0, v[4].ToFloat());
			r.p[1] = Mark(r.p[0], r.p[2]);
			if (r.lage == "L")
			{
				float fritt = 12;
				if (r.namn.Contains("mack"))
					fritt = 26;
				r.p = Sluttning(fritt);
			}
			if (r.lage == "K")
				r.rot = GetGame().GetWorld().FindEntityByName("SO_K_" + r.namn);
			else if (r.lage == "R")
				r.rot = Ny(r.res, r.p, 0);
			else if (r.p != vector.Zero)
				r.rot = Ny(r.res, r.p, r.yaw);
			if (r.lage == "R" && r.rot)
			{
				SCR_EditableEntityComponent ed = SCR_EditableEntityComponent.GetEditableEntity(r.rot);
				vector m[4];
				Math3D.AnglesToMatrix(Vector(r.yaw, 0, 0), m);
				m[3] = r.p;
				if (ed)
					ed.SetTransform(m, true);
				Print("[SO] TK vred som i GM " + (ed != null).ToString());
			}
			if (r.rot)
			{
				Pumpar(r.rot, r.pumpar);
				r.gubbe = Ny(GUBBE, r.p + "0 0.2 -3", 0);
			}
			else
				r.klar = true;
			s_aR.Insert(r);
			r.nasta = System.GetTickCount() + 4000;
			Print("[SO] TK rigg " + r.namn + " " + (r.rot != null).ToString() + " pumpar " + r.pumpar.Count().ToString() + " " + V(r.p));
		}
		Print("[SO] TK chef " + (SCR_SupportStationManagerComponent.GetInstance() != null).ToString());
	}

	// bilens plats vid pumpen: 2,2 m åt sidan, bort från grannpumpen, längs körfältet
	static vector Plats(SO_TankRigg r, int i, out float yaw)
	{
		IEntity p = r.pumpar[i];
		vector m[4];
		p.GetWorldTransform(m);
		float s = 1;
		foreach (IEntity q : r.pumpar)
		{
			vector w[4];
			q.GetWorldTransform(w);
			if (q != p && vector.Distance(w[3], m[3]) < 3)
				s = -Tecken(vector.Dot(w[3] - m[3], m[0]));
		}
		yaw = m[2].ToYaw();
		vector ut = m[3] + m[0] * 2.4 * s;
		ut[1] = Math.Max(Mark(ut[0], ut[2]), m[3][1]) + 0.25;
		return ut;
	}

	static string Svep(IEntity pump, IEntity bil)
	{
		SCR_FuelSupportStationComponent st = SCR_FuelSupportStationComponent.Cast(pump.FindComponent(SCR_FuelSupportStationComponent));
		vector m[4], o = bil.GetOrigin();
		pump.GetWorldTransform(m);
		string ut;
		for (int k = 0; k < 4; k++)
		{
			vector d = m[2];
			if (k == 1)
				d = -m[2];
			if (k == 2)
				d = m[0];
			if (k == 3)
				d = -m[0];
			float langst = -1;
			for (float a = 0; a < 20; a += 0.25)
			{
				vector n = m[3] + d * a;
				n[1] = o[1];
				bil.SetOrigin(n);
				if (st.IsInRange(bil, n))
					langst = a;
			}
			ut += " " + langst.ToString(-1, 2);
		}
		bil.SetOrigin(o);
		return ut;
	}

	static void Mat(SO_TankRigg r, int i, int typ)
	{
		IEntity bil = r.bil;
		SCR_RefuelAtSupportStationAction a;
		if (bil)
			a = Atgard(bil);
		string huvud = "[SO] TM " + r.namn + " " + i.ToString() + " " + typ.ToString();
		if (!a || !r.gubbe)
		{
			Print(huvud + " SAKNAR bil/atgard/figur");
			return;
		}
		SCR_FuelSupportStationComponent st = SCR_FuelSupportStationComponent.Cast(r.pumpar[i].FindComponent(SCR_FuelSupportStationComponent));
		vector m[4];
		r.pumpar[i].GetWorldTransform(m);
		Tom(bil);
		string giltig;
		foreach (IEntity p : r.pumpar)
		{
			SCR_FuelSupportStationComponent s = SCR_FuelSupportStationComponent.Cast(p.FindComponent(SCR_FuelSupportStationComponent));
			ESupportStationReasonInvalid orsak = 0;
			int kostnad;
			bool ok = s.IsValid(bil, r.gubbe, a, a.GetWorldPositionAction(), orsak, kostnad);
			if (ok)
				giltig += " ja";
			else
				giltig += " nej:" + typename.EnumToString(ESupportStationReasonInvalid, orsak);
		}
		float bil0 = Bransle(bil);
		array<float> p0 = {};
		foreach (IEntity p1 : r.pumpar)
			p0.Insert(Bransle(p1));
		bool visas = a.CanBeShown(r.gubbe);
		for (int n = 0; n < 5; n++)
			a.PerformAction(bil, r.gubbe);
		string gav;
		foreach (int j, IEntity p2 : r.pumpar)
			gav += " " + (p0[j] - Bransle(p2)).ToString(-1, 2);
		float fart = -1;
		if (bil.GetPhysics())
			fart = bil.GetPhysics().GetVelocity().Length();
		Print(huvud + " | lagesfel " + vector.Distance(st.GetPosition(), m[3]).ToString(-1, 2) + " avst " + vector.Distance(bil.GetOrigin(), m[3]).ToString(-1, 2) + " fart " + fart.ToString(-1, 2) + " visas " + visas.ToString() + " | giltig" + giltig + " | bil " + bil0.ToString(-1, 2) + " -> " + Bransle(bil).ToString(-1, 2) + " | pump gav" + gav + " | svep" + Svep(r.pumpar[i], bil));
	}

	static void Server()
	{
		int nu = System.GetTickCount();
		bool alla = !s_aR.IsEmpty();
		foreach (SO_TankRigg r : s_aR)
		{
			if (r.klar)
				continue;
			alla = false;
			if (nu < r.nasta)
				continue;
			int nr = r.steg / 2;
			int i = nr / 2;
			int typ = nr - i * 2;
			if (i >= r.pumpar.Count())
			{
				r.klar = true;
				continue;
			}
			if (r.steg == nr * 2)
			{
				float yaw;
				vector p = Plats(r, i, yaw);
				r.bil = Ny(BILAR[typ], p, yaw);
				r.nasta = nu + 5000;
			}
			else
			{
				Mat(r, i, typ);
				SCR_EntityHelper.DeleteEntityAndChildren(r.bil);
				r.bil = null;
				r.nasta = nu + 1000;
			}
			r.steg++;
		}
		if (alla && !s_bServerKlar)
		{
			s_bServerKlar = true;
			foreach (SO_TankRigg k : s_aR)
			{
				array<string> l = {};
				k.klient.Split(",", l, true);
				foreach (string t : l)
				{
					int kp = t.ToInt();
					if (t == "-" || kp >= k.pumpar.Count())
						continue;
					float kyaw;
					vector kplats = Plats(k, kp, kyaw);
					Ny(BILAR[0], kplats, kyaw);
				}
			}
			Print("[SO] TK server klar");
		}
		if (!s_bServerKlar)
			return;
		array<int> sp = {};
		GetGame().GetPlayerManager().GetPlayers(sp);
		foreach (int id : sp)
		{
			int f = s_mFas.Get(id) + 1;
			s_mFas.Set(id, f);
			if (f != 40)
				continue;
			IEntity g = Ny(GUBBE, s_aR[0].p + "0 0.2 -6", 0);
			SCR_PlayerController pc = SCR_PlayerController.Cast(GetGame().GetPlayerManager().GetPlayerController(id));
			if (pc && g)
				pc.SetInitialMainEntity(g);
			SCR_EditorManagerCore core = SCR_EditorManagerCore.Cast(SCR_EditorManagerCore.GetInstance(SCR_EditorManagerCore));
			if (core && core.GetEditorManager(id))
				core.GetEditorManager(id).Close(true, false);
			Print("[SO] TK gav spelare " + id.ToString() + " en figur " + (g != null).ToString());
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

	// ------------------------------------------------------------ klienten
	static IEntity Narmast(vector p, float langst)
	{
		s_aFunna.Clear();
		GetGame().GetWorld().QueryEntitiesBySphere(p, langst, Samla);
		IEntity bast;
		float b = langst;
		foreach (IEntity e : s_aFunna)
		{
			float d = vector.DistanceXZ(e.GetOrigin(), p);
			if (Vehicle.Cast(e) && d < b)
			{
				b = d;
				bast = e;
			}
		}
		return bast;
	}

	static void Klient()
	{
		int nu = System.GetTickCount();
		SCR_PlayerController pc = SCR_PlayerController.Cast(GetGame().GetPlayerController());
		if (!pc)
			return;
		ChimeraCharacter c = ChimeraCharacter.Cast(pc.GetControlledEntity());
		if (!c || s_iBil >= pc.m_aSOBilar.Count() && s_iBil >= 0)
			return;
		if (s_bHall && s_aBilar.Count() > 0 && s_aBilar[0])
		{
			SCR_RefuelAtSupportStationAction h = Atgard(s_aBilar[0]);
			if (h && h.CanBeShown(c) && h.CanBePerformed(c))
				c.DoPerformContinuousObjectAction(h, (nu - s_iForra) * 0.001);
		}
		s_iForra = nu;
		if (nu < s_iNasta)
			return;
		if (s_iBil == -1)
		{
			if (s_iSteg == 0)
			{
				pc.SO_Lista();
				s_iSteg = 1;
				s_iNasta = nu + 6000;
				return;
			}
			if (pc.m_aSOBilar.IsEmpty())
				return;
			s_iBil = 0;
			s_iSteg = 0;
		}
		string namn = pc.m_aSONamn[s_iBil];
		vector p = pc.m_aSOBilar[s_iBil];
		switch (s_iSteg)
		{
			case 0:
				pc.SO_Stall(s_iBil);
				s_iNasta = nu + 3500;
				break;
			case 1:
				s_aBilar.Clear();
				s_aBilar.Insert(Narmast(p, 4));
				if (!s_aBilar[0] || !Atgard(s_aBilar[0]))
				{
					Print("[SO] TC KLIENT " + namn + " ser ingen bil");
					s_iSteg = 3;
					break;
				}
				SCR_RefuelAtSupportStationAction a = Atgard(s_aBilar[0]);
				bool v = a.CanBeShown(c);
				bool k = a.CanBePerformed(c);
				Print("[SO] TC KLIENT " + namn + " fore " + Bransle(s_aBilar[0]).ToString(-1, 2) + " visas " + v.ToString() + " kan " + k.ToString() + " orsak '" + a.GetCannotPerformReason() + "' till lock " + vector.Distance(c.GetOrigin(), Lock(s_aBilar[0])).ToString(-1, 2));
				pc.SO_Logg(s_iBil, "fore");
				c.DoStartObjectAction(a);
				s_bHall = true;
				s_iNasta = nu + 4000;
				break;
			case 2:
				s_bHall = false;
				if (s_aBilar[0])
					c.DoCancelObjectAction(Atgard(s_aBilar[0]));
				s_iNasta = nu + 1500;
				break;
			case 3:
				Print("[SO] TC KLIENT " + namn + " efter " + Bransle(s_aBilar[0]).ToString(-1, 2));
				pc.SO_Logg(s_iBil, "efter");
				s_iNasta = nu + 500;
				break;
		}
		s_iSteg++;
		if (s_iSteg > 3)
		{
			s_iSteg = 0;
			s_iBil++;
			if (s_iBil >= pc.m_aSOBilar.Count())
				Print("[SO] TC KLIENT klar");
		}
	}

	static void Starta()
	{
		if (s_bStart || !System.IsCLIParam("soTank"))
			return;
		s_bStart = true;
		if (Replication.IsServer())
		{
			GetGame().GetCallqueue().CallLater(SattUt, 4000, false);
			GetGame().GetCallqueue().CallLater(Server, 250, true);
		}
		else
			GetGame().GetCallqueue().CallLater(Klient, 0, true);
		Print("[SO] TK start server " + Replication.IsServer().ToString());
	}
}

modded class SCR_PlayerController
{
	ref array<vector> m_aSOBilar = {};
	ref array<string> m_aSONamn = {};

	void SO_Lista()
	{
		Rpc(SO_RpcLista);
	}

	void SO_Stall(int i)
	{
		Rpc(SO_RpcStall, m_aSOBilar[i]);
	}

	void SO_Logg(int i, string nar)
	{
		Rpc(SO_RpcLogg, m_aSOBilar[i], m_aSONamn[i], nar);
	}

	[RplRpc(RplChannel.Reliable, RplRcver.Server)]
	protected void SO_RpcLista()
	{
		foreach (SO_TankRigg k : SO_Tank.s_aR)
		{
			array<string> l = {};
			k.klient.Split(",", l, true);
			foreach (string t : l)
			{
				if (t == "-" || t.ToInt() >= k.pumpar.Count())
					continue;
				float yaw;
				vector p = SO_Tank.Plats(k, t.ToInt(), yaw);
				IEntity b = SO_Tank.Narmast(p, 4);
				if (b)
					Rpc(SO_RpcBil, b.GetOrigin(), k.namn + "/" + t);
				else
					Print("[SO] TC SERVER bil saknas " + k.namn + "/" + t);
			}
		}
	}

	[RplRpc(RplChannel.Reliable, RplRcver.Owner)]
	protected void SO_RpcBil(vector p, string namn)
	{
		m_aSOBilar.Insert(p);
		m_aSONamn.Insert(namn);
	}

	// figuren ställs 0,8 m utanför tanklocket med blicken mot det
	[RplRpc(RplChannel.Reliable, RplRcver.Server)]
	protected void SO_RpcStall(vector p)
	{
		IEntity b = SO_Tank.Narmast(p, 4);
		if (!b)
			return;
		SO_Tank.Tom(b);
		vector l = SO_Tank.Lock(b), m[4];
		b.GetWorldTransform(m);
		vector ut = m[0] * SO_Tank.Tecken(vector.Dot(l - m[3], m[0]));
		vector s = l + ut * 0.8;
		s[1] = m[3][1] + 0.1;
		SO_Tank.Flytta(GetControlledEntity(), s, -ut);
		Rpc(SO_RpcHit, s, -ut);
	}

	[RplRpc(RplChannel.Reliable, RplRcver.Owner)]
	protected void SO_RpcHit(vector s, vector d)
	{
		SO_Tank.Flytta(GetControlledEntity(), s, d);
	}

	[RplRpc(RplChannel.Reliable, RplRcver.Server)]
	protected void SO_RpcLogg(vector p, string namn, string nar)
	{
		Print("[SO] TC SERVER " + GetPlayerId().ToString() + " " + namn + " " + nar + " " + SO_Tank.Bransle(SO_Tank.Narmast(p, 4)).ToString(-1, 2));
	}
}

modded class SCR_BaseGameMode
{
	override void EOnInit(IEntity owner)
	{
		super.EOnInit(owner);
		if (GetGame().InPlayMode())
			SO_Tank.Starta();
	}
}
