r"""Mask för Torgtantens upphöjda bokstäver, så att lom_tex.py kan göra dem ljusare (nött metall).

    blender.exe -b --factory-startup --disable-autoexec --python tools\miljo\text_mask.py -- <fbx-mapp> <mats.json> <ut.json> <figur.blend> baka_brons tant

Skriver tantst_brons_text.npy. Rör inga andra bakade kartor."""
import runpy, shutil, sys, tempfile
from pathlib import Path
import bpy, numpy as np
HAR = Path(__file__).resolve().parent
sys.path.insert(0, str(HAR))
import lom_spel as LS  # noqa: E402
riktig = LS.baka


def baka(namn):
    bpy.ops.wm.open_mainfile(filepath=LS.NAT)
    o = bpy.data.objects["brons_tat"]
    co = np.empty(len(o.data.vertices) * 3)
    o.data.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3) @ np.array(o.matrix_world.to_3x3()).T + np.array(o.matrix_world.translation)
    ner = co[co[:, 2] < co[:, 2].min() + .10]
    fram = ner[:, 1].min()
    print("TEXT fram", round(fram, 4), "antal", int((ner[:, 1] < fram + .0022).sum()), "x", ner[ner[:, 1] < fram + .0022][:, 0].min().round(3), ner[ner[:, 1] < fram + .0022][:, 0].max().round(3), flush=True)

    def kanaler(brons):
        m = bpy.data.materials.new("mask")
        N = LS.Nod(m)
        s = N.n.new("ShaderNodeSeparateXYZ")
        N.l.new(N.n.new("ShaderNodeNewGeometry").outputs["Position"], s.inputs[0])
        v = N.ma("GREATER_THAN", N("Attribute", 2, _attr={"attribute_name": "del"}), 8.5) if LS.ARG[5] == "sv" else N.ma("MULTIPLY", N.ma("LESS_THAN", s.outputs[1], float(fram + .0022)), N.ma("LESS_THAN", s.outputs[2], float(co[:, 2].min() + .10)))
        return m, N, {"text": v}, {}, v
    LS.kanaler = kanaler
    ut = LS.OUT
    LS.OUT = Path(tempfile.mkdtemp(dir=ut))
    riktig(namn)
    f = LS.OUT / f"{LS.PRE}_{namn}_text.npy"
    a = np.load(f)
    print("TEXT täcker", round(float((a[..., 0] > .5).mean()) * 100, 3), "% av kartan", flush=True)
    shutil.move(f, ut / f.name)
    shutil.rmtree(LS.OUT)


LS.baka = baka
runpy.run_path(str(HAR / "staty_spel.py"), run_name="__main__")
