r"""blender --python tools\forskola\barnplagg\med.py -- <baka|provbild> <argument ...>     kör skolans klädskript med barnplaggens skala, tygtjocklek och trianglar. CPU=1: bara processorn"""
import os, runpy, sys
from pathlib import Path
K = Path(__file__).resolve().parents[2] / "skola/klader"; sys.path.insert(0, str(K)); import scen as S  # noqa: E402
S.SKALA = 1400.; S.TJOCK = {"Galonjacka": .0022, "Vinterjacka": .0034, "Skaljacka_barn": .0024, "Fleecetroja": .0032, "Brandrock": .0028, "Riddarrock": .0024}; S.TRI = {n: (2400, 900, 280) for n in S.TJOCK}
if os.environ.get("CPU"):
    def cpu(): import bpy; bpy.ops.preferences.addon_enable(module="cycles"); sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.use_denoising = True; return sc
    S.gpu = cpu
i = sys.argv.index("--"); namn = sys.argv[i + 1]; del sys.argv[i + 1]; runpy.run_path(str(K / f"{namn}.py"), run_name="__main__")
