// Bilder till Game Master-listan i spelläget, ett föremål i taget. spelbild.py lägger filen i ett eget provaddon, aldrig i modden.
// Indata $profile:spelbild.txt: namn|kamera x y z|riktning|lodrät synvinkel|{GUID}prefab|föremål x y z|vridning
class SO_Spelbild
{
	static ref array<string> s_aRad = {};
	static int s_iNu;
	static IEntity s_Nu;

	static void Start()
	{
		FileHandle f = FileIO.OpenFile("$profile:spelbild.txt", FileMode.READ);
		string r;
		while (!f.IsEOF())
		{
			r = "";
			f.ReadLine(r);
			if (r.Length() > 5)
				s_aRad.Insert(r);
		}
		f.Close();
		if (!SCR_EditorManagerEntity.IsOpenedInstance())
			SCR_EditorManagerEntity.OpenInstance();
		GetGame().GetCallqueue().CallLater(Nasta, 10000, false);
	}

	static void Nasta()
	{
		if (s_Nu)
			SCR_EntityHelper.DeleteEntityAndChildren(s_Nu);
		s_Nu = null;
		if (s_iNu >= s_aRad.Count())
		{
			Print("[SO] SPELBILD klar");
			return;
		}
		array<string> d = {};
		s_aRad[s_iNu].Split("|", d, false);
		SCR_ManualCamera mc = SCR_ManualCamera.Cast(GetGame().GetCameraManager().CurrentCamera());
		if (!mc)
		{
			Print("[SO] SPELBILD FEL ingen kamera");
			return;
		}
		int vanta = 4000;
		if (s_iNu == 0)
		{
			ChimeraWorld.CastFrom(GetGame().GetWorld()).GetTimeAndWeatherManager().SetIsDayAutoAdvanced(false);
			vanta = 12000;
		}
		EntitySpawnParams p = new EntitySpawnParams();
		p.TransformMode = ETransformMode.WORLD;
		vector t[4];
		Math3D.AnglesToMatrix(Vector(d[6].ToFloat(), 0, 0), t);
		t[3] = d[5].ToVector();
		p.Transform = t;
		Resource res = Resource.Load(d[4]);
		if (res && res.IsValid())
			s_Nu = GetGame().SpawnEntityPrefab(res, GetGame().GetWorld(), p);
		if (!s_Nu)
			Print("[SO] SPELBILD SAKNAS " + d[0]);
		vector m[4];
		Math3D.DirectionAndUpMatrix(d[2].ToVector().Normalized(), "0 1 0", m);
		m[3] = d[1].ToVector();
		mc.SetInputEnabled(false);
		mc.SetWorldTransform(m);
		mc.SetVerticalFOV(d[3].ToFloat());
		mc.SetDirty(true);
		Dolj();
		GetGame().GetCallqueue().CallLater(Ta, vanta, false, d[0]);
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

	static void Ta(string namn)
	{
		Dolj();
		if (s_Nu)
		{
			Print("[SO] SPELBILD bild " + namn + " " + s_Nu.GetOrigin().ToString());
			System.MakeScreenshot("$profile:spelbild_" + namn);
		}
		s_iNu++;
		GetGame().GetCallqueue().CallLater(Nasta, 1500, false);
	}
}

modded class SCR_BaseGameMode
{
	override void OnGameStart()
	{
		super.OnGameStart();
		if (FileIO.FileExists("$profile:spelbild.txt"))
			GetGame().GetCallqueue().CallLater(SO_Spelbild.Start, 15000, false);
	}
}
