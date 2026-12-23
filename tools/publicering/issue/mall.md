## Goal

Maps of Sweden, Norway and Denmark get buildings from the Workshop addon **Arma Scandinavian Objects**, together with SFP Objects: Arma Scandinavian Objects first, SFP Objects where it has nothing that fits, the base game last.

- Addon: [Arma Scandinavian Objects](https://reforger.armaplatform.com/workshop/@GUID@), ID `@ID@`, GUID `@GUID@`, version **@VERSION@**, licence APL, base game as its only dependency.
- It adds what SFP Objects lacks: @TILLSKOTT@.
- Prefab paths and GUIDs are fixed from this version on.

Code references below are to v2.4.0.

## What has to change

1. **The pack.** Add `SCANDI_OBJECTS` (`key="scandi_objects"`) to `config/object_packs.py`, `measured_version="@VERSION@"`, countries SE, NO, DK.
2. **Two packs at once.** `resolve_object_pack` returns the first pack that matches the country, so a second pack for SE would never be picked by `auto`, and picking it by key turns SFP Objects off. That also removes the Swedish road signs, because `SIGN_PACK_KEY` is `sfp_objects`. Let a map carry an ordered list of packs. `building_catalogue(pack)`, `metadata["object_pack"]["selected"]`, `revert_object_pack` and the setup guide take one key today.
3. **Two switches in the UI.** Today one checkbox, `opt-object-pack`, sends `auto` or `none`. Add one for Arma Scandinavian Objects that works the same way. Requests that send the old `object_pack` values must still work.
4. **Per-prefab rows in `config/buildings.py`** from the table below: GUID, class, RELATIVE_Y, footprint, box centre, foundation, floor, entrance, and `BUILDING_PREFAB_ADDON`.
5. **Catalogue** in `PACK_BUILDING_PREFABS`, `PACK_BUILDING_SIZE_CLASSES` and `PACK_BUILDING_LARGE_STOCK`. Prefabs with the same variant group are colours of one model and belong in `BUILDING_PREFAB_VARIANTS`.
6. **Rules that block some of the houses today:**
   - `BUILDING_SKIP_TYPES` skips `carport`. Skip it only when no active pack has a carport.
   - Terraces are laid with `TERRACE_ROW_PITCH_M` = 12.25 m per house. `SO_Radhus_4` is four homes in one prefab, 6.60 m per home, so it needs its own row rule.
7. **Fixture.** `tests/fixtures/object_pack_scandi_objects.json` is at the end of this issue, in the format of the SFP one.

## Acceptance criteria

- [ ] On a Swedish map with both switches on, buildings come from Arma Scandinavian Objects first and SFP Objects second, and the road signs are still there
- [ ] Each switch can be turned off on its own; with both off the map uses the base game only
- [ ] `addon.gproj` lists an addon only when something from it is placed, and the setup guide, import manifest and completion screen name each one with its version
- [ ] Every GUID, class, flag and dimension in `config/` is held to the fixture by a test
- [ ] Houses with a known front turn it to the road (#542), and no door ends up out of reach (#541)
- [ ] A map outside SE, NO and DK comes out unchanged
- [ ] A generated Swedish map opens in Workbench with both addons installed, and one of each building type has been looked at

## Out of scope

Each of these is a follow-up of its own:

- Boathouses and boat sheds. Their origin is the water line, and buildings on water are skipped today.
- The petrol station as a whole site, from `amenity=fuel`. No rule exists.
- Water towers, in `config/landmarks.py`.
- Turning the railway station to the track, and platforms.
- Letter boxes, post boxes, phone boxes, milk stands and rowing boats.
- The importer. From reading v0.12.0 it needs no change: it takes the required addons from the package's manifest.

## Buildings

Sizes in metres in the prefab's own axes (X × Z, height). Centre is the box centre (x, z) from the origin. Foundation is the depth below the origin, floor the height above it. Front is the compass bearing of the entrance side in the prefab's own frame, clockwise from local +Z, as in `BUILDING_PREFAB_ENTRANCE`. `?` is not measured: do not guess it. Boxes are read from the model files.

@TABELL@

Floor heights that need care:

- `SO_FarmHouse_E_1L01_Falu`: uncertain. 0.09 is the generator's own value for the base game house it is made from. Measured in Workbench: 0.28 in the dwelling and 0.18 in the barn.
- `SO_Villa60_*`: two levels. 0 is the lowest larger floor, the rest is at 0.19.
- `SO_Maskinhall_*`: -0.13 is the generator's value for the base game hall. The measured median is 0.02, the ramps are lower.
- `SO_Carport_01`, `SO_Vedbod_Falu`: open to the ground.

The current Workshop version is 1.0.1. Prefab paths, GUIDs and sizes are the same as in 1.0.0. The `SO_Villa60_*` result under Checked is with the outer door fix in 1.0.1.

@SENARE@

<details><summary>tests/fixtures/object_pack_scandi_objects.json</summary>

```json
@FIXTUR@
```

</details>
