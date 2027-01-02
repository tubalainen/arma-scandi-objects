// Prov i spelläget: viggen.py lägger filen i provaddonet under steget "foto", aldrig i modden.
// Indata $profile:plan.txt: vänta ms före nästa rad|order|värden
class SO_ViggenProv
{
	static ref array<string> s_aRad = {};
	static int s_iNu;
	static IEntity s_Nu;
	static const vector PLATS = "1575 0 2852";
	static const float VRID = 205;

	static void Say(string s)
	{
		Print("[SO] VIGGEN " + s);
	}

	static void Start()
	{
		FileHandle f = FileIO.OpenFile("$profile:plan.txt", FileMode.READ);
		string r;
		while (f && !f.IsEOF())
		{
			r = "";
			f.ReadLine(r);
			if (r.Length() > 4)
				s_aRad.Insert(r);
		}
		if (f)
			f.Close();
		if (!SCR_EditorManagerEntity.IsOpenedInstance())
			SCR_EditorManagerEntity.OpenInstance();
		GetGame().GetCallqueue().CallLater(Nasta, 10000, false);
	}

	static vector Mark()
	{
		vector p = PLATS;
		p[1] = GetGame().GetWorld().GetSurfaceY(p[0], p[2]);
		return p;
	}

	static void Kamera(string v)
	{
		array<string> d = {};
		v.Split(" ", d, true);
		if (!s_Nu || d.Count() < 6)
			return;
		vector fran = s_Nu.CoordToParent(Vector(d[0].ToFloat(), d[1].ToFloat(), d[2].ToFloat()));
		vector mot = s_Nu.CoordToParent(Vector(d[3].ToFloat(), d[4].ToFloat(), d[5].ToFloat()));
		SCR_ManualCamera mc = SCR_ManualCamera.Cast(GetGame().GetCameraManager().CurrentCamera());
		if (!mc)
		{
			Say("FEL ingen kamera");
			return;
		}
		vector m[4];
		Math3D.DirectionAndUpMatrix((mot - fran).Normalized(), "0 1 0", m);
		m[3] = fran;
		mc.SetInputEnabled(false);
		mc.SetWorldTransform(m);
		mc.SetVerticalFOV(45);
		mc.SetDirty(true);
	}

	static void Dolj()
	{
		Widget w = GetGame().GetWorkspace().GetChildren();
		while (w)
		{
			w.SetVisible(false);
			w = w.GetSibling();
		}
	}

	static void Bild(string namn)
	{
		Dolj();
		System.MakeScreenshot("$profile:viggen_" + namn);
		Say("bild " + namn);
		GetGame().GetCallqueue().CallLater(Nasta, 700, false);
	}

	// Avstånd från 30 m höjd ner till det första som tar emot, i objektets egna axlar.
	static string Hojd(float x, float z, int lager)
	{
		TraceParam tp = new TraceParam();
		vector p = s_Nu.CoordToParent(Vector(x, 0, z));
		tp.Start = p + "0 30 0";
		tp.End = p - "0 1 0";
		tp.Flags = TraceFlags.ENTS;
		tp.LayerMask = lager;
		float f = GetGame().GetWorld().TraceMove(tp, null);
		if (tp.TraceEnt != s_Nu)
			return "-";
		return (30 - f * 31).ToString(-1, 2);
	}

	static void Matt(string namn)
	{
		vector lo, hi;
		s_Nu.GetBounds(lo, hi);
		Say("matt " + namn + " " + lo.ToString() + " till " + hi.ToString());
		string s = "";
		for (float z = -8; z <= 8.01; z += 2)
			s += " z" + z.ToString() + ":" + Hojd(0, z, EPhysicsLayerPresets.Projectile);
		Say("profil mitt" + s);
		Say("tar emot, kropp x0: person " + Hojd(0, 0, EPhysicsLayerDefs.Character) + " fordon " + Hojd(0, 0, EPhysicsLayerDefs.Vehicle) + " | vinge x3.5 z-5: kula " + Hojd(3.5, -5, EPhysicsLayerPresets.Projectile) + " person " + Hojd(3.5, -5, EPhysicsLayerDefs.Character));
		Say("modell " + s_Nu.GetVObject().GetResourceName() + " placerad " + s_Nu.GetOrigin().ToString());
	}

	static void Halsa(string namn)
	{
		SCR_DestructionMultiPhaseComponent d = SCR_DestructionMultiPhaseComponent.Cast(s_Nu.FindComponent(SCR_DestructionMultiPhaseComponent));
		if (d)
			Say("halsa " + namn + " " + d.GetHealth().ToString() + " fas " + d.GetDamagePhase().ToString());
		else
			Say("halsa " + namn + " kan inte skadas");
	}

	static void Skott(ResourceName ammo)
	{
		EntitySpawnParams p = new EntitySpawnParams();
		p.TransformMode = ETransformMode.WORLD;
		vector fran = s_Nu.CoordToParent("12 2.6 2");
		vector rikt = (s_Nu.CoordToParent("0 2.6 2") - fran).Normalized();
		vector t[4];
		Math3D.DirectionAndUpMatrix(rikt, "0 1 0", t);
		t[3] = fran;
		p.Transform = t;
		IEntity k = GetGame().SpawnEntityPrefab(Resource.Load(ammo), GetGame().GetWorld(), p);
		ProjectileMoveComponent mc;
		if (k)
			mc = ProjectileMoveComponent.Cast(k.FindComponent(ProjectileMoveComponent));
		if (!mc)
		{
			Say("FEL skott " + ammo);
			return;
		}
		mc.Launch(rikt, vector.Zero, 1, k, null, null, null, null);
		Say("skott " + FilePath.StripPath(ammo));
	}

	static void Nasta()
	{
		if (s_iNu >= s_aRad.Count())
			return;
		array<string> d = {};
		s_aRad[s_iNu].Split("|", d, false);
		s_iNu++;
		int vanta = d[0].ToInt();
		string o = d[1];
		if (o == "tid")
		{
			TimeAndWeatherManagerEntity tw = ChimeraWorld.CastFrom(GetGame().GetWorld()).GetTimeAndWeatherManager();
			tw.SetIsDayAutoAdvanced(false);
			tw.SetTimeOfTheDay(d[2].ToFloat(), true);
		}
		else if (o == "stall")
		{
			if (s_Nu)
				SCR_EntityHelper.DeleteEntityAndChildren(s_Nu);
			EntitySpawnParams p = new EntitySpawnParams();
			p.TransformMode = ETransformMode.WORLD;
			vector t[4];
			Math3D.AnglesToMatrix(Vector(VRID, 0, 0), t);
			t[3] = Mark();
			p.Transform = t;
			s_Nu = GetGame().SpawnEntityPrefab(Resource.Load(d[2]), GetGame().GetWorld(), p);
			if (!s_Nu)
			{
				Say("FEL inte placerad " + d[2]);
				Say("klar");
				return;
			}
		}
		else if (o == "matt")
			Matt(d[2]);
		else if (o == "halsa")
			Halsa(d[2]);
		else if (o == "kam")
			Kamera(d[2]);
		else if (o == "skott")
			Skott(d[2]);
		else if (o == "riv")
		{
			SCR_DestructionMultiPhaseComponent dm = SCR_DestructionMultiPhaseComponent.Cast(s_Nu.FindComponent(SCR_DestructionMultiPhaseComponent));
			vector hit[3];
			hit[0] = s_Nu.CoordToParent("0 3 0");
			hit[1] = "0 -1 0";
			hit[2] = "0 1 0";
			SCR_DamageContext ctx = new SCR_DamageContext(EDamageType.KINETIC, 100000, hit, s_Nu, null, null, null, -1, -1);
			dm.HandleDamage(ctx);
			Say("rivs");
		}
		else if (o == "bild" || o == "bildnu")
		{
			if (o == "bild")
				Kamera(d[3]);
			GetGame().GetCallqueue().CallLater(Bild, vanta, false, d[2]);
			return;
		}
		else if (o == "klar")
		{
			Say("klar");
			return;
		}
		GetGame().GetCallqueue().CallLater(Nasta, vanta, false);
	}
}

modded class SCR_BaseGameMode
{
	override void OnGameStart()
	{
		super.OnGameStart();
		if (FileIO.FileExists("$profile:plan.txt"))
			GetGame().GetCallqueue().CallLater(SO_ViggenProv.Start, 15000, false);
	}
}
