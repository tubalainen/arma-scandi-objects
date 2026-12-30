[ComponentEditorProps(category: "SkandinaviskaObjekt", description: "Plays a static sound source that comes along when Game Master moves the object.")]
class SO_SoundFollowComponentClass : ScriptComponentClass
{
}

//! A StaticSoundComponent keeps the position it was created at, and the sound engine plays it on there even after it has been
//! deleted. This one plays the sound itself on every machine that has sound, moves it along and stops it. Nothing is replicated.
class SO_SoundFollowComponent : ScriptComponent
{
	[Attribute("", UIWidgets.ResourceNamePicker, "Sound project", "acp")]
	protected ResourceName m_rSound;

	[Attribute("SOUND_SO_FONTAN_LP", UIWidgets.EditBox, "Name of the looping sound in the sound project")]
	protected string m_sEvent;

	[Attribute("70", UIWidgets.EditBox, "The sound is stopped when the listener is farther away than this (m)")]
	protected float m_fRange;

	protected static const int PERIOD = 500;		// ms
	protected static const float MOVED = 0.05;		// m
	protected AudioHandle m_Handle = AudioHandle.Invalid;
	protected vector m_vLast;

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
		Silence();
		super.OnDelete(owner);
	}

	//------------------------------------------------------------------------------------------------
	protected void Silence()
	{
		if (m_Handle != AudioHandle.Invalid)
			AudioSystem.TerminateSoundFadeOut(m_Handle, true, 0.3);
		m_Handle = AudioHandle.Invalid;
	}

	//------------------------------------------------------------------------------------------------
	protected void Refresh()
	{
		IEntity owner = GetOwner();
		if (!owner)
			return;
		vector cam[4];
		owner.GetWorld().GetCurrentCamera(cam);
		if (vector.Distance(cam[3], owner.GetOrigin()) > m_fRange)
		{
			Silence();
			return;
		}
		vector mat[4];
		owner.GetWorldTransform(mat);
		// SetSoundTransformation left the loop audible at the old place, so a moved sound is stopped and started again once the object stands still
		if (m_Handle != AudioHandle.Invalid && vector.Distance(mat[3], m_vLast) > MOVED)
		{
			Silence();
			m_vLast = mat[3];
			return;
		}
		// IsSoundPlayed is true when the sound has FINISHED playing
		if (m_Handle == AudioHandle.Invalid || AudioSystem.IsSoundPlayed(m_Handle))
		{
			if (m_Handle == AudioHandle.Invalid && vector.Distance(mat[3], m_vLast) > MOVED)
			{
				m_vLast = mat[3];
				return;
			}
			m_Handle = AudioSystem.PlayEvent(m_rSound, m_sEvent, mat);
		}
	}
}
