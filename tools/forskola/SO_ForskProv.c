// Prov av förskolan (tools\forskola\run_forskola.py lägger filen i ett tillfälligt addon, aldrig i modden).
// Sätter ut dem på samma sätt som Game Master gör: förhandsvisning, höjd och lutning efter marken, sedan SpawnEntityResource.
class SO_ForskProv
{
	static const ResourceName GUBBE = "{26A9756790131354}Prefabs/Characters/Factions/BLUFOR/US_Army/Character_US_Rifleman.et";
	static const ref array<string> OBJ = {@OBJ@};		// "kort resurs"
	static const ref array<string> PLATS = {@PLATS@};	// "namn objekt lutning(grader) vridning"
	static ref array<vector> s_aPos = {};
	static ref array<vector> s_aNed = {};		// riktningen nedför backen
	static ref array<float> s_aGrad = {};
	static ref array<IEntity> s_aEnt = {};
	static ref array<IEntity> s_aFunna = {};
	static ref array<string> s_aPlan = {};
	static ref map<int, int> s_mFas = new map<int, int>();
	static bool s_bStart, s_bKlar;
	static int s_iSteg, s_iNasta, s_iId, s_iDelar, s_iVantat;

	static void Say(string s)
	{
		Print("[SO] MI " + s);
	}

	static string V(vector v)
	{
		return v[0].ToString(-1, 3) + " " + v[1].ToString(-1, 3) + " " + v[2].ToString(-1, 3);
	}

	static bool Samla(IEntity e)
	{
		if (e.GetVObject() && !GenericTerrainEntity.Cast(e))
			s_aFunna.Insert(e);
		return true;
	}

	static float Y(float x, float z)
	{
		return GetGame().GetWorld().GetSurfaceY(x, z);
	}

	// Leta en jämn yta (radie 3 m) med rätt lutning, utan hus, stenar eller träd nära.
	static bool Leta(float vill, float radie, out vector pos, out vector ned, out float grad)
	{
		BaseWorld w = GetGame().GetWorld();
		float hav = w.GetOceanBaseHeight();
		for (int i = 0; i < 26000; i++)
		{
			int rad = i / 125;
			int kol = i - rad * 125;
			float x = 700 + 23 * kol;
			float z = 700 + 19 * rad;
			float y = Y(x, z);
			if (y < hav + 4)
				continue;
			float gx = (Y(x + 2.5, z) - Y(x - 2.5, z)) / 5;
			float gz = (Y(x, z + 2.5) - Y(x, z - 2.5)) / 5;
			float g = Math.Atan2(Math.Sqrt(gx * gx + gz * gz), 1) * Math.RAD2DEG;
			if (Math.AbsFloat(g - vill) > 0.8)
				continue;
			float varst = 0;
			for (int k = 0; k < 12; k++)
			{
				float a = k * Math.PI / 6;
				float dx = Math.Cos(a) * 2.6;
				float dz = Math.Sin(a) * 2.6;
				varst = Math.Max(varst, Math.AbsFloat(Y(x + dx, z + dz) - y - gx * dx - gz * dz));
			}
			if (varst > 0.12 + Math.Max(0, vill - 15) * 0.03)
				continue;
			for (int k2 = 0; k2 < 16 && radie > 3; k2++)
			{
				float a2 = k2 * Math.PI / 8;
				float dx2 = Math.Cos(a2) * radie;
				float dz2 = Math.Sin(a2) * radie;
				varst = Math.Max(varst, Math.AbsFloat(Y(x + dx2, z + dz2) - y - gx * dx2 - gz * dz2) - radie * (0.03 + vill * 0.012));
			}
			if (varst > 0.12 + Math.Max(0, vill - 15) * 0.03)
				continue;
			pos = Vector(x, y, z);
			bool nara = false;
			foreach (vector q : s_aPos)
			{
				if (vector.DistanceXZ(q, pos) < 40 + radie * 1.6)
					nara = true;
			}
			if (nara)
				continue;
			s_aFunna.Clear();
			w.QueryEntitiesBySphere(pos, Math.Max(11, radie), Samla);
			if (s_aFunna.Count() > 0)
				continue;
			ned = Vector(-gx, 0, -gz);
			if (ned.LengthSq() < 0.000001)
				ned = "0 0 1";
			ned = ned.Normalized();
			grad = g;
			return true;
		}
		return false;
	}

	static ResourceName Res(string kort)
	{
		foreach (string s : OBJ)
		{
			array<string> v = {};
			s.Split(" ", v, true);
			if (v[0] == kort)
				return v[1];
		}
		return "";
	}

	// Samma väg som Game Master: förhandsvisningen räknar läget, servern sätter ut
	static IEntity SomGameMaster(ResourceName res, vector p, float yaw)
	{
		vector t[4];
		Math3D.AnglesToMatrix(Vector(yaw, 0, 0), t);
		t[3] = p;
		SCR_PreviewEntityEditorComponent pm = SCR_PreviewEntityEditorComponent.Cast(SCR_PreviewEntityEditorComponent.GetInstance(SCR_PreviewEntityEditorComponent, true));
		if (!pm)
		{
			Say("FEL ingen Game Master-forhandsvisning");
			return null;
		}
		array<vector> off = {vector.Zero};
		if (!pm.CreatePreview(res, off))
		{
			Say("FEL ingen forhandsvisning " + res);
			return null;
		}
		pm.SetPreviewTransform(t, 1, true, EEditorTransformVertical.TERRAIN);
		SCR_EditorPreviewParams par = SCR_EditorPreviewParams.CreateParamsFromPreview(pm);
		SCR_BasePreviewEntity pe = pm.GetPreviewEntity();
		if (pe && pe.GetPreviewChildren() && pe.GetPreviewChildren().Count() > 0)
		{
			vector f[4];
			pe.GetPreviewChildren()[0].GetWorldTransform(f);
			Say("forhandsvisning uppat " + V(f[1]));
		}
		SCR_EditableEntityComponent ed = SCR_PlacingEditorComponent.SpawnEntityResource(par, Resource.Load(res));
		pm.DeletePreview();
		if (!ed)
			return null;
		return ed.GetOwner();
	}

	static void SattUt()
	{
		foreach (string s : PLATS)
		{
			array<string> v = {};
			s.Split(" ", v, true);
			vector p, ned;
			float g;
			bool ok = true;
			if (v[1].StartsWith("d_"))		// provrad på ängen vid flygfältet, var sjätte meter
			{
				float k = s_aPos.Count() - 4;
				p = Vector(1245 + k * 5.196, 0, 2326 - k * 3);
				p[1] = Y(p[0], p[2]);
				ned = "0 0 1";
			}
			else if (v[0].StartsWith("m"))		// menyföremålen: tätt i rutnät på fyra asfaltsplaner, där gräset inte skymmer
			{
				int nr = v[0].Substring(1, v[0].Length() - 1).ToInt();
				int plan = nr / 30;
				int plats = nr - plan * 30;
				int rad = plats / 6;
				array<vector> mitt = {Vector(1436, 0, 2923), Vector(1528, 0, 2714), Vector(1068, 0, 2904), Vector(700, 0, 2543)};
				p = mitt[plan] + Vector((plats - rad * 6 - 2.5) * 3.5, 0, (rad - 2) * 3.5);
				p[1] = Y(p[0], p[2]);
				ned = "0 0 1";
			}
			else
				ok = Leta(v[2].ToFloat(), v[4].ToFloat(), p, ned, g);
			s_aPos.Insert(p);
			s_aNed.Insert(ned);
			s_aGrad.Insert(g);
			if (!ok)
			{
				s_aEnt.Insert(null);
				Say("FEL ingen plats " + s);
				continue;
			}
			IEntity e;
			if (v[1].StartsWith("d_") || v[1].StartsWith("v_"))		// v_ = spelets eget hus som jämförelse
			{
				EntitySpawnParams sp = new EntitySpawnParams();
				sp.TransformMode = ETransformMode.WORLD;
				Math3D.AnglesToMatrix(Vector(v[3].ToFloat(), 0, 0), sp.Transform);
				sp.Transform[3] = p;
				e = GetGame().SpawnEntityPrefab(Resource.Load(Res(v[1])), GetGame().GetWorld(), sp);
			}
			else
				e = SomGameMaster(Res(v[1]), p, v[3].ToFloat());
			s_aEnt.Insert(e);
			if (!e)
			{
				Say("FEL inte utsatt " + s);
				continue;
			}
			vector m[4];
			e.GetWorldTransform(m);
			if (v.Count() > 5)		// höjt för hand, som i Game Master
			{
				m[3][1] = m[3][1] + v[5].ToFloat();
				e.SetWorldTransform(m);
				e.Update();
			}
			float lut = Math.Acos(Math.Clamp(m[1][1], -1, 1)) * Math.RAD2DEG;
			Say("UTE " + v[0] + " mark " + g.ToString(-1, 1) + " grader, objektet lutar " + lut.ToString(-1, 2) + " grader, hojd over mark " + (m[3][1] - Y(m[3][0], m[3][2])).ToString(-1, 3) + " yaw " + Math3D.MatrixToAngles(m)[0].ToString(-1, 0) + " plats " + V(p));
			if (v[1] == "Staket_2m" || v[1] == "Grind")
			{
				float yaw = v[3].ToFloat();
				if (v[1] == "Grind")
				{
					Granne(e, "Staket_2m", "1.655 0 0", yaw, "0.655 0.6 0", "-1 0.6 0");
					Granne(e, "Staket_2m", "-1.655 0 0", yaw, "-0.655 0.6 0", "1 0.6 0");
				}
				else
				{
					IEntity g1 = Granne(e, "Staket_2m_B", "2 0 0", yaw, "1 0.6 0", "-1 0.6 0");
					if (g1)
						Granne(g1, "Staket_2m", "2 0 0", yaw, "1 0.6 0", "-1 0.6 0");
				}
			}
		}
	}

	static IEntity Granne(IEntity e, string kort, vector flytt, float yaw, vector min, vector dess)
	{
		vector p = e.CoordToParent(flytt);
		p[1] = Y(p[0], p[2]);
		IEntity n = SomGameMaster(Res(kort), p, yaw);
		if (n)
			Say("RAD " + kort + " glapp " + vector.Distance(e.CoordToParent(min), n.CoordToParent(dess)).ToString(-1, 3) + " m");
		return n;
	}

	// alla dörrar i huset: läge, vinkel och vart bladet pekar i husets koordinater
	static void Dorrar(IEntity e, string nar, float satt)
	{
		array<IEntity> L = {};
		Alla(e, L);
		foreach (IEntity x : L)
		{
			DoorComponent d = DoorComponent.Cast(x.FindComponent(DoorComponent));
			if (!d)
				continue;
			if (satt > -2)
				d.SetControlValue(satt, RplId.Invalid());
			Say("DORR " + nar + " " + V(e.CoordToLocal(x.GetOrigin())) + " spets " + V(e.CoordToLocal(x.CoordToParent("0 0 0") + x.VectorToParent(Vector(0.8, 0, 0)))) + " lage " + d.GetControlValue().ToString(-1, 2) + " " + FilePath.StripPath(x.GetPrefabData().GetPrefabName()));
		}
	}

	// en person (radie 0,28 m) mellan punkter i objektets koordinater: "namn x z x z ..."
	static void Gang(IEntity e, array<string> v, float bas)
	{
		string tr;
		for (int k = 4; k + 3 < v.Count(); k += 2)
		{
			vector a = Vector(v[k].ToFloat(), bas + 0.62, v[k + 1].ToFloat());
			vector b = Vector(v[k + 2].ToFloat(), bas + 0.62, v[k + 3].ToFloat());
			float f = Spar(e.CoordToParent(a), e.CoordToParent(b), 0.28, tr);
			string r = "fritt";
			if (f < 1)
				r = "STOPP vid " + V(a + (b - a) * f) + " " + tr;
			Say("GANG " + v[3] + " " + V(a) + " -> " + V(b) + " " + r);
		}
	}

	// höjden på det man går på, längs en linje: "gangyta namn x z x z"
	static void Yta(IEntity e, array<string> v)
	{
		string r = "YTA " + v[3];
		float h0 = 1.3;		// strålens start, högre för höjda hus
		if (v.Count() > 8)
			h0 = v[8].ToFloat();
		for (int k = 0; k <= 24; k++)
		{
			float s = k / 24.0;
			vector p = Vector(v[4].ToFloat() + (v[6].ToFloat() - v[4].ToFloat()) * s, h0, v[5].ToFloat() + (v[7].ToFloat() - v[5].ToFloat()) * s);
			TraceParam t = new TraceParam();
			t.Start = e.CoordToParent(p);
			t.End = e.CoordToParent(p - "0 13 0");
			t.Flags = TraceFlags.ENTS | TraceFlags.WORLD;
			t.LayerMask = EPhysicsLayerPresets.Character;
			float f = GetGame().GetWorld().TraceMove(t, null);
			r += " " + (h0 - 13 * f).ToString(-1, 2);
		}
		Say(r);
	}

	// kompositionens delar: läge, höjd över mark, lutning
	static void Komp(IEntity e)
	{
		int n;
		IEntity c = e.GetChildren();
		while (c)
		{
			vector m[4];
			c.GetWorldTransform(m);
			Say("KOMP " + FilePath.StripPath(c.GetPrefabData().GetPrefabName()) + " | " + V(e.CoordToLocal(m[3])) + " | upp " + V(m[1]) + " | mark " + (m[3][1] - Y(m[3][0], m[3][2])).ToString(-1, 3) + " | varld " + V(m[3]) + " | hoger " + V(m[0]));
			n++;
			c = c.GetSibling();
		}
		Say("KOMP antal " + n.ToString());
	}

	// Samma väg som när Game Master drar ett objekt som redan står: SCR_TransformingEditorComponent, StartEditingServer och ConfirmEditingServer
	static void Flytta(IEntity e, float dx, float dz, float vrid)
	{
		SCR_EditableEntityComponent ed = SCR_EditableEntityComponent.GetEditableEntity(e);
		if (!ed)
		{
			Say("FEL flytta: inget redigerbart objekt");
			return;
		}
		set<SCR_EditableEntityComponent> alla = new set<SCR_EditableEntityComponent>();
		alla.Insert(ed);
		EntitySpawnParams sp = new EntitySpawnParams();
		sp.TransformMode = ETransformMode.WORLD;
		e.GetWorldTransform(sp.Transform);
		ResourceName inget;
		SCR_RefPreviewEntity re = SCR_RefPreviewEntity.Cast(SCR_RefPreviewEntity.SpawnPreviewFromEditableEntities(alla, "SCR_RefPreviewEntity", GetGame().GetWorld(), sp, inget, EPreviewEntityFlag.IGNORE_PREFAB | EPreviewEntityFlag.ONLY_EDITABLE));
		if (!re)
		{
			Say("FEL flytta: ingen forhandsvisning");
			return;
		}
		vector p = e.GetOrigin() + Vector(dx, 0, dz);
		p[1] = Y(p[0], p[2]);
		vector t[4];
		Math3D.AnglesToMatrix(Vector(e.GetYawPitchRoll()[0] + vrid, 0, 0), t);
		t[3] = p;
		re.ApplyReference(SCR_EditorPreviewParams.CreateParams(t, verticalMode: EEditorTransformVertical.TERRAIN));
		delete re;
		Say("flyttad till " + V(e.GetOrigin()));
	}

	static void Dekaler(IEntity e, notnull array<string> ut)
	{
		if (DecalEntity.Cast(e))
			ut.Insert(V(e.GetOrigin()) + " skala " + e.GetScale().ToString(-1, 2) + " ner " + V(e.GetWorldTransformAxis(2)));
		for (IEntity b = e.GetChildren(); b; b = b.GetSibling())
			Dekaler(b, ut);
	}

	static void Kam(vector a, vector b)
	{
		SCR_ManualCamera mc = SCR_ManualCamera.Cast(GetGame().GetCameraManager().CurrentCamera());
		if (!mc)
			return;
		vector m[4];
		Math3D.DirectionAndUpMatrix((b - a).Normalized(), "0 1 0", m);
		m[3] = a;
		mc.SetWorldTransform(m);
		mc.SetDirty(true);
	}

	static vector Vec(array<string> v, int i)
	{
		return Vector(v[i].ToFloat(), v[i + 1].ToFloat(), v[i + 2].ToFloat());
	}

	static int Nr(string namn)
	{
		for (int i = 0; i < PLATS.Count(); i++)
		{
			if (PLATS[i].StartsWith(namn + " "))
				return i;
		}
		return -1;
	}

	static void Tid(float t)
	{
		ChimeraWorld cw = ChimeraWorld.CastFrom(GetGame().GetWorld());
		TimeAndWeatherManagerEntity tw;
		if (cw)
			tw = cw.GetTimeAndWeatherManager();
		if (!tw)
			return;
		tw.SetIsDayAutoAdvanced(false);
		tw.SetTimeOfTheDay(t, true);
		float upp;
		float ner;
		tw.GetSunriseHour(upp);
		tw.GetSunsetHour(ner);
		Say("SOL upp " + upp.ToString(-1, 2) + " ner " + ner.ToString(-1, 2) + " nu " + t.ToString(-1, 2));
	}

	static void Alla(IEntity e, notnull array<IEntity> ut)
	{
		ut.Insert(e);
		IEntity c = e.GetChildren();
		while (c)
		{
			Alla(c, ut);
			c = c.GetSibling();
		}
	}

	static void Lista(string sida, string nar, IEntity e, string namn)
	{
		if (!e)
		{
			Say(sida + " " + nar + " " + namn + " saknas");
			return;
		}
		array<IEntity> L = {};
		Alla(e, L);
		string r = sida + " " + nar + " " + namn + " delar " + L.Count().ToString();
		foreach (IEntity x : L)
		{
			string m = x.ClassName();
			if (x.GetVObject())
				m = FilePath.StripPath(x.GetVObject().GetResourceName());
			r += " | " + m + " " + V(e.CoordToLocal(x.GetOrigin()));
			if (x.FindComponent(BaseStaticSoundComponent))
				r += " ljuddel finns";
			ParticleEffectEntity pe = ParticleEffectEntity.Cast(x);
			if (pe && pe.GetParticles())
				r += " partiklar " + pe.GetParticles().GetNumParticles().ToString();
		}
		Say(r);
	}

	static float Spar(vector a, vector b, float r, out string traff)
	{
		TraceSphere t = new TraceSphere();
		t.Radius = r;
		t.Start = a;
		t.End = b;
		t.Flags = TraceFlags.ENTS;
		t.LayerMask = EPhysicsLayerPresets.Character;
		float f = GetGame().GetWorld().TraceMove(t, null);
		traff = "-";
		if (f < 1 && t.TraceEnt && t.TraceEnt.GetVObject())
			traff = FilePath.StripPath(t.TraceEnt.GetVObject().GetResourceName());
		return f;
	}

	static void Kollision()
	{
		foreach (int i, IEntity e : s_aEnt)
		{
			if (!e)
				continue;
			string r = "KOLLISION " + PLATS[i];
			string tr;
			array<string> prov = {"3.2 0.35 0 0 0.35 0", "0 0.35 -3.2 0 0.35 0", "1.35 3 0 1.35 0 0", "3 1.3 0 0 1.3 0", "3 2.4 0.2 0 2.4 0.2", "0 4 0 0 0 0", "3.2 3.6 0 -3.2 3.6 0"};
			foreach (string p : prov)
			{
				array<string> v = {};
				p.Split(" ", v, true);
				vector a = Vec(v, 0);
				vector b = Vec(v, 3);
				float f = Spar(e.CoordToParent(a), e.CoordToParent(b), 0.08, tr);
				vector q = a + (b - a) * f;
				if (f < 1)
					r += " | stopp " + V(q) + " " + tr;
				else
					r += " | fritt";
			}
			Say(r);
		}
	}

	static void Riv(IEntity e, string namn)
	{
		SCR_DamageManagerComponent c;
		if (e)
			c = SCR_DamageManagerComponent.Cast(e.FindComponent(SCR_DamageManagerComponent));
		if (e && (!c || !c.GetDefaultHitZone()))
			c = SCR_DamageManagerComponent.Cast(e.FindComponent(SCR_DestructionMultiPhaseComponent));
		if (!c || !c.GetDefaultHitZone())
		{
			string har;
			array<Managed> alla = {};
			if (e)
				e.FindComponents(GenericComponent, alla);
			foreach (Managed m : alla)
				har += " " + m.Type().ToString();
			Say("RIV " + namn + " ingen skada mojlig:" + har);
			return;
		}
		HitZone hz = c.GetDefaultHitZone();
		vector hp[3];
		hp[0] = e.GetOrigin();
		SCR_DamageContext ctx = new SCR_DamageContext(EDamageType.TRUE, hz.GetMaxHealth() * 3, hp, null, hz, Instigator.CreateInstigator(null), null, -1, -1);
		ctx.hitEntity = e;
		c.HandleDamage(ctx);
		Say("RIV " + namn);
	}

	static void Kvar(string sida, string nar, int i)
	{
		s_aFunna.Clear();
		GetGame().GetWorld().QueryEntitiesBySphere(s_aPos[i], 5, Samla);
		string r = sida + " kvar " + nar + " " + PLATS[i] + ": " + s_aFunna.Count().ToString();
		foreach (IEntity e : s_aFunna)
			r += " " + FilePath.StripPath(e.GetVObject().GetResourceName());
		Say(r);
	}

	static int Ljus(IEntity e, float lv, float radie, bool skugga = false)		// lv < 0: bara läs av lampans egen styrka
	{
		int n;
		LightEntity l = LightEntity.Cast(e);
		if (l)
		{
			SO_LampComponent k = SO_LampComponent.Cast(l.FindComponent(SO_LampComponent));
			if (lv < 0)
			{
				if (k)
					Say("LAMPA " + k.GetLevel().ToString(-1, 2) + " skugga " + l.IsCastShadow().ToString());
				else
					Say("FEL lampan saknar SO_LampComponent");
				return 1;
			}
			if (k)
				k.SetLevels(lv, lv);
			l.SetRadius(radie);
			l.SetCastShadow(skugga);
			n = 1;
		}
		for (IEntity b = e.GetChildren(); b; b = b.GetSibling())
			n += Ljus(b, lv, radie, skugga);
		return n;
	}

	static string s_sMat;
	static int s_iMatSlut, s_iProv;
	static float s_fFps, s_fRita, s_fGpu, s_fMax;

	//! Bildfrekvens: medel över mättiden
	static void Mat(int nu)
	{
		if (s_sMat.IsEmpty())
			return;
		ProfileData d = System.GetProfileData();
		if (d)
		{
			s_iProv++;
			s_fFps += d.FPS;
			s_fRita += d.RenderTimeMs;
			s_fGpu += d.GPUTimeMs;
			if (d.FrameTimeMs > s_fMax)
				s_fMax = d.FrameTimeMs;
		}
		if (nu < s_iMatSlut)
			return;
		float n = Math.Max(1, s_iProv);
		Say("FPS " + s_sMat + " fps " + (s_fFps / n).ToString(-1, 1) + " rita " + (s_fRita / n).ToString(-1, 2) + " gpu " + (s_fGpu / n).ToString(-1, 2) + " max " + s_fMax.ToString(-1, 2) + " prov " + s_iProv.ToString());
		s_sMat = "";
	}

	static void Wb()
	{
		int nu = System.GetTickCount();
		Mat(nu);
		if (nu < s_iNasta || s_bKlar)
			return;
		if (s_iSteg == 0)
		{
			if (!SCR_EditorManagerEntity.IsOpenedInstance())
				SCR_EditorManagerEntity.OpenInstance();
			if (!SCR_ManualCamera.Cast(GetGame().GetCameraManager().CurrentCamera()) && nu < s_iNasta + 60000)
				return;
			SCR_MenuEditorComponent meny = SCR_MenuEditorComponent.Cast(SCR_MenuEditorComponent.GetInstance(SCR_MenuEditorComponent, true));
			if (meny)
				meny.SetVisible(false, true);
		}
		if (s_iSteg >= s_aPlan.Count())
		{
			s_bKlar = true;
			Say("klar");
			return;
		}
		array<string> v = {};
		s_aPlan[s_iSteg].Split(" ", v, true);
		s_iSteg++;
		s_iNasta = nu + v[0].ToInt();
		int i = -1;
		if (v.Count() > 2)
			i = Nr(v[2]);
		if (v[1] == "ut")
			SattUt();
		else if (v[1] == "tid")
		{
			Tid(v[2].ToFloat());
		}
		else if (v[1] == "ned" && i >= 0 && s_aEnt[i])		// från låga sidan: avstånd, vinkel åt sidan, kamerahöjd, målhöjd
		{
			vector n = s_aNed[i];
			float a = v[4].ToFloat() * Math.DEG2RAD;
			vector d = Vector(n[0] * Math.Cos(a) - n[2] * Math.Sin(a), 0, n[0] * Math.Sin(a) + n[2] * Math.Cos(a));
			vector k = s_aPos[i] + d * v[3].ToFloat();
			k[1] = Y(k[0], k[2]) + v[5].ToFloat();
			Kam(k, s_aPos[i] + Vector(0, v[6].ToFloat(), 0));
		}
		else if (v[1] == "kam" && i >= 0 && s_aEnt[i])		// objektets egna koordinater
			Kam(s_aEnt[i].CoordToParent(Vec(v, 3)), s_aEnt[i].CoordToParent(Vec(v, 6)));
		else if (v[1] == "bild")
			Say("shot " + v[2]);
		else if (v[1] == "lista" && i >= 0)
			Lista("WB", v[3], s_aEnt[i], v[2]);
		else if (v[1] == "dorrar" && i >= 0)
			Dorrar(s_aEnt[i], v[3], v[4].ToFloat());
		else if (v[1] == "gang" && i >= 0)
			Gang(s_aEnt[i], v, 0.12);
		else if (v[1] == "gangute" && i >= 0)
			Gang(s_aEnt[i], v, 0.1);
		else if (v[1] == "yta" && i >= 0)
			Yta(s_aEnt[i], v);
		else if (v[1] == "komp" && i >= 0)
			Komp(s_aEnt[i]);
		else if (v[1] == "dekaler" && i >= 0 && s_aEnt[i])
		{
			array<string> dk = {};
			Dekaler(s_aEnt[i], dk);
			Say("DEKALER " + v[2] + " antal " + dk.Count().ToString());
			for (int d2 = 0; d2 < dk.Count() && d2 < 3; d2++)
				Say("DEKAL " + dk[d2]);
		}
		else if (v[1] == "flytta" && i >= 0 && s_aEnt[i])		// flytta <namn> <dx> <dz> <vridning>, som när Game Master flyttar det som redan står
			Flytta(s_aEnt[i], v[3].ToFloat(), v[4].ToFloat(), v[5].ToFloat());
		else if (v[1] == "ljus" && i >= 0 && s_aEnt[i])		// ljus <namn> <styrka> <räckvidd>
			Say(string.Format("ljus %1 antal %2", v[3], Ljus(s_aEnt[i], v[3].ToFloat(), v[4].ToFloat(), v.Count() > 5 && v[5] == "1")));
		else if (v[1] == "kollision")
			Kollision();
		else if (v[1] == "riv" && i >= 0)
			Riv(s_aEnt[i], v[2]);
		else if (v[1] == "radera" && i >= 0 && s_aEnt[i])
		{
			SCR_EditableEntityComponent ed = SCR_EditableEntityComponent.GetEditableEntity(s_aEnt[i]);
			if (ed)
				ed.Delete(true);
		}
		else if (v[1] == "mat")
		{
			s_sMat = v[2];
			s_iMatSlut = nu + 3000;
			s_iProv = 0;
			s_fFps = 0;
			s_fRita = 0;
			s_fGpu = 0;
			s_fMax = 0;
		}
		else if (v[1] == "kvar" && i >= 0)
			Kvar("WB", v[3], i);
	}

	// ---------------------------------------------------------------- server och klient
	static IEntity Hitta(int i, vector p)
	{
		s_aFunna.Clear();
		GetGame().GetWorld().QueryEntitiesBySphere(p, 4, Samla);
		foreach (IEntity e : s_aFunna)
		{
			if (!e.GetParent() && vector.DistanceXZ(e.GetOrigin(), p) < 0.5)
				return e;
		}
		return null;
	}

	static vector MpPlats(int i)
	{
		int rad = i / 14;
		int kol = i - rad * 14;
		vector p = Vector(1500 + 14 * kol, 0, 2840 + 16 * rad);
		if (OBJ[i].StartsWith("hus "))
			p = "1440 0 2840";
		if (OBJ[i].StartsWith("gard "))
			p = "1380 0 2840";
		p[1] = Y(p[0], p[2]);
		return p;
	}

	static void MpUt()
	{
		foreach (int i, string s : OBJ)
		{
			array<string> v = {};
			s.Split(" ", v, true);
			vector t[4];
			Math3D.AnglesToMatrix(Vector(40 * i, 0, 0), t);
			t[3] = MpPlats(i);
			SCR_PlacingEditorComponent.SpawnEntityResource(v[1], t);
		}
		Say("SERVER satt objekt");
	}

	// lampornas styrka: -100 = skriptet har inte kört (så ska det vara på en dedikerad server)
	static void Lampor(IEntity e, inout int n, inout float lag, inout float hog)
	{
		SO_LampComponent k = SO_LampComponent.Cast(e.FindComponent(SO_LampComponent));
		if (k)
		{
			n++;
			lag = Math.Min(lag, k.GetLevel());
			hog = Math.Max(hog, k.GetLevel());
		}
		for (IEntity b = e.GetChildren(); b; b = b.GetSibling())
			Lampor(b, n, lag, hog);
	}

	static void LampRapport(string sida)
	{
		int n;
		float lag = 999;
		float hog = -999;
		foreach (int i, string s : OBJ)
		{
			IEntity e = Hitta(i, MpPlats(i));
			if (e)
				Lampor(e, n, lag, hog);
		}
		Say("LAMPOR " + sida + " antal " + n.ToString() + " lag " + lag.ToString(-1, 2) + " hog " + hog.ToString(-1, 2));
	}

	static int Gardsdelar(vector p)
	{
		s_aFunna.Clear();
		GetGame().GetWorld().QueryEntitiesBySphere(p, 36, Samla);
		int n;
		foreach (IEntity e : s_aFunna)
		{
			if (e.GetPrefabData() && e.GetPrefabData().GetPrefabName().Contains("SO_"))		// delarna ligger under kompositionen
				n++;
		}
		return n;
	}

	static void MpLista(string sida, string nar)
	{
		foreach (int i, string s : OBJ)
		{
			Lista(sida, nar, Hitta(i, MpPlats(i)), s.Substring(0, s.IndexOf(" ")));
			if (!s.StartsWith("gard "))
				continue;
			int n = Gardsdelar(MpPlats(i));
			Say(sida + " " + nar + " gardens delar " + n.ToString());
		}
	}

	// alla dörrar och grindar: samma läge ska synas hos alla
	static void MpExtra(string sida, bool oppna)
	{
		foreach (int i, string s : OBJ)
		{
			string k = s.Substring(0, s.IndexOf(" "));
			IEntity e = Hitta(i, MpPlats(i));
			if (!e || (k != "Grind" && k != "hus" && k != "gard"))
				continue;
			float satt = -9;
			if (oppna)
				satt = 1;
			Dorrar(e, sida + " " + k, satt);
			if (k == "gard")
				Komp(e);
		}
	}

	static void Server()
	{
		array<int> sp = {};
		GetGame().GetPlayerManager().GetPlayers(sp);
		foreach (int id : sp)
		{
			if (s_mFas.Get(id) != 1)		// 1 = klienten är redo, 2 = har fått sin figur
				continue;
			s_mFas.Set(id, 2);
			vector p = MpPlats(0) + "-7 0 -3";
			p[1] = Y(p[0], p[2]) + 0.1;
			EntitySpawnParams ep = new EntitySpawnParams();
			ep.TransformMode = ETransformMode.WORLD;
			Math3D.AnglesToMatrix("65 0 0", ep.Transform);
			ep.Transform[3] = p;
			IEntity g = GetGame().SpawnEntityPrefab(Resource.Load(GUBBE), GetGame().GetWorld(), ep);
			SCR_PlayerController pc = SCR_PlayerController.Cast(GetGame().GetPlayerManager().GetPlayerController(id));
			if (pc && g)
				pc.SetInitialMainEntity(g);
			SCR_EditorManagerCore core = SCR_EditorManagerCore.Cast(SCR_EditorManagerCore.GetInstance(SCR_EditorManagerCore));
			if (core && core.GetEditorManager(id))
				core.GetEditorManager(id).Close(true, false);
			Say("SERVER gav spelare " + id.ToString() + " en figur " + (g != null).ToString());
			MpLista("SERVER", "ute");
			if (id > 1)
				Tid(13);
			MpExtra("SERVER", true);
		}
	}

	static void Klient()
	{
		int nu = System.GetTickCount();
		if (nu < s_iNasta || s_bKlar)
			return;
		SCR_PlayerController pc = SCR_PlayerController.Cast(GetGame().GetPlayerController());
		if (!pc)
			return;
		if (!ChimeraCharacter.Cast(pc.GetControlledEntity()))
		{
			if (pc.GetPlayerId() > 0)
			{
				Say("KLIENT redo, ber om en figur");
				pc.SO_MiKlar();
			}
			s_iNasta = nu + 5000;
			return;
		}
		if (s_iId == 0)
		{
			s_iId = pc.GetPlayerId();
			GetGame().GetCallqueue().CallLater(LampRapport, 4000, true, "KLIENT" + s_iId.ToString());
			s_iNasta = nu + 12000;
			return;
		}
		string jag = "KLIENT" + s_iId.ToString();
		int delar = Gardsdelar(MpPlats(OBJ.Count() - 2));		// gården är näst sist i listan
		if (s_iSteg == 0 && (delar < 60 || delar != s_iDelar) && s_iVantat < 90)		// en klient som ansluter får världen bit för bit
		{
			s_iDelar = delar;
			s_iVantat += 3;
			Say(jag + " laddar, delar " + delar.ToString());
			s_iNasta = nu + 3000;
			return;
		}
		s_iSteg++;
		if (s_iSteg == 1)
		{
			MpLista(jag, "ute");
			MpExtra(jag, false);
			Say("shot " + jag + "_ute");
			s_iNasta = nu + 6000;		// lampornas rapport hinner med före rivningen
		}
		else if (s_iSteg == 2 && System.IsCLIParam("soRiv"))
		{
			pc.SO_MiRiv();
			s_iNasta = nu + 13000;		// längre än lampans tidtagare
		}
		else
		{
			MpLista(jag, "slut");
			Say("shot " + jag + "_slut");
			Say("KLIENT klar");
			s_bKlar = true;
		}
	}

	static void MpRiv()
	{
		foreach (int i, string s : OBJ)
			Riv(Hitta(i, MpPlats(i)), s.Substring(0, s.IndexOf(" ")));
		GetGame().GetCallqueue().CallLater(MpLista, 5000, false, "SERVER", "rivet");
	}

	static void Starta()
	{
		if (s_bStart)
			return;
		s_bStart = true;
		if (!System.IsCLIParam("soMiljoMp"))
		{
			FileHandle f = FileIO.OpenFile("$profile:plan.txt", FileMode.READ);
			string r;
			while (f && !f.IsEOF())
			{
				r = "";
				f.ReadLine(r);
				if (!r.IsEmpty())
					s_aPlan.Insert(r);
			}
			if (f)
				f.Close();
			s_iNasta = System.GetTickCount() + 12000;
			GetGame().GetCallqueue().CallLater(Wb, 50, true);
		}
		else if (Replication.IsServer())
		{
			GetGame().GetCallqueue().CallLater(MpUt, 4000, false);
			GetGame().GetCallqueue().CallLater(Server, 1000, true);
			GetGame().GetCallqueue().CallLater(LampRapport, 15000, true, "SERVER");
		}
		else
			GetGame().GetCallqueue().CallLater(Klient, 100, true);
		Say("start server " + Replication.IsServer().ToString() + " plan " + s_aPlan.Count().ToString());
	}
}

modded class SCR_PlayerController
{
	void SO_MiKlar()
	{
		Rpc(SO_RpcMiKlar);
	}

	[RplRpc(RplChannel.Reliable, RplRcver.Server)]
	protected void SO_RpcMiKlar()
	{
		if (SO_ForskProv.s_mFas.Get(GetPlayerId()) == 0)
			SO_ForskProv.s_mFas.Set(GetPlayerId(), 1);
	}

	void SO_MiRiv()
	{
		Rpc(SO_RpcMiRiv);
	}

	[RplRpc(RplChannel.Reliable, RplRcver.Server)]
	protected void SO_RpcMiRiv()
	{
		SO_ForskProv.MpRiv();
	}
}

modded class SCR_BaseGameMode
{
	override void EOnInit(IEntity owner)
	{
		super.EOnInit(owner);
		if (GetGame().InPlayMode())
			SO_ForskProv.Starta();
	}
}
