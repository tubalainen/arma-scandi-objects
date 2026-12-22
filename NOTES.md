# SkandinaviskaObjekt: notes

What this project has established. Facts about Workbench itself go to the harness instead.
Full report (Swedish): `prototyp-rapport.md`.

## Decisions

- Only inheritance and new files; no vanilla file is overridden.
- Prototype A = re-skin via inherited `.emat` (`MatPBRMulti : "{GUID}vanilla.emat" { Color_n … }`) + inherited prefab with MeshObject `Materials` (entity ID F0DBA538AC2A0552, MeshObject {506EDA9D46FC6C06}).
- Prototype B = parametric Blender script (`tools\blender\lamellhus.py`) → FBX → xob; materials use vanilla `_SharedData` textures + tint; windows/doors/furniture as children at coordinates from `.tmp\lamellhus.json` (no sockets).

## Measured (2026-12-21)

- House_Wooden_E_1I01 EXT layers: 1 patches/plaster, 2 foundation, 3 all wall planks incl. corner boards, 4 roof. Walls and corner trim are not separable by colour.
- FarmHouse_E_1L01 Ext1: layers 1+2 walls, 3 barge boards/trim.
- FBX import mirrors z: Blender +Y → Enfusion +Z, so Enfusion (x,y,z) → Blender (x, z, y). (With (x,-z,y) the back ended up south.)
- `BOXVOL_*` meshes (closed boxes, no material) make the xob build fail ("Build failed", no reason). LOD/UTM_/PRT_ build fine.
- Box faces built with separate verts: `recalc_face_normals` cannot orient them; orient explicitly from box centre.
- WB creates empty `.emat` stubs without `.meta` on first import; xob.meta then references GUIDs that only resolve once you write `.emat` + `.meta` with those GUIDs.
- `DestructibleBuildingComponent_Brick_Huge.ct` carries a Hangar_01 ruin effect: override `m_aEffects { }`.
- `ST_Floor_House_E_01` is an atlas (checkerboard if tiled); use `ST_WoodPlanks_Floor_01`.
- import_asset.py on a reimport ended with exit 124 although the log says "Build successful" and the xob changed on disk.
- Vanilla part conventions: window 130x142 origin at opening centre, local +Z into the house; DoorSet_Village_E_01 origin bottom centre; yaw = compass bearing of local +Z.

## Open questions

- What a valid BOXVOL looks like (compare a vanilla building's FBX/xob).
- Lamellhus not tested in Play mode (doors, colliders, portals, destruction, LOD switch).
- No ruin / light probe for the lamellhus; FarmHouse falu ruin not made; mailbox not a child.

## Ommöblering + trapphus + tak (2026-12-21, speltest)
- Fridge_01: the door is local **+X** (not ±Z). Yaw = wall's inward bearing − 90, side x0 against the wall. Checked in pictures on both sides (+x / −x).
- Measured bounds (x0 y0 z0 x1 y1 z1) are in `tools\furniture_bounds.json` (SO_SocketProbePlugin). FlowerpotPelargonia_01 is a 1.37 m balcony box; LampInterior_01 is a 1.53 m floor lamp; Dresser_01 has its origin in a corner (x −1.5..0).
- Chairs ChairOld_01 with yaw = direction toward the table look right in pictures (front +Z).
- Balcony door: DoorSet_Office_E_Balcony_R_SPE (glazed, 1.44 × 2.49 m) centred in the 1.42 m hole.
- Roof access: Ladder_ApartmentPrefab_5I01_400_B (origin = top, climb 3.52 m, climber on +Z) against the front wall on the top landing; hole in the attic floor and the south roof slope (lamellhus.py ROOF_HOLE_*). HatchSet_Roof_01 is 2.1 × 1.85 m and stands in the local XY plane: too big, so it is not placed (gen: SO_ROOF_HATCH). Climbing not tested in game.
- Stair railings: sloped prisms (prism() in lamellhus.py) along the stair well on every flight, with collider; handrail on the wall side for looks only.
- Runner: `tools\run_gm_test2.py` (SO_STEPS, SO_SHOTS, commands in .tmp\gm\cmd.txt: gen/capture/build/probe2/play/stop). Python stdout to a file needs utf-8 (cp1252 crashed on '\ufffd').
- 2026-12-21 (round 2): wall() bug fixed: the plinth band laid wall pieces all the way up (double faces = flicker). Coplanar check in lamellhus.py (COPLANAR line): 292 → 10 (remaining are hidden inside the walls). The attic floor sits inside the outer walls. Door holes go 1 cm below the floor. Railings are steel balusters in the stair well, free of the steps. Ground-floor balcony doors have a concrete patio + 2 steps.
- Clearance check in gen_prototyp_b.py → tools\lamellhus_framkomlighet.txt (90 cm path door→targets, door swings, 1 m in front of counter, pictures not on openings, door swings in the stairwell). Exterior doors are turned so they open outward on the assumption that DoorSet opens toward its local +Z (not yet confirmed in play).

## Tavlor och bonader (2026-12-21, tråd "svensk rekvisita")

- 16 prefabs i `Prefabs/Props/Decorations/Tavlor/`, texturer/material i `Assets/Props/Decorations/Tavlor/Data/`. Källor, licenser och skript: `tools/tavlor/` (`tavlor.json`, `make_textures.py`, `gen_tavlor.py`, `bonader.py`, `egna_motiv.py`).
- Recept: vanillans tavelramar (PaintingBig_01/02, PaintingSmall_01/02). Duken är det övre vänstra hörnet av en atlas (BCR_4 i `_V1.emat`); rektangeln mättes genom att jämföra V1/V2/V3: Big_01 1024x610 av 1024, Small_01 655x1024 av 1024, Big_02 348x512 av 512, Small_02 512x367 av 512. Bara RGB i den rutan byts, alfa (roughness) och resten av atlasen är vanilla; atlasen skalas 2x.
- Prefab = `GenericEntity : <frame>_base.et`, MeshObject `{5872F0EB7FA40561}` Materials; Big_01 och Small_01 får även `_MLOD`-material (Big_02/Small_02 MLOD-texturer har okänd layout, far-LOD visar vanilla-motiv).
- Uppmätt (WBB_PrefabProbePlugin + capture): `relative_y 0` (Y är absolut höjd), origo i bildens mitt, motivet vänds mot lokal **+Z**, rättvänt och ej speglat. Ramens baksida ligger vid z=0 för Big_01/Small_01/Small_02 (origo i väggplanet); Big_02 har box z -0.045..0, så dess origo ska 0.045 m ut från väggen. yaw = kompassriktningen motivet ska vetta åt.
- Dst-modellerna (när tavlan förstörs) visar vanilla-motiv.
- `.edds` avkodas med `tools/tavlor/edds2png.py` (DX10 + COPY/LZ4-miptabell, Pillow).

| Prefab | Ram (mm) | Motiv |
|---|---|---|
| `{80FE28EFFA96388A}Prefabs/Props/Decorations/Tavlor/SO_Tavla_Big_AlgarVinter.et` | 1000 x 620 (liggande) | Älgar i vinterlandskap (1922) |
| `{31D947049533EFA8}Prefabs/Props/Decorations/Tavlor/SO_Tavla_Big_Stadshuset.et` | 1000 x 620 (liggande) | Stadshuset i skymning (egen tolkning) |
| `{258BA68B972525AA}Prefabs/Props/Decorations/Tavlor/SO_Tavla_Small_AlgSkogsbryn.et` | 650 x 450 (liggande) | Älg vid skogsbrynet (1920) |
| `{57FD22F9E6B08F98}Prefabs/Props/Decorations/Tavlor/SO_Tavla_Small_RottHus.et` | 650 x 450 (liggande) | Rött hus, Dalarö (1895) |
| `{0D55C9EDC65DBCA7}Prefabs/Props/Decorations/Tavlor/SO_Tavla_Small_Midsommardans.et` | 400 x 600 (stående) | Midsommardans (1897) |
| `{69ED7FB1AC845280}Prefabs/Props/Decorations/Tavlor/SO_Tavla_Small_Dalahast.et` | 400 x 600 (stående) | Dalahäst (egen tolkning, eget kurbitsmönster) |
| `{5AEF666CBBD3B8AF}Prefabs/Props/Decorations/Tavlor/SO_Tavla_Big_Molnet.et` | 550 x 770 (stående) | Molnet (1896) |
| `{C8172128D90EC282}Prefabs/Props/Decorations/Tavlor/SO_Tavla_Big_Tuvstarr.et` | 550 x 770 (stående) | Ännu sitter Tuvstarr kvar och ser ner i vattnet (1913) |
| `{262A871850CA6D4F}Prefabs/Props/Decorations/Tavlor/SO_Tavla_Big_BonadBortaBra.et` | 1000 x 620 (liggande) | Bonad: Borta bra men hemma bäst |
| `{F7122C22A679864C}Prefabs/Props/Decorations/Tavlor/SO_Tavla_Big_BonadHjarterum.et` | 1000 x 620 (liggande) | Bonad: Där det finns hjärterum finns det stjärterum |
| `{EC1D93D4CE5EABAF}Prefabs/Props/Decorations/Tavlor/SO_Tavla_Small_BonadEgenHard.et` | 650 x 450 (liggande) | Bonad: Egen härd är guld värd |
| `{632F2134B59CDABB}Prefabs/Props/Decorations/Tavlor/SO_Tavla_Small_BonadMorgonstund.et` | 650 x 450 (liggande) | Bonad: Morgonstund har guld i mund |
| `{AC3E1D857BD0B48A}Prefabs/Props/Decorations/Tavlor/SO_Tavla_Big_BonadVantar.et` | 550 x 770 (stående) | Bonad: Den som väntar på något gott väntar aldrig för länge |
| `{533F90788440942D}Prefabs/Props/Decorations/Tavlor/SO_Tavla_Small_BonadSvenskTiger.et` | 400 x 600 (stående) | Bonad: En svensk tiger (egen tolkning, egen tiger; inte 1941 års affisch av Bertil Almqvist, som är skyddad till 2042) |
| `{6F403B85F8A6FC64}Prefabs/Props/Decorations/Tavlor/SO_Tavla_Big_BonadHallTruten.et` | 1000 x 620 (liggande) | Bonad: Håll truten! (näve med stryptag runt trutens hals) |
| `{C9BCAD0F8D191D00}Prefabs/Props/Decorations/Tavlor/SO_Tavla_Big_BonadHallTrutenNabb.et` | 1000 x 620 (liggande) | Bonad: Håll truten! (näve håller ihop trutens näbb) |
- 2026-12-21 (round 3–4): far LODs (LOD1/LOD2) have windows/doors baked in: an opaque dark pane SO_Lamell_Pane (like vanilla's far-window texture, which is an 8×8 swatch, glass ≈ sRGB 56/54/53) and a brown door leaf SO_Lamell_DoorLod. Vanilla window_glass is translucent: over a dark surface it turned grey (owner, play test). Roof: custom hatch (lid propped open, handles, rim), 2 chimneys, 6 vent pipes; all in the coplanar check.
- Vanilla hatches measured: HatchSet_Lightbeacon 1.48×1.48 (horizontal, can be opened), HarborCrane 1.23×1.19, CoastalBattery 0.92×1.10, HatchSet_Roof_01 2.14×1.85.
- Paintings: own SO_Tavla_* (props session) inherit the vanilla frame bases → same dimensions/mounting as vanilla V variants. Lamellhus: motifs per apartment (MOTIV in gen_prototyp_b.py). Prototype A: copy of the vanilla furniture with paintings swapped (Furniture/*_furniture_sv.et); the wooden house goes via Base/SO_House_Wooden_E_1I01_Sv.et (a copy of the vanilla house, parent _Base) since an inherited child cannot be swapped.

## Rekvisita omgång 2 (2026-12-21)

- Egna motiv (`tools/tavlor/omgang2.py`), texturer/prefabs via `tools/tavlor/rekvisita2.py` (tex, gen) i `Prefabs/Props/Decorations/Rekvisita/`; inramade affischer via `tavlor.json` + `gen_tavlor.py` i `Tavlor/`.
- Vanilla-layouter uppmätta: affisch A3/A1 innehåll x 0..683 av 1024 (resten oanvänt), ritas i A-format och kläms in; TablePhotoFrame_01 foto x 70..443 av 512; Carpet_03 matta x 265..1781, y 21..1000 av 2048x1024 (källmaterial 'Carpet_03'; 'Carpet_03_Green' finns inte i xob:en och togs bort 2026-12-21 efter loggfelet "Can't remap").
- Kontrollbild i Workbench OK: affischer och fotoramar vetter mot +Z som tavlorna, mattorna ligger plant.
- Uppmätt (WBB_PrefabProbePlugin, relative_y 0 för alla): affisch A1 0.594 x 0.842 m, A3 0.297 x 0.42 m, platt plan vid z=0 med origo i mitten (lägg origo ~5 mm ut från väggen mot z-fighting). Fotoram: origo vid underkanten (y 0..0.207, x -0.078..0.083, z -0.045..0.037), ställs med origo på bordsytan. Matta: origo vid golvet (y 0..0.032), 3.19 x 2.21 m (x -1.535..1.655, z -1.109..1.1).
- Arvikafestivalen 2004 (ägarens bild, ägaren uppger att festivalen gett OK, 2026-12-21): `{...}SO_Affisch_Arvikafestivalen2004.et` (A1) och `SO_Tavla_Big_AffischArvikafestivalen2004.et`; bilden ligger orörd på ljust papper, sponsorrad kvar.
- Socialmoderaterna = fiktivt parti, egen logga (hjärta med grodd i ring), petrol/korall.

| Prefab | Typ | Motiv |
|---|---|---|
| `{D9A091E4539AAA16}Prefabs/Props/Decorations/Rekvisita/SO_Affisch_Midsommar.et` | affisch A1 (vägg) | Midsommarfest i bygdegården |
| `{CBD910D99D0A1D47}Prefabs/Props/Decorations/Rekvisita/SO_Affisch_Norrland.et` | affisch A1 (vägg) | Norrland – midnattssolens land (reseaffisch) |
| `{C423C01FEAD064E1}Prefabs/Props/Decorations/Rekvisita/SO_Affisch_Dansband.et` | affisch A1 (vägg) | Dansbandskväll i Folkets park |
| `{B7E85F66BE9FFFFF}Prefabs/Props/Decorations/Rekvisita/SO_Affisch_Nationaldag.et` | affisch A1 (vägg) | Sveriges nationaldag 6 juni (flagga) |
| `{698EDD5C2791CE61}Prefabs/Props/Decorations/Rekvisita/SO_Affisch_Socialmoderaterna.et` | affisch A1 (vägg) | Valaffisch: Socialmoderaterna (fiktivt parti) |
| `{3691392D38380317}Prefabs/Props/Decorations/Rekvisita/SO_Affisch_Kraftskiva.et` | affisch A3 (vägg) | Kräftskiva |
| `{48552F3E0FAA47B0}Prefabs/Props/Decorations/Rekvisita/SO_Affisch_Allemansratten.et` | affisch A3 (vägg) | Allemansrätten |
| `{A3068EB90BB244A5}Prefabs/Props/Decorations/Rekvisita/SO_Affisch_Loppis.et` | affisch A3 (vägg) | Loppis i ladan |
| `{A291A8E2CAC0A9CA}Prefabs/Props/Decorations/Rekvisita/SO_Affisch_Fika.et` | affisch A3 (vägg) | Dags för fika |
| `{02A9E18BD04CAE6F}Prefabs/Props/Decorations/Rekvisita/SO_Foto_Sommarstugan.et` | fotoram (bord/hylla) | Fotoram: Sommarstugan (röd stuga, flagga) |
| `{8B114F7B408EB824}Prefabs/Props/Decorations/Rekvisita/SO_Foto_Dalarna.et` | fotoram (bord/hylla) | Fotoram: Hälsningar från Dalarna (dalahäst) |
| `{D9326F2F56DA0C86}Prefabs/Props/Decorations/Rekvisita/SO_Foto_Midsommar.et` | fotoram (bord/hylla) | Fotoram: Midsommarstång |
| `{01A1D3F2E32FD0C0}Prefabs/Props/Decorations/Rekvisita/SO_Matta_BlaVit.et` | matta (golv) | Trasmatta blå/vit |
| `{628F12C872C483B6}Prefabs/Props/Decorations/Rekvisita/SO_Matta_RodGra.et` | matta (golv) | Trasmatta röd/grå/grön |
| `{7D60451951115596}Prefabs/Props/Decorations/Tavlor/SO_Tavla_Big_AffischMidsommar.et` | tavla 550 x 770 (stående) | Inramad affisch: Midsommarfest i bygdegården |
| `{B71FED526CFEAC77}Prefabs/Props/Decorations/Tavlor/SO_Tavla_Big_AffischNorrland.et` | tavla 550 x 770 (stående) | Inramad affisch: Norrland – midnattssolens land |
| `{B49199D9ABDAC311}Prefabs/Props/Decorations/Tavlor/SO_Tavla_Big_AffischDansband.et` | tavla 550 x 770 (stående) | Inramad affisch: Dansbandskväll i Folkets park |
| `{36316BDF08005AC4}Prefabs/Props/Decorations/Tavlor/SO_Tavla_Big_AffischNationaldag.et` | tavla 550 x 770 (stående) | Inramad affisch: Sveriges nationaldag 6 juni |
| `{52DCC00575E3C89D}Prefabs/Props/Decorations/Tavlor/SO_Tavla_Big_AffischSocialmoderaterna.et` | tavla 550 x 770 (stående) | Inramad affisch: Socialmoderaterna (fiktivt parti) |
| `{CF7E2C7563E287DA}Prefabs/Props/Decorations/Tavlor/SO_Tavla_Small_AffischKraftskiva.et` | tavla 400 x 600 (stående) | Inramad affisch: Kräftskiva |
| `{130E5378948183F4}Prefabs/Props/Decorations/Tavlor/SO_Tavla_Small_AffischAllemansratten.et` | tavla 400 x 600 (stående) | Inramad affisch: Allemansrätten |
| `{EB84371FDFD58A14}Prefabs/Props/Decorations/Tavlor/SO_Tavla_Small_AffischLoppis.et` | tavla 400 x 600 (stående) | Inramad affisch: Loppis i ladan |
| `{0A9131CE6BBF6C22}Prefabs/Props/Decorations/Tavlor/SO_Tavla_Small_AffischFika.et` | tavla 400 x 600 (stående) | Inramad affisch: Dags för fika |
- 2026-12-21 (round 5): HatchSet_Lightbeacon (1.48×1.48, can be opened) in the south roof slope, pitch 112° (lies flush in the slope according to the pictures); roof hole x −1.66..−0.14. Ladder changed to Ladder_ApartmentBuilding_5I01_294_B (bounds y −2.243..0.704), top 20 cm under the closed hatch. LODFactors 500 75 3 on the Lamellhus MeshObject (like vanilla House_Wooden; Building_Base has 20 15 10 1 1): child windows follow LOD0. LOD1 = LOD0 geometry with openings.
- Props round 2 (bounds of the vanilla parents): PosterSingle_A1 0.59×0.84 and A3 0.30×0.42 are planes at z 0 (placed 5 mm from the wall), TablePhotoFrame_01 0.16×0.21, Carpet_03 3.19×2.21 (5 mm above the floor). Prototype A gets a photo frame on each plain Dresser_01 child and a rug under Table_01 (in $grp groups they are skipped).

## Villa 60–70-tal (2026-12-21, tråd "Bygg villa från 60–70-talet")
- Re-skin av vanilla `House_Village_E_1I04` (enplanshus med garage; modeller t, sf, sr, alla med `House_Village_E_1I04_furniture_01`). Generator `tools/gen_villa.py`, egna GUID:er i `tools/villa_guids.json`, körning `tools/run_villa.py` (kö-raden nordic-villa, ett lås hela slotten), placering `tools/plugins/SO_VillaPlacePlugin.c` (kopia, namn SO_Villa_n).
- Väggmaterialet `House_Village_E_1I04_walls.emat` (MatPBRMulti, global mask). Uppmätt med SO_Villa60_Debug (bild 2026-12-21): lager 1 = bas (gavlar + väggar), lager 2 = ljusa fält kring fönstren, 3–4 = flagnande puts/tegel. Vanilla `_red` byter lager 1 (färg + BCR_1) och färgen på lager 2.
- Skal: TegelRod (t, ST_Bricks_02 + vit panel), PanelBrun (sf), PanelGul (sr). MLOD ärver vanilla `_mlod`/`_mlod_red` med färgton.
- Möblering: kopia med SO_Tavla_* i vanillans tre tavelplatser, fotoram på byrån, trasmatta under köksbordet. Huset per modell kopieras som bas (förälder _base) med vår möblering, skalen ärver basen.
- Ej gjort: ruinen har vanilla-färger; ytterdörrarnas slagriktning är vanillas.
- 2026-12-21 (round 6) ROOT CAUSE of "the glass can't be seen through at a distance": LOD2 was a solid shell with dark panes outside the facade, so the child window prefabs (vanilla glass) were buried in the wall. Fix: LOD2 = the same wall boxes with openings as LOD0, no panes (check HAL_BLOCKERADE: old 45/45, new 0). The materials SO_Lamell_Pane/DoorLod were moved to .tmp\borttaget-2026-12-21. Editor capture at 100/150 m: glass with the interior visible, like vanilla.

## Skola (tegelskola 60–70-tal), 2026-12-21
- Re-skin av vanilla Barracks_USSR_03_brick (52×12 m, 3 plan + källare): rött tegel (ST_Bricks_Clean_01), egen möblering
  (kopia av furniture_02 utan logement/sovjet-saker), 3 klassrum (SE-hallen x 13.2–22.8, z −6.85..−1.43) à 16 platser,
  våra tavlor/bonader. Prefab `Prefabs/Structures/Houses/Nordic/SO_Skola_Tegel.et`, i SO_Test_GM som SO_SKOLA (1465 38 2910).
  Verktyg: `tools\skola\` (gen_skola.py, make_klotter.py, run_skola.py, SO_SkolaPlugin.c som skannar väggar/golv).
- Norr (+z) är framsidan med huvudentrén (x ≈ 11.5). Ytterytor: N 5.34, S −7.26, Ö 26.54, V −26.49. Korridorens norra
  vägg mot korridoren ligger på z 0.90–1.06 beroende på x (1.24 är rumssidan!). Öppna dörrblad står i korridoren vid
  dörrarna: lägg inget på väggen närmare än ~1.5 m från en dörröppning.
- Text/klotter: vanilla Graffiti_*_V1 är platta decal-mesher (MatPBRDecal, materialplats "Graffiti_01") som visar var sin
  ruta av 1024²-atlasen Graffiti_01_A. Egen atlas med text i samma rutor + egen emat (Color = färgen) ger egen text.
  Rutor (px): Pamatujeme 621–986×555–712 (1.07×0.46 m), FIA 756–1012×52–256, Peace 370–662×639–968, Anarchy
  683–1002×710–1020, Everon 10–671×1–458 (2.0×1.36 m). Decalens framsida = lokal +Z; lutning = angles 0 yaw roll; scale fungerar.
- TIF till import_asset måste vara RGB: en L-TIF (gråskala) ger "TIFFImageLoader: unsupported format (channels: 0)".
- Anslagstavlor: vanilla NoticeBoardCork_01_posters (mesh NoticeBoard_Motor_Pool, material "NoticeBoardCork_01_US") är bara
  papperslagret och har samma origo som NoticeBoardCork_01. Lagt som syskon med samma coords/angles + egen BCR
  (tools\skola\make_anslag.py ritar om rutorna i NoticeBoardCork_01_US_BCR) = tavlan fylls med våra affischer.
- Everon-klottrets UV är mindre än klustret i atlasen (Pond-taggen hör inte till): håll texten inom px 70–440 × 40–290.

## Kyrka: vitputsad landsortskyrka (2026-12-21)

Re-skin av vanilla ChurchSmall_E_01 (torn + långhus + absid), skript i `tools\kyrka\` (`run_kyrka.py` kör Workbench-sloten, `gen_kyrka.py` skriver allt).
- Prefab `{CB21B3CCDE70A55C}Prefabs/Structures/Cultural/Nordic/SO_Kyrka_Landsort.et`, möblering `.../Furniture/SO_Kyrka_Landsort_furniture.et`, ruin `.../Dst/SO_Kyrka_Landsort_Ruin.et` (vanillans vita ruin-emats). Material i `Assets/Structures/Cultural/Nordic/Kyrka/Data/` (vit puts, skiffertak, vit interiör, egen fjärr-LOD-textur).
- Placerad i SO_Test_GM som `SO_Kyrka_0`, x 1560 z 2805, yaw 270 (plan asfaltyta, > 30 m till andra hus).
- Mätt: barnens prefabnamn blir TOMMA i sondens CHILD-rader (GetAncestor på barn): känn igen dörrar/fönster på gränserna. Dörrbladen: x -0.02..1.05, höjd 2.945, gångjärn utåt, ytterdörrar vid z 8.48.
- Dörrarnas slagriktning är härledd (AngleRange-tecken vända till -/+ → +100/-100), EJ verifierad i spel: kontrollera i GM. Fel håll → kör `gen_kyrka.py` med `SO_DOOR_FLIP=0`.
- Ljudluckorna i klockvåningen (y 13 m) är kvar med flit.
- Chandelier_01 är en glaskula; Chandelier_02 (globlampskrona med kedja, 2.1 x 4.6 m) används.
- Den spegelblanka kulan i långhuset på WB-bilderna är byggnadens reflektionssond (redigerargizmo), syns inte i spel.
- xob-gränser kan läsas utan Workbench: float32 min(x,y,z) max(x,y,z) direkt efter `HEAD` + 4 byte storlek + 4 nollbyte (stämde exakt med mätningen för Chandelier_01).
- Putsens fläckar (sten som skymtar fram) kommer ur xob:ens vertexmasker; färgerna på lager 2/4 är ljusade men mönstret kan inte tas bort med bara material.
- Trasmattan (2.2 m) får inte plats i mittgången (1.6 m) och utelämnas.
- Uppmätt: lager 1 = gavlar, hörn och sockelband; lager 2 = långsidornas fält (fönsterbandet); 3–4 bara fläckar nere vid sockeln. ST_Bricks_02 med TilingU/V 0.5 ger rimlig tegelskala; färger multipliceras och ljusas upp av husets GlobalMCR (brun panel kräver ca 0.2 0.11 0.06 för att bli brun).
- Placerat i SO_Test_GM: SO_Villa_0 TegelRod (1440, 2810), SO_Villa_1 PanelBrun (1504, 2810), SO_Villa_2 PanelGul (1728, 2810). Debug-huset togs bort ur lagret efter mätningen. Bilder: `skarmbilder/villa/`.
- Logg vid placering: "Can't remap Carpet_03.xob material from 'Carpet_03_Green' to SO_Matta_*.emat. Source material do not exist" (rekvisita-trådens mattor). Mattan syns ändå blåvit i bilden.

## Småhus (garage, carport, förråd, vedbod, friggebod), 2026-12-21

Verktyg i `tools\smahus\` (egna GUID:er i `guids.json` där): `gen_smahus.py` (re-skin + möbler + lager),
`carport.py` (Blender-modell), `SO_SmahusProbePlugin.c` (mätning), `run_smahus.py` (hela WB-slotten),
`rooms_fix.py` (rummens mått). Lager `Worlds/SO_Test_GM_Layers/smahus.layer`: en handskriven .layer-fil i
mappen laddas av Workbench utan registrering [V]. Tomt x 1605–1670, z 2895 (färdiga) och 2915 (färgdebug).

- Förlagor: Garage_E_01_Base (vit och gul puts), Shed_02_small (förråd), Shed_02_square (friggebod),
  Shed_01 (litet förråd), Shed_03 (vedbod). Carport = egen modell (`SO_Carport_01`).
- Shed_02 small och square: BÅDA färglagren 1 och 2 är plankor; falurött måste sättas på båda, annars
  vita/grå ränder (texturens masker) [V, bild]. Garage multi02 lager 1+2 = puts.
- Strålar från rummets mitt på 1.6 m träffar bjälkar/inredning i vanilla-boden; mät väggar nära golvet
  (1.0 m) och mittpunkten måste ligga ovanför golvet (grunden går 1–2 m under origo, `C`=botten+1.2 hamnar under golvet).
- Enforce Script: en variabel som heter `st` ger "Incompatible parameter 'st'" [V]; .c-filen måste vara
  ASCII/UTF-8 utan BOM (BOM gav "quoted string not closed on line 1") [V].
- Barnens `GetAncestor().GetResourceName()` gav tom sträng för dörrar/fönster i proben; öppningar
  hittas via barnens bounds i stället.
- Shed_03 (vedbod) saknar golv (strålen ned träffar inget); WoodPile_01 är 6.6 m lång, WoodPile_02_A 1.3 m passar.
- Kvar: dörrar/fönster och ruinerna för bodarna har vanilla-färg; friggebodens dörr är vanilla "weathered".
- RULE for every building/props generator (2026-12-22): write a .et/.et.meta/.emat(.meta) ONLY if its content has changed (compare with the file on disk first; see `_put` in tools/gen_prototyp_a.py and gen_prototyp_b.py), and never change GUIDs. Confirmed in WB logs: "Unknown class 'EntityPrefabResourceClass'" (6 lines per meta) appears only when a .et.meta is rewritten while Workbench is open (Kyrka/Småhus 2026-12-21 19:14, Lamellhus 17:32), never at a clean start, and the metas are byte-identical to Tavlor metas that do not produce the error. ASSUMPTION (not verified): Workbench's live reload of a meta lacks that class.
- (2026-12-22) gen_kyrka.py skriver bara filer vars innehåll ändrats och skriver aldrig om en befintlig .meta (GUID oförändrad). En omskriven .et/.meta medan Workbench är öppet ger 'Unknown class EntityPrefabResourceClass' i loggen.

## Traditionell ladugård med brutet tak, 2026-12-22
- Egen modell 26 x 10 m, nock 9.7 m: putsat fähus (16 bås, mjölkrum, foderkammare), höskulle ovanpå, loge med 4 m port på båda långsidorna. Verktyg i `tools\ladugard\`: `bygg.sh` (Blender -> FBX, JSON, förhandsbilder), `gen_ladugard.py` (material, prefabs, möbler, kontroller -> `ladugard_kontroll.txt`), `tomt.py`, `run_ladugard.py` (könamn nordic-ladugard).
- `matt.py` mäter vanilla-prefabs utan Workbench (följer arvet till .xob, gränserna efter `HEAD`) -> `matt.json`.
- ST_WoodPlanks_01/02 har vågräta bräder: byt u/v för stående panel.
- HayBale_01_square_big har en halmkjol 0.36 m under origo: på ett bjälklag måste den lyftas, annars syns den i taket under.
- Hålkontrollen provar punkter mot konvexa delar (inte AABB): brutna takdelar gav annars falska träffar.
- 2026-12-22: dörrar, fönster och portar är barnentiteter med egna modeller. De färgas om genom att
  skriva över det ärvda barnet med samma ID i husets prefab (`GenericEntity { ID ".." components { MeshObject { Materials ..}}}`,
  samma mönster som vanillas DoorSet_*_painted) [V, inga remap-fel, bild]. Slotnamnet står i .xob-huvudet
  direkt FÖRE emat-sökvägen (garageporten: "door", inte "door_garage_01" eller materialnamnet) [V].
  Mindre smuts: `MudOpacity 0.2`, `DirtOpacity 0.1` i det ärvda .emat [V, bild]. Lilla förrådets ras (Shed_01_Ruin)
  färgas som huset (ej sett i bild). Shed_02 har ingen rasmodell; vedbodens ras är en neutral vedhög.
- 2026-12-22: ruinen har egna material per skal (`Dst/SO_Villa60_<skal>_Ruin.et` ärver vanilla `House_Village_E_1I04sf_Ruin`; källnamn ur xob:en: `House_Village_E_1I04_walls_Ruin`, `House_Village_E_1I04sf_Ruin_MLOD`). Ytterdörrarna byts i baskopiorna mot `Doors/SO_DoorSet_Village_E_01_*_EXT_*_Ut.et`, som vänder bladets `DoorComponent.AngleRange` (L −90, R +90). Riktningen är härledd (lamellhusets speltest + sockel-+Z in i huset), inte provad i spelläge. Workbench-logg utan fel för dessa filer.

## Publicering (2026-12-22, tråd "förbered Workshop")
- Ägarens namn på modden: Arma Scandi Objects (repo arma-scandi-objects). Addonets ID, GUID och mapp ändras INTE. Inget publiceras utan ägarens ja till just den versionen.
- `tools\publicering\`: `kontroll.py` (granskar referenser, .meta, beroenden, oimporterade källor; startar inte Workbench), `undantag.json` (vad som lämnas utanför), `bygg_publik.py` (publik kopia i `.tmp\publik\`, rensar barnentiteter i kopian; `mod\` läses bara), `run_provpack.py` (kö-slot nordic-publik), `make_omslag.py`.
- Packning tar inte med .tif/.fbx/.txo (sett i Viggen-paketen): de får ligga kvar i addonet.
- SFP Objects packar med sina testvärldar och har 9 poster i `Configs/PlaceableEntities/Structures.conf` + `PrefabsEditable/` (Game Master). Vi har inget sådant än.
- Första publiceringen måste göras för hand i Workbench (Publish Project); efter 1.0.0 får prefabs inte flyttas eller byta GUID.
