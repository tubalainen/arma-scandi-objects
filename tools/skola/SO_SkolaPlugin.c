// Tegelskolan: one Workbench start that (1) measures prefab bounds, (2) places the school in the
// opened world if no entity with its name is there yet (flattest free spot near a given point),
// saves, and (3) scans the placed building with traces so that rooms and walls can be read off.
//
// $profile:skola_in.txt, one command per line:
//   probe|{GUID}path.et                       bounds of a prefab (created at a far spot, deleted)
//   place|{GUID}path.et|NAME|cx cz|w d|yaw    place NAME unless it exists; search a 300 m square
//                                             around cx cz for a flat, free w x d (x by z) spot
//   scan|NAME                                 traces against NAME's own colliders (not children)
// Output $profile:skola_out.txt:
//   BOUNDS name | mins | maxs
//   PLACED name x y z yaw | existing|new | score
//   FLOOR lx lz | y1 y2 ...                   down-trace hits (local y), from the roof down
//   HX ly lz | x x x ...                      hits of traces along local +X and -X (local x)
//   HZ ly lx | z z z ...                      hits along local +Z and -Z (local z)

[WorkbenchPluginAttribute(name: "SO: skola", wbModules: {"WorldEditor"})]
class SO_SkolaPlugin : WorkbenchPlugin
{
	protected ref FileHandle m_Out;
	protected WorldEditorAPI m_Api;
	protected BaseWorld m_World;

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
		m_Api = we.GetApi();
		m_World = m_Api.GetWorld();
		FileHandle inp = FileIO.OpenFile("$profile:skola_in.txt", FileMode.READ);
		m_Out = FileIO.OpenFile("$profile:skola_out.txt", FileMode.WRITE);
		if (!inp || !m_Out)
		{
			Workbench.Exit(5);
			return;
		}
		array<string> cmds = {};
		string r;
		int guard = 0;
		while (!inp.IsEOF() && guard < 500)
		{
			guard++;
			r = "";
			inp.ReadLine(r);
			if (r.Length() > 4)
				cmds.Insert(r);
		}
		inp.Close();
		bool dirty = false;
		foreach (string c : cmds)
		{
			array<string> p = {};
			c.Split("|", p, false);
			if (p[0] == "probe")
				Probe(p[1]);
			else if (p[0] == "place")
				dirty = Place(p) || dirty;
			else if (p[0] == "scan")
			{
				// the school not placed yet (first run failed to compile): place it with the defaults
				if (!m_Api.FindEntityByName(p[1]))
				{
					array<string> dp = {"place", "{562A77BEFF50A5F9}Prefabs/Structures/Houses/Nordic/SO_Skola_Tegel.et", p[1], "1575 2930", "58 16", "0"};
					dirty = Place(dp) || dirty;
				}
				Scan(p[1]);
			}
		}
		bool saved = true;
		if (dirty)
			saved = we.Save();
		m_Out.WriteLine("SAVED " + dirty.ToString() + " " + saved.ToString());
		m_Out.Close();
		Print("[SO] skola done, saved " + saved.ToString());
		Workbench.Exit(0);
	}

	protected void Probe(string pref)
	{
		int layer = m_Api.GetCurrentEntityLayerId();
		m_Api.BeginEntityAction("probe");
		IEntitySource src = m_Api.CreateEntity(pref, "", layer, null, "1300 0 2700", "0 0 0");
		if (!src)
		{
			m_Out.WriteLine("BOUNDS " + pref + " | FAIL");
			m_Api.EndEntityAction("probe");
			return;
		}
		IEntity e = m_Api.SourceToEntity(src);
		vector mn, mx;
		e.GetBounds(mn, mx);
		m_Out.WriteLine("BOUNDS " + pref + " | " + V(mn) + " | " + V(mx));
		m_Api.DeleteEntity(src);
		m_Api.EndEntityAction("probe");
	}

	// p: place|pref|NAME|cx cz|w d|yaw
	protected bool Place(array<string> p)
	{
		string pref = p[1];
		string nm = p[2];
		IEntitySource have = m_Api.FindEntityByName(nm);
		if (have)
		{
			IEntity he = m_Api.SourceToEntity(have);
			vector hm[4];
			he.GetWorldTransform(hm);
			m_Out.WriteLine("PLACED " + nm + " " + V(hm[3]) + " fwd " + V(hm[2]) + " | existing | 0");
			return false;
		}
		array<string> c = {};
		p[3].Split(" ", c, true);
		array<string> wd = {};
		p[4].Split(" ", wd, true);
		float cx = c[0].ToFloat(), cz = c[1].ToFloat();
		float w = wd[0].ToFloat(), d = wd[1].ToFloat();
		float yaw = p[5].ToFloat();

		float bestScore = 1000000;
		vector best = "0 0 0";
		for (float x = cx - 150; x <= cx + 150; x += 10)
		{
			for (float z = cz - 150; z <= cz + 150; z += 10)
			{
				float lo = 100000, hi = -100000;
				int blocked = 0;
				for (float dx = -w / 2 - 4; dx <= w / 2 + 4; dx += 4)
				{
					for (float dz = -d / 2 - 4; dz <= d / 2 + 4; dz += 4)
					{
						float ty = m_Api.GetTerrainSurfaceY(x + dx, z + dz);
						if (ty < lo) lo = ty;
						if (ty > hi) hi = ty;
						// anything standing here (Arland's own objects, other placed buildings)?
						TraceParam tp = new TraceParam();
						tp.Start = Vector(x + dx, ty + 30, z + dz);
						tp.End = Vector(x + dx, ty + 0.3, z + dz);
						tp.Flags = TraceFlags.ENTS;
						float f = m_World.TraceMove(tp, null);
						if (f < 1)
							blocked++;
					}
				}
				if (lo < 3)
					continue;
				float dist = Math.Sqrt((x - cx) * (x - cx) + (z - cz) * (z - cz));
				float score = (hi - lo) * 100 + blocked * 1000 + dist * 0.5;
				if (score < bestScore)
				{
					bestScore = score;
					best[0] = x;
					best[2] = z;
				}
			}
		}
		best[1] = 0;
		int layer = m_Api.GetCurrentEntityLayerId();
		m_Api.BeginEntityAction("SO skola place");
		IEntitySource src = m_Api.CreateEntity(pref, nm, layer, null, best, Vector(0, yaw, 0));
		if (!src)
		{
			m_Api.EndEntityAction("SO skola place");
			m_Out.WriteLine("PLACED " + nm + " FAIL");
			return false;
		}
		IEntity ent = m_Api.SourceToEntity(src);
		float terrainY = m_Api.GetTerrainSurfaceY(best[0], best[2]);
		if (ent && !(ent.GetFlags() & EntityFlags.RELATIVE_Y))
		{
			best[1] = terrainY;
			m_Api.ModifyEntityKey(src, "coords", V(best));
		}
		m_Api.EndEntityAction("SO skola place");
		m_Out.WriteLine("PLACED " + nm + " " + best[0].ToString() + " " + terrainY.ToString() + " " + best[2].ToString() + " " + yaw.ToString() + " | new | " + bestScore.ToString());
		return true;
	}

	protected void Scan(string nm)
	{
		IEntitySource src = m_Api.FindEntityByName(nm);
		if (!src)
		{
			m_Out.WriteLine("SCAN " + nm + " not found");
			return;
		}
		IEntity e = m_Api.SourceToEntity(src);
		vector m[4];
		e.GetWorldTransform(m);
		vector mn, mx;
		e.GetBounds(mn, mx);
		m_Out.WriteLine("SCAN " + nm + " | " + V(m[3]) + " | " + V(mn) + " | " + V(mx));
		// floors: down traces on a 1 m grid
		for (float fx = Math.Floor(mn[0]); fx <= mx[0]; fx += 1)
		{
			for (float fz = Math.Floor(mn[2]); fz <= mx[2]; fz += 1)
			{
				string s1 = "FLOOR " + fx.ToString() + " " + fz.ToString() + " |";
				array<float> hits = {};
				Hits(e, m, Vector(fx, mx[1] + 1, fz), Vector(fx, mn[1] - 1, fz), 1, hits);
				foreach (float h1 : hits)
					s1 += " " + h1.ToString(-1, 2);
				m_Out.WriteLine(s1);
			}
		}
		// walls: horizontal traces at several heights, both directions
		for (float ly = Math.Floor(mn[1]) + 0.5; ly < mx[1]; ly += 0.5)
		{
			for (float lz = Math.Floor(mn[2]); lz <= mx[2]; lz += 0.25)
			{
				array<float> hx = {};
				Hits(e, m, Vector(mn[0] - 1, ly, lz), Vector(mx[0] + 1, ly, lz), 0, hx);
				Hits(e, m, Vector(mx[0] + 1, ly, lz), Vector(mn[0] - 1, ly, lz), 0, hx);
				string s2 = "HX " + ly.ToString(-1, 2) + " " + lz.ToString(-1, 2) + " |";
				foreach (float h2 : hx)
					s2 += " " + h2.ToString(-1, 2);
				m_Out.WriteLine(s2);
			}
			for (float lx = Math.Floor(mn[0]); lx <= mx[0]; lx += 0.25)
			{
				array<float> hz = {};
				Hits(e, m, Vector(lx, ly, mn[2] - 1), Vector(lx, ly, mx[2] + 1), 2, hz);
				Hits(e, m, Vector(lx, ly, mx[2] + 1), Vector(lx, ly, mn[2] - 1), 2, hz);
				string s3 = "HZ " + ly.ToString(-1, 2) + " " + lx.ToString(-1, 2) + " |";
				foreach (float h3 : hz)
					s3 += " " + h3.ToString(-1, 2);
				m_Out.WriteLine(s3);
			}
		}
	}

	// Successive hits on e's own colliders between local a and b; appends local coordinate 'axis'.
	protected void Hits(IEntity e, vector m[4], vector a, vector b, int axis, array<float> res)
	{
		vector wa = a.Multiply4(m);
		vector wb = b.Multiply4(m);
		vector dir = (wb - wa).Normalized();
		int guard = 0;
		while (guard < 40)
		{
			guard++;
			TraceParam tp = new TraceParam();
			tp.Start = wa;
			tp.End = wb;
			tp.Flags = TraceFlags.ENTS;
			tp.Include = e;
			float f = m_World.TraceMove(tp, null);
			if (f >= 1)
				return;
			vector hit = wa + (wb - wa) * f;
			vector lh = hit.InvMultiply4(m);
			res.Insert(lh[axis]);
			wa = hit + dir * 0.06;
			if (vector.Dot(wb - wa, dir) <= 0)
				return;
		}
	}

	protected string V(vector v)
	{
		return v[0].ToString(-1, 3) + " " + v[1].ToString(-1, 3) + " " + v[2].ToString(-1, 3);
	}
}
