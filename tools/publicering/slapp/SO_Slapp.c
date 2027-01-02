// Serverprov inför release: hela det nya innehållet och tidigare hus på en server med en klient i taget, två varv. Aldrig i modden.
class SO_Slapp
{
	static const ResourceName GUBBE = "{26A9756790131354}Prefabs/Characters/Factions/BLUFOR/US_Army/Character_US_Rifleman.et";
	static const ref array<string> OBJ = {@OBJ@};		// "namn resurs x z radie flyttas"
	static const ref array<string> GRUND = {@GRUND@};	// "namn resurs x z": grundfilerna, som kartor och skript använder direkt
	static ref array<IEntity> s_aEnt = {};
	static ref array<IEntity> s_aFunna = {};
	static ref array<IEntity> s_aFore = {};
	static ref map<int, int> s_mFas = new map<int, int>();
	static bool s_bStart;
	static int s_iFas, s_iSek, s_iNasta;
	static bool s_bBedd;

	static void Say(string s)
	{
		Print("[SO] SL " + s);
	}

	static string V(vector v)
	{
		return v[0].ToString(-1, 2) + " " + v[1].ToString(-1, 2) + " " + v[2].ToString(-1, 2);
	}

	static bool Samla(IEntity e)
	{
		s_aFunna.Insert(e);
		return true;
	}

	static array<string> Rad(int i)
	{
		array<string> v = {};
		OBJ[i].Split(" ", v, true);
		return v;
	}

	// fas 3 och framåt: de som flyttas står 9 m längre bort
	static vector Plats(int i, int fas)
	{
		array<string> v = Rad(i);
		vector p = Vector(v[2].ToFloat(), 0, v[3].ToFloat());
		if (fas >= 3 && v[5] == "1")
			p = p + "9 0 0";
		p[1] = GetGame().GetWorld().GetSurfaceY(p[0], p[2]);
		return p;
	}

	static void Alla(IEntity e, notnull array<IEntity> ut)
	{
		ut.Insert(e);
		for (IEntity c = e.GetChildren(); c; c = c.GetSibling())
			Alla(c, ut);
	}

	// en färdig plats (SCR_EditorLinkComponent): de flesta delarna blir egna föremål, några ligger kvar som platsens barn
	static bool Plan(int i)
	{
		return Rad(i)[5] == "2";
	}

	// kartans egna redigerbara föremål kan stå inom platsens radie. De hör inte till platsen: delarna i alla färdiga platser ligger under Nordic.
	static bool Egen(IEntity r)
	{
		return r.GetPrefabData() && r.GetPrefabData().GetPrefabName().Contains("/Nordic/");
	}

	static void Frammande(IEntity r, int fas)
	{
		string s = "utan grundfil";
		if (r.GetPrefabData())
			s = r.GetPrefabData().GetPrefabName();
		string sida = "KLIENT";
		if (Replication.IsServer())
			sida = "SERVER";
		Say("FRAMMANDE " + sida + " " + fas.ToString() + " " + V(r.GetOrigin()) + " " + r.ClassName() + " " + s);
	}

	static void Grupp(int i, int fas, notnull array<IEntity> ut)
	{
		vector p = Plats(i, fas);
		s_aFunna.Clear();
		GetGame().GetWorld().QueryEntitiesBySphere(p, Rad(i)[4].ToFloat(), Samla);
		foreach (IEntity e : s_aFunna)
		{
			IEntity r = e.GetRootParent();
			if (!r || ChimeraCharacter.Cast(r) || !r.FindComponent(SCR_EditableEntityComponent) || vector.DistanceXZ(r.GetOrigin(), p) > Rad(i)[4].ToFloat())
				continue;
			if (Plan(i) && !r.FindComponent(SCR_EditorLinkComponent) && !Egen(r))
			{
				if (ut.Find(r) < 0)
					Frammande(r, fas);
				continue;
			}
			if (!r.FindComponent(SCR_EditorLinkComponent))
			{
				if (ut.Find(r) < 0)
					ut.Insert(r);
				continue;
			}
			for (IEntity c = r.GetChildren(); c; c = c.GetSibling())
			{
				if (c.FindComponent(SCR_EditableEntityComponent) && ut.Find(c) < 0)
					ut.Insert(c);
			}
		}
	}

	static void TaBortPlatser()
	{
		foreach (int i, string s : OBJ)
		{
			if (!Plan(i))
				continue;
			array<IEntity> g = {};
			Grupp(i, 1, g);
			foreach (IEntity e : g)
			{
				SCR_EditableEntityComponent ed = SCR_EditableEntityComponent.GetEditableEntity(e);
				if (ed)
					ed.Delete(false, false);
			}
		}
	}

	static IEntity Hitta(int i, int fas)
	{
		array<string> v = Rad(i);
		if (Plan(i))
		{
			array<IEntity> g = {};
			Grupp(i, fas, g);
			if (g.Count() < v[6].ToInt())
				return null;
			return g[0];
		}
		vector p = Plats(i, fas);
		s_aFunna.Clear();
		GetGame().GetWorld().QueryEntitiesBySphere(p, v[4].ToFloat(), Samla);
		foreach (IEntity e : s_aFunna)
		{
			IEntity r = e.GetRootParent();
			if (!r || ChimeraCharacter.Cast(r) || !r.FindComponent(SCR_EditableEntityComponent) || vector.DistanceXZ(r.GetOrigin(), p) > 0.3)
				continue;
			return r;
		}
		return null;
	}

	// vilka delar ett hus består av, en rad per sort: förklarar skillnader mellan server och klient
	static void Delar(string sida, string namn, notnull array<IEntity> L)
	{
		map<string, int> m = new map<string, int>();
		foreach (IEntity x : L)
		{
			if (!x.GetVObject())
				continue;
			string s;
			if (x.GetPrefabData())
				s = x.GetPrefabData().GetPrefabName();
			s = FilePath.StripPath(s) + "/" + x.ClassName() + "/" + FilePath.StripPath(x.GetVObject().GetResourceName());
			s.Replace(" ", "_");
			m.Set(s, m.Get(s) + 1);
		}
		foreach (string k, int n : m)
			Say("DEL " + sida + " " + namn + " " + n.ToString() + " " + k);
	}

	// allt som står för sig självt på provytan. BAS = före utsättningen, KVAR = när allt är borttaget: skillnaden är delar som blev kvar
	static void Rester(string sort, string sida)
	{
		s_aFunna.Clear();
		GetGame().GetWorld().QueryEntitiesByAABB("1385 -50 2690", "@HORN@", Samla);
		int n;
		foreach (IEntity e : s_aFunna)
		{
			if (e.GetParent() || !e.GetVObject() || ChimeraCharacter.Cast(e) || e.ClassName() == "Tree")
				continue;
			string s;
			if (e.GetPrefabData())
				s = e.GetPrefabData().GetPrefabName();
			if (s.IsEmpty())
				s = e.GetVObject().GetResourceName();
			s = FilePath.StripPath(s);
			s.Replace(" ", "_");
			vector p = e.GetOrigin();
			Say(sort + " " + sida + " " + p[0].ToString(-1, 1) + " " + p[2].ToString(-1, 1) + " " + s);
			n++;
		}
		Say(sort + "KLAR " + sida + " " + n.ToString());
	}

	static void Bild(string sida, int fas)
	{
		if (fas == 40)
		{
			Rester("KVAR", sida);
			return;
		}
		foreach (int i, string s : OBJ)
		{
			array<string> v = Rad(i);
			IEntity e = Hitta(i, fas);
			if (!e)
			{
				int kvar;
				if (Plan(i))
				{
					array<IEntity> gk = {};
					Grupp(i, fas, gk);
					kvar = gk.Count();
				}
				if (kvar > 0)
					Say("BILD " + sida + " " + fas.ToString() + " " + v[0] + " delar " + kvar.ToString() + " av " + v[6] + " OFULLSTANDIG");
				else
					Say("BILD " + sida + " " + fas.ToString() + " " + v[0] + " saknas");
				continue;
			}
			array<IEntity> L = {};
			if (Plan(i))
			{
				array<IEntity> g = {};
				Grupp(i, fas, g);
				foreach (IEntity x0 : g)
					Alla(x0, L);
			}
			else
				Alla(e, L);
			if (fas == 1 && L.Count() > 3 && !Plan(i))
				Delar(sida, v[0], L);
			int n, d;
			float lage;
			vector sum;
			foreach (IEntity x : L)
			{
				DoorComponent k = DoorComponent.Cast(x.FindComponent(DoorComponent));
				if (k)
				{
					d++;
					lage += k.GetControlValue();
				}
				if (!x.GetVObject())
					continue;
				n++;
				sum = sum + x.GetOrigin() - Plats(i, fas);
			}
			if (n > 0)
				sum = sum * (1.0 / n);
			Say("BILD " + sida + " " + fas.ToString() + " " + v[0] + " delar " + n.ToString() + " alla " + L.Count().ToString() + " dorrar " + d.ToString() + " lage " + lage.ToString(-1, 1) + " mitt " + V(sum));
		}
		Say("BILDKLAR " + sida + " " + fas.ToString());
	}

	// grundfilen utan Game Master: ett skript skapar den och tar bort den. Barn utan Hierarchy blir då kvar.
	static void SattGrund()
	{
		Rester("GBAS", "SERVER");
		s_aFore.Copy(s_aFunna);
		foreach (string s : GRUND)
		{
			array<string> v = {};
			s.Split(" ", v, true);
			EntitySpawnParams ep = new EntitySpawnParams();
			ep.TransformMode = ETransformMode.WORLD;
			Math3D.MatrixIdentity4(ep.Transform);
			vector p = Vector(v[2].ToFloat(), 0, v[3].ToFloat());
			p[1] = GetGame().GetWorld().GetSurfaceY(p[0], p[2]);
			ep.Transform[3] = p;
			IEntity e = GetGame().SpawnEntityPrefab(Resource.Load(v[1]), GetGame().GetWorld(), ep);
			if (e)
				s_aEnt.Insert(e);
			else
				Say("FEL grundfil inte utsatt " + v[0]);
		}
		Say("GRUND utsatta " + s_aEnt.Count().ToString());
	}

	static void TaBortGrund()
	{
		foreach (IEntity e : s_aEnt)
		{
			if (e)
				SCR_EntityHelper.DeleteEntityAndChildren(e);
		}
		s_aEnt.Clear();
	}

	static void KvarGrund()
	{
		Rester("GKVAR", "SERVER");
		s_aFunna.Clear();
		// de lösa delarna får inte stå kvar i resten av provet
		GetGame().GetWorld().QueryEntitiesByAABB("1385 -50 2690", "@HORN@", Samla);
		foreach (IEntity e : s_aFunna)
		{
			if (e && !e.GetParent() && s_aFore.Find(e) < 0 && !ChimeraCharacter.Cast(e))
				SCR_EntityHelper.DeleteEntityAndChildren(e);
		}
	}

	static void Satt()
	{
		Rester("BAS", "SERVER");
		foreach (int i, string s : OBJ)
		{
			array<string> v = Rad(i);
			vector t[4];
			Math3D.MatrixIdentity4(t);
			t[3] = Plats(i, 1);
			SCR_EditableEntityComponent ed = SCR_PlacingEditorComponent.SpawnEntityResource(v[1], t);
			if (ed)
				s_aEnt.Insert(ed.GetOwner());
			else if (Plan(i))
				s_aEnt.Insert(null);
			else
			{
				s_aEnt.Insert(null);
				Say("FEL inte utsatt " + v[0]);
			}
		}
	}

	// samma väg som när Game Master drar ett objekt som redan står
	static void Flytta(IEntity e, vector p, string namn)
	{
		SCR_EditableEntityComponent ed = SCR_EditableEntityComponent.GetEditableEntity(e);
		if (!ed)
		{
			Say("FEL flytta " + namn);
			return;
		}
		set<SCR_EditableEntityComponent> alla = new set<SCR_EditableEntityComponent>();
		alla.Insert(ed);
		EntitySpawnParams sp = new EntitySpawnParams();
		sp.TransformMode = ETransformMode.WORLD;
		e.GetWorldTransform(sp.Transform);
		ResourceName inget;
		SCR_RefPreviewEntity re = SCR_RefPreviewEntity.Cast(SCR_RefPreviewEntity.SpawnPreviewFromEditableEntities(alla, "SCR_RefPreviewEntity", GetGame().GetWorld(), sp, inget, EPreviewEntityFlag.IGNORE_PREFAB | EPreviewEntityFlag.ONLY_EDITABLE));
		if (!re)
		{
			Say("FEL flytta, ingen forhandsvisning " + namn);
			return;
		}
		vector t[4];
		Math3D.AnglesToMatrix(Vector(e.GetYawPitchRoll()[0], 0, 0), t);
		t[3] = p;
		re.ApplyReference(SCR_EditorPreviewParams.CreateParams(t, verticalMode: EEditorTransformVertical.TERRAIN));
		delete re;
	}

	static void Riv(IEntity e, string namn)
	{
		SCR_DamageManagerComponent c;
		if (e)
			c = SCR_DamageManagerComponent.Cast(e.FindComponent(SCR_DamageManagerComponent));
		if (!c || !c.GetDefaultHitZone())
			return;
		HitZone hz = c.GetDefaultHitZone();
		vector hp[3];
		hp[0] = e.GetOrigin();
		SCR_DamageContext ctx = new SCR_DamageContext(EDamageType.TRUE, hz.GetMaxHealth() * 3, hp, null, hz, Instigator.CreateInstigator(null), null, -1, -1);
		ctx.hitEntity = e;
		c.HandleDamage(ctx);
		Say("RIV " + namn);
	}

	// 1 = står när klienten ansluter, 2 = dörrar öppnas, 3 = flytt, 4 = nya exemplar medan spelaren är med, 5 = rivning, 6 = allt tas bort
	static void Gor(int fas)
	{
		Say("FAS " + fas.ToString());
		if (fas == 6)
			TaBortPlatser();
		if (fas == 4)
		{
			foreach (IEntity e4 : s_aEnt)
			{
				SCR_EditableEntityComponent ed4;
				if (e4)
					ed4 = SCR_EditableEntityComponent.GetEditableEntity(e4);
				if (ed4)
					ed4.Delete(false, false);
			}
			TaBortPlatser();
			s_aEnt.Clear();
			GetGame().GetCallqueue().CallLater(Kvar, 6000, false);
			GetGame().GetCallqueue().CallLater(Satt4, 8000, false);
			return;
		}
		foreach (int i, IEntity e : s_aEnt)
		{
			if (!e)
				continue;
			array<string> v = Rad(i);
			if (fas == 2)
			{
				array<IEntity> L = {};
				Alla(e, L);
				foreach (IEntity x : L)
				{
					DoorComponent k = DoorComponent.Cast(x.FindComponent(DoorComponent));
					if (k)
						k.SetControlValue(1, RplId.Invalid());
				}
			}
			else if (fas == 3 && v[5] == "1")
				Flytta(e, Plats(i, 3), v[0]);
			else if (fas == 5)
				Riv(e, v[0]);
			else if (fas == 6)
			{
				SCR_EditableEntityComponent ed = SCR_EditableEntityComponent.GetEditableEntity(e);
				if (ed)
					ed.Delete(false, false);
			}
		}
	}

	static void Kvar()
	{
		Rester("KVAR", "SERVER");
		array<int> sp = {};
		GetGame().GetPlayerManager().GetPlayers(sp);
		foreach (int id : sp)
		{
			SCR_PlayerController pc = SCR_PlayerController.Cast(GetGame().GetPlayerManager().GetPlayerController(id));
			if (pc)
				pc.SO_SlBild(40);
		}
	}

	// samma platser som efter flytten, så att bilden jämförs på samma sätt
	static void Satt4()
	{
		foreach (int i, string s : OBJ)
		{
			vector t[4];
			Math3D.MatrixIdentity4(t);
			t[3] = Plats(i, 4);
			SCR_EditableEntityComponent ed = SCR_PlacingEditorComponent.SpawnEntityResource(Rad(i)[1], t);
			if (ed)
				s_aEnt.Insert(ed.GetOwner());
			else
				s_aEnt.Insert(null);
		}
	}

	static void Server()
	{
		array<int> sp = {};
		GetGame().GetPlayerManager().GetPlayers(sp);
		int klara;
		foreach (int id : sp)
		{
			if (s_mFas.Get(id) == 3)
				klara++;
			if (s_mFas.Get(id) != 1)
				continue;
			s_mFas.Set(id, 2);
			vector p = "@GUBBPLATS@";
			p[1] = GetGame().GetWorld().GetSurfaceY(p[0], p[2]) + 0.1;
			p[0] = p[0] + id;
			EntitySpawnParams ep = new EntitySpawnParams();
			ep.TransformMode = ETransformMode.WORLD;
			Math3D.MatrixIdentity4(ep.Transform);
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
		if (klara < 1)		// en spelare per varv, aldrig två spelfönster samtidigt
			return;
		s_iSek++;
		int inne = s_iSek - (s_iFas - 1) * 30;		// 30 s per fas
		if (s_iFas == 0 || inne == 30)
		{
			if (s_iFas == 0)
				s_iSek = 0;
			s_iFas++;
			if (s_iFas == 7)
			{
				Say("SERVER ALLT KLART");
				return;
			}
			if (s_iFas > 1 && s_iFas < 7)
				Gor(s_iFas);
		}
		else if (inne == 22 && s_iFas < 7)
		{
			Bild("SERVER", s_iFas);
			foreach (int id2 : sp)
			{
				SCR_PlayerController pc2 = SCR_PlayerController.Cast(GetGame().GetPlayerManager().GetPlayerController(id2));
				if (pc2)
					pc2.SO_SlBild(s_iFas);
			}
		}
	}

	static void Klient()
	{
		SCR_PlayerController pc = SCR_PlayerController.Cast(GetGame().GetPlayerController());
		if (!pc || pc.GetPlayerId() < 1 || s_bBedd)
			return;
		s_iSek++;
		if (!ChimeraCharacter.Cast(pc.GetControlledEntity()))
		{
			if (s_iSek > 6 && s_iSek % 5 == 0)
				pc.SO_SlRedo(1);
			return;
		}
		int n;
		foreach (int i, string s : OBJ)
		{
			if (Hitta(i, 1))
				n++;
		}
		if (n != s_iFas)		// laddar fortfarande
		{
			s_iFas = n;
			s_iNasta = 0;
			Say("KLIENT laddar " + n.ToString() + " av " + OBJ.Count().ToString());
			return;
		}
		s_iNasta++;
		if (s_iNasta < 10 || (n < OBJ.Count() && s_iNasta < 60))
			return;
		s_bBedd = true;
		Say("KLIENT redo " + n.ToString() + " av " + OBJ.Count().ToString());
		pc.SO_SlRedo(3);
	}

	static void Starta()
	{
		if (s_bStart || !System.IsCLIParam("soSlapp"))
			return;
		s_bStart = true;
		if (Replication.IsServer())
		{
			GetGame().GetCallqueue().CallLater(SattGrund, 4000, false);
			GetGame().GetCallqueue().CallLater(TaBortGrund, 10000, false);
			GetGame().GetCallqueue().CallLater(KvarGrund, 14000, false);
			GetGame().GetCallqueue().CallLater(Satt, 18000, false);
			GetGame().GetCallqueue().CallLater(Server, 1000, true);
		}
		else
			GetGame().GetCallqueue().CallLater(Klient, 1000, true);
		Say("start server " + Replication.IsServer().ToString());
	}
}

modded class SCR_PlayerController
{
	void SO_SlRedo(int n)
	{
		Rpc(SO_RpcSlRedo, n);
	}

	[RplRpc(RplChannel.Reliable, RplRcver.Server)]
	protected void SO_RpcSlRedo(int n)
	{
		if (SO_Slapp.s_mFas.Get(GetPlayerId()) < n)
			SO_Slapp.s_mFas.Set(GetPlayerId(), n);
	}

	void SO_SlBild(int fas)
	{
		Rpc(SO_RpcSlBild, fas);
	}

	[RplRpc(RplChannel.Reliable, RplRcver.Owner)]
	protected void SO_RpcSlBild(int fas)
	{
		SO_Slapp.Bild("KLIENT" + GetPlayerId().ToString(), fas);
	}
}

modded class SCR_BaseGameMode
{
	override void EOnInit(IEntity owner)
	{
		super.EOnInit(owner);
		if (GetGame().InPlayMode())
			SO_Slapp.Starta();
	}
}

// Spelets eget fel, inte moddens: valkomstskarmen oppnar kartan innan spelaren har en figur, platstexten tas da bort,
// och tio sekunder senare skriver SCR_MapLocator till den om provet hunnit dela ut en figur. Skyddet finns bara i provtillagget.
modded class SCR_MapLocator
{
	override protected void CalculateClosestLocation()
	{
		if (m_wUIHintText && m_wUIHintText2)
			super.CalculateClosestLocation();
	}
}
