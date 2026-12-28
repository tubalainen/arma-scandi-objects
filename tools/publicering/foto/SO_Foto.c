// Workshop-bilderna, tagna i spelläget: Game Master-kameran, inget gränssnitt, klart väder. foto.py lägger filen i en
// privat kopia. Aldrig i modden. Indata $profile:foto.txt: namn|x y z|dx dy dz|timme per rad, och om man vill |lodrät synvinkel.

class SO_Foto
{
	static ref array<string> s_aRad = {};
	static int s_iNu;
	static vector s_vSist;

	static void Start()
	{
		FileHandle f = FileIO.OpenFile("$profile:foto.txt", FileMode.READ);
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
		if (s_iNu >= s_aRad.Count())
		{
			Print("[SO] FOTO klar");
			return;
		}
		array<string> d = {};
		s_aRad[s_iNu].Split("|", d, false);
		SCR_ManualCamera mc = SCR_ManualCamera.Cast(GetGame().GetCameraManager().CurrentCamera());
		if (!mc)
		{
			Print("[SO] FOTO FEL ingen kamera");
			return;
		}
		TimeAndWeatherManagerEntity tw = ChimeraWorld.CastFrom(GetGame().GetWorld()).GetTimeAndWeatherManager();
		if (s_iNu == 0)
		{
			tw.SetIsDayAutoAdvanced(false);
			tw.ForceWeatherTo(true, "Clear");
		}
		tw.SetTimeOfTheDay(d[3].ToFloat(), true);
		vector m[4];
		vector pos = d[1].ToVector();
		Math3D.DirectionAndUpMatrix(d[2].ToVector().Normalized(), "0 1 0", m);
		m[3] = pos;
		mc.SetInputEnabled(false);
		mc.SetWorldTransform(m);
		if (d.Count() > 4)
			mc.SetVerticalFOV(d[4].ToFloat());
		mc.SetDirty(true);
		int vanta = 4500;
		if (vector.Distance(pos, s_vSist) > 60)
			vanta = 9000;
		s_vSist = pos;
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
		SCR_ManualCamera mc = SCR_ManualCamera.Cast(GetGame().GetCameraManager().CurrentCamera());
		Print("[SO] FOTO bild " + namn + " " + mc.GetOrigin().ToString());
		System.MakeScreenshot("$profile:foto_" + namn);
		s_iNu++;
		GetGame().GetCallqueue().CallLater(Nasta, 2500, false);
	}
}

modded class SCR_BaseGameMode
{
	override void OnGameStart()
	{
		super.OnGameStart();
		if (FileIO.FileExists("$profile:foto.txt"))
			GetGame().GetCallqueue().CallLater(SO_Foto.Start, 15000, false);
	}
}
