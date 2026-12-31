[ComponentEditorProps(category: "SkandinaviskaObjekt", description: "Lets a hanging object swing a little in the wind.")]
class SO_LanternSwayComponentClass : ScriptComponentClass
{
}

//! Sits on the hanging model, whose origin is the point it hangs from. The parent, with the collision, stands still.
//! Runs only near the camera, on each player's machine. Nothing is replicated.
class SO_LanternSwayComponent : ScriptComponent
{
	[Attribute("10", UIWidgets.EditBox, "Largest swing in degrees in a fresh breeze")]
	protected float m_fSwing;

	[Attribute("60", UIWidgets.EditBox, "Hangs still when the camera is farther away than this (m)")]
	protected float m_fRange;

	protected static const int PERIOD = 1000;		// ms
	protected float m_fTime;
	protected float m_fWind = 0.4;					// 0..1
	protected bool m_bRuns;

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
		bool near = vector.Distance(cam[3], owner.GetOrigin()) < m_fRange;
		if (near)
		{
			ChimeraWorld world = ChimeraWorld.CastFrom(owner.GetWorld());
			if (world && world.GetTimeAndWeatherManager())
				m_fWind = Math.Clamp(0.15 + world.GetTimeAndWeatherManager().GetWindSpeed() / 10, 0.15, 1);
		}
		if (near == m_bRuns)
			return;
		m_bRuns = near;
		if (near)
		{
			// the place gives the phase, so that lanterns on one line do not swing in step
			vector p = owner.GetOrigin();
			m_fTime = Math.AbsFloat(p[0] * 7.3 + p[2] * 3.1);
			SetEventMask(owner, EntityEvent.FRAME);
		}
		else
			ClearEventMask(owner, EntityEvent.FRAME);
	}

	//------------------------------------------------------------------------------------------------
	override void EOnFrame(IEntity owner, float timeSlice)
	{
		m_fTime = m_fTime + timeSlice;
		float a = m_fSwing * m_fWind;
		float gust = 0.65 + 0.35 * Math.Sin(m_fTime * 0.37);
		float pitch = a * gust * (0.8 * Math.Sin(m_fTime * 2.9) + 0.2 * Math.Sin(m_fTime * 1.13));
		float roll = a * gust * 0.55 * Math.Sin(m_fTime * 2.45 + 1.3);
		float yaw = a * 2.5 * Math.Sin(m_fTime * 0.71);
		owner.SetAngles(Vector(pitch, yaw, roll));
	}
}
