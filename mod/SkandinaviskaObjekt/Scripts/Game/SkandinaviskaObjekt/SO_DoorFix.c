//! Doors in houses that are spawned while the game runs (Game Master, scripts).
//! The server keeps house > door set > leaf. The client gets the leaf from replication as a direct child of the house, with the angle it
//! had there, but the door still turns the leaf from angle zero. A leaf that sits 90 or 180 degrees round in the house then turns the wrong way.
//! Houses that are part of the map are right on both sides and are not touched.
//! Fix: on the client, put the leaf back on the socket of its door frame, the same chain as on the server. Only in our own houses.
class SO_DoorFix
{
	protected static const float MAX_DISTANCE = 0.12;	// leaf hinge to frame socket; replication rounds the position by a few cm
	protected static const int MAX_TRIES = 20;
	protected static const int FRAME_TRIES = 10;			// the frame can arrive after the leaf

	//------------------------------------------------------------------------------------------------
	static void Queue(IEntity leaf)
	{
		if (Replication.IsClient() && leaf && !leaf.IsLoaded() && GetGame().InPlayMode())
			GetGame().GetCallqueue().CallLater(Repair, 50, false, leaf, 0);
	}

	//------------------------------------------------------------------------------------------------
	protected static bool IsOurHouse(IEntity house)
	{
		EntityPrefabData data = house.GetPrefabData();
		if (!data)
			return false;
		string name = SCR_BaseContainerTools.GetPrefabResourceName(data.GetPrefab());
		return name.Contains("/SO_") || name.Contains("/E_SO_");
	}

	//------------------------------------------------------------------------------------------------
	//! Nearest socket of one entity. Shutters sit on sockets without "door" in the name.
	protected static void Nearest(IEntity owner, vector hinge, inout float best, inout IEntity frame, inout int socket, bool anyName)
	{
		Animation anim = owner.GetAnimation();
		if (!anim)
			return;
		array<string> names = {};
		anim.GetBoneNames(names);
		foreach (string n : names)
		{
			string low = n;
			low.ToLower();
			if (low == "scene_root" || (!anyName && !low.Contains("door") && !low.Contains("gate")))
				continue;
			int node = anim.GetBoneIndex(n);	// a hash of the name, can be negative
			vector mat[4];
			if (!anim.GetBoneMatrix(node, mat))
				continue;
			float d = vector.Distance(owner.CoordToParent(mat[3]), hinge);
			if (d >= best)
				continue;
			best = d;
			frame = owner;
			socket = node;
		}
	}

	//------------------------------------------------------------------------------------------------
	//! Nearest door socket of the frames below parent.
	protected static void FindSocket(IEntity parent, vector hinge, inout float best, inout IEntity frame, inout int socket)
	{
		IEntity child = parent.GetChildren();
		while (child)
		{
			if (!child.FindComponent(DoorComponent) && vector.DistanceSq(child.GetOrigin(), hinge) < 25)
				Nearest(child, hinge, best, frame, socket, false);
			FindSocket(child, hinge, best, frame, socket);
			child = child.GetSibling();
		}
	}

	//------------------------------------------------------------------------------------------------
	protected static void Repair(IEntity leaf, int tries)
	{
		if (!leaf)
			return;
		IEntity house = leaf.GetParent();
		if (!house)								// not attached yet
		{
			if (tries < MAX_TRIES)
				GetGame().GetCallqueue().CallLater(Repair, 100, false, leaf, tries + 1);
			return;
		}
		if (!IsOurHouse(house))
			return;
		DoorComponent door = DoorComponent.Cast(leaf.FindComponent(DoorComponent));
		if (!door)
			return;
		float best = MAX_DISTANCE;
		IEntity frame;
		int socket = -1;
		FindSocket(house, leaf.GetOrigin(), best, frame, socket);
		if (!frame && tries < FRAME_TRIES)
		{
			GetGame().GetCallqueue().CallLater(Repair, 100, false, leaf, tries + 1);
			return;
		}
		if (!frame)									// no frame: the leaf sits on a socket of the house itself
			Nearest(house, leaf.GetOrigin(), best, frame, socket, true);
		if (!frame)
		{
			// a leaf without a frame keeps its angle, but one that was open when this client joined got the opening twice
			float state = door.GetDoorState() * Math.RAD2DEG;
			if (Math.AbsFloat(state) < 1)
				return;
			vector own[4], back[4], res[4];
			leaf.GetWorldTransform(own);
			Math3D.AnglesToMatrix(Vector(-state, 0, 0), back);
			Math3D.MatrixMultiply4(own, back, res);
			leaf.SetWorldTransform(res);
			leaf.Update();
			return;
		}
		// world position on the socket first: a leaf that is left at the world's origin for a moment is streamed out
		vector turn[4], bone[4], inFrame[4], frameMat[4], mat[4];
		Math3D.AnglesToMatrix(Vector(door.GetDoorState() * Math.RAD2DEG, 0, 0), turn);
		frame.GetAnimation().GetBoneMatrix(socket, bone);
		frame.GetWorldTransform(frameMat);
		Math3D.MatrixMultiply4(bone, turn, inFrame);
		Math3D.MatrixMultiply4(frameMat, inFrame, mat);
		house.RemoveChild(leaf, true);
		leaf.SetWorldTransform(mat);
		// AUTO_TRANSFORM: without it the leaf jumps to the world's origin as soon as the door turns
		frame.AddChild(leaf, socket, EAddChildFlags.AUTO_TRANSFORM);
		leaf.SetLocalTransform(turn);
		leaf.Update();
	}
}

modded class SCR_DoorUserAction
{
	//------------------------------------------------------------------------------------------------
	override void Init(IEntity pOwnerEntity, GenericComponent pManagerComponent)
	{
		super.Init(pOwnerEntity, pManagerComponent);
		SO_DoorFix.Queue(pOwnerEntity);
	}
}
