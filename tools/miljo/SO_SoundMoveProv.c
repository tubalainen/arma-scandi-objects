// Bara i provet (ärende 50), variant B: spelets StaticSoundComponent behålls och startas om när objektet har flyttats.
[ComponentEditorProps(category: "SkandinaviskaObjekt", description: "Test only")]
class SO_SoundMoveProvComponentClass : ScriptComponentClass
{
}

class SO_SoundMoveProvComponent : ScriptComponent
{
	protected vector m_vLast;

	//------------------------------------------------------------------------------------------------
	override void OnPostInit(IEntity owner)
	{
		if (System.IsConsoleApp() || !GetGame().InPlayMode())
			return;
		m_vLast = owner.GetOrigin();
		GetGame().GetCallqueue().CallLater(Refresh, 500, true);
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
		if (!owner || vector.Distance(owner.GetOrigin(), m_vLast) < 0.05)
			return;
		m_vLast = owner.GetOrigin();
		StaticSoundComponent sound = StaticSoundComponent.Cast(owner.FindComponent(StaticSoundComponent));
		if (!sound)
			return;
		sound.Deactivate(owner);
		sound.Activate(owner);
		Print("[SO] MI LJUD varb omstartad vid " + m_vLast.ToString());
	}
}
