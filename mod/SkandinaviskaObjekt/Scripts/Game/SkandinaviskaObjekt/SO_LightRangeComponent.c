[ComponentEditorProps(category: "SkandinaviskaObjekt", description: "Switches the light children off when the camera is far away.")]
class SO_LightRangeComponentClass : ScriptComponentClass
{
}

//! LightEntity has no view distance of its own, so a churchyard full of lit candles would keep every light burning.
//! This one turns the LightEntity children on and off by the distance to the camera, on each player's machine. Nothing is replicated.
class SO_LightRangeComponent : ScriptComponent
{
	[Attribute("40", UIWidgets.EditBox, "The light is off when the camera is farther away than this (m)")]
	protected float m_fRange;

	protected static const int PERIOD = 700;		// ms
	protected static const float MARGIN = 4;		// m, so that it does not flicker at the limit
	protected int m_iState = -1;					// -1 = not set yet, 0 = off, 1 = on

	//------------------------------------------------------------------------------------------------
	override void OnPostInit(IEntity owner)
	{
		if (System.IsConsoleApp() || !GetGame().InPlayMode())
			return;
		GetGame().GetCallqueue().CallLater(Refresh, PERIOD, true);
	}

	//------------------------------------------------------------------------------------------------
	override void OnDelete(IEntity owner)
	{
		if (GetGame() && GetGame().GetCallqueue())
			GetGame().GetCallqueue().Remove(Refresh);
		super.OnDelete(owner);
	}

	//------------------------------------------------------------------------------------------------
	protected void Refresh()
	{
		IEntity owner = GetOwner();
		if (!owner)
			return;
		vector cam[4];
		owner.GetWorld().GetCurrentCamera(cam);
		float limit = m_fRange;
		if (m_iState == 1)
			limit = limit + MARGIN;
		int state = 0;
		if (vector.Distance(cam[3], owner.GetOrigin()) < limit)
			state = 1;
		if (state == m_iState)
			return;
		bool found = false;
		IEntity child = owner.GetChildren();
		while (child)
		{
			LightEntity light = LightEntity.Cast(child);
			if (light)
			{
				light.SetEnabled(state == 1);
				found = true;
			}
			child = child.GetSibling();
		}
		if (found)
			m_iState = state;
	}
}
