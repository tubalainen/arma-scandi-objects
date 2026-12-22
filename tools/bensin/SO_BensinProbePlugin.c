// Bensin: measures prefabs for the small-buildings generator, without saving the world.
// Input $profile:bensin_probe.txt, one job per line:
//   <{GUID}prefab.et>                 bounds, RELATIVE_Y, children (prefab, local pos, axes, bounds)
//   <{GUID}prefab.et>|ix iy iz        the same, plus ray casts from the local interior point (ix iy iz):
//                                     floor (down), ceiling (up) and walls along +-X and +-Z at 1.0/1.6 m
//   SITE|x0 z0 x1 z1 step             terrain height grid (min, max, and every sample) over a rectangle
// Output $profile:bensin_probe_out.txt
//   ROOT <ref> | rel <0/1> | <mins> | <maxs>
//    CHILD <prefab> | pos <local> | right .. | up .. | fwd .. | <mins> | <maxs>
//    RAY <dir> <h> | <dist or -1> | <entity class of hit>
//   SITE <x0 z0 x1 z1> | min <y> | max <y>
//    H <x> <z> <y>

[WorkbenchPluginAttribute(name: "SO: bensin probe", wbModules: {"WorldEditor"})]
class SO_BensinProbePlugin : WorkbenchPlugin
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
		FileHandle inp = FileIO.OpenFile("$profile:bensin_probe.txt", FileMode.READ);
		m_Out = FileIO.OpenFile("$profile:bensin_probe_out.txt", FileMode.WRITE);
		if (!api || !inp || !m_Out)
		{
			Workbench.Exit(5);
			return;
		}
		array<string> lines = {};
		string r;
		int guard = 0;
		while (!inp.IsEOF() && guard < 500)
		{
			guard++;
			r = "";
			inp.ReadLine(r);
			if (r.Length() > 5)
				lines.Insert(r);
		}
		inp.Close();

		int layer = api.GetCurrentEntityLayerId();
		int n = 0;
		foreach (string line : lines)
		{
			array<string> parts = {};
			line.Split("|", parts, true);
			if (parts[0] == "SITE")
			{
				Site(api, parts[1]);
				continue;
			}
			// every probe at its own spot, far from the test buildings, 40 m apart
			vector pos = "1250 0 2600";
			pos[0] = pos[0] + n * 40;
			n++;
			api.BeginEntityAction("probe");
			IEntitySource src = api.CreateEntity(parts[0], "", layer, null, pos, "0 0 0");
			if (!src)
			{
				m_Out.WriteLine("FAIL " + parts[0]);
				api.EndEntityAction("probe");
				continue;
			}
			IEntity e = api.SourceToEntity(src);
			int rel = 0;
			if (e.GetFlags() & EntityFlags.RELATIVE_Y)
				rel = 1;
			vector mn, mx;
			e.GetBounds(mn, mx);
			vector pm[4];
			e.GetWorldTransform(pm);
			m_Out.WriteLine("ROOT " + parts[0] + " | rel " + rel.ToString() + " | " + V(mn) + " | " + V(mx) + " | origin " + V(pm[3]));
			IEntity c = e.GetChildren();
			while (c)
			{
				vector cm[4];
				c.GetWorldTransform(cm);
				vector cmn, cmx;
				c.GetBounds(cmn, cmx);
				string pf = "";
				IEntitySource cs = api.EntityToSource(c);
				if (cs && cs.GetAncestor())
					pf = cs.GetAncestor().GetResourceName();
				string s = " CHILD " + pf + " | pos " + V(cm[3] - pm[3]);
				s += " | right " + V(cm[0]) + " | up " + V(cm[1]) + " | fwd " + V(cm[2]);
				s += " | " + V(cmn) + " | " + V(cmx);
				m_Out.WriteLine(s);
				c = c.GetSibling();
			}
			if (parts.Count() > 1)
			{
				string pt = parts[1];
				if (pt == "C")	// middle of the bounds, 1.2 m above their bottom
					pt = ((mn[0] + mx[0]) * 0.5).ToString() + " " + (mn[1] + 1.2).ToString() + " " + ((mn[2] + mx[2]) * 0.5).ToString();
				if (pt.StartsWith("L "))
					Levels(e, pm[3], pt);
				else
					Rays(e, pm[3], pt);
			}
			api.DeleteEntity(src);
			api.EndEntityAction("probe");
		}
		m_Out.Close();
		Print("[SO] bensin probe done, " + n.ToString() + " prefabs");
		Workbench.Exit(0);
	}

	// "L x z top": heights of all shelves under the local point (x, z), from the top down
	protected void Levels(IEntity e, vector origin, string pt)
	{
		array<string> a = {};
		pt.Split(" ", a, true);
		vector p = origin;
		p[0] = p[0] + a[1].ToFloat();
		p[2] = p[2] + a[2].ToFloat();
		float h = a[3].ToFloat();
		for (int i = 0; i < 60; i++)
		{
			if (h < 0.05)
				break;
			p[1] = origin[1] + h;
			float d = CastRay(e.GetWorld(), p, "0 -1 0", h - 0.02);
			if (d < 0)
				break;
			h = h - d;
			m_Out.WriteLine(" LEVEL " + h.ToString(-1, 3));
			h = h - 0.06;
		}
	}

	// Ray casts from the interior point; distances in metres, -1 = no hit within 8 m.
	protected void Rays(IEntity e, vector origin, string pt)
	{
		array<string> xyz = {};
		pt.Split(" ", xyz, true);
		vector p = origin;
		p[0] = p[0] + xyz[0].ToFloat();
		p[1] = p[1] + xyz[1].ToFloat();
		p[2] = p[2] + xyz[2].ToFloat();
		BaseWorld w = e.GetWorld();
		// floor and ceiling from the point itself
		Ray(w, e, p, "0 -1 0", "down", 0, 6);
		Ray(w, e, p, "0 1 0", "up", 0, 6);
		array<float> hs = {1.0, 1.6};
		foreach (float h : hs)
		{
			Ray(w, e, p, "1 0 0", "+x", h, 8);
			Ray(w, e, p, "-1 0 0", "-x", h, 8);
			Ray(w, e, p, "0 0 1", "+z", h, 8);
			Ray(w, e, p, "0 0 -1", "-z", h, 8);
		}
	}

	// h > 0: the ray starts h metres above the floor found below p (or above p if none)
	protected void Ray(BaseWorld w, IEntity e, vector p, vector dir, string name, float h, float len)
	{
		vector s = p;
		if (h > 0)
		{
			float fd = CastRay(w, p, "0 -1 0", 6);
			if (fd >= 0)
				s[1] = p[1] - fd + h;
			else
				s[1] = p[1] + h;
		}
		float d = CastRay(w, s, dir, len);
		m_Out.WriteLine(" RAY " + name + " " + h.ToString(-1, 2) + " | " + d.ToString(-1, 3) + " | from " + V(s));
	}

	protected float CastRay(BaseWorld w, vector s, vector dir, float len)
	{
		TraceParam tp = new TraceParam();
		tp.Start = s;
		tp.End = s + dir * len;
		tp.Flags = TraceFlags.ENTS;
		float f = w.TraceMove(tp, null);
		if (f >= 1 || !tp.TraceEnt)
			return -1;
		return f * len;
	}

	protected void Site(WorldEditorAPI api, string spec)
	{
		array<string> v = {};
		spec.Split(" ", v, true);
		float x0 = v[0].ToFloat();
		float z0 = v[1].ToFloat();
		float x1 = v[2].ToFloat();
		float z1 = v[3].ToFloat();
		float gridStep = v[4].ToFloat();
		float lo = 100000;
		float hi = -100000;
		array<string> rows = {};
		int nx = Math.Floor((x1 - x0) / gridStep + 0.001);
		int nz = Math.Floor((z1 - z0) / gridStep + 0.001);
		for (int ix = 0; ix <= nx; ix++)
		{
			float x = x0 + ix * gridStep;
			for (int iz = 0; iz <= nz; iz++)
			{
				float z = z0 + iz * gridStep;
				float y = api.GetTerrainSurfaceY(x, z);
				if (y < lo) lo = y;
				if (y > hi) hi = y;
				vector tpos = "0 0 0";
				tpos[0] = x;
				tpos[1] = y + 40;
				tpos[2] = z;
				float free = CastRay(api.GetWorld(), tpos, "0 -1 0", 39.7);
				rows.Insert(" H " + x.ToString(-1, 1) + " " + z.ToString(-1, 1) + " " + y.ToString(-1, 2) + " " + free.ToString(-1, 1));
			}
		}
		m_Out.WriteLine("SITE " + spec + " | min " + lo.ToString(-1, 2) + " | max " + hi.ToString(-1, 2));
		foreach (string row : rows)
			m_Out.WriteLine(row);
	}

	protected string V(vector v)
	{
		return v[0].ToString(-1, 3) + " " + v[1].ToString(-1, 3) + " " + v[2].ToString(-1, 3);
	}
}
