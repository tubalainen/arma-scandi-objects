r"""Jämförelseprov för ärende 41: samma yta med och utan DisableInteriorProbes 1, bytt i samma körning med $remap.

Läge A = materialet utan raden, B = samma material med raden, K = kontrollmaterial (visar att bytet verkligen tar)."""
import hashlib, re
from pathlib import Path
KL = {"MatPBRMulti", "MatPBRBasic", "MatPBRDecal", "MatPBR2Layers", "MatPBRBasicGlass"}
MAPP = "Assets/ProbProv"
C = '''
	static const ref array<string> BYT = {@BYT@};		// "modell plats utan med"
	static void Byt(IEntity e, string lage, inout int n, bool spara)
	{
		if (e.GetVObject())
		{
			string x = FilePath.StripPath(e.GetVObject().GetResourceName());
			string r;
			foreach (string s : BYT)
			{
				array<string> v = {};
				s.Split(" ", v, true);
				if (v[0] != x)
					continue;
				int k = 2;
				if (lage == "B")
					k = 3;
				string m = v[k];
				if (lage == "K")
					m = "@KONTROLL@";
				r += "$remap '" + v[1] + "' '" + m + "';";
				n++;
			}
			if (!r.IsEmpty())
				e.SetObject(e.GetVObject(), r);
		}
		for (IEntity b = e.GetChildren(); b; b = b.GetSibling())
			Byt(b, lage, n, spara);
	}

	static void TillHus(IEntity e, IEntity hus, vector p, float vrid)
	{
		vector m[4];
		hus.GetWorldTransform(m);
		vector t[4];
		Math3D.AnglesToMatrix(Vector(Math3D.MatrixToAngles(m)[0] + vrid, 0, 0), t);
		t[3] = hus.CoordToParent(p);
		e.SetWorldTransform(t);
		e.Update();
	}

	static void Wb()'''
STEG = '''		if (v[1] == "byt" && i >= 0 && s_aEnt[i])
		{
			int nb;
			Byt(s_aEnt[i], v[3], nb, false);
			Say("BYT " + v[2] + " " + v[3] + " platser " + nb.ToString());
			if (nb == 0)
				Say("FEL inget byttes " + v[2]);
		}
		else if (v[1] == "tillhus" && i >= 0 && s_aEnt[i])
			TillHus(s_aEnt[i], s_aEnt[0], Vec(v, 3), v[6].ToFloat());
		else if (v[1] == "ut")
'''


def gor(c, SRC, IN, MOD, skriv, kontroll, vanilj, mod_mappar):
    """Skriver materialen med raden i provaddonet och lägger in bytet i provskriptet."""
    byt, gjort = [], {}
    for rot, filer in ((IN, IN.rglob("*.xob.meta")), (MOD, [f for m in mod_mappar for f in (MOD / m).rglob("*.xob.meta")])):
        for f in filer:
            for plats, res in re.findall(r'SourceMaterial "([^"]+)"\s+AssignedMaterial "([^"]+)"', f.read_text(encoding="utf-8")):
                rel = res.split("}")[1]; e = next((d / rel for d in (IN, MOD) if (d / rel).exists()), None)
                if e is None: continue
                t = e.read_text(encoding="utf-8")
                if "DisableInteriorProbes 1" in t: utan, med = re.search(r': "([^"]+)"', t)[1], res          # vår färdiga utvändiga variant ärver den utan
                else:
                    if t.split()[0] not in KL: continue
                    utan = res; g = hashlib.md5(("prob" + res).encode()).hexdigest()[:16].upper(); med = f"{{{g}}}{MAPP}/P_{g}.emat"
                    if g not in gjort:
                        gjort[g] = 1; skriv(SRC / MAPP / f"P_{g}.emat", f'{t.split()[0]} : "{res}" {{\n DisableInteriorProbes 1\n}}\n')
                        k = "".join(f"  EMATResourceClass {p}{'' if p == 'PC' else ' : PC'} {{\n  }}\n" for p in ("PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS")); skriv(SRC / MAPP / f"P_{g}.emat.meta", f'MetaFileClass {{\n Name "{med}"\n Configurations {{\n{k} }}\n}}\n')
                assert not {" ", "'"} & set(plats + utan + med), (plats, utan, med); byt.append(f"{f.name[:-5]} {plats} {utan} {med}")
    byt += vanilj; print("prob: byten", len(byt), "nya material", len(gjort), flush=True)
    a = '\t\tif (v[1] == "ut")\n'; b = "\n\tstatic void Wb()"; assert c.count(a) == 1 and c.count(b) == 1
    return c.replace(a, STEG).replace(b, C.replace("@BYT@", ",\n\t\t".join(f'"{x}"' for x in byt)).replace("@KONTROLL@", kontroll))
