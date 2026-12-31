// Bara i provet (ärende 50): tre sätt att få ett ljud att följa med när objektet flyttas. B = SO_SoundMoveProvComponent (startar om spelets ljudkomponent).
[ComponentEditorProps(category: "SkandinaviskaObjekt", description: "Test only")]
class SO_LjudProvAComponentClass : ScriptComponentClass
{
}

// A: spela ljudet själv och starta om det efter en flytt, som SO_SoundFollowComponent, men utan att upprepa ett ljud som är slut
class SO_LjudProvAComponent : ScriptComponent
{
	[Attribute()]
	protected ResourceName m_rSound;
	[Attribute()]
	protected string m_sEvent;
	protected AudioHandle m_Handle = AudioHandle.Invalid;
	protected vector m_vLast;
	protected bool m_bSlut;

	override void OnPostInit(IEntity owner)
	{
		if (System.IsConsoleApp() || !GetGame().InPlayMode())
			return;
		GetGame().GetCallqueue().CallLater(Refresh, 500, true);
	}

	override void OnDelete(IEntity owner)
	{
		if (GetGame() && GetGame().GetCallqueue())
			GetGame().GetCallqueue().Remove(Refresh);
		if (m_Handle != AudioHandle.Invalid)
			AudioSystem.TerminateSound(m_Handle);
		super.OnDelete(owner);
	}

	protected void Refresh()
	{
		IEntity owner = GetOwner();
		if (!owner)
			return;
		vector mat[4];
		owner.GetWorldTransform(mat);
		if (m_Handle == AudioHandle.Invalid || vector.Distance(mat[3], m_vLast) > 0.05)
		{
			if (m_Handle != AudioHandle.Invalid)
				AudioSystem.TerminateSound(m_Handle);
			m_vLast = mat[3];
			m_Handle = AudioSystem.PlayEvent(m_rSound, m_sEvent, mat);
			m_bSlut = false;
			Print("[SO] MI LJUD A startat " + (m_Handle != AudioHandle.Invalid).ToString());
		}
		if (AudioSystem.IsSoundPlayed(m_Handle) != m_bSlut)
		{
			m_bSlut = !m_bSlut;
			Print("[SO] MI LJUD A slut " + m_bSlut.ToString());
		}
	}
}

[ComponentEditorProps(category: "SkandinaviskaObjekt", description: "Test only")]
class SO_LjudProvDComponentClass : ScriptComponentClass
{
}

// D: spelets ljudkomponent sitter på ett eget osynligt föremål som byts ut mot ett nytt efter en flytt
class SO_LjudProvDComponent : ScriptComponent
{
	[Attribute()]
	protected ResourceName m_rPrefab;
	protected IEntity m_Ljud;
	protected vector m_vLast;

	override void OnPostInit(IEntity owner)
	{
		if (System.IsConsoleApp() || !GetGame().InPlayMode())
			return;
		GetGame().GetCallqueue().CallLater(Refresh, 500, true);
	}

	override void OnDelete(IEntity owner)
	{
		if (GetGame() && GetGame().GetCallqueue())
			GetGame().GetCallqueue().Remove(Refresh);
		delete m_Ljud;
		super.OnDelete(owner);
	}

	protected void Refresh()
	{
		IEntity owner = GetOwner();
		if (!owner || m_Ljud && vector.Distance(owner.GetOrigin(), m_vLast) < 0.05)
			return;
		m_vLast = owner.GetOrigin();
		delete m_Ljud;
		EntitySpawnParams ep = new EntitySpawnParams();
		ep.TransformMode = ETransformMode.WORLD;
		owner.GetWorldTransform(ep.Transform);
		m_Ljud = GetGame().SpawnEntityPrefabLocal(Resource.Load(m_rPrefab), owner.GetWorld(), ep);
		Print("[SO] MI LJUD D nytt " + (m_Ljud != null).ToString());
	}
}
