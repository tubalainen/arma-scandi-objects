"""Mått och klass på vanilla-prefabs utan Workbench -> tools/sexhus/matt.json (lånar tools/bensin/matt.py)."""
import importlib.util, json, re, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parent.parent
s = importlib.util.spec_from_file_location("m", ROOT / "tools/bensin/matt.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
m.OUT = ROOT / ".tmp/sexhus/vanilla"
NAMES = """DoorSet_PrisonCell_L_EXT_B Door_PrisonCell_E_A_Left_INT_ST_B DoorSet_Office_E_Balcony_L_SPE DoorSet_Office_E_Balcony_R_SPE DoorSet_Village_E_01_R_INT_ST_B
DoorSet_Village_E_01_R_EXT_ST_B_brown Win_village_e_a_130x142_2_B Win_village_e_a_130x72_2_B Win_village_e_a_90x72_1_B Win_woodenhouse_130x142_0_B
PoliceControlPanel_01 Computer_E_01_on Computer_E_01_off Typewriter_01 CabinetMetal_01_grey_V1 CabinetMetal_02_grey_V1 CabinetCardFile_01 Safe_01 Desk_01_short Desk_01_long
ChairOffice_01 Chair_01_blue Chair_01_red Chair_03_blue Chair_03_brown BenchOffice_01 PhoneTable_01_grey PhoneTable_01_black FileOffice_01_Stack FileOffice_01 Flipchart_01 NoticeBoardCork_01 WallMap_01
PlantRoom_01 PlantRoom_02 PlantRoom_03 PlantRoom_04 ShoppingBasket_01_red ShoppingCart_01 Bed_01 Toilet_01 Toilet_02 Sink_01 Urinal_01 MirrorBathroom_01 BinInterior_01_red BinInterior_01_white
TrashBin_02 LampFluorescent_01 LampFluorescent_02 ClockWall_01 CoatRack_01 CoatRack_04 FireExtinguisher_01 FirstAidBox_01 Pallet_01 CardboardBoxStack_01 CardboardBox_01 CardboardBox_02 CardboardBox_05
CardboardBox_07 Rack_01_Long Rack_01_Short ShelfUniversal_01_wide PalletJack_01 SackTruck_01 Crate_01_red Crate_01_green Crate_01_yellow Kitchen_02 Fridge_01 TableKitchen_01 ChairOld_01 TableSmall_01_LightWood
Table_01 Table_02 RadioSmall_01_black LitterInterior_USSR_01_mug Notebook_01_Open Notebook_01_Single_Blue Bucket_01 Broom_01 TowelRack_01 Mailbox_02 BenchStreet_01_green BenchStreet_01_red
Television_01 TV_01 RadiatorCastIron_01_130_v2 Fan_01 LampDesk_01 LampTable_01 AshtrayStreet_01 BikeRack_01 GarbageContainer_01 FlowerpotStreet_01_rect_long_begonia_red Bookshelf_01 Dresser_01 Sofa_01 Couch_01 Typewriter_01_grey Notebook_01_Stack NoticeBoardCork_01_posters CoatRack_05 NewspaperStand_01""".split()
r = subprocess.run([sys.executable, str(m.PAK.with_name("rdb.py")), "--game", "Prefabs/(Props|Structures/BuildingParts)/.*/(" + "|".join(NAMES) + ")[.]et$"], capture_output=True, text=True).stdout
res = {}
for ref in re.findall(r"\{[0-9A-F]{16}\}\S+\.et", r):
    p = ref.split("}")[1]; n = p.rsplit("/", 1)[1][:-3]
    if n not in NAMES or "/Auto/" in p: continue
    x = m.xob_of(p); b = m.bounds(x) if x else None
    res[n] = {"ref": ref, "b": b, "cls": re.match(r"\s*(\w+)", m.get(p).read_text(encoding="utf-8")).group(1)}
    print(f"{n:38} {res[n]['cls']:26} {b}")
print("saknas", sorted(set(NAMES) - set(res)))
(HERE / "matt.json").write_text(json.dumps(res, indent=1, sort_keys=True), encoding="utf-8")
