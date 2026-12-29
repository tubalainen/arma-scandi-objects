r"""Val av grafikkort för Cycles, gemensamt för alla bilder och bakningar i tools\miljo. Bygger på grafikkort() i tools\nyahus\scenrit.py."""
import bpy, os


def grafikkort(s):
    """Cycles på grafikkortet: OptiX, annars CUDA. Skriver ut vad som är valt och varnar högt om det blir processorn. Brusborttagningen körs på kortet och scenen ligger kvar mellan bilderna.
    ENHET=CPU tvingar processorn, GRAFIK_GAMMAL=1 ger det gamla sättet (för jämförelser)."""
    s.render.engine, valda = "CYCLES", []
    p = bpy.context.preferences.addons["cycles"].preferences
    for typ in () if os.environ.get("ENHET") == "CPU" else ("OPTIX", "CUDA"):
        try:
            p.compute_device_type = typ
        except TypeError:                                                   # typen finns inte i den här Blender-versionen
            continue
        p.get_devices()
        valda = [d for d in p.devices if d.type == typ]
        for d in p.devices:
            d.use = d.type == typ
        if valda:
            break
    s.cycles.device = "GPU" if valda else "CPU"
    if not os.environ.get("GRAFIK_GAMMAL"):
        s.cycles.denoising_use_gpu, s.render.use_persistent_data = bool(valda), True
    print("GRAFIK", p.compute_device_type if valda else "-", s.cycles.device, [d.name for d in valda], "brus:", s.cycles.denoiser, "kort" if s.cycles.denoising_use_gpu else "processor", "kvar mellan bilder:", s.render.use_persistent_data, flush=True)
    if not valda:
        print("GRAFIK VARNING: INGET GRAFIKKORT, RÄKNAR PÅ PROCESSORN", flush=True)
