"""Mått och entitetsklass på vanilla-möblerna, utan Workbench -> tools/butik/matt.json (lånar tools/bensin/matt.py)."""
import importlib.util, json, re, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parent.parent
s = importlib.util.spec_from_file_location("m", ROOT / "tools/bensin/matt.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
m.OUT = ROOT / ".tmp/butik/vanilla"
NAMES = """CoolingBoxShop_01 ScaleShop_01_white NewspaperStand_01 ShoppingBasket_01_pile ShoppingBasket_01_red ShoppingCart_01
CoffeeGrinderShop_01 BreadSlicer_01_orange Toilet_02 Sink_01 Rack_01_Long Rack_01_Short Pallet_01 CardboardBoxStack_01 CardboardBox_01
CardboardBox_02 CardboardBox_03 CardboardBox_05 CardboardBox_07 Crate_01_red Crate_01_green Crate_01_white Crate_01_yellow LampFluorescent_01
LampFluorescent_02 LampFluorescent_01_exterior PalletJack_01 FirstAidBox_01 TrashBin_02 BenchStreet_01_green Kitchen_02 ChairOld_01 TableKitchen_01
Fridge_01 MirrorBathroom_01 Desk_01_short ClockWall_01 CoatRack_01 FireExtinguisher_01 Mailbox_02 Broom_01 Bucket_01 ClockPunch_01""".split()
r = subprocess.run([sys.executable, str(m.PAK.with_name("rdb.py")), "--game", "Prefabs/Props/.*/(" + "|".join(NAMES) + ")[.]et$"], capture_output=True, text=True).stdout
res = {}
for ref in re.findall(r"\{[0-9A-F]{16}\}\S+\.et", r):
    p = ref.split("}")[1]; n = p.rsplit("/", 1)[1][:-3]
    if n not in NAMES: continue
    x = m.xob_of(p); b = m.bounds(x) if x else None
    f, cls = m.get(p), None
    cls = re.match(r"\s*(\w+)", f.read_text(encoding="utf-8")).group(1)
    res[n] = {"ref": ref, "b": b, "cls": cls}
    print(f"{n:28} {cls:28} {b}")
print("saknas", set(NAMES) - set(res))
(HERE / "matt.json").write_text(json.dumps(res, indent=1, sort_keys=True), encoding="utf-8")
