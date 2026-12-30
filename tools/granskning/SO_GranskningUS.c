// Granskningskartan: gör US och civila valbara. I spelets eget GM_Arland är ingen sida spelbar förrän en Game Master slår på den,
// och startmenyn visar bara spelbara sidor. Gör samma sak som Game Masters inställning "spelbara fraktioner", en gång när servern startat.
// Inget annat i spelläget ändras.
modded class SCR_BaseGameMode
{
	protected int m_iSO_Forsok;

	override void EOnInit(IEntity owner)
	{
		super.EOnInit(owner);
		if (GetGame().InPlayMode() && Replication.IsServer())
			GetGame().GetCallqueue().CallLater(SO_SlaPaSidor, 1000, true);
	}

	protected void SO_SlaPaSidor()
	{
		m_iSO_Forsok++;
		bool klart = SO_SlaPa("US");
		klart = SO_SlaPa("CIV") && klart;
		if (!klart && m_iSO_Forsok < 60)
			return;
		GetGame().GetCallqueue().Remove(SO_SlaPaSidor);
		Print("[SO Granskning] US och CIV valbara: " + klart.ToString());
	}

	protected bool SO_SlaPa(string nyckel)
	{
		FactionManager fm = GetGame().GetFactionManager();
		SCR_DelegateFactionManagerComponent dm = SCR_DelegateFactionManagerComponent.GetInstance();
		if (!fm || !dm)
			return false;
		SCR_Faction f = SCR_Faction.Cast(fm.GetFactionByKey(nyckel));
		if (!f)
			return false;
		SCR_EditableFactionComponent ed = dm.GetFactionDelegate(f);
		if (ed)
			ed.SetFactionPlayableServer(true);
		return f.IsPlayable();
	}
}
