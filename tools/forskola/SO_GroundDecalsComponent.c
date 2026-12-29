[ComponentEditorProps(category: "SkandinaviskaObjekt", description: "Lets ground decals follow when the object is moved in Game Master.")]
class SO_GroundDecalsComponentClass : ScriptComponentClass
{
}

//! A DecalEntity stays where it was created, also when its parent moves (see SCR_EditableDecalComponent in the game).
//! After a move, every decal directly under this entity is therefore created again. Each decal must be its own prefab.
//! Only looks: every machine with a picture does this for itself, nothing is replicated.
class SO_GroundDecalsComponent : ScriptComponent
{
	protected static const int DELAY = 200;		// ms, a composition moves its parts one by one

	//------------------------------------------------------------------------------------------------
	override void OnPostInit(IEntity owner)
	{
		if (System.IsConsoleApp() || !GetGame().InPlayMode())
			return;
		SCR_EditableEntityCore core = SCR_EditableEntityCore.Cast(SCR_EditableEntityCore.GetInstance(SCR_EditableEntityCore));
		if (core)
			core.Event_OnEntityTransformChanged.Insert(OnMoved);
	}

	//------------------------------------------------------------------------------------------------
	override void OnDelete(IEntity owner)
	{
		SCR_EditableEntityCore core = SCR_EditableEntityCore.Cast(SCR_EditableEntityCore.GetInstance(SCR_EditableEntityCore));
		if (core)
			core.Event_OnEntityTransformChanged.Remove(OnMoved);
		if (GetGame() && GetGame().GetCallqueue())
			GetGame().GetCallqueue().Remove(Renew);
		super.OnDelete(owner);
	}

	//------------------------------------------------------------------------------------------------
	protected void OnMoved(SCR_EditableEntityComponent moved)
	{
		if (!moved)
			return;
		IEntity movedOwner = moved.GetOwner();
		IEntity step = GetOwner();
		while (step && step != movedOwner)
			step = step.GetParent();
		if (!step)
			return;
		GetGame().GetCallqueue().Remove(Renew);
		GetGame().GetCallqueue().CallLater(Renew, DELAY, false);
	}

	//------------------------------------------------------------------------------------------------
	protected void Renew()
	{
		IEntity owner = GetOwner();
		if (!owner || owner.IsDeleted())
			return;
		array<IEntity> old = {};
		IEntity child = owner.GetChildren();
		while (child)
		{
			if (DecalEntity.Cast(child))
				old.Insert(child);
			child = child.GetSibling();
		}
		foreach (IEntity decal : old)
		{
			EntityPrefabData data = decal.GetPrefabData();
			if (!data)
				continue;
			Resource prefab = Resource.Load(SCR_BaseContainerTools.GetPrefabResourceName(data.GetPrefab()));
			if (!prefab || !prefab.IsValid())
				continue;
			vector m[4];
			decal.GetLocalTransform(m);
			for (int i = 0; i < 3; i++)
			{
				m[i] = m[i].Normalized();
			}
			EntitySpawnParams params = new EntitySpawnParams();
			params.Parent = owner;
			params.TransformMode = ETransformMode.LOCAL;
			params.Transform = m;
			params.Scale = decal.GetScale();
			if (GetGame().SpawnEntityPrefab(prefab, owner.GetWorld(), params))
				delete decal;
		}
	}
}
