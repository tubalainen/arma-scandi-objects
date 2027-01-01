// Prov av fontänen och Lommannen (tools\miljo\run_miljo.py lägger filen i ett tillfälligt addon, aldrig i modden).
// Sätter ut dem på samma sätt som Game Master gör: förhandsvisning, höjd och lutning efter marken, sedan SpawnEntityResource.
class SO_MiljoProv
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
	protected static int s_iFas, s_iBesok;		// sekunder i det här besöket, och vilket besök i ordningen
	static bool s_bStart, s_bKlar;
	static int s_iSteg, s_iNasta, s_iId;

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
	static bool Leta(float vill, out vector pos, out vector ned, out float grad)
	{
		BaseWorld w = GetGame().GetWorld();
		float hav = w.GetOceanBaseHeight();
		if (vill < 0)
			return LetaVatten(hav, pos, ned, grad);
		if (vill >= 300)
			return LetaStor(hav, pos, ned, grad, vill >= 400);
		if (vill >= 200)
			return LetaBy(hav, pos, ned, grad);
		if (vill >= 100)
			return LetaOjamn(hav, pos, ned, grad);
		float fritt = 11;
		if (vill > 0.55 && vill < 0.65)		// 0.6 = plan mark för ett helt torg
			fritt = 17;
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
			pos = Vector(x, y, z);
			bool nara = false;
			foreach (vector q : s_aPos)
			{
				if (vector.DistanceXZ(q, pos) < 40)
					nara = true;
			}
			if (nara)
				continue;
			s_aFunna.Clear();
			w.QueryEntitiesBySphere(pos, fritt, Samla);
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

	// En fri yta på 128 x 52 m för det stora torget. ned blir torgets riktning. ojamn: vanlig lite ojämn mark, annars så plan som möjligt.
	static bool LetaStor(float hav, out vector pos, out vector ned, out float grad, bool ojamn)
	{
		BaseWorld w = GetGame().GetWorld();
		float bast = 100000;
		for (int i = 0; i < 26000; i++)
		{
			int rad = i / 160;
			float x = 500 + 20 * (i - rad * 160);
			float z = 500 + 20 * rad;
			float y = Y(x, z);
			if (y < hav + 2)
				continue;
			bool nara = false;
			foreach (vector q : s_aPos)
			{
				if (vector.DistanceXZ(q, Vector(x, y, z)) < 150)
					nara = true;
			}
			if (nara)
				continue;
			for (int k = 0; k < 12; k++)
			{
				float a = k * Math.PI / 12;
				vector fram = Vector(Math.Sin(a), 0, Math.Cos(a));
				vector sida = Vector(fram[2], 0, -fram[0]);
				float varst = 0;
				for (int j = 0; j < 45; j++)
				{
					int rr = j / 9;
					vector ps = Vector(x, 0, z) + fram * ((j - rr * 9) * 16 - 64) + sida * (rr * 13 - 26);
					varst = Math.Max(varst, Math.AbsFloat(Y(ps[0], ps[2]) - y));
					if (varst > 1.6)
						break;
				}
				float betyg = varst;
				if (ojamn)
					betyg = Math.AbsFloat(varst - 0.9);
				if (varst > 1.6 || betyg >= bast)
					continue;
				s_iHinder = 0;
				for (int h = -2; h < 3; h++)
				{
					vector c = Vector(x, y, z) + fram * (h * 26);
					w.QueryEntitiesBySphere(c, 28, RaknaHinder);
				}
				if (s_iHinder > 0)
					continue;
				bast = betyg;
				pos = Vector(x, y, z);
				ned = fram;
				grad = varst;
			}
			if (bast < 0.12)
				break;
		}
		if (bast > 99999)
			return false;
		Say("STOR yta: markens hojd skiljer " + grad.ToString(-1, 2) + " m plats " + V(pos));
		return true;
	}

	static int s_iHus, s_iHinder;

	static bool RaknaHus(IEntity e)
	{
		if (SCR_DestructibleBuildingEntity.Cast(e))
			s_iHus++;
		return true;
	}

	// Allt som sticker upp mer än en halv meter är i vägen. Vägar och beläggning är platta.
	static bool RaknaHinder(IEntity e)
	{
		if (!e.GetVObject() || GenericTerrainEntity.Cast(e))
			return true;
		vector mi, ma;
		e.GetBounds(mi, ma);
		if (ma[1] - mi[1] > 0.5)
			s_iHinder++;
		return true;
	}

	static string Mark(float x, float z)
	{
		TraceParam t = new TraceParam();
		t.Start = Vector(x, Y(x, z) + 2.5, z);
		t.End = Vector(x, Y(x, z) - 1, z);
		t.Flags = TraceFlags.WORLD | TraceFlags.ENTS;
		if (GetGame().GetWorld().TraceMove(t, null) >= 1)
			return "";
		string m = t.TraceMaterial;
		m.ToLower();
		return m;
	}

	// Torget i en by: plan mark med minst fyra hus inom 45 m, inget i vägen inom 8 m, och så mycket hårdgjord yta som möjligt.
	static bool LetaBy(float hav, out vector pos, out vector ned, out float grad)
	{
		BaseWorld w = GetGame().GetWorld();
		int bast = -1;
		string material;
		int hus;
		for (int i = 0; i < 90000; i++)
		{
			int rad = i / 300;
			float x = 600 + 10 * (i - rad * 300);
			float z = 600 + 10 * rad;
			float y = Y(x, z);
			if (y < hav + 2)
				continue;
			float varst = 0;
			for (int k = 0; k < 8; k++)
				varst = Math.Max(varst, Math.AbsFloat(Y(x + Math.Cos(k * Math.PI / 4) * 7, z + Math.Sin(k * Math.PI / 4) * 7) - y));
			if (varst > 0.55)
				continue;
			vector p = Vector(x, y, z);
			s_iHus = 0;
			w.QueryEntitiesBySphere(p, 45, RaknaHus);
			if (s_iHus < 4)
				continue;
			s_iHinder = 0;
			w.QueryEntitiesBySphere(p, 8, RaknaHinder);
			if (s_iHinder > 0)
				continue;
			int hard = 0;
			for (int k2 = 0; k2 < 25; k2++)
			{
				int led = k2 / 5;
				string m = Mark(x + (k2 - led * 5 - 2) * 3, z + (led - 2) * 3);
				if (m.Contains("asphalt") || m.Contains("cobble") || m.Contains("concrete") || m.Contains("pav") || m.Contains("gravel") || m.Contains("tile") || m.Contains("stone"))
					hard++;
			}
			if (hard <= bast)
				continue;
			bast = hard;
			pos = p;
			hus = s_iHus;
			material = Mark(x, z);
		}
		if (bast < 0)
			return false;
		ned = "0 0 1";
		grad = 200;
		Say("BY hard yta " + bast.ToString() + " av 25 punkter, " + hus.ToString() + " hus inom 45 m, mark " + material + " plats " + V(pos));
		return true;
	}

	// Vanlig, lite ojämn mark för färdiga platser: marken går upp och ned 0.15 till 0.45 m kring planet inom 9 m, och lutar högst 3 grader.
	static bool LetaOjamn(float hav, out vector pos, out vector ned, out float grad)
	{
		BaseWorld w = GetGame().GetWorld();
		for (int i = 0; i < 40000; i++)
		{
			int rad = i / 200;
			float x = 700 + 13 * (i - rad * 200);
			float z = 700 + 13 * rad;
			float y = Y(x, z);
			if (y < hav + 4)
				continue;
			float gx = (Y(x + 9, z) - Y(x - 9, z)) / 18;
			float gz = (Y(x, z + 9) - Y(x, z - 9)) / 18;
			float g = Math.Atan2(Math.Sqrt(gx * gx + gz * gz), 1) * Math.RAD2DEG;
			if (g > 3)
				continue;
			float varst = 0;
			for (int k = 0; k < 24; k++)
			{
				float a = k * Math.PI / 6;
				float r = 9;
				if (k >= 12)
					r = 5;
				float dx = Math.Cos(a) * r;
				float dz = Math.Sin(a) * r;
				varst = Math.Max(varst, Math.AbsFloat(Y(x + dx, z + dz) - y - gx * dx - gz * dz));
			}
			if (varst < 0.15 || varst > 0.45)
				continue;
			pos = Vector(x, y, z);
			bool nara = false;
			foreach (vector q : s_aPos)
			{
				if (vector.DistanceXZ(q, pos) < 60)
					nara = true;
			}
			if (nara)
				continue;
			s_aFunna.Clear();
			w.QueryEntitiesBySphere(pos, 17, Samla);
			if (s_aFunna.Count() > 0)
				continue;
			ned = Vector(-gx, 0, -gz);
			if (ned.LengthSq() < 0.0001)
				ned = "0 0 1";
			ned = ned.Normalized();
			grad = g;
			Say("OJAMNT " + varst.ToString(-1, 2) + " m kring planet");
			return true;
		}
		return false;
	}

	// Bryggan: strandkant där det blir 1,2-2,6 m djupt 8 m ut. pos = 4 m ut i vattenytan, ned = rakt ut från land
	static bool LetaVatten(float hav, out vector pos, out vector ned, out float grad)
	{
		BaseWorld w = GetGame().GetWorld();
		for (int i = 0; i < 40000; i++)
		{
			int rad = i / 200;
			float x = 700 + 13 * (i - rad * 200);
			float z = 700 + 13 * rad;
			float y = Y(x, z);
			if (y < hav + 0.15 || y > hav + 0.6)
				continue;
			vector g = Vector(-(Y(x + 3, z) - Y(x - 3, z)), 0, -(Y(x, z + 3) - Y(x, z - 3)));
			if (g.LengthSq() < 0.0001)
				continue;
			g = g.Normalized();
			float d = hav - Y(x + g[0] * 8, z + g[2] * 8);
			if (d < 1.2 || d > 2.6 || Y(x - g[0] * 4, z - g[2] * 4) > hav + 1.5)
				continue;
			pos = Vector(x + g[0] * 4, hav, z + g[2] * 4);
			s_aFunna.Clear();
			w.QueryEntitiesBySphere(pos, 8, Samla);
			if (s_aFunna.Count() > 0)
				continue;
			ned = g;
			grad = -1;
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
			bool ok = Leta(v[2].ToFloat(), p, ned, g);
			s_aPos.Insert(p);
			s_aNed.Insert(ned);
			s_aGrad.Insert(g);
			if (!ok)
			{
				s_aEnt.Insert(null);
				Say("FEL ingen plats " + s);
				continue;
			}
			if (v[2].ToFloat() < 0 || v[2].ToFloat() >= 300)
				v[3] = (Math.Atan2(ned[0], ned[2]) * Math.RAD2DEG).ToString();
			IEntity e = SomGameMaster(Res(v[1]), p, v[3].ToFloat());
			s_aEnt.Insert(e);
			if (!e)
			{
				Say("FEL inte utsatt " + s);
				continue;
			}
			vector m[4];
			e.GetWorldTransform(m);
			float lut = Math.Acos(Math.Clamp(m[1][1], -1, 1)) * Math.RAD2DEG;
			Say("UTE " + v[0] + " mark " + g.ToString(-1, 1) + " grader, objektet lutar " + lut.ToString(-1, 2) + " grader, hojd over mark " + (m[3][1] - Y(m[3][0], m[3][2])).ToString(-1, 3) + " yaw " + Math3D.MatrixToAngles(m)[0].ToString(-1, 0) + " plats " + V(p));
			if (v[1] == "kedja" || v[1] == "gard" || v[1] == "rabrak")
				Rad(e, v[1], v[3].ToFloat());
			float yaw = v[3].ToFloat();
			if (v[1] == "gardhorn")
			{
				Granne(e, "gardh", "-2 0 0", yaw, "-1 0.6 0", "1 0.6 0");
				Granne(e, "gardv", "0 0 2", yaw - 90, "0 0.6 1", "-1 0.6 0");
			}
			if (v[1] == "rabhorn")
			{
				Granne(e, "rabrak", "-1.9 0 0", yaw, "-0.9 0.1 0", "1 0.1 0");
				Granne(e, "rabande", "0 0 0.9", yaw - 90, "0 0.1 0.9", "0 0.1 0");
			}
			if (v[1] == "grind")
			{
				Granne(e, "gardh", "2.4 0 0", yaw, "1.4 0.6 0", "-1 0.6 0");
				Granne(e, "gardv", "-2.4 0 0", yaw, "-1.4 0.6 0", "1 0.6 0");
			}
		}
	}

	// Två stolpar till i rad, 2 m isär som spelaren skulle ställa dem: hur nära hamnar kedjans ände nästa stolpes ögla?
	static void Rad(IEntity e, string kort, float yaw)
	{
		if (kort == "gard")
		{
			Granne(e, "gardv", "2 0 0", yaw, "1 0.6 0", "-1 0.6 0");
			Granne(e, "gardh", "-2 0 0", yaw, "-1 0.6 0", "1 0.6 0");
			return;
		}
		for (int i = 0; i < 2; i++)
		{
			if (!e)
				return;
			if (kort == "kedja")
				e = Granne(e, kort, "2 0 0", yaw, "1.894 0.682 0", "-0.106 0.682 0");
			else
				e = Granne(e, kort, "2 0 0", yaw, "1 0.1 0", "-1 0.1 0");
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

	static void Grind(IEntity e, bool oppna)
	{
		array<IEntity> L = {};
		Alla(e, L);
		foreach (IEntity x : L)
		{
			DoorComponent d = DoorComponent.Cast(x.FindComponent(DoorComponent));
			if (!d)
				continue;
			if (oppna)
				d.SetControlValue(1, RplId.Invalid());
			Say("GRIND lage " + d.GetControlValue().ToString() + " vinkel " + x.GetLocalYawPitchRoll()[0].ToString(-1, 1));
		}
	}

	static void Lampor(string nar)
	{
		foreach (int i, IEntity e : s_aEnt)
		{
			if (!e)
				continue;
			array<IEntity> L = {};
			Alla(e, L);
			foreach (IEntity x : L)
			{
				LightEntity l = LightEntity.Cast(x);
				if (l)
					Say("LAMPA " + nar + " " + PLATS[i] + " tand " + l.IsEnabled().ToString() + " vid " + V(e.CoordToLocal(l.GetOrigin())));
			}
		}
	}

	static void Kam(vector a, vector b)
	{
		SCR_ManualCamera mc = SCR_ManualCamera.Cast(GetGame().GetCameraManager().CurrentCamera());
		if (!mc)
			return;
		a[1] = Math.Max(a[1], Y(a[0], a[2]) + 0.35);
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
	}

	static void Vind(float fart)
	{
		ChimeraWorld cw = ChimeraWorld.CastFrom(GetGame().GetWorld());
		if (!cw || !cw.GetTimeAndWeatherManager())
			return;
		TimeAndWeatherManagerEntity tw = cw.GetTimeAndWeatherManager();
		tw.SetWindDirectionOverride(true, 60);
		tw.SetWindSpeedOverride(true, fart);
		Say("VIND " + tw.GetWindSpeed().ToString() + " overstyrd " + tw.IsWindSpeedOverridden().ToString());
	}

	// en ren modell i en vanlig entitet, eller en prefab, x meter från plats i
	static void Modell(int i, float x, float z, ResourceName res, float h = 0, float vand = 0)
	{
		vector p = s_aPos[i] + Vector(x, 0, z);
		p[1] = Y(p[0], p[2]);
		EntitySpawnParams ep = new EntitySpawnParams();
		ep.TransformMode = ETransformMode.WORLD;
		Math3D.AnglesToMatrix(Vector(0, 0, vand), ep.Transform);
		p[1] = p[1] + h;
		ep.Transform[3] = p;
		Resource r = Resource.Load(res);
		IEntity e;
		if (res.EndsWith(".et"))
			e = GetGame().SpawnEntityPrefab(r, GetGame().GetWorld(), ep);
		else
		{
			e = GetGame().SpawnEntity(GenericEntity, GetGame().GetWorld(), ep);
			if (e)
				e.SetObject(r.GetResource().ToVObject(), "");
		}
		Say("MODELL " + FilePath.StripPath(res) + " " + (e && e.GetVObject() != null).ToString());
	}

	// Till listbilderna: tar bort det som står på plats i och ställer ett annat objekt där, vridet så att framsidan får sol
	static void Stall(int i, float yaw, ResourceName res)
	{
		if (s_aEnt[i])
			SCR_EntityHelper.DeleteEntityAndChildren(s_aEnt[i]);
		EntitySpawnParams ep = new EntitySpawnParams();
		ep.TransformMode = ETransformMode.WORLD;
		Math3D.AnglesToMatrix(Vector(yaw, 0, 0), ep.Transform);
		vector p = s_aPos[i];
		p[1] = Y(p[0], p[2]);
		ep.Transform[3] = p;
		s_aEnt[i] = GetGame().SpawnEntityPrefab(Resource.Load(res), GetGame().GetWorld(), ep);
		Say("STALL " + FilePath.StripPath(res) + " " + (s_aEnt[i] != null).ToString());
	}

	static void Vader(string namn)
	{
		ChimeraWorld cw = ChimeraWorld.CastFrom(GetGame().GetWorld());
		if (!cw || !cw.GetTimeAndWeatherManager())
			return;
		cw.GetTimeAndWeatherManager().ForceWeatherTo(true, namn);
		Say("VADER " + namn);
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
		if (!c || !c.GetDefaultHitZone())
		{
			Say("RIV " + namn + " ingen skada mojlig");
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

	// ---------------------------------------------------------------- det stora torget
	static int s_iAntal;

	static bool RaknaVara(IEntity e)
	{
		if (e.GetVObject() && FilePath.StripPath(e.GetVObject().GetResourceName()).StartsWith("SO_"))
			s_iAntal++;
		return true;
	}

	static void Antal(string sida, string namn, vector p)
	{
		s_iAntal = 0;
		GetGame().GetWorld().QueryEntitiesBySphere(p, 75, RaknaVara);
		Say("ANTAL " + sida + " " + namn + " " + s_iAntal.ToString());
	}

	// Riv torget del för del, som när spelare skjuter sönder det
	static void RivDelar(IEntity e, string namn)
	{
		SCR_EditorLinkComponent lk;
		if (e)
			lk = SCR_EditorLinkComponent.Cast(e.FindComponent(SCR_EditorLinkComponent));
		if (!lk || !lk.GetLinkedChildren())
		{
			Say("FEL inga delar att riva " + namn);
			return;
		}
		foreach (int i, IEntity d : lk.GetLinkedChildren())
		{
			if (d)
				GetGame().GetCallqueue().CallLater(Riv, 30 * i, false, d, namn + "_" + i.ToString());
		}
	}

	static void TaBort(IEntity e, string namn)
	{
		SCR_EditableEntityComponent ed = SCR_EditableEntityComponent.GetEditableEntity(e);
		if (ed)
			Say("TABORT " + namn + " " + ed.Delete(true).ToString());
		else
			Say("FEL gar inte att ta bort " + namn);
	}

	// Golvets kant runt om: hur högt över marken är ovansidan? Undersidan ligger 0,6 m under origo, så kanten svävar om marken är lägre än så.
	static void Kant(IEntity e)
	{
		float lagst = 1000;
		float hogst = -1000;
		float under = -1000;
		for (int k = 0; k < 180; k++)
		{
			float s = k * 2;
			vector q = Vector(26.2, 0, s - 64);
			if (s >= 128)
				q = Vector(s - 128 - 26, 0, 64.2);
			if (s >= 180)
				q = Vector(-26.2, 0, s - 180 - 64);
			if (s >= 308)
				q = Vector(s - 308 - 26, 0, -64.2);
			vector w = e.CoordToParent(q);
			float mark = Y(w[0], w[2]);
			lagst = Math.Min(lagst, w[1] + 0.106 - mark);
			hogst = Math.Max(hogst, w[1] + 0.106 - mark);
			under = Math.Max(under, w[1] - 0.6 - mark);
		}
		Say("KANT ovansidan over marken " + lagst.ToString(-1, 3) + " till " + hogst.ToString(-1, 3) + " m, undersidan som hogst " + under.ToString(-1, 3) + " m");
	}

	static IEntity s_Bil, s_Gubbe;
	static int s_iKor;
	static vector s_vFram;

	static IEntity SattVid(ResourceName r, vector p, vector vinkel)
	{
		EntitySpawnParams ep = new EntitySpawnParams();
		ep.TransformMode = ETransformMode.WORLD;
		Math3D.AnglesToMatrix(vinkel, ep.Transform);
		ep.Transform[3] = p;
		return GetGame().SpawnEntityPrefab(Resource.Load(r), GetGame().GetWorld(), ep);
	}

	// En bil rullar från marken utanför, över kanten och in på stenen. En gubbe släpps ner på stenen.
	static void Bil(IEntity e)
	{
		vector a = e.CoordToParent("9 0 -72");
		a[1] = Y(a[0], a[2]) + 0.4;
		vector g = e.CoordToParent("-6 0.6 10");
		s_vFram = e.VectorToParent("0 0 1");
		s_Bil = SattVid("{259EE7B78C51B624}Prefabs/Vehicles/Wheeled/UAZ469/UAZ469.et", a, Vector(e.GetYawPitchRoll()[0], 0, 0));
		s_Gubbe = SattVid(GUBBE, g, Vector(e.GetYawPitchRoll()[0], 0, 0));
		s_iKor = 0;
		Say("BIL ute " + (s_Bil != null).ToString() + " gubbe " + (s_Gubbe != null).ToString());
		GetGame().GetCallqueue().CallLater(Kor, 50, true, e);
	}

	static void Kor(IEntity e)
	{
		s_iKor++;
		if (!s_Bil || !e || s_iKor > 200)
		{
			GetGame().GetCallqueue().Remove(Kor);
			return;
		}
		Physics ph = s_Bil.GetPhysics();
		if (ph && s_iKor > 60 && s_iKor < 160)
		{
			ph.SetActive(ActiveState.ACTIVE);
			vector v = s_vFram * 6;
			v[1] = ph.GetVelocity()[1];
			ph.SetVelocity(v);
		}
		int rest = s_iKor - (s_iKor / 10) * 10;
		if (rest != 0)
			return;
		vector b = e.CoordToLocal(s_Bil.GetOrigin());
		string r = "BIL " + s_iKor.ToString() + " z " + b[2].ToString(-1, 2) + " hojd over torgets origo " + b[1].ToString(-1, 3) + " lutning " + s_Bil.GetYawPitchRoll()[1].ToString(-1, 1) + " " + s_Bil.GetYawPitchRoll()[2].ToString(-1, 1);
		if (s_Gubbe)
			r += " | gubben " + e.CoordToLocal(s_Gubbe.GetOrigin())[1].ToString(-1, 3);
		Say(r);
	}

	// Som när en Game Master drar i en sammansatt plats (SCR_TransformingEditorComponent): varje del behåller sin höjd över marken.
	// SetTransformWithChildren är "snäpp mot marken" och behåller i stället höjdskillnaderna från den gamla platsen.
	static void Dra(SCR_EditableEntityComponent ed, vector t[4])
	{
		set<SCR_EditableEntityComponent> alla = new set<SCR_EditableEntityComponent>();
		alla.Insert(ed);
		EntitySpawnParams sp = new EntitySpawnParams();
		ed.GetOwner().GetWorldTransform(sp.Transform);
		ResourceName mat;
		SCR_RefPreviewEntity r = SCR_RefPreviewEntity.Cast(SCR_RefPreviewEntity.SpawnPreviewFromEditableEntities(alla, "SCR_RefPreviewEntity", GetGame().GetWorld(), sp, mat, EPreviewEntityFlag.IGNORE_PREFAB | EPreviewEntityFlag.ONLY_EDITABLE));
		if (!r)
		{
			Say("FEL ingen forhandsbild att dra");
			return;
		}
		SCR_EditorPreviewParams par = SCR_EditorPreviewParams.CreateParams(t, verticalMode: EEditorTransformVertical.TERRAIN);
		r.ApplyReference(par);
		delete r;
	}

	static void Flytta(int i, float dx, float dz, float vrid)
	{
		IEntity e = s_aEnt[i];
		SCR_EditableEntityComponent ed = SCR_EditableEntityComponent.GetEditableEntity(e);
		Lista("WB", "fore_flytt", e, PLATS[i]);
		vector t[4];
		e.GetWorldTransform(t);
		vector a = Math3D.MatrixToAngles(t);
		a[0] = a[0] + vrid;
		vector p = t[3] + Vector(dx, 0, dz);
		p[1] = Y(p[0], p[2]);
		Math3D.AnglesToMatrix(a, t);
		t[3] = p;
		bool ok = true;
		SCR_EditorLinkComponent lk = SCR_EditorLinkComponent.Cast(e.FindComponent(SCR_EditorLinkComponent));
		if (lk)
			Dra(ed, t);
		else if (ed)
			ok = ed.SetTransform(t, true);
		else		// grundfilen: som när ett skript flyttar den
		{
			e.SetWorldTransform(t);
			e.Update();
		}
		s_aPos[i] = p;
		Say("FLYTT " + PLATS[i] + " " + ok.ToString() + " till " + V(e.GetOrigin()) + " vridning " + e.GetYawPitchRoll()[0].ToString(-1, 1));
		Lista("WB", "efter_flytt", e, PLATS[i]);
	}

	static void Delar(IEntity e, string namn)
	{
		SCR_EditorLinkComponent lk = SCR_EditorLinkComponent.Cast(e.FindComponent(SCR_EditorLinkComponent));
		if (!lk || !lk.GetLinkedChildren())
		{
			Say("FEL torget har inga delar");
			return;
		}
		foreach (int i, IEntity d : lk.GetLinkedChildren())
		{
			if (!d)
			{
				Say("DEL " + namn + " " + i.ToString() + " borta");
				continue;
			}
			vector m[4];
			d.GetWorldTransform(m);
			Say("DEL " + namn + " " + i.ToString() + " " + FilePath.StripPath(d.GetPrefabData().GetPrefabName()) + " lutar " + (Math.Acos(Math.Clamp(m[1][1], -1, 1)) * Math.RAD2DEG).ToString(-1, 2) + " hojd over mark " + (m[3][1] - Y(m[3][0], m[3][2])).ToString(-1, 3) + " egen " + (SCR_EditableEntityComponent.GetEditableEntity(d) != null).ToString());
		}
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

	static void Wb()
	{
		int nu = System.GetTickCount();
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
		else if (v[1] == "klocka")
		{
			GameSignalsManager sm = GetGame().GetSignalsManager();
			ChimeraWorld kw = ChimeraWorld.CastFrom(GetGame().GetWorld());
			Say("KLOCKA signal " + sm.GetSignalValue(sm.AddOrFindSignal("TimeOfDay")).ToString() + " spelets tid " + kw.GetTimeAndWeatherManager().GetTimeOfTheDay().ToString());
		}
		else if (v[1] == "fps")
			Say("FPS WB " + v[2] + " " + System.GetFPS().ToString());
		else if (v[1] == "vind")
			Vind(v[2].ToFloat());
		else if (v[1] == "vader")
			Vader(v[2]);
		else if (v[1] == "stall" && i >= 0)
			Stall(i, v[3].ToFloat(), v[4]);
		else if (v[1] == "modell")
			{
			if (v.Count() > 7)
				Modell(i, v[3].ToFloat(), v[4].ToFloat(), v[5], v[6].ToFloat(), v[7].ToFloat());
			else
				Modell(i, v[3].ToFloat(), v[4].ToFloat(), v[5]);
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
		else if (v[1] == "mark" && i >= 0)		// världens riktningar, höjd över marken
		{
			vector a = s_aPos[i] + Vec(v, 3);
			vector b = s_aPos[i] + Vec(v, 6);
			a[1] = Y(a[0], a[2]) + v[4].ToFloat();
			b[1] = Y(b[0], b[2]) + v[7].ToFloat();
			Kam(a, b);
		}
		else if (v[1] == "plats" && i >= 0)		// bestämd plats i världen i stället för den som söktes fram (flygfältets hårda, plana yta); ställ dit något med stall eller modell
		{
			vector ny = Vector(v[3].ToFloat(), 0, v[4].ToFloat());
			ny[1] = Y(ny[0], ny[2]);
			s_aPos[i] = ny;
			Say("PLATSBYTE " + v[2] + " till " + V(s_aPos[i]));
		}
		else if (v[1] == "bild")
			Say("shot " + v[2]);
		else if (v[1] == "lista" && i >= 0)
			Lista("WB", v[3], s_aEnt[i], v[2]);
		else if (v[1] == "lampor")
			Lampor(v[2]);
		else if (v[1] == "oppna" && i >= 0)
			Grind(s_aEnt[i], true);
		else if (v[1] == "grind" && i >= 0)
			Grind(s_aEnt[i], false);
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
		else if (v[1] == "rest")		// namn, x, z: allt med en modell inom 25 m från en plats i världen
		{
			vector rp = Vector(v[3].ToFloat(), 0, v[4].ToFloat());
			rp[1] = Y(rp[0], rp[2]);
			s_aFunna.Clear();
			GetGame().GetWorld().QueryEntitiesBySphere(rp, 25, Samla);
			string rr;
			foreach (int ri, IEntity re : s_aFunna)
			{
				if (ri < 6)
					rr += " " + FilePath.StripPath(re.GetVObject().GetResourceName());
			}
			Say("REST " + v[2] + " " + s_aFunna.Count().ToString() + rr);
		}
		else if (v[1] == "kvar" && i >= 0)
			Kvar("WB", v[3], i);
		else if (v[1] == "granne" && i >= 0 && s_aEnt[i])		// plats, objekt, x, z, vridning: en del till intill
		{
			array<string> pl = {};
			PLATS[i].Split(" ", pl, true);
			Granne(s_aEnt[i], v[3], Vector(v[4].ToFloat(), 0, v[5].ToFloat()), pl[3].ToFloat() + v[6].ToFloat(), vector.Zero, vector.Zero);
		}
		else if (v[1] == "delar" && i >= 0 && s_aEnt[i])		// torget: hur varje del står
			Delar(s_aEnt[i], PLATS[i]);
		else if (v[1] == "rivdel" && i >= 0 && s_aEnt[i])		// torget: riv en enda del
		{
			SCR_EditorLinkComponent lk = SCR_EditorLinkComponent.Cast(s_aEnt[i].FindComponent(SCR_EditorLinkComponent));
			if (lk && lk.GetLinkedChildren())
				Riv(lk.GetLinkedChildren()[v[3].ToInt()], v[2]);
		}
		else if (v[1] == "rivalla" && i >= 0)
			RivDelar(s_aEnt[i], v[2]);
		else if (v[1] == "tabort" && i >= 0)
			TaBort(s_aEnt[i], v[2]);
		else if (v[1] == "antal" && i >= 0)
			Antal("WB", v[2] + " " + v[3], s_aPos[i]);
		else if (v[1] == "kant" && i >= 0 && s_aEnt[i])
			Kant(s_aEnt[i]);
		else if (v[1] == "bil" && i >= 0 && s_aEnt[i])
			Bil(s_aEnt[i]);
		else if (v[1] == "flytta" && i >= 0 && s_aEnt[i])		// plats, dx, dz, vridning: som när en Game Master flyttar och vrider
			Flytta(i, v[3].ToFloat(), v[4].ToFloat(), v[5].ToFloat());
		else if (v[1] == "gang" && i >= 0 && s_aEnt[i])		// plats, namn, sex tal: hur långt en gubbes kapsel kommer
		{
			string tr;
			vector ga = Vec(v, 4);
			vector gb = Vec(v, 7);
			float gf = Spar(s_aEnt[i].CoordToParent(ga), s_aEnt[i].CoordToParent(gb), 0.28, tr);
			Say("GANG " + v[2] + " " + v[3] + " " + (gf * 100).ToString(-1, 0) + " procent, stopp " + V(ga + (gb - ga) * gf) + " " + tr);
		}
	}

	// ---------------------------------------------------------------- server och klient
	static IEntity Hitta(int i, vector p)
	{
		s_aFunna.Clear();
		float radie = 4;
		if (OBJ[i].StartsWith("torg") || OBJ[i].StartsWith("restorg"))		// ett torg kan vara tomt i mitten: närmaste del står längre bort än 4 m
			radie = Math.Max(4, TorgRadie(OBJ[i].Substring(0, OBJ[i].IndexOf(" "))));
		GetGame().GetWorld().QueryEntitiesBySphere(p, radie, Samla);
		foreach (IEntity e : s_aFunna)
		{
			if (!e.GetParent() && vector.DistanceXZ(e.GetOrigin(), p) < 0.5)
				return e;
			IEntity r = e.GetRootParent();		// torget: roten har ingen egen modell
			if (r && r != e && !r.GetVObject() && vector.DistanceXZ(r.GetOrigin(), p) < 0.5)
				return r;
		}
		return null;
	}

	// Hur stort torget är. 0 = inget torg.
	static float TorgRadie(string k)
	{
		if (k == "torgstor")
			return 19.5;
		if (k == "torg" || k == "domring")
			return 13;
		if (k == "torglilla")
			return 9;
		if (k.StartsWith("restorg"))
			return 75;
		return 0;
	}

	// Ett torgs delar blir egna objekt när det ställs ut. Räkna därför alla våra modeller på torgets yta.
	static void ListaTorg(string sida, string nar, int i, string k)
	{
		vector p = MpPlats(i);
		s_aFunna.Clear();
		GetGame().GetWorld().QueryEntitiesBySphere(p, TorgRadie(k), Samla);
		int n;
		foreach (IEntity e : s_aFunna)
		{
			string mn = FilePath.StripPath(e.GetVObject().GetResourceName());
			if (mn.StartsWith("SO_") && !mn.EndsWith(".ptc"))		// vatteneffekten finns bara hos spelarna
				n++;
		}
		string r = " delar " + n.ToString();
		if (n == 0)
			r = " saknas";
		Say(sida + " " + nar + " " + k + r);
	}

	static vector MpPlats(int i)
	{
		int rad = i / 14;
		if (OBJ[i].StartsWith("restorg"))		// 52 x 128 m: två egna platser, nära de andra så att spelarna har dem inom synhåll
		{
			vector s = "1340 0 2880";
			if (OBJ[i].StartsWith("restorgsten "))
				s = "1340 0 2720";
			s[1] = Y(s[0], s[2]);
			return s;
		}
		if (OBJ[i].StartsWith("torg ") || OBJ[i].StartsWith("torgstor ") || OBJ[i].StartsWith("torglilla ") || OBJ[i].StartsWith("domring "))		// 12-30 meter breda: får en egen plats
		{
			vector q = "1475 0 2850";
			if (OBJ[i].StartsWith("domring "))
				q = "1435 0 2885";
			if (OBJ[i].StartsWith("torgstor "))
				q = "1435 0 2850";
			if (OBJ[i].StartsWith("torglilla "))
				q = "1475 0 2880";
			q[1] = Y(q[0], q[2]);
			return q;
		}
		vector p = Vector(1500 + 14 * (i - rad * 14), 0, 2840 + 16 * rad);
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

	static const vector MPFLYTT = "0 0 5";		// dit servern flyttar några objekt medan båda spelarna är inne
	static const ref array<string> MPFLYTTAS = {"font", "dammros", "torgkl", "kgrind", "lykt1", "stand", "restorg", "restorgsten"};

	static IEntity HittaMp(int i)
	{
		IEntity e = Hitta(i, MpPlats(i));
		if (!e)
			e = Hitta(i, MpPlats(i) + MPFLYTT);
		return e;
	}

	static IEntity HittaKort(string kort)
	{
		foreach (int i, string s : OBJ)
		{
			if (s.StartsWith(kort + " "))
				return HittaMp(i);
		}
		return null;
	}

	static void MpFlytta()
	{
		foreach (int i, string s : OBJ)
		{
			string k = s.Substring(0, s.IndexOf(" "));
			if (!MPFLYTTAS.Contains(k))
				continue;
			IEntity e = Hitta(i, MpPlats(i));
			SCR_EditableEntityComponent ed = SCR_EditableEntityComponent.GetEditableEntity(e);
			if (!ed)
			{
				Say("FEL gar inte att flytta " + k);
				continue;
			}
			vector t[4];
			e.GetWorldTransform(t);
			t[3] = t[3] + MPFLYTT;
			t[3][1] = Y(t[3][0], t[3][2]);
			if (SCR_EditorLinkComponent.Cast(e.FindComponent(SCR_EditorLinkComponent)))
			{
				Dra(ed, t);
				Say("SERVER flyttar " + k + " med delar");
				continue;
			}
			Say("SERVER flyttar " + k + " " + ed.SetTransform(t, true).ToString());
		}
	}

	static void MpLista(string sida, string nar)
	{
		Say("FPS " + sida + " " + nar + " " + System.GetFPS().ToString());
		foreach (int i, string s : OBJ)
		{
			string k = s.Substring(0, s.IndexOf(" "));
			if (TorgRadie(k) > 0)
			{
				ListaTorg(sida, nar, i, k);
				continue;
			}
			IEntity e = HittaMp(i);
			Lista(sida, nar, e, k);
			if (e && MPFLYTTAS.Contains(k))
				Say("PLATS " + sida + " " + nar + " " + k + " z " + (e.GetOrigin()[2] - MpPlats(i)[2]).ToString(-1, 2));
		}
	}

	static void Gm(bool oppen)
	{
		SCR_EditorManagerEntity ed = SCR_EditorManagerEntity.GetInstance();
		if (!ed)
		{
			Say("FEL ingen Game Master");
			return;
		}
		if (oppen)
			ed.Open(false);
		else
			ed.Close(false);
	}

	static string GmLage()
	{
		SCR_EditorManagerEntity ed = SCR_EditorManagerEntity.GetInstance();
		return " GM oppen " + (ed && ed.IsOpened()).ToString();
	}

	// grinden och lyktorna: samma läge ska synas hos alla
	static void MpExtra(string sida, bool oppna)
	{
		foreach (int i, string s : OBJ)
		{
			string k = s.Substring(0, s.IndexOf(" "));
			IEntity e = HittaMp(i);
			if (!e)
				continue;
			if (k == "grind" || k == "kgrind")
			{
				Say("EXTRA " + sida + " " + k);
				Grind(e, oppna);
			}
			if (k != "lykt1" && k != "lykt2")
				continue;
			array<IEntity> L = {};
			Alla(e, L);
			foreach (IEntity x : L)
			{
				LightEntity l = LightEntity.Cast(x);
				if (l)
					Say("EXTRA " + sida + " " + k + " lampa tand " + l.IsEnabled().ToString());
				if (x.FindComponent(SO_LanternSwayComponent))		// olika vinklar vid olika tider = den vajar hos spelaren
					Say("EXTRA " + sida + " " + k + " vinkel " + V(x.GetLocalAngles()));
			}
		}
	}

	static void Server()
	{
		array<int> sp = {};
		GetGame().GetPlayerManager().GetPlayers(sp);
		if (sp.IsEmpty() && s_iFas > 0)		// spelaren har kopplat från: nästa är ett nytt besök. Bara en spelare åt gången (ägaren 2026-12-31: ett spelfönster)
		{
			s_iFas = 0;
			Say("SERVER tom efter besok " + s_iBesok.ToString());
		}
		foreach (int id : sp)
		{
			if (s_iFas == 0)
				s_iBesok++;
			s_iFas++;
			int f = s_iFas;
			if (s_iBesok == 1 && f == 5)		// medan spelaren är inne, som när en Game Master sätter ut dem
				MpUt();
			if (s_iBesok == 1 && f == 90)
			{
				MpFlytta();
				GetGame().GetCallqueue().CallLater(MpLista, 3000, false, "SERVER", "flyttat");
			}
			if (f != 12)
				continue;
			vector p = MpPlats(0) + Vector(-7, 0, -3 - 1.5 * s_iBesok);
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
			if (s_iBesok > 1)
				Tid(22.5);
			MpExtra("SERVER", true);
		}
	}

	// 1-13: se allt, öppna och stäng Game Master två gånger, bilder. Sedan flyttar servern några, spelare 2 river allt och Game Master öppnas igen.
	static void Klient()
	{
		int nu = System.GetTickCount();
		if (nu < s_iNasta || s_bKlar)
			return;
		SCR_PlayerController pc = SCR_PlayerController.Cast(GetGame().GetPlayerController());
		if (!pc)
			return;
		if (s_iId == 0)
		{
			if (!ChimeraCharacter.Cast(pc.GetControlledEntity()))
				return;
			s_iId = pc.GetPlayerId();
			s_iNasta = nu + 10000;
			return;
		}
		string jag = "KLIENT1";
		if (System.IsCLIParam("soRiv"))
			jag = "KLIENT2";		// samma spelare, sen anslutning
		s_iSteg++;
		s_iNasta = nu + 3000;
		array<string> vyer = {"dammros 2.6 1.6 3.4 0 .1 0", "torgkl .5 3.3 2.2 0 3.45 0", "torgkl -.5 3.3 -2.2 0 3.45 0", "kgrind 1.4 1.8 5.4 0 .9 0", "stand 1.9 1.75 4.6 0 1.2 0", "lykt1 2.5 1.8 6 0 1.7 0"};
		if (s_iSteg == 1)
		{
			MpLista(jag, "ute");
			MpExtra(jag, false);
			Say("LJUD " + jag + " nara fontanen");
			Say("shot " + jag + "_ute");
			s_iNasta = nu + 6000;
		}
		else if (s_iSteg == 2 || s_iSteg == 10)
			Gm(true);
		else if (s_iSteg >= 3 && s_iSteg <= 8)
		{
			array<string> v = {};
			vyer[s_iSteg - 3].Split(" ", v, true);
			IEntity e = HittaKort(v[0]);
			if (e)
				Kam(e.CoordToParent(Vec(v, 1)), e.CoordToParent(Vec(v, 4)));
			s_iNasta = nu + 2500;
			GetGame().GetCallqueue().CallLater(Say, 2000, false, "shot " + jag + "_" + v[0] + s_iSteg.ToString());
		}
		else if (s_iSteg == 9 || s_iSteg == 12)
		{
			Say(jag + GmLage());
			Gm(false);
		}
		else if (s_iSteg == 11)
		{
			Say(jag + " igen" + GmLage());
			MpLista(jag, "gmigen");
		}
		else if (s_iSteg == 13)
		{
			Say(jag + " stangd" + GmLage());
			MpLista(jag, "stangt");
		}
		else if (s_iSteg < 100)		// vänta på servern: flytten
		{
			IEntity f = HittaKort("font");
			if (f && f.GetOrigin()[2] - MpPlats(0)[2] > 2)
			{
				s_iSteg = 100;
				s_iNasta = nu + 5000;
			}
		}
		else if (s_iSteg == 101)
		{
			MpLista(jag, "flyttat");
			MpExtra(jag, false);
			s_iNasta = nu + 12000;
			if (!System.IsCLIParam("soRiv"))		// första besöket slutar här, det andra river
				s_iSteg = 200;
		}
		else if (s_iSteg == 102)
		{
			if (System.IsCLIParam("soRiv"))
				pc.SO_MiRiv();
			s_iNasta = nu + 15000;
		}
		else if (s_iSteg == 103)
		{
			MpLista(jag, "rivet");
			Say("LJUD " + jag + " fontanen riven");
			Say("shot " + jag + "_rivet");
			s_iNasta = nu + 6000;
		}
		else if (s_iSteg == 104)
			Gm(true);
		else if (s_iSteg == 105)
		{
			Say(jag + " efter rivning" + GmLage());
			Gm(false);
		}
		else
		{
			Say("KLIENT klar");
			s_bKlar = true;
		}
	}

	static void MpRiv()
	{
		foreach (int i, string s : OBJ)
		{
			string k = s.Substring(0, s.IndexOf(" "));
			if (k == "restorgsten")		// tas bort som i Game Master, de andra torgen rivs del för del
				TaBort(HittaMp(i), k);
			else if (TorgRadie(k) > 0)
				RivDelar(HittaMp(i), k);
			else
				Riv(HittaMp(i), k);
		}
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
			GetGame().GetCallqueue().CallLater(Server, 1000, true);
		}
		else
			GetGame().GetCallqueue().CallLater(Klient, 100, true);
		Say("start server " + Replication.IsServer().ToString() + " plan " + s_aPlan.Count().ToString());
	}
}

modded class SCR_PlayerController
{
	void SO_MiRiv()
	{
		Rpc(SO_RpcMiRiv);
	}

	[RplRpc(RplChannel.Reliable, RplRcver.Server)]
	protected void SO_RpcMiRiv()
	{
		SO_MiljoProv.MpRiv();
	}
}

modded class SCR_BaseGameMode
{
	override void EOnInit(IEntity owner)
	{
		super.EOnInit(owner);
		if (GetGame().InPlayMode())
			SO_MiljoProv.Starta();
	}
}
