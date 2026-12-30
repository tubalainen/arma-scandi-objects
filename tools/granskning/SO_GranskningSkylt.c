// Genererad av tools\granskning\granskning.py ur tools\granskning\SO_GranskningSkylt.c. Visar numret på närmaste objekt överst på skärmen, bara hos spelaren själv.
class SO_GranskningSkylt
{
	protected static ref array<int> s_aNr = {};
	protected static ref array<vector> s_aPos = {};	// x, storlek, z
	protected static ref array<string> s_aNamn = {};
	protected TextWidget m_wText;
	protected float m_fTid;
	protected int m_iSist = -2;

	protected static void L(int nr, float x, float z, float r, string namn)
	{
		s_aNr.Insert(nr);
		s_aPos.Insert(Vector(x, r, z));
		s_aNamn.Insert(namn);
	}

	protected static void Fyll()
	{
		//@RADER@
	}

	void Uppdatera(float dt)
	{
		m_fTid += dt;
		if (m_fTid < 0.4)
			return;
		m_fTid = 0;
		if (s_aNr.IsEmpty())
			Fyll();
		WorkspaceWidget ws = GetGame().GetWorkspace();
		if (!ws)
			return;
		if (!m_wText)
		{
			m_wText = TextWidget.Cast(ws.CreateWidget(WidgetType.TextWidgetTypeID, WidgetFlags.VISIBLE | WidgetFlags.IGNORE_CURSOR, new Color(1, 1, 1, 0.9), 0, ws));
			if (!m_wText)
				return;
			m_wText.SetFont("{EABA4FE9D014CCEF}UI/Fonts/RobotoCondensed/RobotoCondensed_Bold.fnt");
			m_wText.SetExactFontSize(22);
			FrameSlot.SetAnchorMin(m_wText, 0.5, 0);
			FrameSlot.SetAnchorMax(m_wText, 0.5, 0);
			FrameSlot.SetAlignment(m_wText, 0.5, 0);
			FrameSlot.SetSizeToContent(m_wText, true);
			FrameSlot.SetPos(m_wText, 0, 14);
			m_iSist = -2;
		}
		IEntity e = SCR_PlayerController.GetLocalControlledEntity();
		int bast = -1;
		if (e)
		{
			vector p = e.GetOrigin();
			float narmast = 9;
			for (int i = 0; i < s_aPos.Count(); i++)
			{
				float dx = p[0] - s_aPos[i][0];
				float dz = p[2] - s_aPos[i][2];
				float d = Math.Sqrt(dx * dx + dz * dz) - s_aPos[i][1];
				if (d < narmast)
				{
					narmast = d;
					bast = i;
				}
			}
		}
		if (bast == m_iSist)
			return;
		m_iSist = bast;
		string t = "";
		if (bast >= 0)
			t = "Nr " + s_aNr[bast].ToString() + "  " + s_aNamn[bast];
		m_wText.SetText(t);
	}
}

modded class SCR_PlayerController
{
	protected ref SO_GranskningSkylt m_SO_Skylt;

	override void OnUpdate(float timeSlice)
	{
		super.OnUpdate(timeSlice);
		if (System.IsConsoleApp() || GetGame().GetPlayerController() != this)
			return;
		if (!m_SO_Skylt)
			m_SO_Skylt = new SO_GranskningSkylt();
		m_SO_Skylt.Uppdatera(timeSlice);
	}
}
