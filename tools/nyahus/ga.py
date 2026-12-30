"""Steget ga: går igenom hela huset som en spelare, från dörren och vidare överallt dit det går att gå (rutor om 25 cm, trappsteg upp till 55 cm), i vårt hus och i spelets.
Platser som nås i spelets hus men inte i vårt är osynliga hinder, möbler i vägen eller trappor som spärrats. Stegar täcks inte."""
import json, re
from pathlib import Path
import numpy as np
import provgem

KOD = """
	static float GaTras(IEntity e, vector a, vector b, float r)
	{
		TraceParam t = new TraceParam();
		if (r > 0)
		{
			TraceSphere s = new TraceSphere();
			s.Radius = r;
			t = s;
		}
		t.Start = e.CoordToParent(a);
		t.End = e.CoordToParent(b);
		t.Flags = TraceFlags.ENTS | TraceFlags.WORLD;
		t.LayerMask = EPhysicsLayerPresets.Character;
		return GetGame().GetWorld().TraceMove(t, null);
	}

	// ga <namn> x y z minx minz maxx maxz
	static void Ga(IEntity e, array<string> v)
	{
		float S = 0.25;
		set<int> sett = new set<int>();
		array<vector> ko = {};
		array<vector> hall = {"0.25 0 0", "-0.25 0 0", "0 0 0.25", "0 0 -0.25"};
		ko.Insert(Vector(Math.Round(v[3].ToFloat() / S) * S, v[4].ToFloat(), Math.Round(v[5].ToFloat() / S) * S));
		FileHandle f = FileIO.OpenFile("$profile:ga_" + v[2] + ".txt", FileMode.WRITE);
		for (int i = 0; i < ko.Count() && i < 40000; i++)
		{
			vector p = ko[i];
			f.WriteLine(p[0].ToString(-1, 2) + " " + p[1].ToString(-1, 2) + " " + p[2].ToString(-1, 2));
			foreach (vector d : hall)
			{
				vector q = p + d;
				if (q[0] < v[6].ToFloat() || q[2] < v[7].ToFloat() || q[0] > v[8].ToFloat() || q[2] > v[9].ToFloat())
					continue;
				vector u = Vector(q[0], p[1] + 0.55, q[2]);
				float n = GaTras(e, u, u - "0 1.15 0", 0);
				if (n >= 1)
					continue;
				q[1] = u[1] - 1.15 * n;
				int nyckel = (Math.Round(q[0] / S) + 200) * 1000000 + (Math.Round(q[2] / S) + 200) * 1000 + Math.Round((q[1] + 30) / 0.4);
				if (sett.Contains(nyckel))
					continue;
				if (GaTras(e, p + "0 0.9 0", q + "0 0.9 0", 0.28) < 1 || GaTras(e, q + "0 0.9 0", q + "0 1.4 0", 0.25) < 1)
					continue;
				sett.Insert(nyckel);
				ko.Insert(q);
			}
		}
		f.Close();
		Say("GA " + v[2] + " rutor " + ko.Count().ToString());
	}

"""


def hus(prov): return getattr(prov, "HUS", None) or provgem.HUS


def forbered(prov, rader, R):
    """Spelets hus bredvid vårt, och raderna i planen."""
    H = hus(prov); PL, L, V = [], [], {}
    for k, (o, scen) in H.items():
        V[f"g{k}"] = next(r for r in sorted(R, key=lambda r: not r.startswith("Prefabs/")) if r.endswith(f"/{scen}.et")); r = next(r for r in rader if r[1].endswith(f"/SO_{o}.et")); a, b = [[float(x) for x in r[i].split()] for i in (4, 5)]
        d = max(((float(q.split()[i]), float(q.split()[i + 1]), float(n.split("@")[1]) - .08) for n, q in provgem.dorrar(scen) for i in (0, 4)), key=lambda p: max(abs(p[0]) / max(b[0], -a[0]), abs(p[1]) / max(b[2], -a[2])), default=(0, b[2] + .5, 0))
        for n, w in ((f"{k}0", o), (f"q{k}", f"v_g{k}")):
            PL.append(f"{n} {w} 0.5 205 {round(max(b[0] - a[0], b[2] - a[2]) * .75 + 6)}"); L += [f"3500 dorrar {n} oppnar 1", f"2500 ga {n} {d[0]:.2f} {d[2] + .1:.2f} {d[1]:.2f} {a[0] - 1:.2f} {a[2] - 1:.2f} {b[0] + 1:.2f} {b[2] + 1:.2f}"]
    prov.VANILJ = {**getattr(prov, "VANILJ", {}), **V}; prov.PLATS["ga"] = PL; plan = prov.plan; prov.plan = lambda s: L if s == "ga" else plan(s)


def kod(c):
    g, a = "\tstatic void Kollision()\n", '\t\telse if (v[1] == "kollision")\n'; assert c.count(g) == c.count(a) == 1
    return c.replace(g, KOD.lstrip("\n") + g).replace(a, '\t\telse if (v[1] == "ga" && i >= 0 && s_aEnt[i])\n\t\t\tGa(s_aEnt[i], v);\n' + a)


def jamfor(prov, prof):
    """Skriver ut vad som nås i spelets hus men inte i vårt, våning för våning och samlat i klumpar."""
    las = lambda n: np.array([[float(x) for x in l.split()] for l in (prof / f"ga_{n}.txt").read_text().splitlines()])
    for k, (o, scen) in hus(prov).items():
        A, B = las(f"{k}0"), las(f"q{k}"); kvar = [b for b in B if not ((np.abs(A[:, [0, 2]] - b[[0, 2]]).max(1) < .3) & (np.abs(A[:, 1] - b[1]) < .5)).any()]; print(f"GA {o}: {len(A)} rutor, spelets {len(B)}, bara i spelets {len(kvar)}; våningar", {h: (int((np.floor(A[:, 1]) == h).sum()), int((np.floor(B[:, 1]) == h).sum())) for h in np.unique(np.floor(B[:, 1])).astype(int)})
        while kvar:
            K_ = [kvar.pop()]
            for p in K_:
                nara = [i for i, q in enumerate(kvar) if np.abs(q - p).max() < .6]; K_ += [kvar[i] for i in nara]; kvar = [q for i, q in enumerate(kvar) if i not in set(nara)]
            if len(K_) >= 6: K_ = np.array(K_); print("   saknas", len(K_), "rutor vid", K_.mean(0).round(2), "från", K_.min(0).round(2), "till", K_.max(0).round(2))
