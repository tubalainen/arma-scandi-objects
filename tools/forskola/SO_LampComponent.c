[ComponentEditorProps(category: "SkandinaviskaObjekt", description: "Brighter lamp by day than by night, so that rooms look lit at noon without glare at midnight.")]
class SO_LampComponentClass : ScriptComponentClass
{
}

//! Sits on a LightEntity. Only looks: every machine with a picture does this for itself, nothing is replicated.
class SO_LampComponent : ScriptComponent
{
	[Attribute("10.4", desc: "LV in daylight. One step up is twice the light.")]
	protected float m_fDay;

	[Attribute("6", desc: "LV at night.")]
	protected float m_fNight;

	protected static const int PERIOD = 10000;		// ms
	protected static const float RAMP = 1.5;		// hours from sunrise to full daylight level, same before sunset: the eye is still used to the dark at sunrise
	protected float m_fLast = -100;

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
		super.OnDelete(owner);
	}

	//------------------------------------------------------------------------------------------------
	void SetLevels(float day, float night)
	{
		m_fDay = day;
		m_fNight = night;
		Refresh();
	}

	//------------------------------------------------------------------------------------------------
	float GetLevel()
	{
		return m_fLast;
	}

	//------------------------------------------------------------------------------------------------
	//! 0 at night, 1 in daylight, a slope after sunrise and before sunset
	protected static float Daylight()
	{
		ChimeraWorld world = ChimeraWorld.CastFrom(GetGame().GetWorld());
		if (!world)
			return 0;
		TimeAndWeatherManagerEntity time = world.GetTimeAndWeatherManager();
		if (!time)
			return 0;
		float sunrise, sunset;
		if (!time.GetSunsetHour(sunset))		// the sun never sets
			return 1;
		if (!time.GetSunriseHour(sunrise))		// the sun never rises
			return 0;
		float now = time.GetTimeOfTheDay();
		return Math.Clamp(Math.Min(now - sunrise, sunset - now) / RAMP, 0, 1);
	}

	//------------------------------------------------------------------------------------------------
	protected void Refresh()
	{
		LightEntity lamp = LightEntity.Cast(GetOwner());
		if (!lamp)
			return;
		float level = m_fNight + (m_fDay - m_fNight) * Daylight();
		if (Math.AbsFloat(level - m_fLast) < 0.02)
			return;
		m_fLast = level;
		lamp.SetColor(Color.FromRGBA(255, 243, 222, 255), level);
	}
}
