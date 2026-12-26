// Locked cells: the arrest doors of the police stations.
// The game has no lock on building doors, so the lock lives here: a replicated component on the door leaf,
// three actions (lock and unlock from the corridor, pick the lock from inside the cell) and a check in the game's door action.
// Installed by tools\celler\run_celler.py. The prefab that uses it is Prefabs/Structures/Services/Nordic/Doors/SO_DoorSet_Cell.et.

[EntityEditorProps(category: "SkandinaviskaObjekt", description: "Lock on a cell door. Place it on the door leaf, next to its DoorComponent and RplComponent.")]
class SO_CellLockComponentClass : ScriptComponentClass
{
}

class SO_CellLockComponent : ScriptComponent
{
	[Attribute("0", UIWidgets.CheckBox, "The door is locked when the scenario starts")]
	protected bool m_bStartLocked;

	[Attribute("0", UIWidgets.CheckBox, "The cell lies on the door frame's -Z side instead of its +Z side")]
	protected bool m_bCellOnMinusZ;

	[RplProp()]
	protected bool m_bLocked;

	protected RplComponent m_Rpl;
	protected DoorComponent m_Door;

	//------------------------------------------------------------------------------------------------
	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);
		m_Rpl = RplComponent.Cast(owner.FindComponent(RplComponent));
		m_Door = DoorComponent.Cast(owner.FindComponent(DoorComponent));
		m_bLocked = m_bStartLocked;
	}

	//------------------------------------------------------------------------------------------------
	bool IsLocked()
	{
		return m_bLocked;
	}

	//------------------------------------------------------------------------------------------------
	//! Only the server changes the lock, everyone else gets it by replication (late joiners too).
	void SetLocked(bool locked)
	{
		if (m_Rpl && m_Rpl.IsProxy())
			return;
		if (m_bLocked == locked)
			return;
		m_bLocked = locked;
		Replication.BumpMe();
	}

	//------------------------------------------------------------------------------------------------
	bool IsClosed()
	{
		if (!m_Door)
			return false;
		return !m_Door.IsOpening() && !m_Door.IsClosing() && Math.AbsFloat(m_Door.GetNormalizedDoorState()) < 0.02;
	}

	//------------------------------------------------------------------------------------------------
	//! Which side of the door the user stands on, in the frame's own space: the leaf turns, the frame does not.
	bool IsInsideCell(notnull IEntity user)
	{
		IEntity frame = GetOwner().GetParent();
		if (!frame)
			frame = GetOwner();
		vector p = frame.CoordToLocal(user.GetOrigin());
		if (m_bCellOnMinusZ)
			return p[2] < 0;
		return p[2] > 0;
	}

	//------------------------------------------------------------------------------------------------
	static SO_CellLockComponent Find(IEntity door)
	{
		if (!door)
			return null;
		return SO_CellLockComponent.Cast(door.FindComponent(SO_CellLockComponent));
	}
}

//------------------------------------------------------------------------------------------------
class SO_CellLockActionBase : ScriptedUserAction
{
	protected SO_CellLockComponent m_Lock;

	//------------------------------------------------------------------------------------------------
	override void Init(IEntity pOwnerEntity, GenericComponent pManagerComponent)
	{
		m_Lock = SO_CellLockComponent.Find(pOwnerEntity);
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		if (!user || !m_Lock)
			return false;
		ChimeraCharacter character = ChimeraCharacter.Cast(user);
		if (character && SCR_ScriptedUserAction.IsUserPlayingBlockingAnimation(character))
			return false;
		return IsPossible(user);
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBePerformedScript(IEntity user)
	{
		return user && m_Lock && IsPossible(user);
	}

	//------------------------------------------------------------------------------------------------
	protected bool IsPossible(notnull IEntity user)
	{
		return false;
	}
}

//------------------------------------------------------------------------------------------------
//! From the corridor: lock a closed door, or unlock it.
class SO_CellLockAction : SO_CellLockActionBase
{
	//------------------------------------------------------------------------------------------------
	override protected bool IsPossible(notnull IEntity user)
	{
		if (m_Lock.IsInsideCell(user))
			return false;
		return m_Lock.IsLocked() || m_Lock.IsClosed();
	}

	//------------------------------------------------------------------------------------------------
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (CanBePerformedScript(pUserEntity))
			m_Lock.SetLocked(!m_Lock.IsLocked());
	}

	//------------------------------------------------------------------------------------------------
	override bool GetActionNameScript(out string outName)
	{
		if (m_Lock && m_Lock.IsLocked())
			outName = "Unlock cell";
		else
			outName = "Lock cell";
		return true;
	}

	//------------------------------------------------------------------------------------------------
	//! The server alone performs it and replicates the result: a toggle must not run twice.
	override bool CanBroadcastScript()
	{
		return false;
	}
}

//------------------------------------------------------------------------------------------------
//! From inside a locked cell: hold to pick the lock. No tool is needed; the time is the action's Duration in the prefab.
class SO_CellPickLockAction : SO_CellLockActionBase
{
	//------------------------------------------------------------------------------------------------
	override protected bool IsPossible(notnull IEntity user)
	{
		return m_Lock.IsLocked() && m_Lock.IsInsideCell(user);
	}

	//------------------------------------------------------------------------------------------------
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (CanBePerformedScript(pUserEntity))
			m_Lock.SetLocked(false);
	}

	//------------------------------------------------------------------------------------------------
	override bool GetActionNameScript(out string outName)
	{
		outName = "Pick the lock";
		return true;
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBroadcastScript()
	{
		return false;
	}
}

//------------------------------------------------------------------------------------------------
//! The game's own open and close action: refuses while the door has our lock and it is locked. All other doors are unchanged.
modded class SCR_DoorUserAction
{
	protected SO_CellLockComponent m_SO_Lock;
	protected bool m_bSO_Searched;

	//------------------------------------------------------------------------------------------------
	protected bool SO_IsLocked()
	{
		if (!m_bSO_Searched)
		{
			m_bSO_Searched = true;
			m_SO_Lock = SO_CellLockComponent.Find(GetOwner());
		}
		return m_SO_Lock && m_SO_Lock.IsLocked();
	}

	//------------------------------------------------------------------------------------------------
	//! Hidden while locked, so that the lock's own action is the one the player gets at once.
	override bool CanBeShownScript(IEntity user)
	{
		return !SO_IsLocked() && super.CanBeShownScript(user);
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBePerformedScript(IEntity user)
	{
		if (SO_IsLocked())
		{
			SetCannotPerformReason("#AR-UserAction_Locked");
			return false;
		}
		return super.CanBePerformedScript(user);
	}

	//------------------------------------------------------------------------------------------------
	//! Checked here too: the AI calls this directly.
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (SO_IsLocked())
			return;
		super.PerformAction(pOwnerEntity, pUserEntity);
	}
}
