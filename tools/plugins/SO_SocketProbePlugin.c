// Measures how vanilla windows and doors sit on their sockets: creates the prefabs in
// $profile:probe.txt, and for each prints its own bounds and every child's prefab, local
// position, local axes (right/up/forward in the parent's frame) and bounds. Exits without saving.
// Output: $profile:probe_out.txt

[WorkbenchPluginAttribute(name: "SO: socket probe", wbModules: {"WorldEditor"})]
class SO_SocketProbePlugin : WorkbenchPlugin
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
		FileHandle inp = FileIO.OpenFile("$profile:probe.txt", FileMode.READ);
		m_Out = FileIO.OpenFile("$profile:probe_out.txt", FileMode.WRITE);
		int layer = api.GetCurrentEntityLayerId();
		vector pos = "1300 0 2700";
		string r;
		int guard = 0;
		while (!inp.IsEOF() && guard < 500)
		{
			guard++;
			r = "";
			inp.ReadLine(r);
			if (r.Length() < 20)
				continue;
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
			api.DeleteEntity(src);
			api.EndEntityAction("probe");
		}
		m_Out.Close();
		Print("[SO] socket probe done");
		Workbench.Exit(0);
	}

	protected string V(vector v)
	{
		return v[0].ToString(-1, 3) + " " + v[1].ToString(-1, 3) + " " + v[2].ToString(-1, 3);
	}
}
