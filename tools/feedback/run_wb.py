r"""Workbench-provet för ärende 53 (könamn nordic-feedback). Importen skriver i den här grenens egen mod\, provet ligger i ett tillfälligt addon.

    python tools\feedback\run_wb.py torr <steg>            bygger provaddonet och planen (ingen Workbench)
    python tools\feedback\run_wb.py slot import,ute,...     väntar på turen och kör stegen under ett lås
Stegens objekt och kameror ligger i prov.py. import tar .tmp/fb/imp.json = [fbx, tif] relativt grenen."""
import json, os, re, shutil, subprocess, sys, threading, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE), str(ROOT / "tools/miljo"), str(ROOT / "tools/nyahus")]
import run_miljo as K  # noqa: E402
import mp, prov  # noqa: E402,E401
MOD, skriv, TMP = K.MOD, K.skriv, ROOT / ".tmp/fb/spel"
K.TMP, K.SRC = TMP, TMP / "addons/SO_MiljoProv"; K.SESSION = K.M.SESSION = os.environ.get("KONAMN", "nordic-feedback")
K.GUID, K.VARLD, K.PACKAD = "5A07E57A11D1F530", "5A07E57A11D1F531", MOD.parent
K.KIT = K.M.KIT = next(p for p in (r / "workbench-api-baseline/tools" for r in ROOT.parents) if (p / "import_asset.py").exists())      # arbetskopian ligger olika djupt
K.VISA = r"\[SO\] MI (?!shot)|SCRIPT +\(E\)|Hierarchy cannot|RplCreationError|\(E\).*SO_"
DELAD = next(p for p in ROOT.parents if (p / "mod/SkandinaviskaObjekt/Worlds/SO_Test_GM.ent").exists()) / "mod/SkandinaviskaObjekt/Worlds/SO_Test_GM.ent"
KULA = r"""
	// en riktig kula (5,56 mm som i M16): hur långt den kom förbi målet och med vilken fart. Stannar den tas den bort av spelet
	static IEntity s_Kula;
	static vector s_vKa, s_vKb, s_vKd;
	static string s_sKula;
	static float s_fKlangst, s_fKfart, s_fKfore;
	static int s_iKn;

	static void Skjut(IEntity hus, string vad, vector ka, vector kb)
	{
		s_vKa = hus.CoordToParent(ka);
		s_vKb = hus.CoordToParent(kb);
		s_vKd = (s_vKb - s_vKa).Normalized();
		s_sKula = vad;
		s_fKlangst = -99;
		s_fKfart = 0;
		s_iKn = 0;
		vector km[4];
		vector kupp = "0 1 0";
		if (Math.AbsFloat(s_vKd[1]) > 0.95)
			kupp = "1 0 0";
		Math3D.DirectionAndUpMatrix(s_vKd, kupp, km);
		km[3] = s_vKa;
		EntitySpawnParams ksp = new EntitySpawnParams();
		ksp.TransformMode = ETransformMode.WORLD;
		ksp.Transform = km;
		s_Kula = GetGame().SpawnEntityPrefab(Resource.Load("{9CE4CC890A2A574F}Prefabs/Weapons/Ammo/Ammo_556x45_Ball_M193.et"), GetGame().GetWorld(), ksp);
		ProjectileMoveComponent kmv;
		if (s_Kula)
			kmv = ProjectileMoveComponent.Cast(s_Kula.FindComponent(ProjectileMoveComponent));
		if (!kmv)
		{
			Say("FEL ingen kula");
			return;
		}
		kmv.Launch(s_vKd, vector.Zero, 1, s_Kula, null, null, null, null);
		GetGame().GetCallqueue().CallLater(Kulkoll, 1, true);
	}

	static void Kulkoll()
	{
		s_iKn++;
		if (s_Kula)
		{
			float kl = vector.Dot(s_Kula.GetOrigin() - s_vKb, s_vKd);
			if (kl > s_fKlangst)
				s_fKlangst = kl;
			ProjectileMoveComponent kmv = ProjectileMoveComponent.Cast(s_Kula.FindComponent(ProjectileMoveComponent));
			if (kmv && kl > 0)
				s_fKfart = kmv.GetVelocity().Length();
		}
		if (s_Kula && s_iKn < 40 && s_fKlangst < 60)
			return;
		GetGame().GetCallqueue().Remove(Kulkoll);
		string ku = "STOPPAD";
		if (s_fKlangst > 0.3)
			ku = "IGENOM";
		Say("SKJUT " + s_sKula + " " + ku + " langst forbi " + s_fKlangst.ToString(-1, 2) + " m fart " + s_fKfart.ToString(-1, 0) + " bilder " + s_iKn.ToString());
		if (s_Kula)
			SCR_EntityHelper.DeleteEntityAndChildren(s_Kula);
	}

	// en figur utan AI går rakt från a mot b; loggar väg och höjd
	static ref array<IEntity> s_aFolk = {};
	static ref array<vector> s_aFmal = {};
	static ref array<string> s_aFnamn = {};
	static ref array<float> s_aFtid = {};
	static ref array<string> s_aFspar = {};

	static void Folk(IEntity hus, string vad, vector fa, vector fb)
	{
		EntitySpawnParams fsp = new EntitySpawnParams();
		fsp.TransformMode = ETransformMode.WORLD;
		vector fm[4];
		vector fva = hus.CoordToParent(fa);
		vector fvb = hus.CoordToParent(fb);
		vector fd = fvb - fva;
		fd[1] = 0;
		Math3D.DirectionAndUpMatrix(fd.Normalized(), "0 1 0", fm);
		fm[3] = fva;
		fsp.Transform = fm;
		IEntity fe = GetGame().SpawnEntityPrefab(Resource.Load("{26A9756790131354}Prefabs/Characters/Factions/BLUFOR/US_Army/Character_US_Rifleman.et"), GetGame().GetWorld(), fsp);
		if (!fe)
		{
			Say("FEL ingen figur");
			return;
		}
		if (s_aFolk.IsEmpty())
			GetGame().GetCallqueue().CallLater(FolkSteg, 1, true);
		s_aFolk.Insert(fe);
		s_aFmal.Insert(fvb);
		s_aFnamn.Insert(vad);
		s_aFtid.Insert(0);
		s_aFspar.Insert("");
	}

	// vad står i vägen för en figur som inte kom fram: närmaste föremål på tre höjder, och andra figurer inom 1,5 m
	static void Hinder(IEntity hf, vector hd, string hn)
	{
		for (int hi = 0; hi < 3; hi++)
		{
			TraceSphere ht = new TraceSphere();
			ht.Radius = 0.25;
			ht.Start = hf.GetOrigin() + Vector(0, 0.35 + 0.55 * hi, 0);
			ht.End = ht.Start + hd;
			ht.Flags = TraceFlags.ENTS;
			ht.LayerMask = EPhysicsLayerPresets.Character;
			ht.Exclude = hf;
			float hs = GetGame().GetWorld().TraceMove(ht, null);
			string hv = "-";
			if (hs < 1 && ht.TraceEnt && ht.TraceEnt.GetVObject())
				hv = FilePath.StripPath(ht.TraceEnt.GetVObject().GetResourceName());
			Say("HINDER " + hn + " hojd " + (0.35 + 0.55 * hi).ToString(-1, 2) + " efter " + hs.ToString(-1, 2) + " m: " + hv);
		}
		// kontakten runt kroppen: kort svep åt åtta håll med figurens egen bredd, och strålar nära golvet
		for (int kr = 0; kr < 8; kr++)
		{
			vector kd = Vector(Math.Sin(kr * 0.7853982), 0, Math.Cos(kr * 0.7853982));
			for (int kh = 0; kh < 6; kh++)
			{
				float ky = 0.04 + 0.06 * kh;
				if (kh > 2)
					ky = 0.45 + 0.5 * (kh - 3);
				TraceSphere kt = new TraceSphere();
				kt.Radius = 0.03;
				kt.Start = hf.GetOrigin() + Vector(0, ky, 0);
				kt.End = kt.Start + kd * 0.5;
				kt.Flags = TraceFlags.ENTS;
				kt.LayerMask = EPhysicsLayerPresets.Character;
				kt.Exclude = hf;
				float ks = GetGame().GetWorld().TraceMove(kt, null);
				if (ks < 1 && kt.TraceEnt)
				{
					string kn = "-";
					if (kt.TraceEnt.GetVObject())
						kn = FilePath.StripPath(kt.TraceEnt.GetVObject().GetResourceName());
					vector kl = kt.TraceEnt.GetRootParent().CoordToLocal(vector.Lerp(kt.Start, kt.End, ks));
					Say("KONTAKT " + hn + " hall " + (kr * 45).ToString() + " hojd " + ky.ToString(-1, 2) + " avstand " + (ks * 0.5).ToString(-1, 3) + " vid " + kl.ToString(false) + " " + kn + " del " + kt.ColliderName);
				}
			}
		}
		foreach (IEntity ha : s_aFolk)
		{
			if (ha && ha != hf)
				Say("HINDER " + hn + " annan figur " + vector.Distance(ha.GetOrigin(), hf.GetOrigin()).ToString(-1, 2) + " m bort");
		}
	}

	static void Slitkoll(IEntity hus, bool bort)
	{
		array<IEntity> L = {};
		Alla(hus, L);
		int antal, fysik;
		foreach (IEntity x : L)
		{
			if (!x || !x.GetVObject() || !x.GetVObject().GetResourceName().Contains("Dorrslit"))
				continue;
			antal++;
			if (x.GetPhysics())
				fysik++;
			if (bort)
				SCR_EntityHelper.DeleteEntityAndChildren(x);
		}
		Say("SLITKOLL antal " + antal.ToString() + " med kollision " + fysik.ToString() + " borttagna " + bort.ToString());
	}

	static void FolkSteg()
	{
		for (int fi = s_aFolk.Count() - 1; fi >= 0; fi--)
		{
			ChimeraCharacter fc = ChimeraCharacter.Cast(s_aFolk[fi]);
			s_aFtid[fi] = s_aFtid[fi] + GetGame().GetWorld().GetTimeSlice();
			float ftk = s_aFtid[fi];
			if (!fc || ftk < 1.5)
				continue;
			vector fo = fc.GetOrigin();
			vector fr = s_aFmal[fi] - fo;
			fr[1] = 0;
			float fl = fr.Length();
			CharacterControllerComponent fcc = fc.GetCharacterController();
			int fant = s_aFspar[fi].Length() / 6;
			if (ftk > 1.5 + fant * 0.4 && fant < 40)
				s_aFspar[fi] = s_aFspar[fi] + (fo[1] - s_aFmal[fi][1] + 10).ToString(5, 2) + " ";
			if (fl > 0.3 && ftk < 14)
			{
				fcc.SetHeadingAngle(Math.Atan2(fr[0], fr[2]), true);
				fcc.SetMovement(1, "0 0 1");
				continue;
			}
			fcc.SetMovement(0, "0 0 1");
			string fu = "FRAM";
			if (fl > 0.3)
			{
				fu = "FAST";
				Hinder(fc, fr.Normalized(), s_aFnamn[fi]);
			}
			Say("FOLK " + s_aFnamn[fi] + " " + fu + " kvar " + fl.ToString(-1, 2) + " m, stannade " + V(s_aEnt[0].CoordToLocal(fo)) + ", tid " + (ftk - 1.5).ToString(-1, 1) + " s, hojd-malhojd+10: " + s_aFspar[fi]);
			SCR_EntityHelper.DeleteEntityAndChildren(fc);
			s_aFolk.Remove(fi);
			s_aFmal.Remove(fi);
			s_aFnamn.Remove(fi);
			s_aFtid.Remove(fi);
			s_aFspar.Remove(fi);
		}
		if (s_aFolk.IsEmpty())
			GetGame().GetCallqueue().Remove(FolkSteg);
	}

	// allt en kula möter på vägen, med ytans material
	static void Kula(IEntity hus, vector sa, vector sb, string vad)
	{
		vector sd = (sb - sa).Normalized();
		string sr = "SKOTT " + vad;
		for (int sn = 0; sn < 8; sn++)
		{
			TraceParam kt = new TraceParam();
			kt.Start = sa;
			kt.End = sb;
			kt.Flags = TraceFlags.ENTS | TraceFlags.WORLD;
			kt.LayerMask = EPhysicsLayerPresets.Projectile;
			float sf = GetGame().GetWorld().TraceMove(kt, null);
			if (sf >= 1)
				break;
			sa = sa + (sb - sa) * sf + sd * 0.012;
			string sx = "-";
			if (kt.TraceEnt && kt.TraceEnt.GetVObject())
				sx = FilePath.StripPath(kt.TraceEnt.GetVObject().GetResourceName());
			string sm = "-";
			if (kt.SurfaceProps)
				sm = FilePath.StripPath(kt.SurfaceProps.GetResourceName());
			sr += " | " + V(hus.CoordToLocal(sa)) + " " + sx + " " + sm + " " + kt.ColliderName;
		}
		Say(sr);
	}

"""
EXTRA = r"""
		else if (v[1] == "krossa" && i >= 0 && s_aEnt[i])		// krossa <namn> <del av modellnamnet> <hur många>
		{
			array<IEntity> kl = {};
			Alla(s_aEnt[i], kl);
			int kn;
			foreach (IEntity kx : kl)
			{
				if (kn >= v[4].ToInt() || !kx.GetVObject() || !kx.GetVObject().GetResourceName().Contains(v[3]))
					continue;
				kn++;
				Riv(kx, v[3]);
			}
			Say("KROSSA " + v[2] + " " + v[3] + " traffade " + kn.ToString());
		}
		else if (v[1] == "kamdel" && i >= 0 && s_aEnt[i])		// kamdel <namn> <del av modellnamnet> x y z x y z, i delens egna koordinater
		{
			array<IEntity> dl = {};
			Alla(s_aEnt[i], dl);
			bool df;
			foreach (IEntity dx : dl)
			{
				if (df || !dx.GetVObject() || !dx.GetVObject().GetResourceName().Contains(v[3]))
					continue;
				df = true;
				Kam(dx.CoordToParent(Vec(v, 4)), dx.CoordToParent(Vec(v, 7)));
			}
			if (!df)
				Say("FEL ingen del " + v[3]);
		}
		else if (v[1] == "skottalla" && i >= 0 && s_aEnt[i])		// skottalla <namn> <del eller DORR>: en kula rakt genom mitten av varje sådan del, längs dess tunnaste led
		{
			array<IEntity> al = {};
			Alla(s_aEnt[i], al);
			foreach (IEntity ax : al)
			{
				if (!ax.GetVObject())
					continue;
				string an = ax.GetVObject().GetResourceName();
				if (v[3] == "DORR" && !DoorComponent.Cast(ax.FindComponent(DoorComponent)))
					continue;
				if (v[3] != "DORR" && !an.Contains(v[3]))
					continue;
				vector lo, hi;
				ax.GetBounds(lo, hi);
				vector storl = hi - lo;
				int led = 0;
				if (storl[1] < storl[led])
					led = 1;
				if (storl[2] < storl[led])
					led = 2;
				vector am = (lo + hi) * 0.5;
				if (v.Count() > 4)
					led = v[4].ToInt();
				vector ad = "0 0 0";
				ad[led] = storl[led] * 0.5 + 0.5;
				Kula(s_aEnt[i], ax.CoordToParent(am + ad), ax.CoordToParent(am - ad), v[2] + " " + FilePath.StripPath(an));
			}
		}
		else if (v[1] == "skjut" && i >= 0 && s_aEnt[i])		// skjut <namn> <vad> x y z x y z: en riktig kula, startar i första punkten och ska förbi den andra
			Skjut(s_aEnt[i], v[2] + " " + v[3], Vec(v, 4), Vec(v, 7));
		else if (v[1] == "slitkoll" && i >= 0 && s_aEnt[i])		// slitkoll <namn> <0|1>: har slitaget på dörrarna kollision? 1 tar bort slitaget
			Slitkoll(s_aEnt[i], v[3] == "1");
		else if (v[1] == "folk" && i >= 0 && s_aEnt[i])		// folk <namn> <vad> x y z x y z: en figur går från första till andra punkten
			Folk(s_aEnt[i], v[2] + " " + v[3], Vec(v, 4), Vec(v, 7));
		else if (v[1] == "skott" && i >= 0 && s_aEnt[i])		// skott <namn> <vad> x y z x y z
			Kula(s_aEnt[i], s_aEnt[i].CoordToParent(Vec(v, 4)), s_aEnt[i].CoordToParent(Vec(v, 7)), v[2] + " " + v[3]);
"""


def bygg(steg):
    shutil.rmtree(K.SRC, ignore_errors=True); K.gproj(True)
    ref = lambda r: re.search(r'Name "([^"]+)"', K.ren(MOD / (r + ".meta")))[1]
    E = {f.stem[2:]: f for f in (MOD / "PrefabsEditable").rglob("E_*.et")}; H = prov.STEG[steg]; obj = {}
    for r in H["plats"]:
        n = r.split()[1]
        if n.removeprefix("v_") in prov.SPELET: obj[n] = prov.SPELET[n.removeprefix("v_")]
        elif n in prov.VARIANT: obj[n] = variant(n)
        elif n in prov.AFFISCH: obj[n] = affisch(n)
        elif n.startswith("d_"): f = next((MOD / "Prefabs").rglob(n[2:] + ".et")); obj[n] = ref(f.relative_to(MOD).as_posix())
        else: obj[n] = ref(E["SO_" + n].relative_to(MOD).as_posix())
    li = lambda L: ", ".join(f'"{x}"' for x in L)
    c = (ROOT / "tools/forskola/SO_ForskProv.c").read_text(encoding="utf-8").replace("\r", "").replace("@OBJ@", li(f"{k} {v}" for k, v in obj.items())).replace("@PLATS@", li(H["plats"]))
    a = '\t\telse if (v[1] == "kvar" && i >= 0)\n'; assert c.count(a) == 1; c = c.replace(a, EXTRA.strip("\n") + "\n" + a); a = "\tstatic void Kollision()\n"; assert c.count(a) == 1; c = c.replace(a, KULA.lstrip("\n") + a); c = funktion("run_nyahus.py", "plan_plats")(c)
    if "skol" in steg:
        sys.path[:0] = [str(ROOT / "tools/skola")]; import gm_fil; g_ = gm_fil.gamla(); assert not g_, f"Game Master-filerna är gamla, kör tools/skola/gm_fil.py: {g_}"
    if "skol" in steg:                                                             # 54 m långt hus: marken ska vara plan under hela
        c = c.replace("for (int x = -12; x <= 12; x += 3)", "for (int x = -28; x <= 28; x += 4)").replace("QueryEntitiesBySphere(s_aPos[i], 5, Samla)", "QueryEntitiesBySphere(s_aPos[i], 30, Samla)")
    if steg == "bok":                                                              # förskolan är 31 m lång: plan mark under hela, och allt inom 20 m räknas efter rivningen
        c = c.replace("for (int x = -12; x <= 12; x += 3)", "for (int x = -20; x <= 20; x += 4)").replace("QueryEntitiesBySphere(s_aPos[i], 5, Samla)", "QueryEntitiesBySphere(s_aPos[i], 20, Samla)")
    if "skol" in steg:                                                             # slitaget är barn till dörrbladet: ligger det kvar på bladet i varje läge?
        a = '\t\t\tSay("DORR " + nar'; assert c.count(a) == 1; c = c.replace(a, DSLIT.lstrip("\n") + a)
    if steg in ("skoldorr", "skold1", "skold2", "skold3"): assert c.count("ftk < 14)") == 1; c = c.replace("ftk < 14)", "ftk < 9.5)")          # en figur som fastnat ska vara borta innan nästa når samma dörr
    if steg == "mpskola":
        import mp
        c = mp.gor(c); assert c.count("MpPlats(i), 17, Samla") == 2; c = c.replace("MpPlats(i), 17, Samla", "MpPlats(i), 34, Samla").replace("DistanceXZ(a, p) < 40", "DistanceXZ(a, p) < 80").replace("s_aMpPlats[0], p) > 90", "s_aMpPlats[0], p) > 140")
    if steg in ("mphus", "mpstora", "mpstad2") or steg.startswith("mpr"):
        import mp
        c = mp.gor(c); assert c.count("MpPlats(i), 17, Samla") == 2
        if steg == "mpstora" or steg.startswith("mpr"): c = c.replace("MpPlats(i), 17, Samla", "MpPlats(i), 22, Samla").replace("DistanceXZ(a, p) < 40", "DistanceXZ(a, p) < 50").replace("s_aMpPlats[0], p) > 90", "s_aMpPlats[0], p) > 110")
    skriv(K.SRC / "Scripts/Game/SO_ForskProv.c", mp_affisch(c) if steg == "mp" else c)
    gm = re.search(r'Parent "([^"]+)"', K.ren(DELAD))[1]
    k = "".join(f"  ENTResourceClass {p}{'' if p == 'PC' else ' : PC'} {{\n  }}\n" for p in ("PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS"))
    skriv(K.SRC / "Worlds/SO_Miljo.ent", f'SubScene {{\n Parent "{gm}"\n}}\n'); skriv(K.SRC / "Worlds/SO_Miljo.ent.meta", f'MetaFileClass {{\n Name "{{{K.VARLD}}}Worlds/SO_Miljo.ent"\n Configurations {{\n{k} }}\n}}\n'); skriv(K.SRC / "Worlds/SO_Miljo_Layers/default.layer", "")
    L = ["14000 ut", "1500 tid 14.5"] + H["plan"]; skriv(TMP / "plan.txt", "\n".join(L) + "\n"); print("provaddon", steg, len(L), "steg", round(sum(int(p.split()[0]) for p in L) / 1000), "s", flush=True)


def funktion(fil, namn):
    """En funktion ur ett annat provskript, utan att köra resten av det."""
    import ast
    k = ast.parse((ROOT / "tools/nyahus" / fil).read_text(encoding="utf-8")); f = next(x for x in k.body if isinstance(x, ast.FunctionDef) and x.name == namn); m = {"re": re}
    exec(compile(ast.Module([f], []), fil, "exec"), m); return m[namn]


def mp_affisch(c):
    """Klient 1 tittar dessutom på affischerna i mackens lager i själva spelet: vår (z -3,4), spelets egen (-4,95) och vår bild på spelets A0-modell (-2,75)."""
    import mp
    c = mp.gor(c)
    if "Bensinstation_Mackapar" not in prov.MP: return c
    a = '\t\telse if (s_iSteg == 2 && System.IsCLIParam("soRiv"))\n'; b = "\tstatic void Klient()\n"; assert c.count(a) == c.count(b) == 1; i = prov.MP.index("Bensinstation_Mackapar")
    c = c.replace(a, '\t\telse if (s_iSteg <= 7 && !System.IsCLIParam("soRiv"))\n\t\t{\n\t\t\tAffisch(s_iSteg);\n\t\t\ts_iNasta = nu + 5000;\n\t\t}\n' + a)
    return c.replace(b, """\tstatic CameraBase s_Kamera;

\tstatic void Affisch(int steg)
\t{
\t\tIEntity h = Hitta(@I@, MpPlats(@I@));
\t\tif (!h)
\t\t{
\t\t\tSay("AFFISCH macken finns inte");
\t\t\treturn;
\t\t}
\t\tif (!s_Kamera)
\t\t{
\t\t\tarray<ResourceName> R = {"@A@", "@B@"};
\t\t\tforeach (int i, ResourceName r : R)
\t\t\t{
\t\t\t\tEntitySpawnParams ap = new EntitySpawnParams();
\t\t\t\tap.TransformMode = ETransformMode.WORLD;
\t\t\t\tMath3D.AnglesToMatrix(Vector(h.GetYawPitchRoll()[0] + 270, 0, 0), ap.Transform);
\t\t\t\tap.Transform[3] = h.CoordToParent(Vector(7.19, 1.8, -4.95 + i * 2.2));
\t\t\t\tIEntity e = GetGame().SpawnEntityPrefab(Resource.Load(r), GetGame().GetWorld(), ap);
\t\t\t\tSay("AFFISCH jamforelse " + i.ToString() + " " + (e != null).ToString());
\t\t\t}
\t\t\tEntitySpawnParams kp = new EntitySpawnParams();
\t\t\tkp.TransformMode = ETransformMode.WORLD;
\t\t\ts_Kamera = CameraBase.Cast(GetGame().SpawnEntity(CameraBase, GetGame().GetWorld(), kp));
\t\t}
\t\tarray<vector> P = {"3.3 1.75 -3.8", "3.3 1.75 -3.8", "5.2 1.75 -3.8", "5.2 1.75 -3.8", "6.2 1.75 -3.8", "3.3 1.75 -3.8"};
\t\tvector a = h.CoordToParent(P[steg - 2]);
\t\tvector b = h.CoordToParent("7.19 1.75 -3.8");
\t\tvector m[4];
\t\tMath3D.DirectionAndUpMatrix((b - a).Normalized(), "0 1 0", m);
\t\tm[3] = a;
\t\ts_Kamera.SetWorldTransform(m);
\t\tGetGame().GetCameraManager().SetCamera(s_Kamera);
\t\tGetGame().GetCallqueue().CallLater(Say, 900, false, "shot affisch" + steg.ToString() + "_snabb");
\t\tGetGame().GetCallqueue().CallLater(Say, 4300, false, "shot affisch" + steg.ToString() + "_sen");
\t}

""".replace("@I@", str(i)).replace("@A@", prov.SPELET["Affisch_spel"]).replace("@B@", affisch("Affisch_A0")) + b)


def variant(n):
    """En kopia av ett objekt med andra LODFactors: d_<namn>_<värden med _>"""
    import hashlib
    bas, lod = prov.VARIANT[n]; f = next((MOD / "Prefabs").rglob(bas + ".et")); r = re.search(r'Name "([^"]+)"', K.ren(MOD / (f.relative_to(MOD).as_posix() + ".meta")))[1]; t = K.ren(f)
    mo = re.search(r'MeshObject "(\{\w+\})"', t)[1]; g = hashlib.sha256(n.encode()).hexdigest()[:16].upper(); rel = f"Prefabs/Prov/{n}.et"
    skriv(K.SRC / rel, f'{t.split(" ")[0]} : "{r}" {{\n ID "{re.search(chr(34) + "([0-9A-F]{16})" + chr(34), t)[1]}"\n components {{\n  MeshObject "{mo}" {{\n   LODFactors {{\n    {lod}\n   }}\n  }}\n }}\n}}\n')
    k = "".join(f"  EntityPrefabResourceClass {p}{'' if p == 'PC' else ' : PC'} {{\n  }}\n" for p in ("PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS")); skriv(K.SRC / (rel + ".meta"), f'MetaFileClass {{\n Name "{{{g}}}{rel}"\n Configurations {{\n{k} }}\n}}\n')
    return f"{{{g}}}{rel}"


def affisch(n):
    """En affisch med spelets A0-modell i skala 0,706: samma storlek som A1 men annan uppgift om texturtäthet i modellen."""
    import hashlib
    emat = prov.AFFISCH[n]; g = hashlib.sha256(n.encode()).hexdigest()[:16].upper(); rel = f"Prefabs/Prov/{n}.et"
    skriv(K.SRC / rel, f'GenericEntity : "{{D6C170EB16143178}}Prefabs/Props/Commercial/Posters/PosterSingle_A0.et" {{\n ID "F0DBA538AC2A0552"\n components {{\n  MeshObject "{{5872F0EB7FA40561}}" {{\n   Materials {{\n    MaterialAssignClass "{{CA64B3E8CCEB9108}}" {{\n     SourceMaterial "Poster_A0_mat"\n     AssignedMaterial "{emat}"\n    }}\n   }}\n  }}\n }}\n scale 0.706\n}}\n')
    k = "".join(f"  EntityPrefabResourceClass {p}{'' if p == 'PC' else ' : PC'} {{\n  }}\n" for p in ("PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS")); skriv(K.SRC / (rel + ".meta"), f'MetaFileClass {{\n Name "{{{g}}}{rel}"\n Configurations {{\n{k} }}\n}}\n')
    return f"{{{g}}}{rel}"


def importera():
    fbx, tif = json.loads((ROOT / ".tmp/fb/imp.json").read_text()); klar = lambda f: (ROOT / f).with_suffix(".xob" if f.endswith("fbx") else ".edds")
    nu = time.time()
    for f in fbx + tif: os.utime(ROOT / f, (nu + 20, nu + 20))                    # se HOW.txt: .xob får källans tid och ska ändå räknas som nybyggd
    a = [K.PY, str(K.KIT / "import_asset.py"), "--project", str(MOD)]
    for t in tif: a += ["--texture", str(ROOT / t)]
    for m in fbx: a += ["--model", str(ROOT / m)]
    with K.fonster.ensam(): r = subprocess.run(a + ["--work", str(TMP / "imp"), "--session", K.SESSION, "--timeout", "1500"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    skriv(TMP / "import.txt", r.stdout + "\n" + r.stderr); saknas = [f for f in fbx + tif if not klar(f).exists() or klar(f).stat().st_mtime < nu - 5]
    print(r.stdout.partition("PROBLEMS:")[2][-3000:] or r.stdout[-800:], r.stderr[-1200:], "import exit", r.returncode, "inte nybyggda", len(saknas), saknas[:12], flush=True)
    return not saknas


DSLIT = """
\t\t\tfor (IEntity sl = x.GetChildren(); sl; sl = sl.GetSibling())
\t\t\t{
\t\t\t\tif (!sl.GetVObject() || !sl.GetVObject().GetResourceName().Contains("Dorrslit"))
\t\t\t\t\tcontinue;
\t\t\t\tfloat av = vector.Distance(sl.CoordToParent("1.2 1 0"), x.CoordToParent("1.2 1 0"));
\t\t\t\tSay("DSLIT " + nar + " " + V(e.CoordToLocal(x.GetOrigin())) + " avvik " + av.ToString(-1, 4) + " lage " + d.GetControlValue().ToString(-1, 2) + " " + FilePath.StripPath(sl.GetVObject().GetResourceName()));
\t\t\t}
"""


def dorrslit(filer):
    """Slitaget på skolans dörrblad: 48 dörrar i varje hus, samma sort på samma dörr i alla loggar, högst 2 mm från bladets läge och uppmätt även på öppna dörrar."""
    ok, forst = True, None
    for f in filer:
        R = re.findall(r"MI DSLIT \S+ (?:(\S+) )?(-?[\d.]+) (-?[\d.]+) (-?[\d.]+) avvik (\S+) lage (\S+) ([^\s']+)", (TMP / f).read_text(encoding="utf-8", errors="replace")); D, L = {}, []
        for hus, x, y, z, av, lage, modell in R:
            L.append((float(av), float(lage))); p = [float(q) for q in (x, y, z)]
            if len(filer) > 1: D[next((k for k in D if k[0] == hus and max(abs(m - n) for m, n in zip(k[1], p)) < .03), (hus, tuple(p)))] = modell
        antal = {h: sum(k[0] == h for k in D) for h in sorted({k[0] for k in D})}; forst = forst or D
        lika = sum(any(k[0] == n[0] and v == m and max(abs(q - r) for q, r in zip(k[1], n[1])) < .03 for n, m in forst.items()) for k, v in D.items())
        bra = bool(L) and max(a for a, _ in L) <= .002 and any(abs(s) > .5 for _, s in L) and (len(filer) == 1 or (sorted(antal.values()) == [48, 48] and lika == len(forst) == 96)); ok &= bra
        print("DORRSLIT", f, "dörrar", antal, "samma sort som servern", lika if len(filer) > 1 else "-", "mätningar", len(L), "störst avvik", max((a for a, _ in L), default=None), "öppna", sum(abs(s) > .5 for _, s in L), "OK" if bra else "FEL", flush=True)
    return ok


def kor_mp(steg="mp"):
    assert steg in ("mp", "mphus", "mpstora", "mpstad2", "mpskola", "mpforskola") or steg.startswith("mpr"), steg + ": jämförelsen kopplas bara in för kända namn, döp steget till mpr<n>"
    import mp; bygg(steg); ok = mp.kor(K, TMP)
    return dorrslit(["mp_server.log", "mp_klient1.log", "mp_klient2.log"]) and ok if steg == "mpskola" else ok


def hel_kopia():
    """En gles utcheckning går att importera i, men provet kompilerar inte utan moddens skript. Källbilderna (.tif) får saknas."""
    r = subprocess.run(["git", "ls-files", "-v", "mod"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8").stdout.splitlines()
    fel = [x[2:] for x in r if x.startswith("S ") and not x.rstrip('"').endswith(".tif")] + subprocess.run(["git", "ls-files", "-d", "mod"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8").stdout.splitlines()
    if fel: raise SystemExit(f"arbetskopian {ROOT.name} saknar {len(fel)} av moddens filer, t.ex. {fel[0]}: checka ut hela mod först")


def spel(steg):
    bygg(steg); ok = K.spel(rensa=False); shutil.copyfile(TMP / "wb_park.log", TMP / f"{steg}.log"); return all([ok, dorrslit(["skola.log"]), rester("skola.log")]) if steg == "skola" else rester("skolforrad.log") and ok if steg == "skolforrad" else rester("bok.log", 3) and ok if steg == "bok" else ok


def rester(logg, hus=2):
    """Efter flytt och rivning får inget av huset stå kvar: varken våra modeller eller mössorna (spelets modell)."""
    rad = re.findall(r"MI WB kvar rivet (\S+) .*?: \d+ (.*)", (TMP / logg).read_text(encoding="utf-8", errors="replace"))
    fel = {n: k for n, r in rad if (k := [x for x in r.split() if x.startswith(("SO_", "Hat_")) and "Ruin" not in x])}
    print("RESTER efter flytt och rivning:", len(rad), "hus,", fel or "inget av våra kvar", "OK" if len(rad) == hus and not fel else "FEL", flush=True); return len(rad) == hus and not fel


def inne(steg):
    """Stegen när låset redan hålls, av den här processen eller en förälder. "<arbetskopia>:<steg>+<steg>" körs av samma skript i en annan arbetskopia, så att flera grenar provas i samma tur."""
    fel = 0
    for s in steg:
        if ":" in s: m, _, d = s.partition(":"); ok = subprocess.run([K.PY, str(ROOT.parent / m / "tools/feedback/run_wb.py"), "inne", d.replace("+", ",")], cwd=ROOT.parent / m).returncode == 0
        else: ok = importera() if s == "import" else subprocess.run([K.PY, str(ROOT / "tools/gm/spelbild.py"), "nu", K.SESSION], cwd=ROOT).returncode == 0 if s == "listbild" else kor_mp(s) if s.startswith("mp") else spel(s)
        print("STEG", s, "OK" if ok else "FEL", time.strftime("%H:%M:%S"), flush=True)
        fel |= not ok
        if not ok and s == "import": return 1
    return int(fel)


def slot(steg, minuter):
    K.vanta_tur("arende 53: import i egen kopia av modden + bilder och prov, skriver inte i delade mod", minuter); print("MIN TUR", time.strftime("%H:%M:%S"), flush=True)
    try:
        if "armareforger" in subprocess.run(["tasklist"], capture_output=True, text=True, errors="replace").stdout.lower():
            print("spelet eller Workbench kör redan, avbryter"); return 3
        with K.wb.WorkbenchLock(K.WBQ / "wb.lock", K.SESSION):
            return inne(steg)
    finally:
        q = K.WBQ / "queue.txt"; q.write_bytes(b"".join(r for r in q.read_bytes().splitlines(keepends=True) if r.split(b"|")[0].strip() != K.SESSION.encode())); print("WB KLAR", time.strftime("%H:%M:%S"), flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if sys.argv[1] in ("torr", "slot"): hel_kopia()
    if sys.argv[1] == "torr": [bygg(s) for s in sys.argv[2].split(",")]
    elif sys.argv[1] == "inne":
        if K.wb.WorkbenchLock(K.WBQ / "wb.lock", K.SESSION).holder()[1] not in K.wb.ancestor_pids(): raise SystemExit("körs bara inifrån en tur som håller låset")
        raise SystemExit(inne(sys.argv[2].split(",")))
    else: raise SystemExit(slot(sys.argv[2].split(","), int(sys.argv[3]) if len(sys.argv) > 3 else 30))
