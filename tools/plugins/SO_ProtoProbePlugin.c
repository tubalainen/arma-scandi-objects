// Copy of SO_VillaProbePlugin (villa thread) for the moraklocka placement in the re-skinned wooden house and
// farmhouse (nordic-proto, 2026-12-22). Differences: GRID takes a 5th field, the local heights to start the
// floor ray from (one per storey; the farmhouse has two), and each grid point also gets the free height
// up from floor+0.05 ("U"), so a sloping ceiling shows. Nothing is saved.
// Input $profile:proto_probe.txt, one job per line:
//   <{GUID}prefab.et>                          bounds + children (two levels: house -> furniture -> items)
//   GRID|<{GUID}prefab.et>|x0 z0 x1 z1 step|h1 h2 ...
//        the same, plus a ray grid in the prefab's local frame (placed at angle 0): for every point,
//        the floor below (down from local y 2.0) and the free distance along +x -x +z -z at each local height h.
// Output $profile:proto_probe_out.txt
//   ROOT <ref> | rel <0/1> | <mins> | <maxs>
//    CHILD <depth> | <prefab> | pos <local> | right .. | up .. | fwd .. | <mins> | <maxs>
//   G <x> <z> <floor or -99> | <h> <d+x> <d-x> <d+z> <d-z> | ...   (distance -1 = nothing within 12 m)

[WorkbenchPluginAttribute(name: "SO: proto probe", wbModules: {"WorldEditor"})]
class SO_ProtoProbePlugin : WorkbenchPlugin
{
	protected ref FileHandle m_Out;
	protected WorldEditorAPI m_Api;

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
		FileHandle inp = FileIO.OpenFile("$profile:proto_probe.txt", FileMode.READ);
		m_Out = FileIO.OpenFile("$profile:proto_probe_out.txt", FileMode.WRITE);
		if (!m_Api || !inp || !m_Out)
		{
			Print("[SO] no api / input / output", LogLevel.ERROR);
			Workbench.Exit(5);
			return;
		}
		array<string> lines = {};
		string r;
		int guard = 0;
		while (!inp.IsEOF() && guard < 1000)
		{
			guard++;
			r = "";
			inp.ReadLine(r);
			if (r.Length() > 5)
				lines.Insert(r);
		}
		inp.Close();

		int layer = m_Api.GetCurrentEntityLayerId();
		int n = 0;
		foreach (string line : lines)
		{
			array<string> parts = {};
			line.Split("|", parts, true);
			string pf = parts[0];
			bool grid = false;
			if (pf == "GRID")
			{
				pf = parts[1];
				grid = true;
			}
			// every probe at its own spot, far from the test buildings, 40 m apart, high above the ground
			vector pos = "1250 300 2500";
			pos[0] = pos[0] + n * 40;
			n++;
			m_Api.BeginEntityAction("probe");
			IEntitySource src = m_Api.CreateEntity(pf, "", layer, null, pos, "0 0 0");
			if (!src)
			{
				m_Out.WriteLine("FAIL " + pf);
				m_Api.EndEntityAction("probe");
				continue;
			}
			IEntity e = m_Api.SourceToEntity(src);
			int rel = 0;
			if (e.GetFlags() & EntityFlags.RELATIVE_Y)
				rel = 1;
			vector mn, mx;
			e.GetBounds(mn, mx);
			vector pm[4];
			e.GetWorldTransform(pm);
			m_Out.WriteLine("ROOT " + pf + " | rel " + rel.ToString() + " | " + V(mn) + " | " + V(mx) + " | origin " + V(pm[3]));
			Kids(e, pm[3], 1);
			if (grid)
			{
				string starts = "2.0";
				if (parts.Count() > 4)
					starts = parts[4];
				array<string> storeyList = {};
				starts.Split(" ", storeyList, true);
				foreach (string s0 : storeyList)
				{
					m_Out.WriteLine("STOREY " + s0);
					Grid(e, pm[3], parts[2], parts[3], s0.ToFloat());
				}
			}
			m_Api.DeleteEntity(src);
			m_Api.EndEntityAction("probe");
		}
		m_Out.Close();
		Print("[SO] proto probe done, " + n.ToString() + " prefabs");
		Workbench.Exit(0);
	}

	protected void Kids(IEntity e, vector origin, int depth)
	{
		IEntity c = e.GetChildren();
		while (c)
		{
			vector cm[4];
			c.GetWorldTransform(cm);
			vector cmn, cmx;
			c.GetBounds(cmn, cmx);
			string pf = "";
			IEntitySource cs = m_Api.EntityToSource(c);
			if (cs && cs.GetAncestor())
				pf = cs.GetAncestor().GetResourceName();
			string s = " CHILD " + depth.ToString() + " | " + pf + " | pos " + V(cm[3] - origin);
			s += " | right " + V(cm[0]) + " | up " + V(cm[1]) + " | fwd " + V(cm[2]);
			s += " | " + V(cmn) + " | " + V(cmx);
			m_Out.WriteLine(s);
			if (depth < 3)
				Kids(c, origin, depth + 1);
			c = c.GetSibling();
		}
	}

	protected void Grid(IEntity e, vector origin, string spec, string heights, float startY)
	{
		array<string> v = {};
		spec.Split(" ", v, true);
		array<string> hs = {};
		heights.Split(" ", hs, true);
		float x0 = v[0].ToFloat();
		float z0 = v[1].ToFloat();
		float x1 = v[2].ToFloat();
		float z1 = v[3].ToFloat();
		float gridStep = v[4].ToFloat();
		BaseWorld w = e.GetWorld();
		int nx = Math.Floor((x1 - x0) / gridStep + 0.001);
		int nz = Math.Floor((z1 - z0) / gridStep + 0.001);
		for (int ix = 0; ix <= nx; ix++)
		{
			for (int iz = 0; iz <= nz; iz++)
			{
				vector p = origin;
				p[0] = p[0] + x0 + ix * gridStep;
				p[2] = p[2] + z0 + iz * gridStep;
				vector top = p;
				top[1] = origin[1] + startY;
				float fd = CastRay(w, top, "0 -1 0", 3);
				float floorY = -99;
				float up = -1;
				if (fd >= 0)
				{
					floorY = startY - fd;
					vector f0 = p;
					f0[1] = origin[1] + floorY + 0.05;
					up = CastRay(w, f0, "0 1 0", 6);
				}
				string s = "G " + (x0 + ix * gridStep).ToString(-1, 2) + " " + (z0 + iz * gridStep).ToString(-1, 2) + " " + floorY.ToString(-1, 3) + " U " + up.ToString(-1, 2);
				foreach (string h : hs)
				{
					vector q = p;
					q[1] = origin[1] + floorY + h.ToFloat();
					s += " | " + h + " " + CastRay(w, q, "1 0 0", 12).ToString(-1, 2) + " " + CastRay(w, q, "-1 0 0", 12).ToString(-1, 2);
					s += " " + CastRay(w, q, "0 0 1", 12).ToString(-1, 2) + " " + CastRay(w, q, "0 0 -1", 12).ToString(-1, 2);
				}
				m_Out.WriteLine(s);
			}
		}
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

	protected string V(vector v)
	{
		return v[0].ToString(-1, 3) + " " + v[1].ToString(-1, 3) + " " + v[2].ToString(-1, 3);
	}
}
