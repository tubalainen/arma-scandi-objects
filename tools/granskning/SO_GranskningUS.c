// Granskningskartan: gör US valbar. I spelets eget GM_Arland är US avstängd tills en Game Master slår på den, och då syns inte US-startplatsen.
// Gör samma sak som Game Masters inställning "spelbara fraktioner", en gång när servern startat. Inget annat i spelläget ändras.
modded class SCR_BaseGameMode
{
	protected int m_iSO_UsForsok;

	override void EOnInit(IEntity owner)
	{
		super.EOnInit(owner);
		if (GetGame().InPlayMode() && Replication.IsServer())
			GetGame().GetCallqueue().CallLater(SO_SlaPaUS, 1000, true);
	}

	protected void SO_SlaPaUS()
	{
		m_iSO_UsForsok++;
		SCR_Faction us;
		FactionManager fm = GetGame().GetFactionManager();
		if (fm)
			us = SCR_Faction.Cast(fm.GetFactionByKey("US"));
		SCR_DelegateFactionManagerComponent dm = SCR_DelegateFactionManagerComponent.GetInstance();
		SCR_EditableFactionComponent ed;
		if (us && dm)
			ed = dm.GetFactionDelegate(us);
		if (ed)
			ed.SetFactionPlayableServer(true);
		if (!ed && m_iSO_UsForsok < 60)
			return;
		GetGame().GetCallqueue().Remove(SO_SlaPaUS);
		Print("[SO Granskning] US valbar: " + (us && us.IsPlayable()).ToString());
	}
}
