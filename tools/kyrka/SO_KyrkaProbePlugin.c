// Kyrkan: mäter prefabs (egna gränser + varje barns läge, axlar och gränser, som SO_SocketProbePlugin)
// och terrängen vid kandidatplatser för placeringen. Sparar inget.
//
// $profile:probe.txt  en "{GUID}path.et" per rad
// $profile:cands.txt  "x z" per rad: kandidatplatser (kyrkans origo)
// Ut: $profile:probe_out.txt
//   ROOT <ref> | mins | maxs
//    CHILD <prefab> | pos <x y z> | right .. | up .. | fwd .. | mins | maxs
//   CAND x z | lo hi | y vid origo      (terrängens min/max inom 34 x 18 m runt platsen)
//   RAY name | dist | klass             (se Rays)

[WorkbenchPluginAttribute(name: "SO: kyrka probe", wbModules: {"WorldEditor"})]
class SO_KyrkaProbePlugin : WorkbenchPlugin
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
			Workbench.Exit(4);
			return;
		}
		WorldEditorAPI api = we.GetApi();
		m_Out = FileIO.OpenFile("$profile:probe_out.txt", FileMode.WRITE);
		int layer = api.GetCurrentEntityLayerId();
		vector pos = "1300 0 2700";
		string r;
		int guard = 0;
		FileHandle inp = FileIO.OpenFile("$profile:probe.txt", FileMode.READ);
		while (inp && !inp.IsEOF() && guard < 500)
		{
			guard++;
			r = "";
			inp.ReadLine(r);
			if (r.Length() < 20)
				continue;
			bool rays = r.EndsWith("|rays");
			if (rays)
				r = r.Substring(0, r.Length() - 5);
			api.BeginEntityAction("probe");
			IEntitySource src = api.CreateEntity(r, "", layer, null, pos, "0 0 0");
			if (!src)
			{
				m_Out.WriteLine("FAIL " + r);
				api.EndEntityAction("probe");
				continue;
			}
			IEntity e = api.SourceToEntity(src);
			vector mn, mx;
			e.GetBounds(mn, mx);
			vector pm[4];
			e.GetWorldTransform(pm);
			m_Out.WriteLine("ROOT " + r + " | " + V(mn) + " | " + V(mx));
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
			if (rays)
				Rays(api, pm[3]);
			api.DeleteEntity(src);
			api.EndEntityAction("probe");
		}
		if (inp)
			inp.Close();

		FileHandle cin = FileIO.OpenFile("$profile:cands.txt", FileMode.READ);
		guard = 0;
		while (cin && !cin.IsEOF() && guard < 200)
		{
			guard++;
			r = "";
			cin.ReadLine(r);
			array<string> xz = {};
			r.Split(" ", xz, true);
			if (xz.Count() < 2)
				continue;
			float x = xz[0].ToFloat();
			float z = xz[1].ToFloat();
			float lo = 100000, hi = -100000;
			// kyrkan står öst-väst (altaret i öster): 34 m längs x, 18 m längs z
			for (float dx = -17; dx <= 17; dx += 2)
			{
				for (float dz = -9; dz <= 9; dz += 2)
				{
					float y = api.GetTerrainSurfaceY(x + dx, z + dz);
					if (y < lo) lo = y;
					if (y > hi) hi = y;
				}
			}
			m_Out.WriteLine("CAND " + x.ToString(-1, 1) + " " + z.ToString(-1, 1) + " | " + lo.ToString(-1, 2) + " " + hi.ToString(-1, 2) + " | " + api.GetTerrainSurfaceY(x, z).ToString(-1, 2));
		}
		if (cin)
			cin.Close();
		m_Out.Close();
		Print("[SO] kyrka probe done");
		Workbench.Exit(0);
	}

	// $profile:rays.txt: "name x y z dx dy dz len" i byggnadens lokala koordinater (origo = pos, ingen rotation).
	// Ut: "RAY name | dist | entity-klass" (dist -1 = ingen träff inom len).
	protected void Rays(WorldEditorAPI api, vector origin)
	{
		FileHandle f = FileIO.OpenFile("$profile:rays.txt", FileMode.READ);
		if (!f)
			return;
		BaseWorld world = api.GetWorld();
		int guard = 0;
		while (!f.IsEOF() && guard < 2000)
		{
			guard++;
			string line = "";
			f.ReadLine(line);
			array<string> p = {};
			line.Split(" ", p, true);
			if (p.Count() < 8)
				continue;
			vector s = Vector(p[1].ToFloat(), p[2].ToFloat(), p[3].ToFloat()) + origin;
			vector d = Vector(p[4].ToFloat(), p[5].ToFloat(), p[6].ToFloat());
			float len = p[7].ToFloat();
			TraceParam tp = new TraceParam();
			tp.Start = s;
			tp.End = s + d * len;
			tp.Flags = TraceFlags.ENTS | TraceFlags.WORLD;
			float frac = world.TraceMove(tp, null);
			string cls = "-";
			if (tp.TraceEnt)
				cls = tp.TraceEnt.ClassName();
			float dist = -1;
			if (frac < 1)
				dist = frac * len;
			m_Out.WriteLine("RAY " + p[0] + " | " + dist.ToString(-1, 3) + " | " + cls);
		}
		f.Close();
	}

	protected string V(vector v)
	{
		return v[0].ToString(-1, 3) + " " + v[1].ToString(-1, 3) + " " + v[2].ToString(-1, 3);
	}
}
