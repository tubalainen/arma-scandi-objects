[ComponentEditorProps(category: "SkandinaviskaObjekt", description: "Plays a static sound source that comes along when Game Master moves the object.")]
class SO_SoundFollowComponentClass : ScriptComponentClass
{
}

//! A StaticSoundComponent keeps the position it was created at. This one puts out a sound source on every machine that has
//! sound, and puts out a new one when the object has been moved. Nothing is replicated.
class SO_SoundFollowComponent : ScriptComponent
{
	[Attribute("", UIWidgets.ResourceNamePicker, "Prefab with a StaticSoundComponent", "et")]
	protected ResourceName m_rSound;

	protected static const int PERIOD = 1000;		// ms
	protected static const float MOVED = 0.3;		// m
	protected IEntity m_Sound;
	protected vector m_vLast;

	//------------------------------------------------------------------------------------------------
	override void OnPostInit(IEntity owner)
	{
		if (System.IsConsoleApp() || !GetGame().InPlayMode())
			return;
		GetGame().GetCallqueue().CallLater(Refresh, 100, false);
		GetGame().GetCallqueue().CallLater(Refresh, PERIOD, true);
	}

	//------------------------------------------------------------------------------------------------
	override void OnDelete(IEntity owner)
	{
		if (GetGame() && GetGame().GetCallqueue())
			GetGame().GetCallqueue().Remove(Refresh);
		Silence();
		super.OnDelete(owner);
	}

	//------------------------------------------------------------------------------------------------
	protected void Silence()
	{
		if (m_Sound)
			SCR_EntityHelper.DeleteEntityAndChildren(m_Sound);
		m_Sound = null;
	}

	//------------------------------------------------------------------------------------------------
	protected void Refresh()
	{
		IEntity owner = GetOwner();
		if (!owner || m_Sound && vector.Distance(owner.GetOrigin(), m_vLast) < MOVED)
			return;
		Silence();
		Resource res = Resource.Load(m_rSound);
		if (!res.IsValid())
			return;
		EntitySpawnParams params = new EntitySpawnParams();
		params.TransformMode = ETransformMode.WORLD;
		owner.GetWorldTransform(params.Transform);
		m_vLast = owner.GetOrigin();
		m_Sound = GetGame().SpawnEntityPrefabLocal(res, owner.GetWorld(), params);
	}
}
