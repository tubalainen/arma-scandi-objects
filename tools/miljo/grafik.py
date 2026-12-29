r"""Val av grafikkort för Cycles, gemensamt för alla bilder och bakningar i tools\miljo."""
import bpy, os


def valj(scen=None):
    """OptiX, annars CUDA. Skriver ut enheten. Saknas grafikkort: tydlig varning, sedan processorn. ENHET=CPU tvingar processorn."""
    s = scen or bpy.context.scene
    s.render.engine = "CYCLES"
    p = bpy.context.preferences.addons["cycles"].preferences
    for typ in () if os.environ.get("ENHET") == "CPU" else ("OPTIX", "CUDA"):
        try:
            p.compute_device_type = typ
        except TypeError:                                                   # typen finns inte i den här Blender-versionen
            continue
        p.get_devices()
        kort = [d for d in p.devices if d.type == typ]
        if kort:
            for d in p.devices:
                d.use = d.type == typ
            s.cycles.device = "GPU"
            print(f"GRAFIK: {typ}, {', '.join(d.name for d in kort)}", flush=True)
            return typ
    s.cycles.device = "CPU"
    print("GRAFIK: processorn, tvingat med ENHET=CPU" if os.environ.get("ENHET") == "CPU" else "*** VARNING *** GRAFIK: INGET GRAFIKKORT HITTADES, räknar på processorn (mycket långsammare)", flush=True)
    return "CPU"
