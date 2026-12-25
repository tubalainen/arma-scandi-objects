// Shoreline measuring for the boathouses, then surface heights on furniture. Nothing is saved.
// Input $profile:sjoytor.txt: "P <{GUID}prefab>" then "M key lx lz ytop" (local to the prefab); output $profile:sjoytor_out.txt: "M key h1 h2 ..."
// Input $profile:sjostrand.txt: x0 z0 x1 z1 step
// Output $profile:sjostrand_out.txt: "Y x y0 y1 ..." (terrain height along z, a row continues on the next line with the same x), "O x z top" where terrain is -0.8..2.5 m and something stands higher than 0.4 m

[WorkbenchPluginAttribute(name: "SO: sjo strand", wbModules: {"WorldEditor"})]
class SO_SjoStrandPlugin : WorkbenchPlugin
{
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
		FileHandle inp = FileIO.OpenFile("$profile:sjostrand.txt", FileMode.READ);
		FileHandle res = FileIO.OpenFile("$profile:sjostrand_out.txt", FileMode.WRITE);
		if (!api || !inp || !res)
		{
			Workbench.Exit(5);
			return;
		}
		string r;
		inp.ReadLine(r);
		inp.Close();
		array<string> v = {};
		r.Split(" ", v, true);
		float x0 = v[0].ToFloat();
		float z0 = v[1].ToFloat();
		float x1 = v[2].ToFloat();
		float z1 = v[3].ToFloat();
		float gridStep = v[4].ToFloat();
		BaseWorld world = api.GetWorld();
		int objects = 0;
		for (float x = x0; x < x1; x += gridStep)
		{
			string line = "Y " + x.ToString(-1, 1);
			for (float z = z0; z < z1; z += gridStep)
			{
				float y = api.GetTerrainSurfaceY(x, z);
				line += " " + y.ToString(-1, 2);
				if (line.Length() > 900)
				{
					res.WriteLine(line);
					line = "Y " + x.ToString(-1, 1);
				}
				if (y < -0.8 || y > 2.5)
					continue;
				TraceParam tp = new TraceParam();
				tp.Start = Vector(x, y + 40, z);
				tp.End = Vector(x, y + 0.1, z);
				tp.Flags = TraceFlags.ENTS;
				float f = world.TraceMove(tp, null);
				float top = 40 - f * 39.9;
				if (f < 1 && top > 0.4)
				{
					res.WriteLine("O " + x.ToString(-1, 1) + " " + z.ToString(-1, 1) + " " + top.ToString(-1, 2));
					objects++;
				}
			}
			res.WriteLine(line);
		}
		res.Close();
		Print("[SO] strand done, objects " + objects.ToString());
		Surfaces(api, world);
		Workbench.Exit(0);
	}

	protected void Surfaces(WorldEditorAPI api, BaseWorld world)
	{
		FileHandle inp = FileIO.OpenFile("$profile:sjoytor.txt", FileMode.READ);
		FileHandle res = FileIO.OpenFile("$profile:sjoytor_out.txt", FileMode.WRITE);
		if (!inp || !res)
			return;
		IEntitySource src = null;
		IEntity e = null;
		vector org;
		int n = 0;
		string r;
		while (!inp.IsEOF())
		{
			r = "";
			inp.ReadLine(r);
			if (r.Length() < 3)
				continue;
			array<string> v = {};
			r.Split(" ", v, true);
			if (v[0] == "P")
			{
				if (src)
					api.DeleteEntity(src);
				vector pos = "1250 0 2600";
				pos[0] = pos[0] + n * 12;
				pos[1] = api.GetTerrainSurfaceY(pos[0], pos[2]) + 60;
				n++;
				api.BeginEntityAction("ytor");
				src = api.CreateEntity(v[1], "", api.GetCurrentEntityLayerId(), null, pos, "0 0 0");
				api.EndEntityAction("ytor");
				e = null;
				if (src)
					e = api.SourceToEntity(src);
				if (e)
					org = e.GetOrigin();
				else
					Print("[SO] cannot create " + v[1], LogLevel.WARNING);
			}
			else if (v[0] == "M" && e)
			{
				string line = "M " + v[1];
				float x = org[0] + v[2].ToFloat();
				float z = org[2] + v[3].ToFloat();
				float y = org[1] + v[4].ToFloat();
				for (int k = 0; k < 8; k++)
				{
					if (y < org[1] + 0.05)
						break;
					TraceParam tp = new TraceParam();
					tp.Start = Vector(x, y, z);
					tp.End = Vector(x, org[1] - 0.05, z);
					tp.Flags = TraceFlags.ENTS;
					float f = world.TraceMove(tp, null);
					if (f >= 1)
						break;
					float hy = y + (org[1] - 0.05 - y) * f;
					float loc = hy - org[1];
					line += " " + loc.ToString(-1, 3);
					y = hy - 0.04;
				}
				res.WriteLine(line);
			}
		}
		if (src)
			api.DeleteEntity(src);
		inp.Close();
		res.Close();
		Print("[SO] surfaces done, prefabs " + n.ToString());
	}
}
