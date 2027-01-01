[ComponentEditorProps(category: "SkandinaviskaObjekt", description: "Keeps the game's own static sound on a separate invisible entity, so that the sound comes along when Game Master moves the object.")]
class SO_SoundCarrierComponentClass : ScriptComponentClass
{
}

//! A StaticSoundComponent keeps the position it was created at. Restarting it does not help, and a sound of the type Timer is silent
//! when it is played with AudioSystem.PlayEvent (SO_SoundFollowComponent is for loops). So the sound component sits on a prefab of its
//! own, which is replaced by a new one after a move. Each machine that has sound does this by itself. Nothing is replicated.
class SO_SoundCarrierComponent : ScriptComponent
{
	[Attribute("", UIWidgets.ResourceNamePicker, "Prefab with the StaticSoundComponent. It is created at this object's position and rotation", "et")]
	protected ResourceName m_rCarrier;

	protected static const int PERIOD = 500;		// ms
	protected static const float MOVED = 0.05;		// m
	protected static const vector ARM = "0 0 10";		// a point away from the origin: notices a turn on the spot too
	protected IEntity m_Carrier;
	protected vector m_vLast;
	protected vector m_vLastArm;

	//------------------------------------------------------------------------------------------------
	override void OnPostInit(IEntity owner)
	{
		if (System.IsConsoleApp() || !GetGame().InPlayMode() || m_rCarrier.IsEmpty())
			return;
		GetGame().GetCallqueue().CallLater(Refresh, PERIOD, true);
	}

	//------------------------------------------------------------------------------------------------
	override void OnDelete(IEntity owner)
	{
		if (GetGame() && GetGame().GetCallqueue())
			GetGame().GetCallqueue().Remove(Refresh);
		delete m_Carrier;
		super.OnDelete(owner);
	}

	//------------------------------------------------------------------------------------------------
	protected void Refresh()
	{
		IEntity owner = GetOwner();
		if (!owner)
			return;
		vector pos = owner.GetOrigin();
		vector arm = owner.CoordToParent(ARM);
		if (m_Carrier && vector.Distance(pos, m_vLast) < MOVED && vector.Distance(arm, m_vLastArm) < MOVED)
			return;
		Resource res = Resource.Load(m_rCarrier);
		if (!res.IsValid())
			return;
		m_vLast = pos;
		m_vLastArm = arm;
		delete m_Carrier;
		EntitySpawnParams params = new EntitySpawnParams();
		params.TransformMode = ETransformMode.WORLD;
		owner.GetWorldTransform(params.Transform);
		m_Carrier = GetGame().SpawnEntityPrefabLocal(res, owner.GetWorld(), params);
	}
}
