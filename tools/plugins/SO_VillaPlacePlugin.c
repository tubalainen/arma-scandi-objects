// Villa 60-70 (copy of SO_PlacePlugin, own names SO_Villa_n, own files; fixed spots only). Prototyp A/B: probe the prefabs listed in $profile:place.txt, place them in a row on a flat
// spot of the opened world (a SubScene of EmptyArland), save, and report.
//
// place.txt: one "{GUID}path.et" per line, or "{GUID}path.et|x z" for a fixed spot (no row,
// name SO_B_n) so that a later run does not move or rename what is already placed.
// Output $profile:placed.txt, one line per prefab:
//   ref|created|class|relY|x y z|mins|maxs|materials (Source=Assigned;...)|ruin
// plus a first line "spot|x y z" with the chosen spot.

[WorkbenchPluginAttribute(name: "SO: place villa", wbModules: {"WorldEditor"})]
class SO_VillaPlacePlugin : WorkbenchPlugin
{
	protected ref FileHandle m_Out;

	override void RunCommandline()
	{
		string worldPath;
		System.GetCLIParam("wbbWorld", worldPath);
		Workbench.OpenModule(WorldEditor);
		WorldEditor we = Workbench.GetModule(WorldEditor);
		if (!we || !we.SetOpenedResource(worldPath))
		{
			Print("[SO] cannot open world " + worldPath, LogLevel.ERROR);
			Workbench.Exit(4);
			return;
		}
		WorldEditorAPI api = we.GetApi();
		FileHandle inp = FileIO.OpenFile("$profile:villa_place.txt", FileMode.READ);
		m_Out = FileIO.OpenFile("$profile:villa_placed.txt", FileMode.WRITE);
		if (!api || !inp || !m_Out)
		{
			Print("[SO] no api / input / output", LogLevel.ERROR);
			Workbench.Exit(5);
			return;
		}
		array<string> refs = {};
		string r;
		int guard = 0;
		while (!inp.IsEOF() && guard < 1000)
		{
			guard++;
			r = "";
			inp.ReadLine(r);
			if (r.Length() > 20)
				refs.Insert(r);
		}
		inp.Close();

		// A flat spot: the row is refs.Count() * 35 m along X, 60 m deep.
		vector tmin, tmax;
		if (!we.GetTerrainBounds(tmin, tmax))
		{
			Print("[SO] world has no terrain", LogLevel.ERROR);
			Workbench.Exit(6);
			return;
		}
		float rowLen = refs.Count() * 35;
		float cx = (tmin[0] + tmax[0]) / 2;
		float cz = (tmin[2] + tmax[2]) / 2;
		float bestScore = 1000000;
		vector best = "0 0 0";
		for (float x = tmin[0] + 200; x < tmax[0] - 200 - rowLen; x += 40)
		{
			for (float z = tmin[2] + 200; z < tmax[2] - 200; z += 40)
			{
				float lo = 100000, hi = -100000;
				for (float dx = 0; dx <= rowLen; dx += 10)
				{
					for (float dz = -30; dz <= 30; dz += 10)
					{
						float y = api.GetTerrainSurfaceY(x + dx, z + dz);
						if (y < lo) lo = y;
						if (y > hi) hi = y;
					}
				}
				if (lo < 3)
					continue;
				float d = Math.Sqrt((x - cx) * (x - cx) + (z - cz) * (z - cz));
				float score = (hi - lo) * 100 + d * 0.01;
				if (score < bestScore)
				{
					bestScore = score;
					best[0] = x;
					best[2] = z;
				}
			}
		}
		best[1] = api.GetTerrainSurfaceY(best[0], best[2]);
		m_Out.WriteLine("spot|" + V(best) + "|score " + bestScore.ToString(-1, 2));

		int layer = api.GetCurrentEntityLayerId();
		int n = 0, failed = 0;
		api.BeginEntityAction("SO place");
		foreach (string line : refs)
		{
			array<string> parts = {};
			line.Split("|", parts, true);
			string pref = parts[0];
			vector pos = best;
			pos[0] = best[0] + n * 35 + 12;
			string nm = "SO_" + n.ToString();
			if (parts.Count() > 1)
			{
				array<string> xz = {};
				parts[1].Split(" ", xz, true);
				pos[0] = xz[0].ToFloat();
				pos[2] = xz[1].ToFloat();
				nm = "SO_Villa_" + n.ToString();
			}
			float ty = api.GetTerrainSurfaceY(pos[0], pos[2]);
			float slo = 100000, shi = -100000;
			for (float sx = -12; sx <= 12; sx += 3)
				for (float sz = -8; sz <= 8; sz += 2)
				{
					float sy = api.GetTerrainSurfaceY(pos[0] + sx, pos[2] + sz);
					if (sy < slo) slo = sy;
					if (sy > shi) shi = sy;
				}
			m_Out.WriteLine("spread|" + nm + "|" + (shi - slo).ToString(-1, 2));
			pos[1] = 0;
			IEntitySource src = api.CreateEntity(pref, nm, layer, null, pos, "0 0 0");
			n++;
			if (!src)
			{
				m_Out.WriteLine(pref + "|false");
				failed++;
				continue;
			}
			IEntity ent = api.SourceToEntity(src);
			int rel = 0;
			if (ent && (ent.GetFlags() & EntityFlags.RELATIVE_Y))
				rel = 1;
			if (rel == 0)
			{
				pos[1] = ty;
				api.ModifyEntityKey(src, "coords", V(pos));
			}
			vector mins, maxs;
			if (ent)
				ent.GetBounds(mins, maxs);
			string s = pref + "|true|" + src.GetClassName() + "|" + rel.ToString();
			s += "|" + pos[0].ToString(-1, 2) + " " + ty.ToString(-1, 2) + " " + pos[2].ToString(-1, 2);
			s += "|" + V(mins) + "|" + V(maxs);
			s += "|" + Materials(src) + "|" + Ruin(src);
			m_Out.WriteLine(s);
		}
		api.EndEntityAction("SO place");
		bool saved = we.Save();
		m_Out.Close();
		Print("[SO] placed " + (n - failed).ToString() + ", failed " + failed.ToString() + ", saved " + saved.ToString());
		Workbench.Exit(failed);
	}

	// MeshObject "Materials" as the merged prefab source sees them.
	protected string Materials(IEntitySource src)
	{
		string res = "";
		for (int i = 0; i < src.GetComponentCount(); i++)
		{
			IEntityComponentSource c = src.GetComponent(i);
			if (c.GetClassName() != "MeshObject")
				continue;
			BaseContainerList l = c.GetObjectArray("Materials");
			if (!l)
				return "none";
			for (int j = 0; j < l.Count(); j++)
			{
				BaseContainer m = l.Get(j);
				string sm;
				ResourceName am;
				m.Get("SourceMaterial", sm);
				m.Get("AssignedMaterial", am);
				res += sm + "=" + am + ";";
			}
		}
		return res;
	}

	protected string Ruin(IEntitySource src)
	{
		for (int i = 0; i < src.GetComponentCount(); i++)
		{
			IEntityComponentSource c = src.GetComponent(i);
			if (c.GetClassName() != "SCR_DestructibleBuildingComponent")
				continue;
			BaseContainerList l = c.GetObjectArray("m_aEffects");
			if (!l)
				return "no effects";
			string res = "";
			for (int j = 0; j < l.Count(); j++)
			{
				ResourceName rp;
				l.Get(j).Get("m_sRuinsPrefab", rp);
				res += rp + ";";
			}
			return res;
		}
		return "no destruction component";
	}

	protected string V(vector v)
	{
		return v[0].ToString(-1, 3) + " " + v[1].ToString(-1, 3) + " " + v[2].ToString(-1, 3);
	}
}
