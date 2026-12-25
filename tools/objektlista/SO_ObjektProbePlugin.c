// Object list (copy of tools/hallar/SO_HallProbePlugin.c): generic measuring plugin, nothing is saved.
// Input $profile:objekt_probe.txt, one job per line:
//   P <{GUID}prefab>                     create the prefab at its own spot; following R/M lines are local to it
//   K                                    dump all children recursively (local matrix + bounds + model)
//   R id sx sy sz ex ey ez               first hit: fraction 0..1 (or -1)
//   M id x z ytop ybot                   vertical: first surface of the prefab itself (children and furniture excluded)
//   T x0 z0 x1 z1 step                   world: terrain height and first object height from above
// Output $profile:objekt_probe_out.txt

[WorkbenchPluginAttribute(name: "SO: object list probe", wbModules: {"WorldEditor"})]
class SO_ObjektProbePlugin : WorkbenchPlugin
{
	protected ref FileHandle m_Out;
	protected WorldEditorAPI m_Api;
	protected BaseWorld m_World;
	protected vector m_Org;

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
		FileHandle inp = FileIO.OpenFile("$profile:objekt_probe.txt", FileMode.READ);
		m_Out = FileIO.OpenFile("$profile:objekt_probe_out.txt", FileMode.WRITE);
		if (!m_Api || !inp || !m_Out)
		{
			Workbench.Exit(5);
			return;
		}
		m_World = m_Api.GetWorld();
		int layer = m_Api.GetCurrentEntityLayerId();
		IEntitySource src = null;
		IEntity e = null;
		int n = 0;
		string r;
		while (!inp.IsEOF())
		{
			r = "";
			inp.ReadLine(r);
			if (r.Length() < 1)
				continue;
			array<string> v = {};
			r.Split(" ", v, true);
			string op = v[0];
			if (op == "P")
			{
				if (src)
				{
					m_Api.DeleteEntity(src);
					src = null;
					e = null;
				}
				vector pos = "1250 0 2600";
				int col = n;
				while (col >= 8)
					col = col - 8;
				pos[0] = pos[0] + col * 70;
				float gy = m_Api.GetTerrainSurfaceY(pos[0], pos[2]);
				n++;
				m_Api.BeginEntityAction("probe");
				src = m_Api.CreateEntity(v[1], "", layer, null, pos, "0 0 0");
				m_Api.EndEntityAction("probe");
				if (!src)
				{
					m_Out.WriteLine("FAIL " + v[1]);
					continue;
				}
				e = m_Api.SourceToEntity(src);
				int rel = 0;
				if (e.GetFlags() & EntityFlags.RELATIVE_Y)
					rel = 1;
				vector mn, mx;
				vector pm[4];
				e.GetBounds(mn, mx);
				e.GetWorldTransform(pm);
				m_Org = pm[3];
				m_Out.WriteLine("ROOT " + v[1] + "|" + rel.ToString() + "|" + V(mn) + "|" + V(mx) + "|" + V(m_Org) + "|" + gy.ToString(-1, 3));
			}
			else if (op == "K")
			{
				if (e)
					Kids(e, 0);
			}
			else if (op == "R")
			{
				vector s = m_Org;
				vector t = m_Org;
				s[0] = s[0] + v[2].ToFloat();
				s[1] = s[1] + v[3].ToFloat();
				s[2] = s[2] + v[4].ToFloat();
				t[0] = t[0] + v[5].ToFloat();
				t[1] = t[1] + v[6].ToFloat();
				t[2] = t[2] + v[7].ToFloat();
				float f = Hit(s, t);
				m_Out.WriteLine("R " + v[1] + " " + f.ToString(-1, 5));
			}
			else if (op == "M")
			{
				string line = "M " + v[1];
				float x = m_Org[0] + v[2].ToFloat();
				float z = m_Org[2] + v[3].ToFloat();
				float y = m_Org[1] + v[4].ToFloat();
				float yb = m_Org[1] + v[5].ToFloat();
				vector a = Vector(x, y, z);
				vector b = Vector(x, yb, z);
				float fr = Hit(a, b, e);
				if (fr >= 0)
				{
					float loc = y + (yb - y) * fr - m_Org[1];
					line += " " + loc.ToString(-1, 3);
				}
				m_Out.WriteLine(line);
			}
			else if (op == "T")
				Terrain(v);
		}
		inp.Close();
		if (src)
		{
			m_Api.DeleteEntity(src);
		}
		m_Out.Close();
		Print("[SO] object probe done, " + n.ToString() + " prefabs");
		Workbench.Exit(0);
	}

	protected float Hit(vector s, vector t, IEntity only = null)
	{
		TraceParam tp = new TraceParam();
		tp.Start = s;
		tp.End = t;
		tp.Flags = TraceFlags.ENTS;
		if (only)
			tp.Include = only;
		float f = m_World.TraceMove(tp, null);
		if (f >= 1)
			return -1;
		return f;
	}

	protected void Kids(IEntity e, int depth)
	{
		IEntity c = e.GetChildren();
		while (c)
		{
			vector m[4];
			c.GetWorldTransform(m);
			vector mn, mx;
			c.GetBounds(mn, mx);
			string pf = "";
			VObject vo = c.GetVObject();
			if (vo)
				pf = vo.GetResourceName();
			string s = "K " + depth.ToString() + "|" + pf;
			s += "|" + V(m[3] - m_Org) + "|" + V(m[0]) + "|" + V(m[1]) + "|" + V(m[2]);
			s += "|" + V(mn) + "|" + V(mx);
			m_Out.WriteLine(s);
			if (depth < 3)
				Kids(c, depth + 1);
			c = c.GetSibling();
		}
	}

	protected void Terrain(array<string> v)
	{
		float x0 = v[1].ToFloat();
		float z0 = v[2].ToFloat();
		float x1 = v[3].ToFloat();
		float z1 = v[4].ToFloat();
		float gridStep = v[5].ToFloat();
		for (float x = x0; x <= x1; x += gridStep)
		{
			for (float z = z0; z <= z1; z += gridStep)
			{
				float y = m_Api.GetTerrainSurfaceY(x, z);
				float top = 0;
				float f = Hit(Vector(x, y + 60, z), Vector(x, y + 0.05, z));
				if (f >= 0)
					top = 60 - f * 59.95;
				m_Out.WriteLine("T " + x.ToString(-1, 1) + " " + z.ToString(-1, 1) + " " + y.ToString(-1, 2) + " " + top.ToString(-1, 2));
			}
		}
	}

	protected string V(vector v)
	{
		return v[0].ToString(-1, 3) + " " + v[1].ToString(-1, 3) + " " + v[2].ToString(-1, 3);
	}
}
