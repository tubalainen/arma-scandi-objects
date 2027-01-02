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
- Smuts: `masker.py` gör en gemensam atlas 2048² ur `bake.npz` (position, normal, AO per texel, andra UV-lagret). `SO_Ladugard_01_MASK` (R/G/B = lager 2/3/4) och `_VFX` (R = Dirt, G = Mud) kopplas i materialen med `UVSrcGlobalMaps "UV set 2"`, samma teknik som vanillas CowShed_E_01. Kör om `masker.py` efter varje `bygg.sh`.
- Egna redskap: `redskap.py` → `Prefabs/Props/Nordic/Redskap/SO_{Spade,Grep,Hotjuga,Skyffel}_01.et` (vanilla har bara brandpostens spade). Origo i nederkanten vid väggen, +Z ut. Fria att använda i andra hus; på husprefabens instans behövs `Hierarchy`.
- Speltest i GM-läge 2026-12-22 09:33–09:36: 9 av 9 dörrar öppnar, 11 av 11 gångvägar fria, rivning lämnar 0 av husets delar i husets låda efter 46 s. Tre rundbalar utanför östra gaveln står utanför lådan och blir kvar på marken. Provet gjordes innan ruinen fanns.
- Ruin: `ruin.py` (körs av `ladugard.py`) → `SO_Ladugard_01_Ruin.fbx`, importerad 2026-12-22 11:33. Samma material och smutsatlas som huset. Prefab `{6D468FF5E83037A0}.../Dst/SO_Ladugard_01_Ruin.et`, kopplad via `Prefab_Ruins_01`. Inte sedd i spelmotorn än: provas i det samlade speltestet (`speltest\ladugard.txt`).
- Lagerfiler: hus (`Building_Base`) har höjd relativt marken (`coords x 0 z`), men ruiner (`BuildingRuin_base`) har absolut höjd (`coords x 39 z`). Med 0 hamnar ruinen under marken utan felmeddelande.
- Efter speltestet flyttades bara stegen (x 3.75, stod för ett fönster) och höet i hoarna sänktes. Kontrollerat med bilder i Workbench, inte i nytt speltest.
- Mätfälla: en stråle rakt ned i `Trough_01` träffar först kollisionslådans lock (0.601), botten är andra träffen (0.402).
- `import_asset.py` med 2 texturer och 5 modeller blev klar 09:20 men Workbench avslutade sig inte förrän tidsgränsen (exit 124). Resultatet på disk var helt. Kameramenyn i `capture.py` saknas ibland, därför tar `run_ladugard.py` om saknade bilder.

## Publicering (2026-12-22, tråd "förbered Workshop")
- **1.0.0 publicerad av ägaren 2026-12-22 17:46** som **Arma Scandinavian Objects**: https://reforger.armaplatform.com/workshop/4011137F1A614505 (240 MB, APL, taggar STRUCTURES, PROPS, MISC m.fl.). Första publiceringen gjordes för hand i Workbench-fönstret. Fliken har 123 objekt, de 61 sista kommer i 1.0.1. Ärende hos kartgeneratorn: arma_reforger_base_map_generator_ng#766.
- **1.0.1 publicerad 2026-12-22 19:08 på ägarens ja (18:32)**, från kommandoraden: `run_provpack.py publicera 1.0.1 publicering_1.0.1\andringar.txt` (könamn nordic-publik, 6 min med packning). Innehåll: de 61 sista objekten i fliken (184 nu), villornas ytterdörrar, `[BaseContainerProps()]` på flikens klass (gav loggfel när listan stängdes). Beskrivning, bild, taggar, licens och synlighet följde med från 1.0.0; skärmbilderna är samma åtta men i annan ordning. Beskrivningens "123 objects" går bara att ändra i Workbench-fönstret.
- Ärende #766 uppdateras med `gor_issue.py --uppdatera 1.0.0 766` (byter bara tabellen och testfilen).
- **1.0.2 publicerad 2026-12-23 09:12** (185 objekt, bekräftad på Workshop-sidan): ägarens återkoppling på 1.0.1. Rättat enligt nedan, texter i `publicering_1.0.2\`.
  - Ljusstyrka: `tools\ljus\dampa.py` halverar färgen i 263 egna material (inte trähuset, bondgården och den bruna villan, de var redan lika mörka som spelets hus) och körs av `bygg_publik.py`. Generatorerna skriver fortfarande ursprungsfärgerna, så kör skriptet efter varje generator. `dampning.json` minns före och efter, inget dämpas två gånger. Ändra en enskild färg i generatorn, inte i `.emat`.
  - Höbalar: staplingen räknade med gränslådan, som tar med löst strå. Balarnas fasta kropp är 0.03 till 1.12 (stor) och 0.08 till 0.44 (liten) över origo. Stapla med 1.10 och 0.36.
  - Ladugården: innerväggen x = -9.3 är öppen för |z| < 0.84 (korridoren). Häng inget där.
  - `SO_Skola_Tegel_UtanKlotter` skrivs av `gen_skola.py`: samma hus, egen möblering utan de 73 klotterdekalerna (skylten SKOLA är kvar).
- **1.0.7 publicerad 2026-12-27 11:40** (ägarens ja 10:07: "Kör hela vägen in till nya releaser. Först fabriken sen det andra."). 37 vända objekt, 122 av 1856 filer skiljer mot 1.0.6.
  Speltest, celltest, Game Master-prov 281 av 281, beroendeprov 453 av 453 och server med två klienter för sex hus på samma paket. Miniatyrbilderna i fliken är inte omtagna.
- **1.0.6 publicerad 2026-12-27 10:11** (ägarens ja: "Ja, fabriken först"). Innehåller bara `SO_Fabrik.et` utöver 1.0.5, byggd ur en egen kopia av main (`tools\riktning\snabbslapp.py`),
  jämförd fil för fil med det släppta 1.0.5-paketet och provad med server och två klienter på samma paket. De vända husen hör till 1.0.7.
- **1.0.5 publicerad 2026-12-26 12:53** (ägarens ja samma dag: "Allt ser bra, gör en ny release på workshoppen"). 332 MB, 453 prefabs. Vända dörrar som blockerade, låsbara celler, `SO_Polishus_SE_Villa`, två skyltar, fliken har 279 objekt. Före släpp: dämpning 0 kvar, 0 fel, Game Master-prov 281 av 281, beroendeprov 453 av 453. Bilder och omslag är oförändrade sedan 1.0.4.
  - Köslot för GM-provet: `python tools\gm\run_gm.py slot gen,spel` (första ordet måste stå med). Kopian byggs före med `run_gm.py nu kopia,gen`.
  - Sidans korta text och beskrivning säger fortfarande "over 180 objects". Ny text för ägaren: `publicering_1.0.5\1_summary.txt` och `2_description.txt` (ersätter dem i 1.0.4).
- **1.0.4 publicerad 2026-12-25 13:59** (ägarens ja samma dag: "Gör en ny release till workshopen", "Uppdatera också med nya bilder"). 332 MB, 446 prefabs. Systembolaget, Alko, fyra polishus, 67 inredningsobjekt, 18 affischer, fliken "Scandi objects" med 276 objekt, maskinhallarnas tak. Speltest 278 av 278 (två är spelets egna), beroendeprov 446 av 446.
  - Omslag och tio skärmbilder byttes från kommandoraden: `-publishAddonPreviewImage <jpg>` och `-publishAddonScreenshots <mapp>`. Mappen ersätter alla gamla. `run_provpack.py` tar med `omslag.jpg` och `skarmbilder\` om de ligger bredvid ändringstexten.
  - Bilderna tas i spelläget: `tools\publicering\foto\` (`foto.py`, `slot.py`, `valj.py`). Glaskulan i Workbench-bilder är husets miljöprob och syns bara i editorn.
  - Kort text och beskrivning på sidan kan bara ägaren ändra. Färdig text: `publicering_1.0.4\1_summary.txt` och `2_description.txt`. Den gamla säger 123 objekt, "Svenska objekt" och att alla butiksnamn är påhittade.
- **1.0.3 publicerad 2026-12-23 20:34** (ägarens återkoppling på 1.0.2 den 2026-12-23: "fortfarande på tok för ljusa, jämför mot vanilla", kiosken och macken inte "nymålade och kritvita", men inte heller "lika slitna och nedgångna som vanillahusen"). Texter i `publicering_1.0.3\`.
  - Mätt i Workbench: våra hus bredvid spelets med åtta gråkort i bild. Spelets putsade och målade fasader har albedo 0.13 till 0.24, de vitaste 0.24 till 0.33, plåt 0.09 till 0.16. Våra låg i 1.0.2 på 0.22 till 0.45, macken 0.38. Nu vita kring 0.19, gula 0.15, plåt 0.09. Maskinhallens tak var för ljust i 1.0.3 (0.55 mot spelets 0.33 från solsidan) och är rättat i 1.0.4: taket är lager 3 (blank plåt) i `SO_Maskinhall_*_Detaljer`, ärvt från spelets material, och speglar solen när rosten är borta. `FAST` i dampa.py sätter färg, strävhet 2 och metall 0.3. Nu 0.33 mot 0.33 och 0.17 mot 0.17 från andra sidan, båda hallarna.
  - `tools\ljus\dampa.py` räknar nu ur sparade ursprungstexter (`dampning.json`), så reglerna kan ändras och köras om. L' = 0.25 (1 - e^(-L/0.25)) på Color x texturens medel. Neutrala ljusa färger värms. Rum inomhus behåller 1.0.2:s nivå. Fjärrmodeller får samma faktor som husets väggar.
  - `ST_MetalPaint_Mate` är blank (strävhet 0.29) och speglar himlen: `Roughness_1 2`.
  - Smutslager (Dirt, Mud, lager 2 med Mask) syns INTE på våra egna modeller utan `VFXMap`/`MaskMap`. Slitage måste bakas in i en egen textur: `tools\slitage\make_slitage.py`, 4 x 4 m. Modellernas V är 1 - höjd/2, så med TilingV 0.5 hamnar marken mitt i bilden.
  - Smutsen från spelets material dämpas i `VARDAT` i dampa.py. Mossan på ladugårdens tak är av (`UTAN_MOSSA`).
- Packning: `run_provpack.py oppna` (könamn nordic-publik) bygger kopian, packar (cirka 2 min) och öppnar den i Workbench. Texter och bilder: `publicering_1.0.0\`, bilderna görs av `make_omslag.py`. `gen` i mod\ tar bara med objekt som har importerad bild.
- **Alko och de norska, danska och finska polishusen borttagna 2026-12-27** (ägaren: "Ta bort alla norska, danska och finska objekt"), släpps i 1.0.8. 54 objekt ur fliken (225 kvar), 684 filer, bland dem 13 material som bara de husen använde. Filerna finns i commit 13fbb4b och i `.tmp\borttaget-2026-12-27\`. Inget kvarvarande pekar på dem. "Nordic" och "Scandinavian" ska inte synas för spelare; mappnamnen är kvar. `tools\sexhus\data.py` (`BORTTAGET`) hindrar generatorerna från att skriva tillbaka dem.
- **Namnbyte förberett 2026-12-27, publicerat i 1.0.8 den 28:e** (ägaren: "Modden ska heta Swedish Objects"). Visningsnamnet (`titel` i undantag.json) och Game Master-fliken heter nu "Swedish Objects". ID, GUID, mapp, prefabnamn och sökvägar är oförändrade på ägarens begäran. Texter och omslag: `publicering_1.0.8\`, omslaget görs av `tools\publicering\foto\omslag.py`. Ägaren publicerar tillsammans med Claude, i Workbench-fönstret. Efter släppet: README i repot och kartgeneratorns texter har kvar det gamla namnet.
- **1.0.8 publicerad av ägaren 2026-12-28 08:55 som "Swedish Objects".** Det uppladdade paketet är identiskt med det provade, fil för fil. Mot 1.0.7: 1593 lika, 2 ändrade (`SO_GameMaster.c`, registret), 261 borta. Kvar: taggarna NORDIC, SCANDINAVIA och SCANDINAVIAN ligger kvar på Workshop, meningen om AI finns inte i den publicerade beskrivningen, och kartgeneratorns texter har det gamla namnet. Pushat till GitHub samma dag. Proven: Game Master 227 av 227, 225 av 225 i fliken, inga skriptfel i GM-provet. Granskning 0 fel, 1595 filer i paketet, 0 av de 684 borttagna kvar, 282,2 MB, sha256 för data.pak börjar df11b0e6. Server och två klienter godkända för `SO_Systembolaget_01` och `SO_Polishus_SE`; övriga hus är inte provade mot just det paketet (oförändrade modell- och objektfiler sedan 1.0.7). Ägaren rapporterade samma morgon dörrar som öppnar åt fel håll eller 180 grader (polishuset, matvarubutiken, maskinhallen med flera); det är inte rättat i 1.0.8.
- **1.0.13 uppladdad 2027-01-01 10:00** (ägaren: "Vi försöker att ladda upp till workshopen imorgon", "Ok på skolan och etapp 3!"). Allt från 1.0.12 plus skolans insida (PR #63) och miljöobjekt etapp 3 (PR #59). 483 objekt. Nytt nummer eftersom 1.0.12 laddades upp två gånger 2026-12-31 (10:55 och 13:02) men aldrig syntes: Workshop svarade "Asset processing took too long", och ägaren säger att Bohemia hade störningar.
- **1.0.14 förbereds (2027-01-01):** 1.0.13 plus bantningen (#69) och PR 66, 68, 72, 88 och 90. 484 objekt i Game Master. `tools/ljus/dampa.py` räknade om färgen på 21 material vid provbygget, bland annat elva affischer från 0.80 till cirka 0.3, fast de var provade som de är. Nu lämnas redan dämpade filer orörda (`om` räknar om allt), och affischerna och skolans verkstad är undantagna. Serverprovet i `slapp.py` tar nu med alla hus som PR 72 ändrade. **Pausat 2027-01-01 20:20 (ägaren):** paketet är packat (1194 MB mot 1694, inget saknas mot 1.0.13) och godkänt i Game Master (152 av 152). Katalogerna är klara. Kvar: serverprovet (`slapp.py nat`, det startade aldrig), uppladdning (`slapp.py publicera`), sedan README:s datum och katalogernas datum om det blir en annan dag.
  - Prov: granskning 0 fel, 4399 filer, 1694,4 MB. Game Master i Workbench 152 av 152. Server med en spelare åt gången, två varv: inga loggfel, inga delar kvar efter borttagning. Lågan i de fyra tända gravljusen syns bara hos spelaren, för en server utan skärm ritar inga partiklar. Provet räknar den nu ur objektets egen fil.
  - "Asset processing took too long" betyder inte att uppladdningen har misslyckats. Workbench väntar 30 minuter på Workshops bearbetning och ger sedan upp. 1.0.11 blev synlig efter 41 minuter, och ett annat av ägarens paket på 1,1 GB blev synligt trots samma besked. Titta på sidans versionslista innan något laddas upp igen.
  - `dampa.py` ville halvera färgen på skolans nya böcker, skyltar, kläder och skåp. De är valda efter bilder i Workbench och är nu undantagna. Titta alltid på `git diff -- mod` efter bygget.
  - **Uppladdad 2027-01-02, all data mottagen 10:58.** Serverprovet godkänt 10:41: 134 objekt, två varv med egen server och en klient. Workbench gav upp väntan 11:28 ("Asset processing took too long"), vilket inte avgör något. Ladda inte upp samma nummer igen.
  - Serverprovet underkände först stora torget. Kartan har en egen byggplats (`SCR_SiteSlotEntity` på 1517, 2938) som räknades in när torget fick en ny plats i provet. `SO_Slapp.c` räknar nu bara delar under `/Nordic/` i färdiga platser och skriver ut främmande föremål som `FRAMMANDE`.
  - Mönster i Workbench-loggarna, inte bevisat: 1.0.12 (två gånger), 1.0.13 och 1.0.14 fick minst två `UploadAssetFileCommit ... Timeout` i slutet av uppladdningen. 1.0.9 fick en och 1.0.10 ingen.
- **1.0.12 förberedd 2026-12-31 på ägarens ja** ("När du är klar med Pazzes fixar vill jag ha en ny release", "publicera mot workshoppen före lunch"), ärende #60. Innehåll: rättningarna efter testservern (PR #54), sexton hus av sex nya typer (#14), miljöobjekten i etapp 2 och fem färdiga torg (#16), rätt färger på listans bilder (#48). Förskolans två hus för backe är borta (#45). 460 objekt i Game Master, 4094 filer i paketet, 1387,0 MB, sha256 för data.pak börjar 79c21fd5. Byggd från main c914b33a och ändringarna i det här släppet.
  - `run_gm.py gen` tappade de sex färdiga kompositionerna (torgen och domarringen) ur registret när bygget gjordes från en ren kopia. Nu läses även `PrefabsEditable/Auto/Compositions`.
  - `gor_e.py` läste komponenter efter indrag. I prefabar där `Materials` har eget indrag tappades `Object`, så stationens förhandsvisning fick `Default.xob` som dörrkarm och de gamla metalldörrarna. Nu räknas klamrarna. Bara stationens två filer påverkades. Jämför alltid `git diff -- mod` efter `bygg_publik.py` innan paketet provas.
  - Server med två klienter: `SCR_MapLocator` (spelets eget skript, rad 136) ger "NULL pointer" när välkomstskärmens karta öppnas innan spelaren har en figur och figuren delas ut inom tio sekunder. Provets klient fastnar då i en felruta. Provtillägget `SO_Slapp.c` har ett skydd. Modden rör inte skriptet.
  - Känt och ofarligt: verkstädernas dörrkarm `DoorFrame_Village_E_A_EXT_B` saknar materialet `Doors_Village_E`, så karmen behåller spelets färg och loggen får rader om "Can't remap".
  - Prov på just det paketet: granskning 0 fel, Game Master 129 av 129, server med två klienter genom sex faser för 100 objekt (81 nya) utan loggfel. Provet skriver nu ut vilka delar som skiljer: klienterna har lågor och vatten (`.ptc`) som servern inte ritar, och `ToolRack_01_Tool_02` i spelets verktygsställ finns bara på servern. Allt annat är lika. Rör inte klientfönstren under provet: en stängd klient fäller det.
  - **Högst ett spelfönster åt gången (ägaren 2026-12-31).** Provet i `tools\publicering\slapp` körs sedan dess som två varv, server och en klient i varje, och startar inget fönster om ett annat spelfönster är öppet. Ombyggt efter 1.0.12: kört mot spelet 2026-12-31 21:12 med packade 1.0.12, godkänt på 9 minuter. Två spelare inne samtidigt provas alltså inte längre.
  - **Delar som blir kvar när Game Master tar bort objekt.** Provet räknar allt som står löst på provytan före utsättningen och efter borttagningen, hos server och spelare. I 1.0.12 var det 765 före och 765 efter i båda varven, alltså inget kvar av de 100 objekten, inte heller Näcken i dammen eller Svärdsbryterskan på torget (barnen utan `Hierarchy` som etapp 3 rättar). Provet ställer också ut grundfilerna (`Prefabs\...\SO_*.et`) med ett skript och tar bort dem. I 1.0.12 blev Näcken, Svärdsbryterskan och hennes strålkastare då kvar, precis som etapp 3 såg, så provet hittar felet. Husens möbler blir också kvar när grundfilen tas bort så, till exempel 402 delar i fabriken. Det skrivs ut men fäller inte provet. Om spelets egna hus gör likadant är inte provat.
  - PDF-katalogen: `rendera.py --vaxter` klarar nu även gräs, näckrosor, vass och avenbok. Playwright behöver finnas i `NODE_PATH`.
- **1.0.11 uppladdad 2026-12-29 på ägarens ja** ("samla ihop det är klarrt och sedan göra en ny release"), ärende #34. Innehåll: torget och parken (PR #28) och förskolan (PR #23). 381 objekt i Game Master, 2548 filer i paketet, 1029,6 MB, sha256 för data.pak börjar eeada43e. Bilderna på sidan är desamma som i 1.0.10.
  - Byggd från en ren worktree av main (`.tmp\1011\repo`), inte ur den gemensamma `mod\`, där andra jobb kan ha halvfärdigt material. Verktygen hittar satsen genom en junction till `workbench-api-baseline` bredvid worktreen. Sätt `WBB_LOCK` till `Q:\Claude\wb\wb.lock`.
  - Prov: granskning 0 fel; alla 1705 filer från 1.0.10 finns kvar, 4 ändrade (registret och flaggstängernas tre E_-filer); server med två klienter på just det paketet, 167 objekt genom sex faser (sen anslutning, dörrar, flytt som i Game Master, utsättning under spel, rivning, borttagning); Game Master 163 av 163. Skript: `tools\publicering\slapp\`.
  - Skillnader mellan server och klient som är ofarliga: vattnets partiklar saknar modell på servern, stationen har 421 delar hos klienten och 420 på servern (lika i 1.0.9), och spelets ruin `Barracks_01_Ruin` saknar två av förskolans materialplatser, vilket ger två loggrader vid rivning.
  - **"Project uploaded successfully" betyder inte publicerad.** Uppladdningen var klar 19:22, men Workshop behandlade filen och versionen syntes först 20:03. Ladda inte upp igen under tiden: servern svarar `assetVersionAlreadyExists`. `run_provpack.py` väntar nu på "Addon processing successful" eller ett nej. Kontrollera alltid sidan med `?x=<tal>`.
  - Sidans korta text säger fortfarande 225 objekt. Kommandoraden kan inte ändra den, bara ägaren i Publish-fönstret.
  - Inte provat: rivning av förskolan med gård (gården är en komposition utan skada, huset för sig rivs), och bildfrekvensen i det färdiga paketet.
  - `gor_e.py` med lodräta flaggstänger och fontänernas mått i `matt.txt` fanns bara i den gemensamma mappen. Utan dem skriver `bygg_publik.py` tillbaka lutande flaggstänger. Nu i repot. `gm_objekt.lista` hoppar över delar i `INTE`.
- **1.0.10 uppladdad 2026-12-28 på ägarens ja** ("Ja, kör på Ny release"): samma paket som 1.0.9 (912f43ab), bara nytt omslag och tolv skärmbilder (`publicering_1.0.10`). Bilder från kommandoraden kan bara bytas ihop med ett versionsnummer.
- **1.0.9 uppladdad 2026-12-28 15:14 på ägarens ja** ("du har ok att publicera en uppdatering", "När du är klar"), ärende #11. Innehåll: ärende 1 och 3 till 10 (dörrar, korvkiosk, mack, tavlor, CIPCA, lekplats, ladugård, Systembolaget, flagga). 1705 filer i paketet, 661,6 MB (1.0.8 var 282 MB; ökningen är de nya bakade texturerna i full kvalitet), sha256 för data.pak börjar 912f43ab.
  - Prov: granskning 0 fel; gång, dörrar och rivning 49 av 49; Game Master 227 av 227; just det paketet på server med två klienter, 9 av 9 (`SO_Polishus_SE`, `SO_Polishus_SE_Villa`, korvkiosken, Systembolaget, macken, CIPCA, stationen, lekplatsen, fabriken). Lekplatsens rivning och `SO_Moraklocka_Bla` är inte provade. Provet i `tools\mpprov` hittade förut bara hus; nu räknar det också delarna i saker utan dörrar.
  - Bildfrekvens i spelläget i Workbench: CIPCA 96 till 112 bilder/s mot 102 till 117 på samma plats utan huset.
  - Miniatyrer i Game Master-listan vars namn slutar på `_A` eller `_H` importeras gråa (Workbench väljer TextureOneChannel efter namnet). Fem rättade: importera under ett annat namn och ta över .edds och färgtypen i .meta.
  - Bilder på Workshop: telefonkiosken på omslaget var utdragen av vidvinkeln (modellen är 1,16 x 2,42 m). `tools\publicering\foto\vyer.py` tar bilder med mindre synvinkel.
  - `run_provpack.publicera` tar själv `wb.lock`: ta det inte utanför också, då väntar den på sig själv.
- Ägarens namn på modden till och med 1.0.7: Arma Scandinavian Objects (före publiceringen Arma Scandi Objects, repo arma-scandi-objects). Addonets ID, GUID och mapp ändras INTE. Inget publiceras utan ägarens ja till just den versionen.
- `tools\publicering\`: `kontroll.py` (granskar referenser, .meta, beroenden, oimporterade källor; startar inte Workbench), `undantag.json` (vad som lämnas utanför), `bygg_publik.py` (publik kopia i `.tmp\publik\`, rensar barnentiteter i kopian; `mod\` läses bara), `run_provpack.py` (kö-slot nordic-publik), `make_omslag.py`.
- Packning tar inte med .tif/.fbx/.txo (sett i Viggen-paketen): de får ligga kvar i addonet.
- SFP Objects packar med sina testvärldar och har 9 poster i `Configs/PlaceableEntities/Structures.conf` + `PrefabsEditable/` (Game Master).
- Ägarens beslut 2026-12-22 (13:31, ersätter det tidigare): "inkludera allt, ingen censur, vi har OK på allt". Arvika, allt skolklotter och bonaderna följer med publikt. Bara testvärldar och debug (arbetsfiler) lämnas utanför Workshop-paketet. Licens APL; en egen flik för svenska objekt i Game Master ska ingå.
- Fliken byggs av `tools\gm\` och är provad i Game Master 2026-12-22 16:20 (123 av 123) och ligger i `mod\`: `gm_objekt.py` (lista och namn; nytt hus = en rad i `NAMN`, ny tavla = en rad i `MOTIV`), `SO_GameMaster.c` (allt från skript, ingen av spelets prefabs ändras, så den krockar inte med SFP), `run_gm.py` (kö-slot nordic-gmmeny på privat kopia; `installera` lägger filerna i `mod\` först när speltestet är godkänt). Kör om den när fler hus är klara.
- Flikens E_-filer skrivs av `tools\gm\gor_e.py` utan Workbench (sekunder; spelets egen metod tog över 4 min för ett enda hus). Kontrollerat mot 23 filer från spelets metod: samma Hierarchy, modeller, lägen och etiketter. En E_-fil pekar ut husets barn med ID, så den måste skrivas om när ett hus byggts om: `python tools\gm\run_gm.py nu uppdatera` (körs automatiskt av `bygg_publik.py`).
- Spelets `LightSwitch_02` och `RadiatorCastIron_*` har `Hierarchy` med `Enabled 0`: de sitter inte fast i huset och blir kvar i luften när det tas bort. Fliken slår på den i E_-filerna (omprovat 2026-12-22 18:42: 186 av 186 utan rester). Rivning på en vanlig karta berörs troligen inte: förstörelsen hittar saker med fysik i husets låda (harness, project-files.md).
- **Bilderna i listan ska importeras som `TextureEntityPreview` (sRGB), #48.** Till och med 1.0.11 hade alla `TextureUnspecified`, och då ljusar spelet upp dem en gång till: urtvättade färger. `tools\gm\bildmeta.py` skriver rätt `.edds.meta` före importen (`run_gm.py import` gör det själv, egna skript anropar `bildmeta.meta(tif)` och bygger med jobbet `rebuild`, inte `import_asset.py --texture`, som skriver över klassen), och `kontroll.py` ger FEL för bilder i fel format. Bygg annars nya `.meta` med en befintlig, till exempel `SO_Lek_Alg.edds.meta`, som mall. Ta inte om eller mörka `.tif`-filerna: de har rätt färger. Hus med lampor får editorns ljussymboler i bild i World Editor (cirklar, röda streck): fota dem i spelläget, med `GameMode_Editor_Full.et` och `PerceptionManager.et` i en värld på EmptyArland och `tools\publicering\foto\SO_Foto.c`. Föremål som göms av gräs tas om på betongen med `tools\gm\spelbild.py` (#55): `forbered [namn,namn]`, `slot`, granska `kontaktark.png`, `installera`. Skriptet tar ett föremål i taget och rör inte `mod\` förrän vid `installera`.
- Loggfel från spelet, inte från oss: Rally-världar och RallySystems, Steamworks, "DestructibleEntity ... was spawned at runtime" (spelets blomlådor, picknickbord och papperskorgar när de placeras i Game Master; spelets egen E_FlowerpotFlowers_01 ger samma rad).
- Undantagen styrs av `undantag.json` (`med` true/false per grupp). Slås personklotter av igen (`med` false) måste SKOLA-skylten få en egen ren textur i `tools\publicering\ersatt\`, eftersom den delar textur med namnen; `bygg_publik.py` ger fel tills den finns.
- Ärendet till kartgeneratorn är förberett (ägaren 2026-12-22: skapas när modden är släppt): kör `gen_objektlista.py`, sedan `tools\publicering\issue\gor_issue.py` (utkast) och `gor_issue.py --skapa <version>` (vägrar tills versionen syns på Workshop). Text i `mall.md`.
- Första publiceringen måste göras för hand i Workbench (Publish Project); efter 1.0.0 får prefabs inte flyttas eller byta GUID.

## Objektlistan för kartgeneratorn och importören (2026-12-22)
- `python tools\objektlista\gen_objektlista.py` skriver `objektlista\objektlista.md`, `objekt.json` och `object_pack_arma_scandi_objects.json` (generatorns testformat). Läser bara modden.
- Mått, GUID, klass och RELATIVE_Y läses statiskt ur prefabens arv och .xob [V, 16 av 16 lika Workbench-mätta]. Framsida, OSM-taggar och teststatus står i `tools\objektlista\katalog.py`.
- Ny husprefab: lägg till en rad i `katalog.py` och uppdatera `status`/`bevis` när huset provats i spelet. Utan rad hamnar den under "Nya prefabs utan uppgifter".
- `run_objektlista.py` (könamn nordic-objektlista) mäter golvhöjd och dörrar i Workbench -> `matning.json`. `tolka` räknar om från förra körningen utan Workbench. Kontroll: kyrkan, fabriken, trähuset, lamellhuset, radhuset.
- Bondgårdens golv: generatorn har 0.09, vi mäter 0.28 (bostad) och 0.18 (lada). Inte utrett; listan behåller 0.09.
- Golvrad med `golv_fast` i katalogen går före mätningen. Prefabs utan egen modell (återvinning, lekplats) får mått beräknade av delarna.
- Personal-klotter (2026-12-22): 58 smeknamn från kompaniet.org, texter i tools\skola\personal_texter.json (ändra där),
  personal.py fördelar på atlaser D–O och väggar (klotter_platser.py hittar fria korridorytor ur skanningen),
  make_klotter.py ritar, gen_skola.py placerar (prefaber SO_Skola_Text_P_<nick>.et). Följer med publikt (ägaren 2026-12-22).

## Utställningen (2026-12-22): alla objekt i en egen värld för Game Master
- `tools\utstallning\utstallning.py` ställer upp allt publikt ur `gen_objektlista.poster()` på landningsbanan på Arlands flygfält, kvarter för kvarter, i `Worlds/SO_Test_Utstallning.ent` (egen SubScene av GM_Arland, GUID 5A07E57A11D1DA7A). Rör inte SO_Test_GM. Namnet SO_Test* gör att världen lämnas utanför den publika modden. Karta och lista: `utstallning\`.
- Kör om när nya prefabs finns. Utan `--installera` skrivs världen bara till `.tmp\utstallning\varld`. Kö-slot: `run_utstallning.py` (könamn nordic-utstallning).
- `arland.py` läser Arlands markhöjder (.ttile) och alla vanilla-objekt med prefabnamn (Arland.ent, formatet EBIN) ur spelets paket, utan Workbench. Höjderna stämmer med de Workbench-mätta 38/39 m på provtomterna.
- Banan: 39.0 m, bäring 74.5 grader, cirka 655 x 80 m. Med gissade mått på husen som inte är klara slutar gatan vid 622 m.
- Strandtomterna tas ur `sjobod.layer` när den finns, annars räknas de ut med `tools\sjobod\tomt.py`.
- Höjden räknas per prefab: har kedjan RELATIVE_Y är lagrets y över marken, annars skrivs absolut höjd (spår, perrong, brevlådor, möbler). Fabriken är ett sådant fall och stod rätt i provet.
- Småsaker under 3,2 m står i tre rader, platta skyltar och reklam hänger på muren. Med stationen, butiken och småobjekten inlagda slutar gatan vid 601 av 655 m (räknat 11:10).
- Provat i Workbench 2026-12-22 10:04: 97 av 97 på plats, inga loggfel om våra filer. Väggens yta och bordets höjd är uppmätta (`matt.json`).

## Radhus, fyra hus i länga, 2000-tal (2026-12-22)
- `Prefabs/Structures/Houses/Nordic/Radhus/SO_Radhus_4.et`. Verktyg i `tools\radhus\`: `plan.py` (mått), `radhus.py` (Blender), `saker.py` (vardagssaker per hushåll), `gen_radhus.py` (prefabs, `--check` utan Workbench), `run_radhus.py` (könamn nordic-radhus). Provtomt: (1469, 2945) i `radhus.layer`.
- **Fönster och saker som hänger kvar i luften när huset rivs.** Orsak: barnet saknar komponenten `Hierarchy` och följer då inte med huset ner. Vanillas fönsterprefab har den inte själv, men alla 288 fönsterrader i vanillas husprefabbar lägger till den på instansen. DoorSet-prefabbarna ärver en och behöver inget.
  - Lösning på varje fönster i husets prefab: `components { Hierarchy "{ny GUID}" { } }`. Samma sak på möbelgruppens rot (`BuildingFurniture_base` saknar den), på egna tavlor och mattor och på `SCR_DestructibleEntity`-saker (krukor, picknickbord), som rivningen annars inte säkert tar.
  - Lägg INTE till en `Hierarchy` där baskedjan redan har en (affischer ärver från `Posters_Base`): i provet med dubbla blev alla 22 affischer kvar, utan den extra försvann de. `loose()` i `gen_radhus.py` avgör vilket som gäller.
  - Vanliga möbler med fysik behöver den inte: rivningen hittar dem med en sökning i husets låda.
  - Bevis: speltest i GM-läge 09:15. Före: 72 fönster/glas och 501 saker i lådan. 46 s efter: bara ruinen kvar (sökning från 15 m under mark till taket). Bilder från 0,5 till 45 s visar inga fönster i luften.
  - Samma brist finns 2026-12-22 i `SO_Lamellhus_3van.et` (38 fönsterrader), enligt sökning i filerna (`SO_Ladugard_01.et` är rättad och riven i spel 09:35). Inte riven i spel av den här tråden.
- Räkna kvarvarande barn med `SCR_BaseContainerTools.GetPrefabResourceName(e.GetPrefabData().GetPrefab())`. `GetPrefabData().GetPrefabName()` är tomt för instanser inne i en annan prefab, så det första provet räknade 0 fast fönstren hängde kvar.
- Diskhon i `Kitchen_02` ligger lokalt x cirka -0.1 till -0.95. Ställ saker på x <= -1.05. Speglade hus speglar inte prefaben, så hon hamnar i andra änden.
- Dusch: `Shower_01_addon` på väggen vid karets ände, `ShowerCurtains_01_straight` (stång, skala 1.43) och tre draperipaneler.
- Tavlan "Molnet" ser ut som en tom ram i spelet, används inte i radhuset.
- De nya bordstavlorna är inlagda i `gen_radhus.py` men prefabbarna är inte omskrivna än; de följer med vid nästa körning. Ta då bort GODKAND i `speltest\radhus.txt`.

## Bordstavlor (2026-12-22)

- 10 nya egna motiv (`tools/tavlor/omgang3.py`) i TablePhotoFrame_01, samma prefabtyp som SO_Foto_* i omgång 2; kontrollbild i Workbench OK. Origo vid underkanten (y 0..0.207 m, bredd 0.161 m, fot bakåt till z -0.045), motiv mot +Z, ställs med origo på bords-/byråytan.

| Prefab | Motiv |
|---|---|
| `{4E12799E2002CA56}Prefabs/Props/Decorations/Rekvisita/SO_Foto_Norrsken.et` | Bordstavla: Norrsken över granskogen |
| `{3F0578B3DFFD625D}Prefabs/Props/Decorations/Rekvisita/SO_Foto_Fyren.et` | Bordstavla: Fyren vid havet |
| `{B42EF5F580369A48}Prefabs/Props/Decorations/Rekvisita/SO_Foto_Algen.et` | Bordstavla: Älgen på myren |
| `{17BD4B5BE00589D6}Prefabs/Props/Decorations/Rekvisita/SO_Foto_Skargarden.et` | Bordstavla: Segelbåt i skärgården |
| `{18FFD0953C91786C}Prefabs/Props/Decorations/Rekvisita/SO_Foto_Lucia.et` | Bordstavla: Luciatåg |
| `{78CC6919C81179C1}Prefabs/Props/Decorations/Rekvisita/SO_Foto_GodJul.et` | Bordstavla: God Jul (röd stuga i snö) |
| `{204EF8425FBA631F}Prefabs/Props/Decorations/Rekvisita/SO_Foto_Blabar.et` | Bordstavla: Blåbär och lingon |
| `{793E17DD3E088D4C}Prefabs/Props/Decorations/Rekvisita/SO_Foto_Bjorkar.et` | Bordstavla: Höst i björkskogen |
| `{DF25846330C3DA89}Prefabs/Props/Decorations/Rekvisita/SO_Foto_Fjall.et` | Bordstavla: Midnattssol över fjällen |
| `{A74C3BC44FCBEA41}Prefabs/Props/Decorations/Rekvisita/SO_Foto_Eka.et` | Bordstavla: Sommar vid sjön (eka och brygga) |
- Katedrarna har bordstavlor (2026-12-22): klass0 Älgen, klass1 Fyren, klass2 Lucia, vända mot läraren (gen_skola.py, "foto").

## Prototyp A/B: Hierarchy för rivning, bordstavlor (2026-12-22)
- Enligt regeln under "Radhus": `gen_prototyp_b.py` lägger nu `Hierarchy` (stabil GUID, nyckel `hier:<barnnyckel>`) på lamellhusets 38 fönster, på möbelgruppens rot och på egna tavlor, fotoramar och mattor (`loose()`, kopierad logik från `gen_radhus.py`). Dörrar, stege och takluckan har ingen, eftersom deras baskedja redan har en (kontrollerat med `chain_has_hier`). Affischerna har ingen extra. Placering oförändrad (0 rader skillnad i coords och angles).
- `gen_prototyp_a.py` (`add_hierarchy`): trähusets och bondgårdens möbelgrupp har nu `Hierarchy` på roten och på egna SO_-saker (tavlor, matta, fotoramar).
- Tavlan Molnet visar en tom ram i spelet. Den är utbytt mot Big_AffischNorrland i båda generatorerna.
- De tio nya bordstavlorna roterar i lamellhusets lägenheter. I trähuset och bondgården står fotoramar också på grupperade ($grp) byråer, på uppmätt ovansida.
- Overifierat i spel tills ruintestet har körts (`run_gm_test2.py`, steg `ruintest`): det spränger lamellhuset, trähuset (Falu) och bondgården (Falu) i följd och skriver allt som blivit kvar med namn.

## Samlat speltest (2026-12-22, ägarens önskemål)
Dörrar, gångvägar och rivning provas för alla hus i EN körning i utställningsvärlden (`tools\speltest\`, könamn nordic-utstallning). Husens egna turer gör bara import, mätning och kontroll av inläsningen. Kör INTE play-steget i din egen tur om huset står här.

**Lämna en fil: `speltest\<trådens könamn utan nordic->.txt`**, till exempel `speltest\bensin.txt` (UTF-8 utan BOM, en rad per sak, mellanslag mellan fälten, inga mellanslag i namn). Samma rader som `radtest.txt`, med en `H`-rad före varje hus:

```
# kommentar
H SO_Bensinstation_Butik.et
D 3
W gata-butik 0 1.3 -8 0 1.3 -3
C butik_inne 2 1.8 -2 -0.6 -0.1 0.8
B
H SO_Bensinstation_Skarmtak.et
W under_taket -6 1.2 0 6 1.2 0
```

| Rad | Betyder |
|---|---|
| `H <prefabens filnamn.et>` | Raderna under gäller det här huset. En `H` per hus. Ta EN färgvariant; de andra har samma modell. |
| `D <antal>` | Frivillig: så många dörrar ska huset ha (fönsterluckor räknas inte). Alla dörrar öppnas och mäts ändå. |
| `W namn sx sy sz ex ey ez` | En kula med radie 0,30 m ska komma fram från start till slut (kulans mitt, alltså cirka 1,2 m över golvet). Görs med alla dörrar öppna. |
| `X namn sx sy sz ex ey ez` | Tvärtom: kulan ska stoppas (räcke, vägg, disk). |
| `C namn x y z dx dy dz` | Bild från punkten i riktningen. Högst 6 per hus, varje bild kostar cirka 5 s. |
| `B` | Riv huset på slutet och räkna vad som blir kvar. Utelämna för saker som inte kan rivas. |
| `GODKAND <datum och vad>` | Huset hoppas över, det är redan provat. Ta bort raden när huset ändrats och ska provas igen. |

- Koordinaterna är husets egna (yaw 0), som i prefaben. Körningen vrider dem själv efter hur huset står.
- Filen kan lämnas innan huset är importerat. Hus som inte finns i modden när körningen startar hoppas över och skrivs upp.
- Kontrollera filen utan Workbench: `python tools\speltest\speltest.py kontroll`. Den söker också efter dubbel `Hierarchy` i alla prefabs. `python tools\speltest\hierarchy.py` söker dessutom i de senaste loggarna.
- Ett hus som blivit godkänt körs inte om förrän testfilen eller någon av husets filer ändrats. Alla fel i ett hus skrivs upp, inget hus stoppar de andra.
- Körningen är steget `test` i `tools\utstallning\run_utstallning.py` (provad i Workbench 2026-12-22 10:04 till 10:17, 17 hus på 8 min).
- Resultat per hus: `speltest\resultat.md`, bilder i `.tmp\speltest\shots`. Rivningen sker bara i spelläget och sparas aldrig i världen.

### Samlat speltest: Game Master-fliken "Scandi objects"
- Körs av den samlade körningen, medan den håller låset: `python tools\gm\run_gm.py nu spel`. En egen Workbench-start, cirka 5 min. Kräver att turen nordic-gmmeny är klar (`.tmp\gmmeny\gm_test.txt` finns).
- Det går på den privata kopian `.tmp\gmmeny\mod`, inte på `mod\`: fliken läggs in i `mod\` först när testet är godkänt (`run_gm.py nu installera`).
- Provar: Game Master öppnas, fliken öppnas och visar rätt antal, varje objekt placeras, flyttas och vrids så att alla delar följer med, tas bort utan rester. Bild på fliken i `.tmp\gmmeny\shots\flik.png`.
- Godkänt: `GMT tab count OK` och `GMT resultat N av N godkanda` i utskriften. `KVAR` = delar som inte följde med, `REST` = något blev kvar.

### Samlat speltest: skolan
- Testpunkter i `speltest\skola.txt` (korridorerna på alla plan, entrén, hjärtat, toalett, fasad, baksida, trapphall, rivning).

## Järnvägsstation "Älgsjö" (2026-12-22)
- `Prefabs/Structures/Infrastructure/Nordic/Station/`: `SO_Station_01.et` (ockra), `SO_Station_01_Rod.et` (falurött, samma modell), moduler `SO_Perrong_20m`, `SO_Perrong_Ramp`, `SO_Spar_20m`, `SO_Stoppbock` och 12 fristående A1-affischer `Reklam/SO_Reklam_*.et` (påhittade märken, går att hänga i andra hus). Prefabarna skrivs av generatorn först efter importen i kö-slotten nordic-station.
- Verktyg i `tools\station\`: `bygg.sh` (Blender -> FBX + station.json), `make_grafik.py` (skyltatlas), `make_reklam.py` (affischer ur `reklam\`), `detaljer.py` (smådetaljer), `gen_station.py` (prefabs; `--check` = ritningskontroller utan Workbench), `tomt.py`, `run_station.py`. Testpunkter: `speltest\station.txt` (skrivs av generatorn).
- Spårmitt ligger 11.12 m från husets origo mot perrongsidan (-Z sedan 2026-12-27, gatan är framsidan), 1.62 m från perrongkanten. Modulerna läggs med 20 m delning.
- Lärdom: kör hela generatorn torrt mot påhittade .meta-filer före turen. Det hittade att `.tmp\ladugard\probe_out.txt` hade skrivits över, så använd en egen kopia av mätdata från andra trådar.
- Importerad 2026-12-22 utan fel; rättvänt och ej speglat enligt bilderna. INTE provat i spel än: dörrarnas riktning, gångvägar, rivning (samlat speltest).
- Fälla: prefabs som ärver `Props_Base`/`DestructibleMultiPhase_Props_Base` har `Flags 0x403` utan RELATIVE_Y (0x80000), så lagrets y är ABSOLUT höjd. `Building_Base` har 0x80403 (y räknas från marken). Spår- och perrongmodulerna är alltså absoluta.
- `ST_roofing_tiles_ceramic_03` är grå och ser ut som träspån när den tonas röd. Rött tegel: `ST_roofing_tiles_ceramic_02` (BCR + NMO). `ST_WoodPlanks_Floor_01` är grå, och `ST_WoodPlain_*` saknar brädfogar (ledstänger, lister). Titta på en textur: `tools\tavlor\edds2png.py`.

## Vattentorn: betongsvamp och tegeltorn (2026-12-22)
- `Prefabs/Structures/Industrial/Nordic/Vattentorn/SO_Vattentorn_Svamp.et` (60-tal, 31.6 m, r 10.8, driftrum i söder) och `SO_Vattentorn_Tegel.et` (1910-tal, 28 m, r 5.2, koppartak). Entrén är framsidan, lokala +Z (sedan 2026-12-27). Ruiner i `Dst/`. Inte importerade eller provade i Workbench när detta skrevs.
- Första importen (2026-12-22 11:02) kraschade Workbench: access violation vid "Finalizing material" av `SO_VTorn_Pipe.emat`, som importen själv skapat ett ögonblick tidigare. Orsaken är inte fastställd (andra hus importeras utan krasch på samma sätt). `gen_vattentorn.py --mat` skriver därför alla `.emat` och `MaterialAssigns` i `.xob.meta` FÖRE importen, så att Workbench inte behöver skapa några. Andra importen 12:20 gick igenom utan krasch, på 3 min.
- Bekräftat i Workbenchs bilder: egna split-normaler ger mjuka runda väggar, rinnmärken med MatPBRDecal på egna ytor syns, 130x72-fönstret vridet 90 grader (roll) sitter rätt, tavlor och affischer vetter inåt, bordsfoton står rätt. INTE provat: dörrar, gång i trappan, rivning (väntar på det samlade speltestet) och LOD på långt håll för svampen (skymd av träd).
- Verktyg i `tools\vattentorn\`: `vattentorn.py` (Blender, `svamp|tegel|svamp_ruin|tegel_ruin`; `bygg.sh` kör alla), `make_tex.py` (egen koppar och rinnmärken), `gen_vattentorn.py` (prefabs, inredning, kontroller, `speltest\vattentorn.txt`; utan .xob.meta bara kontroller och speltestfil), `rendera.py` (Cycles-provbilder med spelets texturer), `tomt.py` (tomter ur spelets terrängfiler, utan Workbench), `run_vattentorn.py` (könamn nordic-vattentorn: `import,site,gen,capture,stop`).
- Spiraltrappan: synliga steg, kollidern är en slät ramp genom stegens mitt. Rinnmärken är egna skikt 1 cm utanför ytan med MatPBRDecal.
- `losgor()` avgör vilka barn som får egen `Hierarchy` (samma regel som radhusen). Affischer är A1 eller A3: läs måttet ur prefabens förälder (`bildmatt()`), `SO_Foto_*` är bordsram och ska inte hängas på vägg.

## Bensinstation MACKAPÄR (2000-tal, 2026-12-22)
- Prefabs i `Prefabs/Structures/Commercial/Nordic/`: `SO_Bensinstation_Mackapar.et` (hela stationen), delarna `_Butik`, `_Skarmtak`, `_Prisskylt`, `SO_Bensinpump_01.et`, ruiner i `Dst/`, omlackad entrédörr i `Delar/`. Testplats 1704 39 2888.
- Verktyg i `tools\bensin\`: `bygg.sh` (material + Blender + kontroller utan Workbench), `gen_bensin.py` (prefabs, lager, `speltest\bensin.txt`), `run_bensin.py [steg,steg]` (en köslot). Egna motiv: `make_grafik.py`, `make_reklam.py`.
- **Inredningen är egna modeller sedan 2026-12-28 (ärende 4):** `tools\bensin\varor\`: bildark i `kalla\` (påhittade märken) -> `klipp.py` -> `atlas.py` (en 4096-textur `SO_Bensin_Varor_BCR` + `varor.json` med rutor, mått och profiler) -> `inredning.py` (Blender, 11 modeller `SO_Bensin_I_*` med tre LOD). Platserna står bara i `plats.py`, som både Blender och kontrollerna i `gen_bensin.py` läser. Prefabs i `Delar/`, barn till `SO_Bensinstation_Butik` med egen `Hierarchy`.
- **Rundade former och ny möblering (2026-12-28, ärende 4):** `Mobel.box` rundar kanterna på LOD0 med egna normaler (`rund=`), `prisma` (valfri kontur), `svarva` (rotationskropp), `slang` (rör), `ribbor` och `skiva_bank` bygger diskar. Nya delar Kampanj, Snurra och Pynt (lampor, vimplar, matta, skyltar; lägen i `plats.py`: LAMPOR, VIMPLAR, HANGSKYLTAR). Gångkontrollens punkter räknas ur `plats.py` (`framfor`), lösa saker på disken följer `_D`. Flyttas disken ska KASSA-skylten i `bensin.py` med.
- **Utsidan ombyggd (2026-12-28, ärende 4):** formerna delas i `varor\former.py`; `bensin.py` lägger rundade delar i `m.fr` (z mot betraktaren framifrån, alltså -z i ritningen) och kollidrar med `m.kol`. `takband`, `ringlock`, `yta`, `stupror`. Texturer: `make_ute.py` (Tegel, Undertak; marken mitt i bilden vid Tiling 0.5). Torrkörning med SO_MOD skriver speltestfilen i kopian, inte i `speltest\`.
- **Lösgodis (ägaren 2026-12-28: bilder i en låda duger inte):** `varor\godis.py` klipper bitar ur fotot efter konturer (`BITAR`) och ger dem kupad form; `lada` fyller en låda, `burk` en glasburk. Fotot under bitarna speglas 2 x 2 så att skalan stämmer.
- **Import av macken (2026-12-28 11:43):** avbröts av dialogen "Deleted materials". `run_bensin.py lagg` rensar nu `MaterialAssigns` som den nya FBX:en saknar (`stada`), och `alla` som andra argument tar om en avbruten import. Omtaget 11:44 gick igenom: 25 modeller, 10 texturer, cirka 1 min import, 6 min bilder. Spelets glas (`Glas`) är klart gråare än i Blender: lägg det inte framför varor som ska synas uppifrån.
- Ytor inomhus: `make_inne.py` (vägg med bröstfält, undertaksplattor, bok). Ägaren 2026-12-28: inga helvita hyllor eller väggar, "fräsht men inte nymålat". Väggbilden är 4 x 4 m med golvet mitt i, Tiling 0.5.
- Köslot: lägg färdiga fbx/tif i `.tmp\bensin\in`, kör `run_bensin.py lagg,import,gen,capture`. `gen` kör `dampa.py` efteråt. Provkör utan att röra modden: `SO_MOD=<kopia>`.
- Första importen är gjord och granskad på bild. Dörrar, gångvägar och rivning är INTE provade (samlat speltest).
- **Tankning (mätt 2026-12-30 på packad 1.0.11, server med två klienter, ärende 42): fungerar** vid alla fyra pumpar och vid den lösa pumpen, lika som vid spelets egen pump. Åtgärden sitter vid fordonets tanklock, inte på pumpen. Zonen är `SCR_FuelSupportStationComponent` (6 m). Spelets pump har också ett barn med `SCR_SupportStationAreaMeshComponent`: bara en ritad yta, tankningen blir likadan med den. Inte provat: en riktig spelare som trycker på knappen. Prov: `tools\bensin\tankning\tankprov.py`.
- `DecalEntity` (vanilla `Prefabs/Decals`) som barn till stationen syntes inte på vår egen asfalt. Orsaken är inte utredd. Fläckarna ligger nu som platta rutor 8 mm över asfalten i modellen, med spelets egna dekalmaterial, och syns bra i Workbench.
- Vanilla `Win_ShopModern_E` och `Door_ShopModern_E` har rostiga galler i samma nät. Fönstren har därför egna karmar i modellen med vanilla-glasen som barn. Glasen (`Glass_*`) ärver redan `Hierarchy` från `DestructibleGlass_Base.et`: ge dem ingen egen, det ger felet "component Hierarchy cannot be combined".
- Importväntan: se "Gemensamt för alla trådar" nedan.
- Vit grafik i förprovningen berodde på att `gen_bensin.py pre` skrev om .emat-filerna utan texturkoppling i den levande modden. Nu läser `pre` texturens GUID när .edds.meta finns. Gäller alla generatorer: ett försteg får aldrig nollställa färdiga material.
- `ShelfUniversal_01`: kollidern är en hel låda, så strålmätning ger inga hyllplan. Ovansidor lästa ur modellens punkter: 0,59, 1,08, 1,57 och 2,07 m. Materialplatsen i `Glass_*` heter `Common/Materials/Glass_generic`, inte som .emat-filen.
- Workbench-tur 09:55–10:04: ruinen importerad (`SO_Lamellhus_3van_Ruin.xob`, inga nya .emat: materialen länkas via `_GUID` i FBX-namnen). Inläsningskontroll (`run_gm_test2.py`, steg `loadcheck`): ruin, lamellhus, trähus Falu, bondgård Falu och de tre möbelgrupperna laddar alla (7/7). Inga fel från våra filer i loggen, bara Steam/DLC och UI-läckor vid avslut. Ruinen har 8 rasmassor: 1 Huge, 1 Large, 6 betong V4. Högar som är större än huset centreras och läggs en gång.
- Lärdom: Blender skrev husets FBX in i modden 09:40 medan en annan tråds Workbench hade projektet öppet. Den Workbench byggde om husets .xob själv (09:40:34). Det blev rätt den här gången, men skriv FBX till modden bara i den egna sloten, eller utanför modden och kopiera in i sloten.
- Stillbilderna U_glas150/U_glas300 hamnade under terrängen (y 22/35 är för lågt där). Glaset på avstånd provas i det samlade speltestet (`speltest\proto.txt`, husets egna koordinater).
- Rivningen är OPROVAD i spel. Den provas i det samlade speltestet.

## Tom ram på avstånd: MLOD för Big_02/Small_02 (2026-12-22)

- Rapport: SO_Tavla_Big_Molnet syntes som tom ram i lamellhuset. Orsak: ramarna PaintingBig_02 och PaintingSmall_02 har en egen MLOD-textur (bakad framsida med tom duk: mörkt glas resp. vitt), och den var inte utbytt. Alla 13 tavlor i de ramarna såg tomma ut på avstånd; Big_01/Small_01 hade redan egen MLOD.
- Rättning: `tools/tavlor/mlod02.py` gör `SO_Tavla_<namn>_MLOD_BCR.tif` (motivet i den bakade dukens ruta: Big_02 x 0..415, y 4..281 av 512 (den vita ytan överst), liggande så motivet vrids +90° (PIL rotate 90, kontrollerat: -90 blir upp och ner); Small_02 x 36..374, y 741..965 av 1024), `gen_tavlor.py` kopplar `PaintingBig_02_MLOD`/`PaintingSmall_02_MLOD` ({AACF1BB2806BCBBF}/{D12A289BCFB3A8C8}). Importerat och kontrollerat i WB 2026-12-22 (bilder på 25 och 50 m visar motiven). Tuvstarr provades först med -90 (upp och ner) och importerades om med +90 12:49; avkodad .edds har samma vridning som Molnet.

## Småobjekt: brevlådor, mjölkpall, korvkiosk, telefonkiosk, kakelugnar, anslagstavlor (2026-12-22)
Skript i `tools\smaobjekt\`. `bygg.sh` bygger och kontrollerar utan Workbench, `preview.py` ger förhandsbilder, `run_smaobjekt.py import,site,gen,capture [modeller]` är Workbench-turen. Miljövariabeln `TAGNING=korv_no,land` tar bara vissa bilder.
- Prefabs: `Prefabs/Props/Nordic/Smaobjekt` (brevlådor, postlådor, mjölkpallar, fyra anslagstavlor), `Prefabs/Structures/BuildingParts/Nordic/Kakelugnar`, `Prefabs/Structures/Infrastructure/Nordic/Telefonkiosk`, `Prefabs/Structures/Commercial/Nordic/SO_Korvkiosk_01.et`. Testlager `smaobjekt.layer`, tomt vid 1415 38 2885.
- Läge: importerat, material kopplade, bilder från World Editor granskade. **Dörrarnas riktning, gångvägar och rivning är inte provade i spelet**; punkterna ligger i `speltest\smaobjekt.txt`.
- **Vanillas glasmaterial `PhoneBooth_E_01_Window_Glass` är en atlas**: nederkanten har en TELEFON-skylt och till höger sitter en fingerskiva. Upprepande UV ger en grå ruta i glaset. Lägg UV i övre delen (u .04–.46, v .50–.97).
- **`ST_Tiles_House_01/02/03` och `ST_Floor_ShopModern_E_01` är fyra olika golv i samma textur** och kan inte upprepas över en yta. `ST_Tiles_Granite_01` och `ST_Tiles_Mosaic_1m_01` kan upprepas.
- **Ljusa färger blir vita i solen**: trä (`ST_WoodPlain_Rough_01`) med färgfaktor 0,75 såg vitmålat ut, papper med 1,0 brände ut texten. Rättat till cirka 0,30 respektive 0,66–0,70, sett rätt i World Editor. Mässing 0,60/0,36/0,10 blev blekt gul; sänkt till 0,24/0,125/0,03 (kontrolleras i turen nordic-utemiljo).
- Kör inte om Blender-bygget i onödan: alla FBX får ny tidsstämpel, även de oförändrade. Lägg tillbaka de oförändrade med gammal tid före turen.
- Rader i `tools\objektlista\katalog.py` läggs in av tråden för objektlistan.

## Sjöbod, båthus och eka (2026-12-22)
- `Prefabs/Structures/Infrastructure/Nordic/Sjobod/`: `SO_Sjobod_01` (röd, `_Gul`, `_Gra`, `_Vit`), `SO_Bathus_01` (röd, `_Gra`), `SO_Eka_01`, `SO_Bathus_Port`. Ruiner i `Dst/`. Lokal +Z är vattensidan (sedan 2026-12-27). Båthusets och ekans y=0 är vattenlinjen.
- Verktyg i `tools\sjobod\`: `bygg.sh` (Blender), `matt.py` (mått på vanillas prefabs utan Workbench), `gen_sjobod.py` (material, prefabs, möbler, kontroller; miljövariabeln `SO_MOD` = torrkörning mot en kopia), `SO_SjoStrandPlugin.c` (mäter strandlinjen och höjden på bord och hyllor), `tomt.py`, `run_sjobod.py` (könamn nordic-sjobod; `SJO_FBX` och `SJO_SHOTS` begränsar import och bilder).
- Ärvt dörrblad som skrivs över i en egen DoorSet: ta med `Hierarchy "{7642683606C70747}" { PivotID "Socket_door_left" }` (resp. right). Utan den hamnade båda portbladen vid karmens origo, ovanpå varandra. Rättat och kontrollerat på bild 13:04.
- Havsytan syns inne i en öppen båt: durken måste vara tät och ligga över vattenlinjen (13 cm här). Rättat och kontrollerat på bild 13:04.
- ST_WoodPlanks_01 är mycket mörkare än ST_WoodPlain_Mid/Clean med samma `Color_1`. Använd samma textur på panel och lockribb, annars lyser ribborna.
- `.xob` får sin .fbx-fils ändringstid. `imp()` i `run_sjobod.py` sätter därför .fbx 20 s framåt så att `wb.py --close-when-built` godtar filen (inte provat i en riktig import än).
- Läge: importerat, färgvarianter, port och eka granskade på bild. Dörrar, gångvägar och rivning är INTE provade (samlat speltest, `speltest\sjobod.txt`).

## Utemiljö: busskurar, flaggstång, återvinningsstation, lekplats, dass (2026-12-22)
Skript i `tools\utemiljo\`; byggsatsen `modell.py` och de flesta materialen lånas från `tools\smaobjekt\`. `bygg.sh` bygger till `.tmp\utemiljo\in` och rör inte modden, `preview.py` ger förhandsbilder, `run_utemiljo.py lagg,import,site,gen,capture` är Workbench-turen (könamn nordic-utemiljo).
- Flaggan och vimpeln rör sig i vinden i spelläge (två bilder med 5 s mellanrum, 2026-12-22).
- Prefabs i `Prefabs/Props/Nordic/Utemiljo`: `SO_Busskur_Glas_01`, `SO_Busskur_Tra_01`, `SO_Hallplats_01`, `SO_Flaggstang_Flagga/_Vimpel/_Tom`, `SO_Atervinningsstation_01` och `SO_Lekplats_01` (hela samlingar) samt varje del för sig (`SO_Atervinning_*`, `SO_Lek_*`). Dasset är byggnad: `Prefabs/Structures/Houses/Nordic/Dass/SO_Dass_01.et`. Samlingarna är raka: lägg dem på plan mark.
- Flaggan är vanillas animerade duk `Flag_1_2.et` med eget tyg (UV: duken ligger i v .047–.56 av texturen) och skala 1,5 (vimpeln 1,9).
- Torrkörning: `UTE_MOD=<låtsasmodd>` kör hela generatorn mot påhittade .meta-filer.
- Testpunkter: `speltest\utemiljo.txt` (skrivs av generatorn). Alla `.emat` skrivs av steget `lagg` innan Workbench startar.
- Importerat och granskat i World Editor 2026-12-22. Samlat speltest 13:54: dass, återvinningsstation och lekplats godkända; busskurar, flaggstång och hållplats provas om i slutturen. Kvar att bekräfta i spelläge: att flaggan och vimpeln rör sig (bilderna `*_vind1`/`*_vind2`, cirka 5 s isär).
- Flaggans genomskinlighetsmask läses med materialets GlobalMapsUVTransform (OffsetU 0,109). Masken måste därför rullas lika mycket i u, annars blir det ett hål nära den fria änden (`make_texturer.py`).
- Etiketter och luckor på runda kroppar byggs med `M.valvd` i `modell.py` (ägarens krav 2026-12-22: etiketten ska följa formen). Skalet ligger 5–7 mm utanför kroppens största radie, med samma indelning i alla LOD, och kanterna går 35 mm in så att grova LOD inte ger glipor.
- Miljövariabeln `SMA=<modeller>` till `run_utemiljo.py` importerar småobjekt från `.tmp\smaobjekt\in` i samma tur.
- **Lekplatsen omgjord 2026-12-28** (issue #7). De fem `SO_Lek_*`-modellerna ägs nu av `lekplats.py` (modeller), `lek_mat.py` (material), `make_lekplats.py` (texturer ur `kalla\lek_*_nb3.png`, Nano Banana 3), `gen_lekplats.py pre|dry|lagg` och `run_lekplats.py lagg,import,capture` (könamn nordic-lekplats). `utemiljo.py` bygger dem inte längre. `lek_preview.py` ger närbilder i Cycles med de riktiga texturerna.
  - Alla material heter `SO_Utemiljo_Lek*` och används bara av lekplatsen: ändringar där påverkar inget annat. Modellernas GUID, namn och framsida (+Z) är oförändrade.
  - Bygg med `bygg_lekplats.sh` (till `.tmp\lekplats`, GUID-tabellen `mats.json` skrivs av `gen_lekplats.py pre`). Mått och material per modell sparas i `lek_info.json`, som `gen_utemiljo.py` läser.
  - Bilderna i Game Master-listan: `lek_gmbild.py forbered` och sedan `slot`. Raden står på betongen (x 1687 till 1723), för i gräset vid x 1450 syns låga föremål som sandlådan inte. Ägaren godkände lekplatsens utseende 2026-12-28.
  - Trä ska ha fibrerna längs virket: varje del får egen UV efter sin längdaxel, och ändytorna eget material med årsringar. `ADRING`-raden i bygget räknar ytor där fibrerna går fel (ska vara 0).
  - `dampa.py` räknar ljusheten ur `.edds`. Körs den före första importen av en ny textur räknas texturen som vit, och färgen hoppar när skriptet körs nästa gång. Därför körs den både före och efter importen i `run_lekplats.py`.
  - `dampa.py` har inget `--help`: allt utom `kontroll` och `lista` skriver i mod\. Kör den bara med Workbench-låset.

### Kyrkkonst (2026-12-22)
- Egen kyrkkonst i `Prefabs/Props/Decorations/Kyrka/SO_Kyrkkonst_*.et` (vanillans tavelramar, samma recept som tools/tavlor): Altartavla, Psalmtavla, bonaderna Herde, Kommen, Frid, GudKarlek, Barnen, Valkommen. Bibelorden ur 1917 års översättning (fri). Skript `tools/kyrka/kyrkkonst.py` (`tex`, `gen`), GUID i `kyrkkonst_guids.json`; körs i sloten med `SO_STEPS=konst,capture`.
- Ommöblerat: altartavla på absidens vägg under fönstret, psalmtavla högt fram på södra väggen, bokbord med psalmböcker + luciatavla i vapenhuset, krukväxter i främre hörnen, korstolar, Carpet_02 x3 i mittgången (1.52 m, ryms), uppslagen bok på altaret. 23/23 kontroller OK, bilder OK i Workbench 2026-12-22.
- `tools/kyrka/vanilla_bounds.py`: gränser för vanilla-prefabs ur .xob-filernas HEAD-block, utan Workbench.
- Testpunkter för det samlade speltestet: `speltest\kyrka.txt`.

## Gemensamt för alla trådar: Workbench och filer i mod\ (2026-12-22)
- **Skriv bara i `mod\` när ingen annan håller `Q:\Claude\wb\wb.lock`.** Workbench läser om filerna direkt, och den som har det öppet får fel i sin logg. Gäller generatorer, Blender-export och materialförsteg. Exempel på spärr: `LOCK` överst i `tools\bensin\gen_bensin.py`.
- **Importen står stilla efter "Build successful" till tidsgränsen:** Workbench ger .xob exakt samma ändringstid som sin .fbx (mätt på 8 modeller), men `wb.py --close-when-built` kräver filer nyare än starten. Lösning: `touch` på de berörda .xob-filerna när loggen har "[WBB] jobs done" och ett "Build successful" per modell. Då stänger wb.py Workbench själv.
  Färdig funktion att kopiera: `stampla(start)` i `tools\bensin\run_bensin.py`, startas som tråd i `imp()` före importen. Den ligger bara i mackens skript, inte i `wb.py`. `touch` för hand mitt i en stillastående import är provat och fungerar; den automatiska versionen är inte provad i en riktig import än.
- **Alternativ till `touch`: `tools\wb_fix\import_asset.py`** (kopia av basens verktyg med rättad väntan, 2026-12-22). En fil räknas som byggd även när dess tid eller storlek har ändrats sedan starten. Byt bara sökvägen i ditt skript, argumenten är desamma: `ROOT / "tools" / "wb_fix" / "import_asset.py"` i stället för `HARNESS / "import_asset.py"`. Allt annat (`wb.py plugin`, `capture.py`) körs som förut från basen. Kopian använder samma lås, `Q:\Claude\wb\wb.lock`.
  Provad mot en låtsad Workbench (klar efter 6 s, och ger fortfarande fel när filen inte byggs om), inte i en riktig import än. Har skriptet redan en egen fungerande `touch`-lösning behöver det inte byta. Sedan 2026-12-22 finns samma rättning även i basen (`workbench-api-baseline\tools\wb.py`, godkänt av användaren), så nya skript kan använda basen direkt. Originalet ligger i `tools\wb_fix\wb_original_2026-12-22.py`.

## Livsmedelsbutik CIPCA (2026-12-22)
- Prefabs i `Prefabs/Structures/Commercial/Nordic/`: `SO_Lanthandel_01.et` (hela butiken med inredning), `Dst/SO_Lanthandel_01_Ruin.et`, `Furniture/SO_Lanthandel_01_furniture_01.et`, 18 egna inredningsdelar i `Inredning/`. Namnet CIPCA är ägarens. Modeller och material i `Assets/Structures/Commercial/Nordic/Lanthandel/`.
- Verktyg i `tools\butik\`: `make_textures.py` och därefter `make_reklam.py` (måste köras sist, annars saknas reklamytorna i atlas.json), `lanthandel.py` (Blender), `gen_butik.py` (plan, 51 kontroller, prefabs; `--layer` skriver testvärldens lager), `tomt.py`, `run_butik.py`. Testpunkter: `speltest\butik.txt`.
- Skyltfönster utan galler: egna karmar i modellen + spelets `Glass_290x162` och två `Glass_54x140` (vridna 90 grader). Glasen ärver redan en Hierarchy: lägg ingen egen, det ger "Hierarchy cannot be combined".
- `Rack_01_Long`: hyllplan på 0,385, 0,88, 1,38 och 1,876 m (de tre lägsta avlästa i bild, det översta mätt).
- Importerad och sedd i Workbench 2026-12-22 13:01, inga butiksfel i loggen. Ruinen är importerad men INTE sedd: den låg under marken i testvärlden (y = 0). INTE provat i spel än: dörrarnas riktning, gångvägar, rivning (samlat speltest).

### CIPCA: nya hyllor och varor (2026-12-28, issue 6)
- Ägaren tyckte att hyllorna var orealistiska, för vita och sterila. Alla `SO_Butik_*`-inredningsdelar är ombyggda i `tools\butik\hyllor.py` (fristående Blender-skript, förhandsbilder med `--render`). Namn, mått och kolliderande lådor är oförändrade, så planen gäller. De används bara av CIPCA.
- Varuatlasen `SO_Butik_Varor` (4096²) görs i `make_varor.py` ur 12 bildark (`motiv\varor`, påhittade märken). Rutorna står i `varor.json`. Flyttas rutorna måste alla modeller importeras om.
- Ny del `SO_Butik_Frysvaror` ligger i spelets två `CoolingBoxShop_01`, med samma origo. Dess ID räknas sist i planen, så att de andra möblernas ID inte flyttas.
- Inläggning: `run_hyllor.py material,import,prefab,bilder`. Kör inte `run_butik.py import` utan lista: `.tmp\butik\fbx` har gamla husfiler.
- Importfälla: ett material som finns i `.xob.meta` men inte längre i FBX:en öppnar rutan "Deleted materials", och Workbench står stilla. `run_hyllor.py` tar bort sådana rader i förväg.
- Inget helvitt: Hylla och Innervagg har varmare ursprungsfärg (MATS i `gen_butik.py`), och Hylla, Vit, Rod och Gron får `SO_Slitage_Allman` genom `SLITAGE` i `dampa.py`. Varornas strävhet är hög (alfa 184 till 211): med 100 till 150 speglade de himlen och såg bleka ut.
- Trianglar i hela huset: 454 616 närmast (förut 233 548), 17 404 i sista nivån (förut 17 924), 421 delmaterial (förut 410).

## Maskinhall och fabrik (2026-12-22)
- `SO_Maskinhall_Falu/_Ljusgra` (omfärgad Warehouse_01, egen inredning) och `SO_Fabrik` (FactoryHall_E_01 + egen påbyggnad: skylt, lasttak, entrétak, ventilation) i `Prefabs/Structures/Industrial/Nordic/`. Allt genereras av `tools\hallar\` (`run_hallar.py`, steg probe,site,plan,gen,import,capture; `gen_hallar.py` vägrar skriva när en annan tråd håller Workbench).
- Portarna i maskinhallen sitter i östra gaveln och på norra långsidan.
- **Fabriken måste ligga på absolut höjd i lagret** (markens höjd som y). Med y 0 hamnar den 39 m under marken i testvärlden. Maskinhallen följer marken.
- **FactoryHall_E_01 är redan möblerad av vanilla** (400 saker) genom två möbelprefabs, `FactoryHall_E_01_furniture_basement_01/_floor_01` (ID 57132DCB5CEA6D51 och 57132DCB5DE81741). Mätningen i Workbench listar dem inte: läs dem med `inred.vanillamobler()`, annars krockar egna saker med dem.
- **Svenska skyltar:** `tools\hallar\skyltar.py` ritar 13 egna texturer med samma indelning som vanillans `SignIndustrial_*`. 48 tjeckiska skyltar i fabriken byts genom överskrivning på samma ID (MeshObject `5872F0EB7FA40561`). Materialen i `Assets/.../Industrial/Nordic/Skyltar/Data` kan användas av andra hus; färdiga prefabs finns för `SO_Skylt_Glasogon` och `SO_Skylt_Rokning`.
- Höbalar (stora): 1,15 m i höjdled per lager.
- Sett i editorbilder i Workbench 1.9.0.42. Fikabordet i herrtoaletten togs bort efter sista bilderna. **Inte provat i spel:** dörrar, gångvägar, rivning (`speltest\maskin.txt`).

## Villa 60-tal: inredning (2026-12-22)

- Layout i `tools\villa_inred.json` (borttag, `clear`-rektanglar, tillägg, `placed` efter kontroll, bildpunkter). `tools\villa_inred.py input|plan|check --fix|speltest`, Workbench-svep `tools\run_villa_inred.py` (`--bilder` = bara gen + bilder). Mätplugin `tools\plugins\SO_VillaProbePlugin.c`.
- Mätt 12:49: alla tre modellerna (t/sf/sr) har samma golv och väggar. Möblerna i husets furniture-prefab syns INTE som barn i entitetsträdet; de mäts ur strålrutnätet (0.25 m) som lådor golv..ovansida. Hallväggen mot sovrummet är 0.4 m tjock (x -5.53..-5.13).
- Förrådet (x 0.9..3.7, z -4.95..-0.3) är nu tonårsrum. 33 tillägg, inga krockar, alla rum nås, dörrbladens slagytor fria (garageportarna, golv 0, undantagna: de går utåt).
- Enforce: `st` är reserverat, går inte som variabelnamn.
- Speltestpunkter: `speltest\villa.txt` (alla tre skinnen).

## Moraklocka

- `tools\moraklocka\` (`bygg.sh` = texturer + modell + kontroller utan Workbench; `run_mora.py lagg,import,gen,capture`, könamn nordic-moraklocka). Prefabs `Prefabs/Props/Nordic/Moraklocka/SO_Moraklocka_{Bla,Gra,Rod}.et`. Importerad 2026-12-22, granskad i World Editor; i spelläge 2026-12-22 såg den rätt ut men spelet stod på 12:00, så visarnas gång är inte bevisad; tickljudet är inte avlyssnat.
- Mått 0,49 x 2,107 m, z -0,200 till +0,058. Origo och framsida som vanillas `ClockFloor_01` (golvmitt, front +Z, ryggen i z = -0,20).
- Visarna sitter på egna ben (HourHand, MinuteHand) och ska drivas av vanillas `anims/proc/Clock_hands.pap`; tickljud från vanillas `Props_ClockFloor_01.acp`. `ExportSceneHierarchy 1` och `ExportSkinning 1` i `.xob.meta` tar med benen (provat). Workbench byter benens Y- och Z-axel: benet ska peka UPPÅT i Blender med Z-axeln mot +Y för att vridas runt urtavlans normal i spelet; `gen_mora.py` kontrollerar det mot vanilla efter importen. Pendeln är stilla.

### Exempelfastigheter i utställningen (2026-12-22, på ägarens begäran)

- `tools\utstallning\fastigheter.py`: 14 tomter (F1 till F14) norr om gatan, i lagren `f_*.layer`. Körs av `utstallning.py`, som också ritar `utstallning\fastigheter.png`.
- Marken: taxibanan är q 109-170 i gatans axlar, gräset q 72-130. Avläst ur spelets marktextur (`worlds/Arland/Terrain/.Data/Terrain_N_supertexture.edds`, rad 0 = lägsta z).
- Vägar är `RoadEntity` med egna punkter i lagret, inte `RoadGeneratorEntity` (den ändrar marken och bygger inget från text). De syns i Workbench, men ligger punkterna exakt i markhöjd sticker vägen bara upp fläckvis. Därför `LYFT = 0.08` i `fastigheter.py` (lyftet är inte sett på bild än).
- Startläget i Game Master sätts av `SCR_EditorCameraDefaultsComponent.GetRandomPosition` på spelläget. `spela` lägger in ett eget läge med ett litet tillägg i `.tmp`, aldrig i modden. Provat 2026-12-22 16:59, fungerar.
- Sjöbodar, båthus och eka: ägaren vill ha dem vid närmaste havskant. `NARA_GATAN` i `utstallning.py` låter tomtväljaren söka från gatan; det blev norra kusten, x 1048 till 1168, z cirka 3545.
- Lagerfiler kan bytas medan speltestet kör (det sparar aldrig), nästa Workbench-start läser de nya.
- Speltestets gånglinjer ska gå genom dörröppningens mitt, räknat från gångjärn och blad. Mitten av dörrens mätta låda låg 0,2 m fel på 60-talsvillorna och gav falska stopp.

## Moraklocka i trähuset och bondgården (2026-12-22, förberedd, inte placerad)
- Klockan byggs av tråden nordic-smaobjekt. Här finns bara platsvalet. Allt läses från `tools\moraklocka.json`: prefab, lokala mått och origo, framsida och placering per hus. `gen_prototyp_a.py` (`add_moraklocka`) skriver ingen klocka så länge `prefab` är null eller `bounds_antagna` är true, och inte om `python tools\mora.py kontroll` underkänner placeringen. Hierarchy sätts av `add_hierarchy` om klockans baskedja saknar en. Färgvarianterna delar möbelfil och får därför samma placering.
- Mätning i Workbench 15:37 (`SO_ProtoProbePlugin.c`, steg `protoprobe`, utdata i `.tmp\mora`): strålrutnät 0.25 m över vanilla-basen (bara väggar) och vår Falu-variant, med golv, fri höjd uppåt och avstånd åt fyra håll på 0.3, 1.2 och 2.0 m.
  - Workbench ger inga namn på husens barn i redigeraren och listar bara några av möbelgruppens barn. Därför känns dörrar och fönster igen på formen: dörr = 1.61 bred och 2.55 hög. Möblerna läses ur möbelfilen, med mått ur `furniture_bounds.json` eller paken.
- Förslag ur `python tools\mora.py analys`:
  - Trähuset: framväggen i stugans västra ände. Väggpunkt (-4.25, -2.86), framsidan mot +z, origo (-4.25, 1.16, -2.50), yaw 0. Fri höjd 2.80 m. Trähuset har inget eget vardagsrum: bordet står i det öppna kök/stuga-rummet.
  - Bondgården: södra väggen mellan de två fönstren i matrummet/vardagsrummet. Väggpunkt (-0.75, -8.45), framsidan mot +z, origo (-0.75, 0.28, -8.09), yaw 0. Fri höjd 2.90 m.
- Antaget, inte mätt:
  - Klockans mått: 0.6 x 0.35 x 2.1 m, origo mitt bak nertill, framsidan mot lokal +z.
  - Dörrbladets längd 0.9 m. Gångjärnets sida är okänd, så slagytan räknas som en cirkel med radien 1.35 m kring dörrens mitt.
- Kör om `analys` när klockans riktiga mått finns, sätt `bounds_antagna` till false, kör `gen_prototyp_a.py` och sedan en kontrollbild.
- Klockans mått från småobjekt-tråden, uppmätta i Blender (preliminära, `bounds_antagna` är fortfarande true):
  - Mått: 0.490 x 0.258 x 2.107 m, z -0.200..+0.058. Origo mitt under klockan på golvet, framsidan mot +Z. Kräver 2.15 m fri höjd.
  - Prefaben ärver ingen Hierarchy. `add_moraklocka` lägger den på instansen (stabil GUID, nyckel `hier:mora:<möbelfil>`).
  - Tre färger i `prefabs` (blagra, gravit, rod). Huset väljer färg i `farg`: trähuset blagra, bondgården rod.
  - Båda platserna går fortfarande igenom och behålls. Nya origon: trähuset (-4.25, 1.16, -2.65) och bondgården (-0.75, 0.28, -8.24), yaw 0, alltså 0.21 m från väggytan.
- Klockan importerad (småobjekt-tråden). GUID:erna är kontrollerade mot .et.meta. Måtten ur den byggda `SO_Moraklocka.xob` (HEAD) stämmer med Blender-måtten, så `bounds_antagna` är false. Färg: trähuset Bla, bondgården Gra (villan får Rod i sin egen tråd). Baskedjan (`DestructibleMultiPhase_Props_Base`) har ingen Hierarchy, så den läggs på instansen.
- En provkörning av `gen_prototyp_a.py` med skrivningen omledd till `.tmp\mora\dry` ändrar bara de två möbelfilerna (+9 rader var, klockan). Den skrivs in i modden först i den egna Workbench-turen.
- Inskriven i den egna Workbench-turen 16:08: inläsningskontrollen gav 9/9 OK, med båda klockprefaberna. Stillbilder 16:20–16:24 i `.tmp\proto_mora\shots`. Båda klockorna står på golvet, rakt mot väggen, med framsidan mot rummet och utan krock. I bondgården kommer älgskallens horn nära klockans krona. Rivningen prövas i den samlade speltestningen (`speltest\proto.txt`).
- Lärdom: `.tmp\gm2` och `.tmp\mora` delas med moraklock-tråden, och dess shots.txt skrev över min mitt i en tur. `run_gm_test2.py` tar nu mappnamnet ur `SO_TMP`. Använd en egen mapp per körning.

### Prestandatest (2026-12-22, inför 1.0.1)

- `tools\prestanda\tyngd.py <prefab>`: delar, trianglar och ljus genom hela prefaben, utan Workbench. Trianglarna läses ur `.xob` (`xob.py`, formatet beskrivs där).
- `tools\prestanda\prestanda.py plan|kor|rapport`: 84 föremål per by på Arlands flygfält, utsatta av skript i spelläget. Mäter med `System.GetProfileData()` (bild, rita, GPU, simulering), entiteter i lådan och processens minne. Testvärlden finns bara i spelläget och sparas aldrig.
- Räknat på papper: vår by 11 935 delar mot 13 283, 17,0 mot 19,2 miljoner trianglar nära, 499 000 mot 433 000 långt bort, 69 mot 6 ljuskällor. Våra egna modeller har svag sista LOD (lamellhuset 4 752 trianglar mot 5 352 nära), så avståndet troddes vara den svaga punkten (inte provat, se nedan).

### Villornas ytterdörrar satt fel (2026-12-22, finns i 1.0.0)

- RÄTTAT och provat 18:49: alla tre villorna godkända, 12 av 12 gångvägar fria, gångjärnet i karmens kant.
- Omtestet 18:07: garaget fritt i alla tre villorna, men ytterdörrarnas blad har gångjärnet mitt i karmen (bladets origo = karmens mitt, 0,65 m fel) och blir stående mitt i dörrhålet. Syns i `.tmp\speltest\shots\SO_Villa60_TegelRod__hall.png`.
- Orsak: `SO_DoorSet_*_Ut.et` (gen_villa.py, `DOORS`) skriver över bladet utan `Hierarchy "{7642683606C70747}" { PivotID ... }`. Samma fel som i hallarna, se raden om ärvt dörrblad ovan.
- Speltestets linjer genom ytterdörrarna var alltså RÄTT. `CanCharacterPass(0.6)` svarar ändå true, så lita på svepet, inte på den. Inga andra hus använder `_Ut`-dörrarna.
- Resultat 19:34 i `prestanda\rapport.md`: vår by kostar i snitt 1,6 ms per bild ute, spelets 0,8 (82 mot 85 bilder/s i Workbench). Inne lika. `GPUTimeMs` är alltid 0 i Workbench.
- Husen lämnar kvar saker som inte är deras barn när de tas bort med `DeleteEntityAndChildren` (cirka 8 000 entiteter efter spelets by, 6 200 efter vår). Skriptet måste städa mot en lista från före utsättningen (`Stada`), annars blir varje senare mätning tyngre.

## Provkarta från kartgeneratorn (2026-12-22)

- `ProvstadObjekt` (generatorns PR 767+768) importerad med importör v0.12.0 utan ändring: alla 80 prefabs på plats, inga fel om vår mod i loggarna. Underlag och skript: `.tmp\provkarta767\` (`leverans\provkarta_resultat.md`).
- Att rätta i generatorn: plan yta under `SO_Bensinstation_Mackapar` är cirka 13 x 21 m men prefaben 28,2 x 31,7 m; macken i delar saknar asfalt under taket; busskurerna behöver plan mark (0,15 till 0,26 m över golvet mot vägen).
- Objekt för objekt 21:52, `prestanda\ensamma.md` (nio av varje): dyrast av våra är båthuset 1,41 ms (oförklarat, mät om), skolan 1,35 (spelets 0,60), fabriken 1,01 (0,99), bensinstationen 0,87 (0,62) och radhusen 0,86 (0,32). Orsaken är inte fastställd: de här kostnaderna förklarar inte hela byskillnaden, och avstånd (LOD) är inte provat, se filens punkter. Villor och trähus kostar som spelets. Städningen fungerar: 21 456 entiteter före, 21 460 efter.
- Omprov med ProvstadObjekt2 (PR 771), 22:21: mackarna och busskurerna är rättade och bekräftade, kvar är en staketstump där radhusraderna möts. Uppmätt: garageporten på SO_Villa60 sitter 4,43 till 8,51 m till höger om origo sett framifrån (alla tre varianterna), ytterdörren 3,2 till 4,8 m till vänster. Underlag i `.tmp\provkarta771\leverans\`.

## Systembolaget, Alko och fyra polishus (2026-12-25)

- `Prefabs/Structures/Services/Nordic/`: `SO_Systembolaget_01`, `SO_Alko_01`, `SO_Polishus_SE|NO|DK|FI`, ruiner i `Dst/`, 67 egna inredningsobjekt i `Inredning/`. 18 A1-affischer ligger bland de andra (`SO_Affisch_*`). Butikerna 18 x 12 m, polishusen 22 x 13 m. Framsidan är -Z, golvet 0,16 m, norska, finska och Alko-huset är spegelvända.
- Verktyg i `tools\sexhus\`: `data.py` (mått, öppningar, möblering), `modell.py` (Blender), `grafik.py` (skyltar), `affischer.py`, `gen.py` (kontroller, `--mat` före importen, `--prefab` efter), `run_sexhus.py` (hela Workbench-turen under ett lås, könamn nordic-sexhus). Kör `gen.py` utan växel efter varje ändring i `data.py`: krockar, dörrsvep, 90 cm gångväg till varje rum och tavlor på hel vägg.
- Första importen gick utan fel eftersom alla material och kopplingar skrevs före den. 79 modeller och 25 texturer på 2 minuter.
- Speltest 11:23 (GM-läge, egen testvärld `SO_Test_Sexhus`): alla sex godkända, 60 dörrar, 80 gångvägar, bara ruinen kvar efter rivning. `DoorSet_PrisonCell_L_EXT_B` med yaw 0 i innerväggen går upp in i cellen.
- Vanilla `WallMap_01` är en tom vit duk, ingen karta. `Rack_01_Long` har hyllplan på 0,385, 0,88 och 1,38 m.
- Varumärken: ägaren har tillstånd för Systembolaget, Alko och polisens märken (2026-12-25). Publicerat i 1.0.4. Svenska polisens vapen är CC BY-SA 2.5 och ska anges: "Koyos, efter Lokal_Profils Polisen vapen.svg" (Wikimedia Commons), beskuret och nedskalat. Uppgiften ska med i Workshop-texten om husen publiceras.
- Affischbilderna `.tmp\sexhus\ai\` är gjorda med PixelDojo (12 krediter).
- Andra turen 2026-12-25 11:35 med mer inredning: alla sex godkända igen. Game Master-fliken "Scandi objects": 276 objekt, provet 93 av 93. Miniatyrer som skyms av gräs tas om med `GM_BARA=<namn,...>`, eller med ett prefabnamn per rad i `.tmp\gmmeny\ta_om.txt`.
- De sex husen, deras 67 inredningsobjekt och 18 affischer står sedan 2026-12-26 även i `SO_Test_Utstallning`, på banans västra del (s -190 till -25), lagda av `nyheter()` i `utstallning.py`. Gatans kvarter i övrigt är oförändrade.

## Lås på cellerna i polishusen (2026-12-26)

- Spelet har inget lås på husdörrar och ingen dyrkning. `SCR_BaseLockComponent` gäller bara fordonssäten. Låset är därför vårt: `Scripts/Game/SkandinaviskaObjekt/SO_CellLock.c`, på dörrbladet i `Doors/SO_DoorSet_Cell.et` (ärver spelets `DoorSet_PrisonCell_L_EXT_B`). Alla åtta celler i `SO_Polishus_SE|NO|DK|FI` använder den. Inga av spelets prefabs skrivs över, men `SCR_DoorUserAction` är moddad (`modded class`) och svarar som vanligt för dörrar utan låset.
- Så fungerar det: "Lock cell" och "Unlock cell" från korridoren (1 s, dörren måste vara stängd). "Pick the lock" inifrån (håll in 20 s, inget verktyg krävs). Cellerna är olåsta från början. `m_bStartLocked` på komponenten låser dem från start, för den som bygger en karta.
- Cellen är dörrkarmens +Z. En dörr åt andra hållet får `m_bCellOnMinusZ`. `tools/celler/las.py`, `blad(gid, minus_z, indrag)`, skriver bladet och används av både `sexhus/gen.py` och `polis_reskin/gen.py`.
- Bladets `RplComponent` har `RuntimeOnly 0` (spelets dörrblad har 1), annars synkas inte låset i hus som ligger i kartan.
- Kör: `python tools\celler\run_celler.py install,check,celltest,speltest,mp` (könamn nordic-celler). `celltest` provar varje cell i spelläget, `mp` startar två spel på datorn (server och klient) med en liten provmodd. Provskriptet ligger aldrig i modden.
- Resultat: celltest 125 av 125. Speltest godkänt för alla fyra husen. Flerspelarprov 10:50 med server och klient: låset syns rätt på klienten både för dörrar i kartan och för ett hus som sätts ut under spelet, även för den som ansluter efter låsningen. Klienten höll in "Pick the lock" i 20 s och låset gick upp på båda sidor (provat på en dörr i kartan).
- Begränsningar: AI kan inte öppna en låst cell och låser inte in någon. Dörren öppnas inåt, så den som dyrkat upp får ta ett steg bakåt, som i spelets egna celler.
- Fälla: `sexhus/gen.py --prefab` skriver butikernas och polisens skyltmaterial odämpade. Kör `tools/ljus/dampa.py` efteråt (`run_celler.py install` gör det).
- Fälla: en dörrsats som barn i en prefab måste ha `coords`, även `0 0 0`. Annars ärvs gamla koordinater ur spelets prefab, och dörren hamnar flera hundra meter bort utan fel i loggen.

## Spelets polisstation omklädd till svensk (2026-12-26)

- `SO_Polishus_SE_Villa` ärver spelets enda polisstation, `Villa_E_2I01_Police_Base`. Planlösning, cell, galler och cellmöbler är spelets. Nytt: tio material (`Assets/Structures/Services/Nordic/PolisVilla/Data`), egen möbelprefab (16 möbler bort, 14 nya), väggskylt, flaggskylt, skyltstolpe, flagga (sedan 2026-12-28 den rörliga flaggstången, issue #10) och egen ruin i samma puts.
- Verktyg: `tools\polis_reskin\` (`gen.py --torr` kontrollerar på en sekund utan Workbench, `run.py` kör turen, könamn nordic-polisreskin). Testvärld `SO_Test_PolisVilla`: spelets hus och vårt sida vid sida.
- Celldörren har vårt lås. Här ligger cellen på karmens -Z (`minus_z=True`), tvärtom mot de egna polishusen. Celltestet utgår från att cellen är +Z och gick därför igenom även när låset satt åt fel håll. Det syntes bara på husets koordinater i loggen och på bilden. `run.py cell` vänder provet och kollar sidan mot husets x-axel.
- Speltest 11:03: 8 av 8 dörrar, 7 av 7 gångvägar, bara ruinen kvar efter rivning. Celltest 24 av 24. Server och klient 11:20 (`run.py mp`): godkänt med spelets polisstation och samma överskrivna celldörr i ett litet provaddon. Klienten såg låsen rätt, även det som låstes innan den anslöt och i ett hus som sattes ut under spelet, dyrkade upp inifrån på 20 s och öppnade dörren.
- Spelets ruin `Villa_E_2I01_Ruin` har själv kvar trappsteg (`Entry_Direct_01`, `Entry_Block_Platform_01_3x12`). `speltest.py` räknar därför delar som ruinprefaben själv placerar ut som ruin.
- `dampa.py` hoppar över `PolisVilla`: materialen ärver spelets och har redan spelets ljushet.

## Dörrar som inte står i vägen (2026-12-26, ägarens önskemål)

- Regel: en helt öppen dörr får inte stå framför en trappa, en annan dörr eller gången. Går det inte ihop vänds dörren.
- Mätt i spelläget i alla 35 husmodeller: `tools\dorrar\dorrar.py [hus,hus]` (könamn nordic-dorrar, modden ändras inte), sedan
  `tools\dorrar\bedom.py [hus]` utan Workbench -> `.tmp\dorrar\resultat.md` och planritningar i `.tmp\dorrar\bild`.
  `bedom.py forslag <hus> <nr,nr>` provar dörren åt andra hållet (B), på andra karmsidan (C) och båda (D). Kör detta för varje nytt hus.
- Vända, i generatorerna: 60-talsvillorna PanelGul/PanelBrun (dörren till garaget stod framför garageporten), Radhus_4 (stora sovrummet i två
  av fyra hem, `SO_Radhus_Innerdorr_H`), Ladugard_01 (fähus-loge, stod framför trappan), Fabrik (avsatsen vid trappan), Skola_Tegel med och utan
  klotter (två bakdörrar utåt, en klassrumsdörr per våning ut i korridoren), Polishus NO och FI (kontor och personalrum, gångjärn på andra sidan).
- Provspelade 2026-12-26: alla ändrade hus godkända (dörrar, gångvägar, rivning). Skolans klassrumsdörr lämnar 1,1 m fritt i korridoren när den är öppen.
- Lämnade med flit: ytterdörrar som slår ut över sin egen farstutrappa eller uteplats (radhusen, båthuset, fabrikens tak). Regeln "entrén utåt" gäller och gången är fri.
  Stationens magasinsport (dörr 10) flaggas för "trappsteg" som är en pall med lådor i hörnet, ingen trappa. Stationens och korvkioskens smala innerdörrar är trånga åt alla håll.
- Vanillas DoorSet slår mot sin lokala +Z. Omvänt tecken på bladets `AngleRange` = andra hållet, samma karmsida. yaw + 180 = andra hållet och andra karmsidan.
  L/R-varianten = andra karmsidan, samma håll. Blad: R_INT_COV_B `55649319921183B4` (-90), L_EXT_COV_B `59C89781C6ED43DE` (+90).
- Barnen i en `$grp` kommer i OMVÄND ordning i spelet (GetChildren) mot filen. Gissa inte sockel ur ordningen utan mät om efteråt.
- `gen_villa`, `gen_radhus`, `gen_ladugard`, `gen_hallar` och `gen_skola` skriver över de dämpade färgerna (`tools\ljus\dampa.py`) i sina `.emat`: kör dampa efteråt eller
  lägg tillbaka materialen. `gen_radhus` väljer dessutom om fotona i möbelfilerna när fler foton finns.

## Fabriken kastade ut klienter (2026-12-26)

- Fel hos ägaren på Garphyttan: när `SO_Fabrik` sattes ut i Game Master kastades klienten ut. Klientloggen: `RplCreationError: Number of items mismatch.
  expected=2, created=3` på `Door_FactoryHall_E_01_elevator_Left_COV_B.xob`. Serverloggen visar bara att klienten försvinner.
- Felet finns i spelets egen `FactoryHall_E_01`: hissdörrarna nere har `DoorComponent Enabled 1`, samma dörrar uppe `Enabled 0`. Spelets fabrik utsatt under spelet
  ger exakt samma fel. Samma sak när lägena skrivs ut uttryckligt som 1 nere och 0 uppe. Lika läge på alla fyra blad fungerar (både 1 och 0).
- Rättat i `gen_hallar.py` (HISS) och `SO_Fabrik.et`: alla fyra av. På vore fel: uppe öppnar dörren mot ett tomt schakt, 3,6 m ned till korgens tak.
  Följd: hissdörrarna nere, som gick att öppna till korgen, är nu stängda. 21 dörrar går att använda i stället för 23.
- Regel: slå aldrig på eller av `DoorComponent` på bara några av flera likadana dörrar i ett hus. Tester i Workbench, spelläget och på en ensam server visar inte felet.
- Prov: `tools\mpprov\run_mpprov.py` (könamn nordic-fabrik) kör `ArmaReforgerServerDiag.exe` som dedikerad server och spelets Diag som klient, med ett litet provaddon.
  Klient 1 är inne när huset sätts ut, klient 2 ansluter efteråt och har Game Master öppet när ett andra hus sätts ut. Kör det för nya hus som ärver spelets.
- Packad mod provad 22:27: inga fel, klienten ser 21 dörrar som servern. Inte provat: Garphyttan, ägarens server och de 17 moddarna.

## Framsidan mot pilen (2026-12-27, ägarens önskemål)

- Regel: objektets framsida ska vara lokal **+Z**. Pilen vid utplacering i Game Master och Workbench pekar åt objektets +Z (spelets `SCR_PreviewEntityEditorUIComponent.c`,
  kontrollerat på bild med spelets egen `DirIndicator.et`). Nya hus byggs så från början.
- Alla 279 objekt i fliken granskade: 225 rätt, 37 vridna kring samma origo, 16 utan framsida, 1 inte åtgärdad (`SO_Forrad_Falu`, spelets skjul med dörren på gaveln).
  Tabell `objektlista\riktning.md`, mått och dörrar före och efter `objektlista\riktning.json`. Namn, GUID och sökvägar är oförändrade.
- Vridna hus vrids även i redan byggda kartor: nytt yaw = gammalt yaw - `vriden_grader`.
- `tools\riktning\riktning.py` är enda stället med graderna (GRAD). Husens ritningar har kvar sina gamla koordinater. Generatorerna vrider när de skriver:
  `vrid_scen` före FBX-exporten i Blender, `prefab(rel, text)`, `lager(text)` och `speltest(text)` i `gen_*.py`. Ändra alltså i ritningen som förut och tänk på att filen i `mod\` är vriden.
- `run_riktning.py sattin` vred de färdiga filerna en gång. Kör den aldrig igen: det vrider tillbaka. Den har en spärr i `.tmp\riktning\satt_in.klar`.
- Fälla: ett barn utan egen `angles`-rad ärver vinkeln från sin prefabs rot (många av spelets saker har `0 68 0`). Ny rad = ärvd vinkel + vridningen, inte bara vridningen.
- Fälla: dörrar och möbler vars egen prefab också är vriden (kassorna) ska ha förälderns vridning minus sin egen.
- Vedboden (`Shed_03`) är öppen åt alla fyra hållen, bara innehållet är vridet. 60-talsvillorna har entré och garage på båda långsidorna och är inte vridna.
- Fälla: vrid aldrig möbelfilen som grupp (`angles 0 180 0` på barnet i huset). I spelet står saker med egen `Hierarchy` kvar på gamla platsen, trots att räkningen på papper stämmer.
  Möbelfilen vrids därför sak för sak (`riktning.grad` på `*_furniture*`). Hittades av speltestet 2026-12-27: 10 av 23 hus hade stopp i gångvägarna.
- Provat 2026-12-27: speltest på alla 23 hus och byggnader (dörrar, gångvägar, rivning), celltest 125 av 125, öppna dörrar samma anmärkningar som i 1.0.5 fast spegelvända.
  Färgvarianterna delar modell och inredning med huvudvarianten och är inte provspelade var för sig. Kartgeneratorn räknar om vinklarna i versioner efter 3.1.4 (PR 868).
- Fälla: Workshop-sidan mellanlagras i timmar (Cloudflare). Läs den med ett slumpat `?x=...` i adressen, annars ser en ny version ut att saknas.
- Släpp av de vända husen: stegen `publikpack,vandamp` (packar, server och två klienter för sex hus) och sedan `vandaut` (laddar upp det provade paketet).
- Bilder med pilen: `run_riktning.py pilalla` (könamn nordic-riktning) tar alla vridna objekt i en enda Workbench-start.

## Ladugården: gången mellan båsen och logen (2026-12-28, issue #8)
- Skottkärran och fyra hinkar stod i den 1,34 m breda gången vid mellanväggen (ritningens x 1.56 till 2.9). Hinkarna står nu i tomma bås, skottkärran på logen längs trappans räcke.
- Fälla: `reach` i `gen_ladugard.py` godkände den gamla placeringen, för allt gick att nå en annan väg. Pröva varje gång för sig med `extra` som stänger omvägarna.
- Generatorn skriver bara filer som skiljer sig från `mod\`. Vid en liten ändring: kör den mot en annan mapp och kopiera bara möbelfilen, annars skrivs de dämpade färgerna över.
- `ladugardtest.txt` tar radie som sista tal på en W-rad. Kula på 1 m höjd missar hinkar och skottkärror: använd 0.62 och radie 0.45.
- Provat i Workbench 2026-12-28: kula med 0,9 m diameter går fritt genom gången åt båda håll, norra gången, foderbordet, dörren mot logen, trappans fot och förbi skottkärran. Negativ kontroll mot en hink stoppades. Provet mäter bara till 0,56 m från innerdörrens gångjärn: helt öppen står den dörren tvärs över gången (issue #1).

## Korvkioskens inredning och fasad (2026-12-28, issue #3)

- Allt inne i `SO_Korvkiosk_01` och ytterväggarna byggs i Blender av `tools\kioskinrede\` och bakas till InredA/B/C (4096, BCR med strävhet i alfa, NMO med metall i B och AO i A). Etiketter och skärmar ligger i InredGrafik. `inredning.npz` är det färdiga nätet, som `tools\smaobjekt\smaobjekt.py` lägger in i husets modell.
- Ändra: `inredning.py` (former), `material.py` (färger), `grafik.py` (etiketter). Förhandsbild: `baka.py -- .tmp/kioskinrede/ut bygg 4096 <vyer>` (25 s). Sedan `bash tools/kioskinrede/allt.sh` (ca 5 min), `slot.py forbered`, rad i WB-kön, `slot.py kor` (5 min).
- `baka.py ... visa0 4096 <vyer> rosa` visar ytor som syns bakifrån (osynliga i spelet), `ao` räknar in AO-kanalen. `helbild.py` visar hela kiosken utifrån med dörren. `plan.py` letar ytor i samma plan.
- Ägaren 2026-12-28: inga helvita ytor på hyllor, väggar eller utsida. "Fräscht men inte nymålat."
- Fälla: kopior delar originalets textur. Bakas originalet inne i en stapel blir hela stapeln svart i spelet, så `baka.py` gömmer kopiorna under bakningen.
- Fälla: bakat ljust rostfritt speglar himlen och ser vitt ut i spelet. Färgen ligger därför på cirka 0,36.
- Fälla: `gen_smaobjekt.py` skriver odämpade färger och alla prefabs. `slot.py` återställer allt utom kiosken, dess Inred-material och Panel, och kör `dampa.py` efteråt.
- Läge 2026-12-28 11:37: importerad i `mod\` och sedd på 14 bilder i Workbench. Gångvägen (90 cm) och dörrytan är bara kontrollerade i modellen; gång med spelare, dörr och rivning är INTE provade (`speltest\smaobjekt.txt`). Dörrens utsida och ruinens väggar fick fasadens nya färg (`Panel`); ruinen är inte sedd på bild. Inte med i 1.0.8.

## Systembolagets hyllor och varor (2026-12-28, issue #9)

- De 13 `SO_Bolag_*`-modellerna byggs av `tools\bolag\`. Namn, GUID, prefabs, yttermått och riktning är oförändrade. Ordning: `klipp.py`, `atlas.py`, `baka.py -- <mapp> 4096`, `till_tif.py <mapp>`,
  `bygg.py -- <mapp> fbx .tmp/bolag/stage` (eller `bild <ut> <vyer>` för förhandsbild), kopiera .tif till stage, `shots.py`, rad i WB-kön, `run_bolag.py import,bilder` (4 min).
- Varje möbel bakas en gång och delas av modellerna (InredA: hyllor, gondol, broschyrställ. InredB: runda bordet, flak, kassa). Varor, etiketter och skyltar ligger i `SO_Bolag_Varor` (4096, utan NMO).
- Flaskorna är svarvade efter fotots egen kontur. Bara framsidan har fotot, baksidan får etikettens kantfärg, annars syns dubbel text i sidled.
- Bildarken ligger som jpg i `tools\bolag\kalla` (originalen i `.tmp\bolag\ark`, som `klipp.py` läser). Varornas märken är påhittade. Systembolagets eget märke finns på skyltarna i `SO_Bolag_Varor`.
- Fälla: `tools\sexhus\gen.py --mat` hämtar FBX från `.tmp\sexhus\in`. De nya ligger där. Kör inte `gen.py --prefab`: den skriver över möbelfilen. `modell.py delar` bygger de gamla möblerna.
- Fälla: rader i `.xob.meta` för material som inte finns kvar i FBX:en ger dialogen "Deleted materials" och stoppar importen. `run_bolag.py` tar bort dem först.
- Läge: importerad och sedd på 13 bilder i World Editor. Gång med spelare är inte provad efter bytet. Miniatyrerna i Game Master visar de gamla möblerna. Alko har kvar den gamla stilen. Inte med i 1.0.8.

## Dörrar som öppnade fel (2026-12-28, issue #1)

- Ägarens regel: svängdörrar öppnar 90 grader, ytterdörrar utåt, och en öppen dörr får inte stå i vägen.
- **Orsak:** när ett hus sätts ut under spelet (Game Master, skript) får klienten dörrbladet som direkt barn till huset i stället för till karmen. Bladets vinkel i huset
  (90 eller 180 grader) bakas in, men dörren vrids från noll. Då slår den åt fel håll eller 180 grader. Den som ansluter sent får dessutom öppningen två gånger.
  Spelets eget `Warehouse_01` gör likadant. Hus som ligger i kartan är rätt på båda sidor. Syns aldrig i Workbench, bara med server och klient.
- **Rättning:** `Scripts/Game/SkandinaviskaObjekt/SO_DoorFix.c`. Klienten sätter tillbaka bladet på karmens fäste, eller på husets eget fäste när karm saknas. Bara i våra hus (`/SO_`, `/E_SO_`).
- Fälla: `AddChild` med `AUTO_TRANSFORM` och därefter `SetLocalTransform`. Med `NONE` eller `RECALC_LOCAL_TRANSFORM` hoppar bladet till världens origo när dörren rör sig.
- Fälla: `Animation.GetBoneIndex` är en kontrollsumma och kan vara negativ. Kolla inte `< 0`.
- **Regel: aldrig olika `AngleRange` på samma bladprefab i ett hus.** Klienten ger alla blad av samma prefab samma värde. Den avvikande dörren får eget blad i egen dörrsats
  (`Prefabs/Structures/Houses/Nordic/Doors/SO_Innerdorr_*_Ut.et`, texten i `tools\dorrar\utat.py`) eller vrids ett halvt varv i karmen. Jämför regeln om `Enabled` på hissdörrarna.
- Fälla: skriv inte `AutoTransform 0` på en dörrsats i ett ärvt hus, den hamnar i världens origo.
- Undantag från "ytterdörrar utåt": båthuset och röda trähuset slår inåt, eftersom trappan börjar vid tröskeln. Fabrikens båda toalettdörrar är vridna ett halvt varv (ärende 53).
  Står A_07 och tvättrummets dörr öppna samtidigt är det 0,7 m emellan. Takdörren slår utåt utan vridning: vriden gick bladet genom räcket innanför. Mät alltid med alla dörrar öppna på en gång.
- Anmärkningar i `bedom.py` som är falska: "TRAPPA" på ladugården (säckpall) och radhusen (låga saker vid dörren), "slår i" i skolans källare (väggnisch), "TRÅNGT" på stationen och korvkiosken (smal öppning).
- Prov: `tools\dorrar\dorrmp.py fix mod bara=<hus,hus> <mapp med packad mod>` (könamn nordic-dorrfix): server, två klienter, sen anslutning, öppningshåll för varje dörr och radering.
  Kör det för varje nytt hus med dörrar.

## Polishusens flagga rör sig (2026-12-28, issue #10)

- Den stillastående flaggan `SO_Polis_Flagga_SE` fanns på tre ställen: `SO_Polishus_SE` (möbelprefaben), `SO_Polishus_SE_Villa` och som eget objekt i Game Master. Alla använder nu `SO_Flaggstang_Flagga`.
- `SO_Polis_Flagga_SE` har kvar sökväg, GUID och namn men ärver flaggstången, så att kartor som använder den fungerar. Modellen `SO_Polis_Flagga_SE.xob` används inte längre.
- Stången är 10,2 m och duken 3 m lång på 7,6 till 9,4 m höjd. Duken vrider sig med vinden, så stången ska stå fritt åt alla håll. I villan flyttades den därför från `-5.4 0 5.7` till `-7.6 0 9.4`, annars går den genom skärmtaket.
- Prov 2026-12-28: `tools\flagga\flagga.py slot` (könamn nordic-flagga, 9 min, startar spelet). Workbench: duken rör sig i fyra vindriktningar, alla dörrar och gångvägar fria, stång och duk borta efter rivning och radering. Minsta avstånd mellan duk och hus i alla uppmätta lägen: villan 1,7 m, polishuset 2,1 m.
  Server och två klienter: 100 jämförelser, högst 0,04 m skillnad, även efter vridning och för den som ansluter sent. Provet gjordes med husen som kopior i ett litet provaddon ovanpå 1.0.8.
- Bytet ligger i `mod\` men inte i 1.0.8.

## Tavlor, affischer och klotter (2026-12-28, issue #5)

- Alla väggsaker i 25 hus är mätta med strålar och fotograferade i Workbench spelläge. 67 saker fick nytt läge: bakom skåp, rör eller pelare, inne i väggen, eller klippta av sockel och möbler. Efterkontroll på bild för alla utom Zydurs text i skolan, som därefter bara höjdes 12 cm på samma vägg.
- **Listan `tools\vaggsaker\rattat.json` gäller före ritningarna.** Generatorerna anropar `ratta.satt(rel, text)` sist. Flyttar en ritning saken gäller ritningen, och det skrivs ut. Valen med skäl står i `flytt.py`.
  Kör `plats.py gor` bara mot en mod där sakerna står kvar på sina gamla lägen, annars hittas de inte.
- **Fälla: väggens kollision är inte väggen som syns.** I skolans korridorer ligger ytan 1 till 4 cm framför kollisionen, på fabrikens innervägg vid x = -0,5 ännu längre. En text som mäter rätt mot strålen kan alltså vara osynlig. Bilden avgör, inte strålen.
- Ramarna `SO_Tavla_Big_*` i stående format har origo i framkanten, övriga i bakkanten.
- Nummer i mätningen är inte samma mellan körningar för saker med samma prefab. Jämför läget.
- Efter ombyggd inredning: `python tools\vaggsaker\papper.py <hus>` (utan Workbench), sedan `vagg.py mat <omgång> <hus:alla> --farsk` (könamn nordic-tavlor) och `bedom.py <omgång>`.
- Kvar som i vanilla: två speglar i skolan och tre anslag i fabriken hamnar bakom en öppen dörr, en väggkarta i fabriken står bakom skåp.

## Fontän och Lommannen, prov av miljöobjekten (2026-12-28, issue #12)

- Byggs av `tools\miljo\` (könamn nordic-miljo): `fontan.py` (fontän, vatten, löv), `lommannen.py` med `lom_pose.py` och `lom_huvud.py` (skulpturen), `lom_spel.py nat|baka_brons|baka_berg|export` (spelmodell och bakade kartor),
  `lom_tex.py`, `gen_miljo.py in` (alla modfiler i `.tmp\miljo\in`), `run_miljo.py torr` och `slot import,spel,nat` (prov i eget litet addon), `in_i_mod.py slot` (in i `mod\` och Game Master-listan).
- **Ojämn mark:** prefaberna ligger under `Prefabs\Structures` och står därför alltid lodrätt i Game Master (0,02 grader på 0 till 22 graders lutning). Saker under `Prefabs\Props\Nordic` lutar med marken: flaggstången lutade 15,5 grader.
  Grunden går 1,1 m under marken för fontänen och Lommannen på sten, och 1,5 m för Lommannen på låg sten. Lovad gräns: 15 graders lutning.
- **Gräs:** `ClutterOccluder 1` och `ClutterOccluderClipPlane 1` på modellen, annars växer gräset upp genom bassängen.
- **Fälla: vända ytor.** `yta()` i `fontan.py` hade fel tecken, så gjutjärnet syntes bara inifrån. Blender visar det inte. Kör `baksidor.py` på varje ny modell: täta delar ska ge 0.
- **Fälla i Blender:** en hämtad attributpekare dör när nästa attribut läggs till. Skriv värdena direkt efter `attributes.new`.
- Vatten: egen modell för ytan och strålarna, och partiklarna `SO_Fontan.ptc` (cirka 155 levande, loopar, syns på nära håll). Partikeln är ett eget barn, `ParticleEffectEntity`, med `UseFrameEvent 1`.
- Ljud: eget barn av `SoundSource_Base` med `Filenames` till `Sounds\Nordic\SO_Fontan.acp`. Det startar av sig självt. Mätt med `niva.ps1` (Workbenchs egen ljudnivå): 0,085 intill fontänen, 0,008 vid den avstängda, tyst efter rivning.
  `StaticSoundComponent` syns inte med `FindComponent` i spelet, mät nivån i stället.
- Lommannen är ett eget verk. Inga bilder av andras statyer har använts, och namnet på en annan konstnärs staty får inte användas i modden.
- Snön är grå i kartan (0,28), annars blir den kritvit i solen.

### Vind i växter (mätt i Workbench 2026-12-28, issue #12)

- **Det fungerar på en vanlig prefab** med `MeshObject`, även när den ställs ut i Game Master. Vinden sitter i materialet: klassen `MatPBRTreeCrown`, samma som spelets gräs, buskar och träd. Inget skript och ingen animation behövs.
- **Två rörelser.** (1) Hela växten böjer sig efter höjden över modellens origo, så roten står still. (2) Kortet fladdrar lokalt efter `WindLocalBranchLength` gånger vertexfärgens **röda** kanal (0 = fast, 1 = rör sig mest). Utan vertexfärg fladdrar inget.
- **`WindStiffness` styr båda.** 0 stänger av all rörelse, även fladdret. Högre värde ger mer böjning. 0,73 (spelets klöver) lägger en växt som står 0,9 m över origo platt i 5 m/s.
- Våra värden finns i `STYV` i `tools\miljo\mil_mat.py`: växter i marken 0,12 / 0,02 (rör sig lika mycket som gräset bredvid), löv högt upp på midsommarstången 0,005 / 0,12. Urnornas växter har samma som marken, för de är en egen modell med origo i jorden (barn på y 0,8).
- **Upphöjda växter:** lägg dem som egen modell med origo vid jorden. Annars flyttar sig allt i sidled bort från urnan, eftersom böjningen växer med höjden. Går det inte (löv längs en stång): låg `WindStiffness`.
- **Blommor av flera kort dras isär av vinden** om korten har olika normal, vikt eller fas. Ge hela blomman samma: `styv_blomma()` i `tools\miljo\vaxter.py`.
- **`MatPBRMulti` multiplicerar färgen med vertexfärgen.** Svart vertexfärg på stenar i samma modell som växter gav svarta stenar i spelet. Ytor som inte är växter ska ha vitt.
- Gör egna modeller: färglager i Blender med rött = vikt (0 vid fästet, 1 i toppen) och lite olika värden i grönt och blått per planta, så att grannarna inte går i takt. FBX gör om färgen från sRGB: `lin()` i `tools\miljo\vaxtbas.py` räknar emot. Alla LOD ska ha samma vikt på samma höjd.
- Prova med `TimeAndWeatherManagerEntity.SetWindSpeedOverride(true, m/s)`, se `vindprov.py` och `vind_modell.py`.
- Fälla: Workbench kan ge en helt ny textur ett eget GUID i `.edds.meta` vid första bygget, och då säger loggen "Wrong GUID". Jämför namnet i `.edds.meta` med det som materialet använder och rätta metafilen.

### Läget i etapp 1 (2026-12-29, issue #12)

- **Provat i Workbench 09:58-10:17 (`run_miljo.py slot import,spel,spelpark,nat`), allt godkänt:** alla objekt på 0, 8 och 15 grader, gärdesgård och rabatter i rad, kollision, lyktor dag och natt, grind, flaggstång, rivning, server med två klienter. Växter, penséer i urnor och stenar har rätt färg.
- **Rättat efter provet:** midsommarstångens blommor drogs isär i vinden (se ovan).
- `ClutterOccluder 1` håller gräset borta ur rabatter och fontäner när jorden är vänd uppåt. En enstaka tuva kan ändå komma upp nära bassängens kant (gjutjärnsfontänen, f0 i provet).
- **Gärdesgårdens ändar (ägaren 2026-12-29):** slanorna är sågade lodrätt med ändträ (`kapa()` och `gard_ande()` i `park.py`, texturen `snitt_tex.py`). `Ande_V` är sågad i +x (vänster framifrån), `Ande_H` i -x, `Kort` i båda. Vid grinden: `Ande_H` på +2,4 och `Ande_V` på -2,4. I slänt lutar biten och snittet med marken.
- **Ärenden:** #12 planen, #15 etapp 1, #16 etapp 2, #17 etapp 3, #18 grästuvan i gjutjärnsfontänen.
- **Finputs (2026-12-29, #15), gren `miljoobjekt-etapp1-finputs`:** stången har en täckt fläck i blommans färg bakom varje blomma (`flack()` i `vaxter.py`), eftersom genomskinliga kronblad tunnas ut på håll. Fläckarna är större i nivå 2 och 3. Älgen har kluvna klövar och matt brons (egen gren i `kanaler()` i `lom_spel.py`, Lommannen är orörd). Gjutjärn, soffa och rabattjord i `mil_mat.py`, dalahästens flagor i `dala_tex.py` (`FLAG`). Slot: `in_i_mod.py bada slot,puts`.
  - Provat i Workbench 2026-12-29 13:38-13:45, i eget addon och ur `mod\`: plan mark och 15 graders slänt. Klövar, brons, soffa, lyktor, pollare, kedja och jord är bra.
  - Grästuvan (#18) är borta på samma plats där den syntes förut, och i 8 graders slänt. Lösningen är en dold kjol under marken utanför muren (`fontan.py`).
  - Stången: blommorna syns tydligt på 30 m. På 15 m syns de i kransarna men svagt på stammen. Över 60 m finns ingen fri bild, sikten skyms på alla provade håll.
  - `Blom` och `Blom3` blev ljusare (0.20 till 0.33-0.35). `dampa.py` läser texturen ur `mod\`, och vid första installationen fanns den inte där, så reservvärdet användes. Kör `dampa` en gång till när nya texturer har kommit in i `mod\`.
  - Tolv lösa `SO_G*/S*/T*/Lag.emat.meta` ligger kvar i `mod\` på datorn (inte på GitHub): `installera()` kopierade tillbaka dem från provaddonet. De är borta ur provaddonet nu. Ta bort dem ur `mod\` i nästa köslot. Borttagna 2026-12-30.
- **LOD:** midsommarstången 45 000 / 27 000 / 12 000 / 1 900 trianglar.
- **Kön:** `vanta_tur()` skriver raden i `queue.txt` och godtar bara ett GO som är nyare än raden. Lägg ingen rad för hand.
- **In i `mod\`:** `in_i_mod.py bada bilder`, sedan `in_i_mod.py bada slot[,nat]` (hela etappen i en köplats). Efteråt `gen_objektlista.py`.
- **Kontroller:** `baksidor.py` på alla modeller efter varje ombyggnad (spelet ritar bara framsidor). Blender-bilderna behöver `transparent_max_bounces = 96`.

## Förskolan Älgkalven (ärende 13)

Källorna ligger i `tools\forskola\`, spelfilerna i `mod\` sedan 2026-12-29. Inte på Workshop. Huset är spelets `Barracks_USSR_01_military_base`, omklätt med egna barn (panel, entré, altan, rum, fönster). Gren `forskola-algkalven`, PR 23, egen worktree `.tmp\github\fsk-pr`. Rader i delade filer: `gm_objekt.py`, `run_gm.py`, `dampa.py`, `katalog.py`.

**Kör:** `gen.py` skriver allt till provaddonet, `koll.py` och `vagg.py` kontrollerar utan Workbench, `run_forskola.py slot <steg>` provar, `in_i_mod.py slot,nat` lägger in i `mod\` och provar därifrån. Egen rad i Workbench-kön först.

**Färdiga varianter i Game Master**
- `E_SO_Forskola_01_Gard` (hus och gård) och `E_SO_Forskolegard_01` (bara gården) för plan mark.
- **Inget görs särskilt för backe** (ägaren 2026-12-30, #45). De två höjda husen `E_SO_Forskola_01_Backe` och `E_SO_Forskola_01_Gard_Backe` och de dolda trapporna `SO_Fsk_Trappa_Fram` och `_Bak` (46 steg, syntes bara i backe) är borttagna efter 1.0.11. Bygg inga nya sådana varianter, varken för förskolan eller andra objekt.
- **Provat i Workbench 2026-12-30 ur grenen (#45):** fliken 379 rader och inga backehus, 14 dörrblad öppnas, alla gångsträckor och båda ramperna fria, samma mätvärden som 12-29, förhandsvisningens 319 modeller ligger exakt som i huset. `gen.py` hoppar över gamla `SO_Fsk_Trappa_*.fbx` i `.tmp\forskola\fbx`, annars kom trapporna tillbaka.
- Huset står alltid lodrätt. Med baksidan uppför hamnar bakdörren under mark redan vid några graders lutning.

**Provat i Workbench 2026-12-29**
- 14 dörrblad och grinden öppnas helt, 26 gångsträckor fria, rivningen lämnar bara spelets rasmassor, panelen flimrar inte på håll.
- Gården i 8 grader åt båda hållen: gräset täcker hela gården, varje lekredskap följer marken, gården följer marken efter flytt i Game Master.
- Lampor: jämnt ljus vid nio klockslag från 6 till 23, mätt i Lingonet och korridoren. Inget synligt läckage genom tak och väggar på natten.
- Bildfrekvens före lampornas skuggor: tomt fält 104-109, 200 m 81, gården 75, framsidan 94, rummen 91-99. Med skuggor: korridoren 77, Blåbäret 87, framsidan 89, Lingonet 108. Olika körningar, så ungefärligt. `SetCastShadow(false)` under körning hade ingen effekt, därför finns ingen ren jämförelse.
- Dedikerad server och två klienter, laddat ur `mod\` (kl. 15:34): huset, gårdens 81 delar och 15 dörrar och grindar ligger lika hos alla. Klient 2 anslöt sent, och huset och de lösa sakerna revs medan lamporna lyste. Inga lampor blev kvar, inget avbrott, inga skriptfel. Servern kör inte lampskriptet. Två tidigare körningar föll på provet självt, se Lärdomar.

**Inte provat:** flytt av huset på en server med flera spelare.

**Vikt** (`vikt.py`): huset 365 delar och cirka 1 002 000 trianglar nära, 33 000 på sista LOD, 21 lampor. Hus och gård 520 delar, 1 227 000 nära, 56 000 på sista LOD. Skolan som jämförelse: 1 711 delar, 2 240 000 nära.

**Slitage:** ägaren har godkänt leksakernas slitage ("Ja, slitaget ser ok ut"). Ändra det inte. Materialet `SO_Fsk_lek` (8 x 8 rutor à 30 cm, ritas av `tex.py lek`) har trä, plåt, plast och tyg i flera slitnivåer. `slitet()` och `@sliten` i `form.py` väljer nivå per yta.

**Arbetsmappar:** ägaren valde 2026-12-29 att behålla `.tmp\forskola` (3,6 GB provfiler) tills vidare. Radera, flytta eller döp inte om den. `.tmp\fsk_behall` ligger också kvar som den är.

**Lärdomar**
- **Lätt slitage på möbler, vitvaror, papper och skyltar** (2026-12-29): `bruk.py` lägger smuts, repor och nötta kanter på texturerna Bjork, Farg, Tyg och Grafik när `tex.py` körs. `smuts()` i `inne.py` lägger märken på enskilda ytor. Leksakernas material `lek` rörs inte. Dekalen `stank` är färgstänk och hör bara hemma i ateljén, inte på speglar eller serveringsvagn. Starkt solljus bleker slitaget, så det syns tydligast inomhus och på nära håll.
- **Samma filer i både `mod\` och ett provaddon slås ihop av motorn.** Prefabben får dubbla komponenter ("cannot be combined with component") och ställs inte ut. Prova därför ur `mod\` utan egna kopior: `in_i_mod.py slot,racke`.
- **Slitage nr 2** (2026-12-29): atlasen `Slit2` (kalk, tvål, avloppsring, nött lack, damm, lera; `tex.py slit2`) för tvättställ, toalett, stolar och cyklar. Motorn visar dekalerna ungefär hälften så starkt som Blender, så ställ in `STYRKA` efter bilder ur Workbench. Tvättställets underplåt låg 1,5 cm över hons botten och dolde avloppet, rättat. Inomhus syns smuts på ljusa ytor starkare än i sol: granska där. Den uppvikta golvkanten har golvets eller väggens normal, annars blänker lampan som en vit strimma. Speglar är matt grå utan metall (metall blir svart inomhus). Skötrummet har två lampor så att båda båsen är ljusa. Spelets `PlantRoom_02` har grova blad på nära håll: använd `PlantRoom_01`.
- Väggsaker har nollpunkten i mitten, som spelets affischer, och ska lyftas upp på väggen efter utsättning. Barnteckningarna hade den i snöret och försvann helt under marken. Nu centrerade.
- **`DecalEntity` följer inte med när ett objekt flyttas i Game Master** (#32). `SO_GroundDecalsComponent.c` skapar dekalerna på nytt lokalt hos varje spelare. Varje dekal måste vara en egen prefab. Arvet från spelets `Decal_Dirt_Patch_01` har `scale 2.5`, som multipliceras med den nya skalan om prefaben inte själv sätter `scale 1`.
- `DecalEntity.FarPlane` är i meter och skalas inte. Når den inte marken syns varken dekalen eller `ClutterOccluder`.
- `ClutterOccluder 1` på en dekal tar bort kartans gräs, även när prefaben skapas under spel. `TerrainOnly 1` fungerar. På en modell av bara grässtrån gav det ingenting. Prov: `grasprov.py`.
- **`MatPBRTreeCrown` på en stor platta med grässtrån ska ha `WindStiffness 0`.** Redan 0,002 drog ut stråna till meterlånga taggar när plattan lutade. På plan mark syntes inget.
- **En lekplats som ett enda föremål lutar efter marken i sin mitt.** Lägg varje redskap för sig i kompositionen (`LEK` i `gen.py`).
- Lampor: `LV` är tvåpotenser, +1 är dubbelt så starkt, och exponeringen jämnar ut det mesta. Fast styrka blir antingen mörk på dagen eller utfrätt på natten. `SO_LampComponent.c` följer solen (dag 10,4, natt 5,7), var tionde sekund, inte på dedikerad server.
- Lampor utan `CastShadow` lyser genom tak och väggar på natten.
- Ytterdörrarnas insida är en egen materialplats, `Barracks_01_Door_INT`. Utan egen tilldelning visar den spelets kritvita, flagnade färg.
- Detaljer tunnare än en bildpunkt flimrar på håll: lockläkterna är målade i texturen från LOD1.
- `set` är ett typnamn i Enforce och får inte vara variabelnamn.
- Workbench väntar för evigt på en TIF i gråskala. Spara alltid som RGB.
- De första bilderna i en Workbench-start har oladdade texturer. Ta en eller två uppvärmningsbilder först.
- Prov med två klienter på samma dator (8 GB grafikminne): små fönster, `-maxFPS 30`, `-forceupdate`, och servern ger figuren först när klienten ber om den. Annars kan klient 2 bli utan.
- En provrad som säger OK räcker inte: stegen faller nu om något föremål saknas eller om en modell inte importerades.
- `dubbel.py` kontrollerar att ingen teckning hänger två gånger i ett rum.

## Byggregel: varken nytt eller nedgånget (ägaren 2026-12-29, gäller allt vi gör)

- Ägaren ordagrant: "allt vi gör ska inte se nytt ut men inte heller allt för slitet/trasigt/använt om jag inte explicit ber om det."
- I praktiken: lätta skavmärken där händer och skor tar i, lite damm, någon enstaka fläck. Inga kraftigt sotiga eller leriga ytor, inget trasigt, inga bucklor, ingen rost utom en antydan på bultar. Naturliga former och variation är viktigare än mer smuts.

## Arbetsgång: PR och ärende på allt (ägaren 2026-12-29)

- Ägaren ordagrant: "Skapa PRs för allt så att vi ett senare skede enkelt kan mergea och göra en release." och "När du är klar, det ska också finnas issues på allt för spårbarhet".
- Pusha inte till main. Egen gren i egen worktree, bara egna ändringar, ärendets nummer i varje commit. Merga inget utan ägarens ja.

### Miljöobjekt etapp 2: arbetssätt (ärende 16, 2026-12-29)
- **Installerad i `mod\` 2026-12-30 18:21 och provad ur modden** (`stad_prov.py slot in,mod` och `mod2` för torgen, som inte får plats i samma prov). 65 nya registerrader. Fontänens ljud (#50) mätt: 0,096 före flytten, 0,015 på gamla platsen, 0,106 på nya. PR 31, väntar på ägarens ja.

- **Städa efter varje omgång.** Disken Q: tog slut 2026-12-29 och då kunde texturer inte sparas. Ta bort `shots*`, `packad`, `imp`, `kor`, bakade `.npy`, `.blend1` och bildark i `.tmp\miljo` när omgången är provad, och resten när etappen är klar. Behåll `fbx`, `in`, `addons` och `hbm` tills dess.
- En egen worktree är 4,3 GB. Med `git sparse-checkout set --cone` och bara miljömapparna blir den under 1 GB. Ta bort den med `git worktree remove` när grenen är pushad och klar.
- Statyerna byggs i `figur.py` (ställning, tyg, hår). Tyget mäts ut mot kroppen utan armar: masken måste ta med alla fingerleder, annars mäts tyget ut mot händerna. Ett tyg runt utspärrade lår kryper uppåt om det får räkna för länge: stanna när det har lagt sig (Näcken: bild 60) och kontrollera med `TYGSPAR`.
- `stad_prov.py` är hela köplatsen för stadsparken och kyrkogården.
- **Ytor ska se använda ut på hel bild (ägaren 2026-12-29).** Ägaren ordagrant: "De objekten som nu fotograferas har väldigt rena och snygga texturer. Såpå ser inte verkligheten ut." och "Ja, kyrkogården framförallt. Statyer och fontäner är mer ok att dom ser snygga ut".
  Slitaget ska synas på hela objektet på 5 till 15 meter, inte bara på nära håll. Granska varje objekt där innan det visas. Det gäller resten av etapp 2 och etapp 3. Gräns åt andra hållet: inget trasigt, övergivet eller kraftigt rostat, inget kritvitt och ingen enfärgad yta.
- **Väderkarta: `slitage.py`.** Varje grupp modeller fälls ut på en egen karta (UV set 2). `SO_Miljo_<grupp>_MCR` mörknar ytan (smuts, rinnmärken, fukt nertill, olika ton per sten), `_MASK` lägger lager 2 och 3 (lav och mossa på sten, rost på järn, flagor och grönt på trä). De upprepade grundtexturerna är kvar.
  Ordning: bygg modellen, `slitage.py -- <fbx> <mats.json> <grupp>` i Blender, `slitage.py <fbx> <grupp>`, `gen_miljo.py in`. Byggs modellen om måste gruppen fällas ut på nytt.
- **Fälla: `GlobalMCRMap` över 128 lyser.** Ljusare än 128 med `OverlayWhitePower 1` gav självlysande fläckar i spelet. Låt kartan bara gå nedåt, höj `Color_1` i stället (`LJUS`), och sätt `OverlayWhitePower 0`. Kartan verkar i sRGB (räkna med 1/2,2) och ligger även över lager 2 och 3.
- **Gräs i dammen: ytorna var vända nedåt.** Då syns varken botten eller vatten, och `ClutterOccluder` håller inte undan gräset. `yta()` i `fontan.py` vänder normalen efter åt vilket håll ringarna räknas: går de inåt mot mitten ska `sg` vara -1. Blender visar inte felet. Mät normalerna i den färdiga .fbx-filen.
- **`dampa.py` och egna texturer:** verktyget läser texturerna ur `mod\`. Finns texturen inte där räknas den som helt vit, och färgen sänks alldeles för mycket (gravstenarna blev nästan svarta). `SO_Miljo_Grav_*` är därför undantagna. Lager 2 och 3 dämpas också: sätt dem ljusare så att flagor och rost syns.
- **Provaddonet får inte hämta färdiga `.xob` ur `mod\`** för modeller som ska byggas om. Då tror importen att de är klara, och provet visar de gamla modellerna.
- Nyregistrerade texturer ger "Wrong GUID" i första importen. `run_miljo.py` kör om importen en gång.
- **"Wrong GUID" som inte går bort:** importen kan ge en textur ett nytt id i `.edds.meta`. Texturen syns ändå, eftersom sökvägen stämmer. `ratt_id()` i `run_miljo.py` skriver tillbaka vårt id, både före provet och efter importen.
- **Halvstarka masker syns inte i spelet.** Lav, rost och smuts i MASK-texturen måste ha en tydlig gräns, annars försvinner de.
- **Torgklockans visare:** en egen modell med benen `HourHand` och `MinuteHand`, som spelets `Clock_hands.pap` vrider. Två barn i prefaben, det bakre vridet 180 grader. Metafilen måste ha `ExportSkinning 1` och `ExportSceneHierarchy 1`.
- **Varor och väv (`vara_tex.py`):** egen atlas `TorgVara`. Tunn väv delas i trianglar längs samma diagonal på båda sidor, annars sticker insidan ut genom utsidan.
- **Prov med två spelare:** `stad_prov.py slot nat`. Spelare 1 är inne när allt sätts ut, spelare 2 ansluter sent. Servern flyttar, spelare 2 river, och Game Master stängs och öppnas igen.
- **Visare som ska röra sig behöver en kollisionskropp.** `ProcAnimComponent` gör inget på en modell utan kollision ("Provided entity is not valid for procedural animation"). Moraklockan och spelets klockor har en liten kropp plus `RigidBody`. Vår klocka har fått det 2026-12-29, oprovat.
- **Färdiga platser (`torgplats.py`) behöver `m_Flags 1793`.** Utan `ORIENT_CHILDREN` (1024) ligger alla delar i ett plan och svävar eller sjunker på ojämn mark. `tools/gm/run_gm.py` skriver om registret från objektlistan och tappar då platsernas rader: kör `in_i_mod.py` efteråt.
- **`Mesh`-axlar i `yta()`:** stockar i `vatten.py` blev svarta (ut och in) med fel tecken. Titta alltid på en bild före Workbench.
- **Importen startar Workbench på riktigt.** `imp()` vägrar nu utan eget kölås, även i en torrkörning.

#### Läge 2026-12-30 (etapp 2)
- **Provat i Workbench 2026-12-30 (kl 11:29 till 11:46), OK:** torgklockans visare, de tre torgen på plan mark, lite ojämn mark och i by, de 14 nya objekten (kollision och rivning), domarringen. Server med två spelare, den ena sent: ingen utkastad.
- **Provat i Workbench 2026-12-30 (kl 13:33 till 13:52), OK:** Residensstadens torg med och utan sten (77 delar, 16 lyktor: höjd, flytt, rivning del för del, borttagning, gå och köra på stenen) och Svärdsbryterskan i tre utföranden. Bilder per sekund, medel av tre platser, dag/natt: med sten 148/138 mot tom mark 151/145, utan sten 137/127 mot 147/137, spelets by 107/98.
- **Provat i Workbench 2026-12-30 (kl 16:17 till 16:25), OK:** fontänernas ljud vid flytt, lindarnas löv, lyktglaset dag och natt, strålkastarna vid statyn, statyns hår. Server med två spelare, den ena sent: 114 objekt lika hos alla efter utsättning, flytt och rivning, ingen utkastad.
- **Fontänens ljud (ärende 50), löst:** `SO_SoundFollowComponent.c` stoppar ljudet när objektet har flyttats och startar det igen när objektet står stilla. Ljudnivå på gamla och nya platsen: `SO_Fontan_01` .014/.105, `SO_Fontan_02` .012/.094, `SO_Torgfontan` .013/.096, bakgrund cirka .006. Att bara flytta ljudet med `SetSoundTransformation` räcker inte: på ett ljud som går runt gäller det först vid nästa varv.
- **Näckens sten och fiol var vända ut och in (rättat 2026-12-30):** de syntes inte i spelet, och högt gräs dolde felet. `nacken_spel.py` vänder nu delar med negativ volym innan texturen bakas. Alla modeller i `Miljo` är kontrollerade.
- **Fotografera listbilder på hårt underlag i klart väder** (`foto2`, `foto3`): gräs gömmer små objekt och fel vid marken.
- **Listbilder:** `stad_prov.py slot foto`, granska bilderna, sedan `slot in,mod`. Klassen är `TextureEntityPreview` (ärende 48).
- **Ljud som sitter på ett objekt som flyttas (ärende 50):** `StaticSoundComponent` flyttar aldrig ljudet, det låter kvar på gamla platsen. Mätt i Workbench även med den utgivna `SO_Fontan_02`. Variant A: `SO_SoundFollowComponent.c` startar ljudet själv med `AudioSystem.PlayEvent` och flyttar det. `AudioSystem.IsSoundPlayed(handle)` är sant när ljudet har spelat KLART, inte medan det spelar. Variant B: `SO_SoundMoveProv.c` stoppar och startar spelets komponent efter en flytt.
- **Provaddonet slås ihop med modden.** En prefab med samma namn och id som i den utgivna modden får BÅDA versionernas komponenter (barn med samma ID slås ihop). Därför spelades fontänens gamla och nya ljud samtidigt i proven 2026-12-30 före kl 15:01, och de mätningarna gäller inte. Prova ändringar av utgivna objekt under eget namn (`ny1`, `ny2` i `run_miljo.py`).
- **Server med två spelare 2026-12-30 14:51:** 112 objekt, med stora torget och statyn. Ingen kastades ut. Provet sade fel för att vatteneffekten (`.ptc`), som bara finns hos spelarna, räknades som en del. Rättat i `SO_MiljoProv.c`.
- **Löv:** `NTCMap`, `SSSColor 1`, `ThicknessScale .35`, `SpecularMul .12` och `RoughnessScale 1.4` gav gröna blad både på dagen och i lyktljus (`mil_mat.py`). Hög glans eller spelets `SpecularIBL` gav grå och vita blad.
- **Opalglas:** `EmissiveLV 2` ser släckt ut på dagen och tänt på natten. 6 lyser på dagen, 0 blir mörkt på natten. Lyktans ljus tänds ändå bara på natten.
- **`dampa.py` före installationen:** en textur som inte ligger i `mod\` räknas som vit, så färgen sänks för mycket och ändras när texturen väl ligger där. Lind, syren, höstblommor och gatsten har därför färdiga provade färger och är undantagna, som gravstenarna.
- **Bakade texturer med många små bitar:** fyll tomrummet mellan bitarna (`lom_tex.py`), annars blöder svart och blankt in på håll och ytan glittrar.
- **Spelets ljus:** strålkastare lyser nedåt med negativ x-vinkel, `angles 42 0 0` lyser alltså uppåt.
- **Flytta en sammansatt plats i skript:** Game Masters drag är `SCR_RefPreviewEntity.SpawnPreviewFromEditableEntities` och `ApplyReference`: varje del behåller sin höjd över marken (`Dra` i provet). `SetTransformWithChildren(t)` är knappen som ställer allt på marken och behåller gamla höjdskillnader, så den ger fel höjd på ojämn mark.
- **En utställd komposition har inte sina delar som barn i världen.** Delarna blir egna objekt (`SCR_EditorLinkComponent.GetLinkedChildren()`); i provet låg bara parksofforna kvar under roten. Räkna därför modeller på ytan, inte barn, när server och spelare jämförs.
- **Svärdsbryterskan:** `staty_spel.py` med `sv` (låg sten) och `svh` (hög sockel). Figuren och bronstexturen är gemensamma, bara stenen bakas två gånger. Efter `baka_brons`: `text_mask.py ... sv` och `lom_tex.py ... sv`.

- Provat och godkänt i Workbench: parken, kyrkogården, torgets objekt och torget som plats (18 delar). Server med två spelare: 73 objekt, ingen kastades ut.
- Föll, rättat men oprovat: klockans visare stod still, torgets delar följde inte ojämn mark, ljudmätningen vid fontänen skrevs över.
- Oprovat: de 14 objekten i `byn.py` och `vatten.py`, domarringen som plats, och alla dem med två spelare.
- Inget av etapp 2 ligger i den delade mod-mappen. Nästa steg: `stad_prov.py slot klocka,torg,byimport,by`, sedan `nat` med de nya objekten.

- **Inget görs särskilt för sluttning (ägaren 2026-12-30).** Ordagrant: "Sluta att göra prefabs, hus och annat som är speciellt anpassade för att stå i sluttning/backe." och "Ta bort alla sådana som du redan gjort och sluta bygg sådana." Regeln ersätter det gamla kravet på 15 graders lutning. Vanlig grund en bit ner i marken är kvar. Etapp 2 genomsökt samma dag: inga prefabs, modeller, varianter eller katalograder för sluttning fanns. `stad_prov.py` provar nu på plan mark (0), vanlig lite ojämn mark (3 grader, `LetaOjamn` för torget) och i en by (`LetaBy`).
- Torgens delar står rätt på ojämn mark genom `m_Flags 1793` i varje torgprefab. Det behövs ingen egen variant.
- **Tre torg (ägaren 2026-12-30).** Ordagrant: "Torgen, jag vill ha minst tre. Gärna i olika storlekar och med olika pynt." `torgplats.py`: `SO_Torg_Stortorget` (30 x 24 m, 32 delar), `SO_Torg_Torgdagen` (20 x 16 m, 15 delar, det tidigare torget, samma id i provet) och `SO_Torg_Lilla` (12 x 10 m, 8 delar). Ingen egen stenläggning. Skiss: `torgskiss.py`.
- Torgståndet finns med grönt, rött och blått tak och med olika varor (`SO_Torgstand`, `_Rod`, `_Bla`). De två nya har egen väderkarta, gruppen `Torg3`.
- Enforce Script saknar operatorn `%`: "Unknown operator '%'" stoppar kompileringen, och importen slutar då med kod 125.
- **Residensstadens torg (ägaren 2026-12-30).** Ordagrant: "Gör ett torg som är lika stort som stora torget i Karlstad också.", "kan du dessutom kopiera hur det ser ut i verkligheten" och "Husen runt torget tar vi inte nu. Så gör bara torget." `residens.py` har planen, `residens_skiss.py` skissen, `residens_tex.py` stenläggningen.
  - Mätt: torget 128 x 52 m mellan gatorna, 169 x 100 m mellan husen, långsidan i bäring 92 grader. Två trädrader med 8 träd (6,2 m mellan träden, 44,7 m mellan raderna), en rad med 7 vid skolan. 16 lyktor (12 m isär). Fontän 11,9 x 3,4 m, 65 m från statyn. Kiosker 3,9 m breda.
  - Uppskattat från foton, inte mätt: flaggstängernas plats, stenbandens plats och bredd, alla höjder.
  - Källor: OpenStreetMap (ODbL) via api.openstreetmap.org, hämtat 2026-12-30. Foton på Wikimedia Commons, bara att titta på: "Stora torget, Karlstad - 20240709 - 04", "Stora torget, Buss, Värmlandstrafik, Karlstad - 20240709 - 05", "2024-08-31 4688 Tågtrafik i Karlstad", "Tingvallagymnasiet - main building", "Stora torget i Karlstad juni 2011", "Dansmässa Karlstad 2008 överblick". Flygfoto: Esri World Imagery. Kartserverns öppna sida lämnar inte ut rådata.
  - Originalstatyn är nedplockad sedan november 2025 (P4 Värmland, NWT, VF). Vår står på den gamla platsen.
- **Svärdsbryterskan (ägaren 2026-12-30).** Ordagrant: "en ny variant av fredsmonumentet med kvinnan som bryter svärdet som finns på stora torget i karlstad". Originalet är av Ivar Johnsson (död 1970) och skyddat till och med 2040. `svardsbryterskan.py` är därför ett eget verk: annan ställning, andra kläder, annat ansikte, annan sockel och egen text.
- Klart i Blender efter bildgranskningen, oprovat i Workbench: Torgtantens brons, torgståndets varor och våg, cykelkorgen, torgklockan hälften så djup, ådring och årsringar (`langs`, `stock`, `by_tex.py`), vindskyddet, eldstaden, brunnslocket, syrenbersån och långbordet.
- **Blender visar baksidor, spelet gör det inte.** Rendera med Workbench-motorn och `show_backface_culling` för att hitta ytor som är ut och in. Så hittades sillen och handtagen på långbordet. NORMALFEL i byggloggen gäller bara mjuka kantnormaler.
- Musikpaviljongen och vindskyddet har ingen egen inomhuszon, så ärende 41 rör dem inte.

## Katalogen för kartbyggare (PDF, ärende #39)

- `katalog/` har en PDF på svenska och en på engelska. Workshop-beskrivningen länkar till dem på main: byt inte namn eller mapp på filerna.
- **Bygg om katalogen vid varje ny modversion:** `python3 tools/katalog/bygg_katalog.py --version <x.y.z> --datum <åååå-mm-dd>`. Den läser Game Master-registret och stannar om ett objekt saknar text i `tools/katalog/texter.txt`.
- Nya objekt: skriv en rad i `texter.txt`, kör `tools/katalog/rendera.py` för bild 2 och 3 (eller lägg foton i `tools/katalog/bilder/`), och uppdatera `tools/gm/matt.txt`. Bild 1 är Game Master-bilden.
- `tools/gm/matt.txt` har för stora mått på hus med trädfria zoner (villorna 24,6 m djupa i stället för 11,1). Därför går `objektlista/objekt.json` före.

## Sex hustyper: brandstation, stadskärnehus, transformatorstationer, fyrar, verkstäder, jakttorn (ärende #14)

- 16 prefabar, alla är spelets hus omklädda (ärvd prefab, egna material, egna delar utanpå). Rivningen och grunden är spelets. Skripten ligger i `tools/nyahus`, ett paket per hustyp med `spel.py`.
- Kedjan: `gen.py <hus>` skriver prefabar och material och kontrollerar dem, `run_nyahus.py <hus> slot import,ute,meny,hall,mp` provar i ett eget provaddon, `in_i_gren.py <hus> <worktree>` lägger det provade i mod-mappen i en gren.
- Målade band på runda torn: flytta punkterna ut från tornets axel, inte längs varje ytas normal. Annars spricker bandet i skarvarna på 30–60 m.
- Samma dörrprefab med olika underdelar i samma hus: klienterna visar bara den ena. Ge dörrarna samma delar.
- Spelets dörrar har en egen färgplätt för långt håll (`Color_palette_*`, platsen heter `color_pallete`). Byts den inte ut blir dörren grå på 60 m.
- `SO_LampComponent` skriver över ljusets färg när spelet körs. Svaga skyltlampor med egen färg ska vara utan den.
- Ett stort hus ligger kvar i serverns lista en stund efter rivningen. Vänta 40 s innan servern jämförs med klienten.
- Lillbergas ruin har ingen blå sockel: den skulle kräva en egen ruinmodell (#25).

## Rendering: en åt gången på hela datorn (2026-12-30)

- Kör varje rendering och varje bakning på grafikkortet genom `python tools\miljo\rendera.py <kommando ...>`. Ett objekt per omgång, så att andra trådar kommer emellan.
- Låsfil: `.tmp\render.lock` i projektmappen, `namn|process-id|tid`. Skapas odelbart (`O_CREAT|O_EXCL`), tas bort i `finally` och bara om den är vår. Någon annans lås är övergivet bara om dess process inte lever.
- Verktyget väntar också på Blender som kör utan lås. Stoppa aldrig någon annans process.
- Låset har inget med Workbench-kön (`Q:\Claude\wb`) att göra: lägg inga renderingsrader där. Rendera inte medan ett eget prov går i Workbench.
- `tools\miljo\grafik.py` väljer OptiX, stänger av processorn som räkneenhet och tar bort brus på kortet. Mätt i ett tungt prov: kortet oftast 90-100 %, cirka 95 W, 4-5,5 GB, en processortråd av tolv.
- Modellbygget (numpy, voxel-remesh, Python) går på processorn. Gör småsten med grövre nät (`saga_delar.sten(..., fin=.38)`) och återanvänd ett fyrtiotal olika stenar i stället för hundratals: gravljusen gick från 43 till 4 s.

## Miljöobjekt etapp 3 (#17): installerad på grenen 2026-12-31

- Åtta objekt, 23 rader i Game Master (menyn går från 460 till 483). Allt ligger i `mod\` på grenen `miljoobjekt-etapp3`, PR 59. Inte på Workshop.
- `e3_in.py <arbetsträd>` installerar, `e3_kontroll.py` provar hela modden från grenen i menyn, `e3_prov.py slot <steg>` kör proven och `lista` bygger listbilderna.
- Näcken i dammen (`SO_Damm_Nacken`) och statyn med strålkastarna på torget (`SO_Svardsbryterskan_Torg`) lämnade delar kvar i luften när grundfilen (`Prefabs\...\SO_*.et`) ställdes ut och togs bort av ett skript. Det gäller alltså egen karta eller skript. Provat före och efter rättningen (`e3_prov.py kvar`), utan flytt. I Game Master (E_-filerna) togs de bort hela redan före rättningen, även i 1.0.12.

### Läget vid pausen 2026-12-30 (historik)

- **Klart:** alla åtta objekten i Blender, med rättningarna på vårdkasen, glasskiosken, lyktorna utan stolpar och sjöjungfruns sten. Bilderna ligger på bildsidan. Inget av etapp 3 är importerat i Workbench eller ligger i `mod\`.
- **Halvfärdigt:** `tools\miljo\saga_spel.py` gör om `.tmp\miljo\e3\*.blend` till spelmodeller (gles modell, UV, bakning av objektens egna material, tre avståndsnivåer, kollision). Första körningen, `Gravljus`, stannade i `hamta()`: i `vaxlys` skickas `("ljus", "plast")` till `np.char.startswith`, som inte tar en tupel så. Gör två anrop och slå ihop dem med `|`. Ingen modell är gjord än, och resten av skriptet är oprovat.
- **Oprovat:** `glasskiosk.py` har fått `BADE=1` (öppen och stängd lucka i samma fil, `glasskiosk_spel.blend`). Den nya koden är inte körd. Kör om bilden `lucka` och jämför innan den används.
- **Körs så:** `python tools\miljo\rendera.py bash tools/miljo/saga_spel.sh <karta> nat,baka,export`. Kartorna står i `KARTA`. Allt hamnar i `.tmp\miljo\e3spel`.
- **Nästa steg:**
  1. Rätta `vaxlys` och få ett tänt gravljus hela vägen till ett provaddon.
  2. Skriv `saga_tex.py` (.npy till .tif, luckorna fyllda från grannarna) och `gen_e3.py` (bara etapp 3). `gen_miljo.py in` går inte att köra, för texturerna från etapp 1 och 2 är städade.
  3. Skriv ett litet skript som släcker ljuset på avstånd (`LightEntity.SetEnabled`). `LightEntity` har ingen egen avståndsgräns. `run_miljo.bygg()` och `in_i_mod.installera()` tar i dag bara ett skript var.
  4. Gör de andra sju, och prova sedan i Workbench genom kön: 30 tända ljus i samma bild, vårdkasens eld med rök och ljud, lyktorna som vajar.
  5. Server med två spelare (en sen), listbilder, in i modden på grenen, städning.

### Etapp 3: lätt arbete 2026-12-31 (grafikkortet och Workbench lämnade fria till nästa version av modden)

Allt nedan är skrivet men **oprovat i Blender och i spelet**. Ägaren 2026-12-31: "miljöerna alldeles för sterila och rena. Det ska vara fräscht men inte nymålat."

- **Slitage i alla åtta scenerna.** Gemensamma delar i `saga_delar.py`: `drag` (rinnmärken), `stank` (jordstänk), `spillning` (fågel), `skrap` (löv och barr), `gras` (tuvor i fogar), `landa` (släpper löv på ytor). Bilderna från före ändringen ligger i `.tmp\miljo\e3\fore`. Nästa steg är att rendera om och jämföra på 5 till 15 meter.
- **`saga_spel.py`:** felet i `vaxlys` rättat. Nya grupper för löv och flisor. Lyktornas glas får egen UV (`sotuv`, höjden = v) och materialet `SgSotglas`. Grästuvorna byts i exporten mot spelets eget gräs (`vaxtbas.gras`, material `VxGras`, varianten `Mark` i prefaben), så att de vajar.
- **`saga_tex.py`:** .npy till .tif (BCR, NMO, EM), tomrum fyllt från närmaste bildpunkt, och sotglasets texturer. Provad med små påhittade kartor.
- **`skript/SO_LightRangeComponent.c`:** släcker ljuset när kameran är långt bort (40 m). `run_miljo.py` och `in_i_mod.py` tar nu flera skript (`SKRIPTEN`). Inte kompilerat i Workbench.
- **`e3_texter.py`:** namn till Game Masters lista och text till katalogen, 23 objekt. Läggs in i `gm_objekt.py` först i vår kötur.
- **`gen_e3.py`** (`pre`, sedan `in`): material, texturkort, modellkort och 23 prefabs för bara etapp 3, till `.tmp\miljo\in3`. `E3_BARA=Gravljus` tar en karta i taget. Torrprov med tomma modeller: kontrollen OK. Grundprefaben delas med `gen_miljo.py` (`mall()`, `skriv_modeller()`).
- **Tända och släckta ljus** delar modell. Den tända byter till `SgGravljusTand` (EM-karta) och har spelets låga `Lamp_fire_small.ptc` och en ljuskälla utan skugga.
- **Kräftskivelyktan** är två modeller: `Kraftkrok_N` (ögla och kollision, står still) och `Kraftlykta_N` (gungar 0,6 m över marken med `skript/SO_LanternSwayComponent.c`, efter vindens styrka, bara nära kameran). Linans modeller har nu origo på marken.
- **Vårdkasen som brinner:** tre lägereldar runt foten, en större eld i mitten, rök i toppen och lägereldens ljud. Storlekarna är gissade och väljs i Workbench. Ljusstyrkorna likaså.
- **Kvar före provet:** `run_miljo.py` läser `in` och de gamla objektlistorna, så provet för etapp 3 behöver egna (`in3`). `tools\ljus\dampa.py` måste undanta `SO_Miljo_Sg*`, annars räknas de nya texturerna som vita och blir för mörka.

## Rättningar efter testservern (ärende 53, 2026-12-30)

Verktyg i `tools\feedback\`: `matt_alla.py` och `spelfil.py` (läser spelets och våra modeller utan Workbench), `fbx.py` (bild av en FBX, `plan` = ytor i samma plan), `rita.py` (bild av ett helt hus), `lock.py` (lock som korsar sig själva), `ivagen.py` (låga saker som bryter en 90 cm bred gång), `kor.sh` (kör en generator och städar), `run_wb.py` + `prov.py` (import i grenens egen kopia, bilder, krossat glas, skottprov, avståndsprov).

- Småhusen: `ARG="--layer" bash tools/feedback/kor.sh tools/smahus/gen_smahus.py`. Utan `--layer` skrivs lagret om.
- Barnens ID räknas av nyckel eller ordningsnummer. Ta aldrig bort en rad mitt i en möbellista; skriv `add(rum, "-", 0, 0, 0)`.
- Framsidan på stolar och soffor är +Z i spelets modeller; mät med `matt_alla.py` innan en ny modell används.
- Kollisionslager: "Building" tar inga kulor, "BuildingFireView" tar både personer och kulor, glas ska ha "GlassFire".
- Glas som ska gå sönder behöver `m_PhaseModel` i `SCR_DestructionMultiPhaseComponent`, annars försvinner rutan helt eller står kvar.
- Träfibrerna i trämaterialen löper längs U: brädans längd ska ligga på U.
- Spelets garagegolv ligger i plan med marken, så gräs lyser igenom. Våra garage har en egen platta (`smahus\garagegolv.py`), och allt som står på den höjs lika mycket.
- Kundkorgarna är egna (`butik\kundkorg.py`), i ställ vid entrén; spelets korghög flimrar.
- Perrongklockans visare: `station\visare.py`, samma rörelse som torgklockan (`Clock_hands.pap`, benen HourHand och MinuteHand).
- Kyrkans korfönster: `kyrka\korfonster.py`, tio rutor som går sönder var för sig. Långhusets fönster är spelets, där hela nedre delen är EN ruta.
- Rundade prismor med hörnradie 0 ger lock som korsar sig själva; bygget i `bensin.py` stoppar på det.
- Enforce Script: variabelnamnet `st` ger kompileringsfel (se även Småhus).
- **`LODFactors`: högre tal = byter till enklare LOD TIDIGARE.** `5 2 1.5 1 1 1` gav bäst resultat för hus och kiosker.
- **Lutning, första talet i `angles`: plus lyfter framsidan (+Z).** `angles 78` på en gitarr ger halsen uppåt; `-90` vänder en dekal nedåt. `vaggsaker\platt.py` hade fel tecken till 2026-12-31. Lita inte på en egen beräkning av lutning förrän den är jämförd med en bild ur spelet.
- **Trädörrar inomhus:** `SO_Innerdorr_Tra` ersätter spelets ståldörr `Door_Metal_02` i Radhus_4 och Station_01. Dörrbladets lager är `DoorFireView` och ytmaterialet spelets trä, så kulor går igenom.
- **Provets kamera och figurer:** hus som provas ska stå på plan mark (`plan_plats` i `tools\nyahus\run_nyahus.py`), annars syns gräs i garagen som inte finns på en rak tomt. Spelets egna prefab saknar GM-fil och måste skapas direkt (prefix `v_` i `prov.py`). En figur i taget i en dörr.
- `tools\gm\run_gm.py nu uppdatera` byter inte modellen i förhandsbildens poster (`SCR_BasePreviewEntry`): kontrollera dem när en modell i ett hus bytts ut.
- **Rendering på grafikkortet** (`tools\miljo\grafik.py`): fem äldre skript i `butik`, `bolag` och `kioskinrede` använder den nu. Jämfört före och efter 2026-12-31: samma bilder (skillnad under 1 av 255), butiksbilderna 15 s i stället för 5 min, kiosken 7 s i stället för 25 s. Systembolagets atlas packas olika vid varje bakning, så bilden och `enheter.npz` hör ihop.

## Stående regel: granska bilderna själv (ägaren 2027-01-01)

- "Sånt här måste du själv upptäcka när du tittar på de bilder som du tar. Kom ihåg det." (multiplikationstabellen satt på en dörrlist)
- "Objekten ska vara väl synliga och inte vara klippta eller hänga i luften eller sitta halvvägs ut i rummet, sväva osv."
- "Saker som ska stå på golvet ska stå på golvet/marken och inte sväva."
- Så här: gå igenom varje bild i full storlek, rum för rum och sak för sak, innan den visas eller något kallas klart. Leta efter saker som går in i varandra, sitter på dörrlister, svävar, skymmer dörrar eller fönster, hamnar bakom skåp eller som ingen skulle ställa så i verkligheten. Mät också: `tools\feedback\sitter.py <hus>` och i skolan `tools\skola\krock.py`.
- "Sopkorgen vid lärarbänken går in i benet på bordet." (ägaren 2027-01-01). Korgen ligger i samma modell som katedern, så ingen kontroll mellan föremål kunde se den. `tools\skola\inuti.py` (via `tools\feedback\blend.py`) jämför delarna inuti varje möbelmodell; kör den efter varje ändring i `mobler.py`/`ting.py`.
- Skolans dörrblad är 1,315 m och karmen med lister 1,61 m. `inredning.py` räknade med 0,93 m, därför satt alla rumsskyltar och några anslag på dörrlisten.
- `gen_skola.py` stannar om `krock.py` eller `sitter.py` hittar något, i båda varianterna.

## Skolans insida (ärende 53, B39 och B40, 2026-12-31)

- Planen är `tools\skola\plan\skola_A.png`: spelets skal och innerväggar är kvar, bara möbleringen är ny. `inredning.py` placerar, `gen_mobler.py` och `mobler.py` bygger modellerna, `gen_skola.py` skriver prefaberna.
- Avvikelser från planen: bänkarna är 1,1 m breda, tavlan sitter på väggen närmast dörren, två klassrum är spegelvända och serveringen är ett eget rum.
- Klassrumsdörrarna slår in i rummen. Blanda inte avstängda och påslagna dörrar av samma ärvda bladprefab.
- Slitaget (`slit.py`): `atlas` ritar bilden, `plan` räknar ut rutorna ur husets geometri till `slitplan.json`. En modell per våning (`SO_Skola_Slitage_0/1/2`) med ett dekalmaterial, så att allt följer huset i Game Master och försvinner vid rivning.
- Ägarens mått på slitage: fräscht men inte nymålat. Första atlasen dämpades efter Blender-bilder med grå väggar. I Workbench 2026-12-31 syntes den nästan inte: väggarna är målade gröna, röda eller gula upp till 1,45 m och golven i de små rummen är mörka, så mörk smuts försvinner. Slitaget där är nu ljust (nött färg, damm) med mörka märken i. Döm alltid slitage mot ytans riktiga färg. Omgjort slitage inläst och granskat i Workbench 2026-12-31: syns på hela rummen (`tools\skola\bilder\spel`).
- `tools\vaggsaker\rattat.json` flyttar klotter EFTER att möblerna är placerade, så `kontroll()` ser inte de slutliga lägena. Räkna om skymda texter på den färdiga prefaben när möbler flyttas.
- Importerat och provat i Workbench 2026-12-31: 158 av 158 dörrar öppnas, en figur går i korridoren och genom fyra dörrar, flytt och rivning med och utan klotter. Server och två klienter: samma delar, dörrar och rivningsrester.
- **Högst ett spelfönster åt gången** (ägaren 2026-12-31). `tools\nyahus\mp.py` kör servern utan fönster och klienterna efter varandra, med den gemensamma spärren `tools\mpprov\fonster.py`. Figurernas egna kläder räknas inte i jämförelsen.
- Innerdörrarna är spelets blad (`Door_Village_E_A_LEFT/RIGHT_INT_COV_B`) och rörs inte. Slitaget är ett barn till bladet (`SO_Skola_Dorrslit_V_A` på vänsterblad, `_H_B` på högerblad), samma sätt som på brandstationen. Bara en sorts slitage per dörrblad i ett hus: med två omväxlande fick klienterna den första på alla dörrar, medan servern hade båda (serverprov 2026-12-31). Skåpet `Cupboard_01_F` har skolans eget material som ärver spelets. Sett i Workbench 2026-12-31.
- Efter ändrad möblering: kör `gen_skola.py`, sedan `slit.py plan .tmp\sk\rum\hus.npz`, bygg om `Slitage_0-2`, sedan generatorn igen.
- **Möblerna mot huset (ägaren 2027-01-01: "Symaskinerna och elementen går ihop", "Och borden"):** elementen, dörrarna och fönstren sitter på fästpunkter inne i husmodellen (`socket_*` i .xob), så den gamla kontrollen såg dem aldrig. `tools\vaggsaker\ben.py` läser nu fästpunkterna och `tools\skola\krock.py` mäter varje möbels riktiga ytor mot väggar, element (minst 3 cm luft), rör, fönster, dörrarnas svep och varandra. 27 möbler skar in i element och 16 stod för nära; allt är flyttat. Kontrollen körs sist i `gen_skola.py`, som stannar vid fel.
- `gen_skola.py` skriver inte över material som redan finns (tonerna är justerade för hand efteråt). `nya_material` tvingar fram nya. `gen_mobler.py` lägger till i `mobler.json` i stället för att skriva över.
- De fyra ståldörrarna `Door_Metal_02_*_INT_COV_B` sitter i källaren vid pannrummen och i källartrappans förrum. De är stål med flit och lämnas.
- **Verklighetstrogna föremål** (ägaren 2026-12-31: "Jag vill ha verklighetstrogna props och objekt"). Plagg och väskor sys av mönsterdelar och simuleras som tyg i Blender (`tools\skola\klader`: `monster.py`, `vaska.py`, `hang.py`), får sömmar, fickor och dragkedjor (`yta.py`, `vyta.py`) och bakas till en gemensam atlas (`baka.py`, `atlas.py`, `tif.py`). Ett plagg har cirka 7 500 / 2 900 / 340 trianglar. Böcker och häften med läsbara svenska titlar kommer ur `bocker.py`, småsaker ur `ting.py`.
- Mössorna på hatthyllan är spelets `Hat_Knitted_01_item.xob` som egna små föremål i huset (`SO_Skola_Mossa_A/B`, går inte att ta upp).
- Game Master-filerna (`E_SO_Skola_Tegel*.et`) pekar ut husets barn med ID och ger dem `Hierarchy`. Ändras inredningen utan att de skrivs om stannar de nya sakerna kvar när huset flyttas, och de som hamnar utanför husets låda på nya platsen står kvar efter rivning (fem krokrader, Workbench 2026-12-31). `gen_skola.py` skriver nu om dem sist (`gm_fil.py`), proven vägrar starta med gamla filer och steget `skola` underkänner varje kvarlämnad del. Serverprovet flyttar inte huset och ser inte felet.
- Motorn släcker allt ljus där skuggningen (alfa i NMO) är 0: ett veck som bakats helt mörkt blir ett svart hål i spelet men inte i Blender. Lägsta värde är nu 0,42.
- Plagg över stolsryggar prövades tre gånger och togs bort: ryggstödet gick igenom tyget eller tryckte ihop det.
- Figuren som fastnade i klassrumsdörren (N1, mellanplan) är spelets eget fel, inte vårt. Svep 42–49 cm från gångjärnet genom tre dörrar i vårt hus och i spelets orörda `Barracks_USSR_03_brick` (`skold2`, `skold3`): spelets hus fastnar på 4 av 33 linjer, vårt på 2 och 4 av 33. Linjerna byts i vårt hus när det flyttas fem meter, medan spelets hus på samma plats ger samma linjer båda gångerna. Figuren rör bara spelets dörrblad och karm. Ett steg åt sidan räcker.

## Ett spelfönster åt gången (ägarens regel 2026-12-31)

- "Nu kör du flera Arma reforger spelfönster samtidigt. Gör inte det." Aldrig mer än ett fönster öppet på hela datorn, räknat över alla trådar: spelklient eller Workbench. Den dedikerade servern körs utan fönster och räknas inte.
- `tools\mpprov\fonster.py` är spärren. Starta aldrig spelet med `subprocess.Popen`, använd `fonster.starta([...])`. Öppnar ett annat program (`wb.py`) Workbench: `with fonster.ensam():` runt anropet.
  Spärren väntar i högst tio minuter och ger sedan felet `Upptaget`, som säger vilken process som är öppen. Den stänger aldrig någon annans fönster. Prov utan spelet: `tools\mpprov\prov_fonster.py`.
- Servern startas alltid med `ArmaReforgerServerDiag.exe`. Spelets eget program med `-server` öppnar ett fönster och nekas.
- Prov på server görs med en klient i taget: spelaren ansluter, objekten sätts ut och flyttas, spelaren kopplar från. Sedan ansluter spelaren igen, sent, och river. Två spelare inne samtidigt provas alltså inte längre.

## Miljöobjekt etapp 3: fel som bilderna från Blender inte visar (ärende 17, 2026-12-31)

- **Spegelvända delar försvinner.** `Matrix.Diagonal((1, 1, -1, 1))` vänder ytorna inåt. Blender ritar båda sidorna, spelet bara framsidan, och `synliga()` i `saga_spel.py` tar dessutom bort dem som dolda. Glasskioskens disk saknades därför helt i spelet. Vänd med `me.flip_normals()` efter en spegling.
- **Tunt papper och plåt kan försvinna i den enklaste avståndsnivån.** Tre papperslyktor hade 7-8 % av ytan kvar i nivå 2, och små saker byter till den nivån redan på ett par meter. `tools/miljo/lod_yta.py` mäter hur stor del som syns i varje nivå och skriver FEL under 70 %. Steget `niva` i `saga_spel.py` gör om nivåerna utan ny bakning.
- **Ett barn som är en egen prefab måste få `Hierarchy` i föräldern.** `StaticObject_base.et` har ingen. Utan den hänger barnet kvar i luften när objektet byts ut eller tas bort. `gen_e3.py in` stoppar nu sådana barn, och `e3_prov.py kvar` provar det i spelet.
- **Skriv om objektets E_-fil när ett barn får `Hierarchy` i grundfilen.** E_-filen kan redan ha en egen, och två krockar (`component Hierarchy cannot be combined`): då släpper Game Master båda och barnet blir kvar. Det hände Näcken i dammen och statyn på torget: i Game Master var de hela före rättningen av grundfilen, och felet syntes först i menyprovet. `e3_kontroll.py bygg` stoppar nu sådana krockar.
- **Granska på 1-2 meters håll i spelet** (`e3_prov.py nara`), inte bara listbilden: alla tre felen fanns i pass 1 och 2 och syntes först i närbilderna.
- **Plana ytor med rå kant får ljusa kilar** när normalerna blir medelvärden över långa smala trianglar: normalkartan rättar bara den närmaste nivån. Sätt `viktad=True` på gruppen i `saga_spel.py` (normaler vägda efter yta, i alla nivåer). Syns direkt i `_NMO.tif`: en plan yta ska vara en enda färg.
- `e3.sh`, `e3s.sh` och `kioskbak.sh` tar inte renderingslåset själva: starta dem alltid genom `python tools\miljo\rendera.py bash …`.
- Varor och etiketter i kiosken har en egen texturbild (`Glassvaror`), stora släta ytor i den har låg vikt så att etiketterna får bildpunkterna.

### Ljudet vid flytt: kyrkan, moraklockorna och ställverket (ärende 50), löst 2027-01-01

**Lösningen:** `SO_Kyrka_Landsort.et` har en `Offsets`-rad i `StaticSoundComponent`, med läget (0 14 8.7) för händelsen `SOUND_WINDOWSHUTTER_MOVEMENT`. Inget skript och ingen kopia av spelets ljudprojekt behövs. Orsaken var alltså att läget bara stod i ljudprojektet.

Först mätt i Workbench 22:02 till 22:18 (`tools\miljo\ljud_prov.py`). Objektet flyttades 150 m med samma funktion som Game Master använder. Ljuden är för tysta för att mäta, så provet har starkare kopior av spelets ljudprojekt. Högsta nivå (tyst är cirka .006):

| Objekt | Före flytt | Gamla platsen | Nya platsen | Borttaget |
|---|---|---|---|---|
| Kyrkan som den är | .114 | .114 | .021 | .007 |
| Moraklockan (blå) som den är | .484 | .051 | .485 | .006 |
| Ställverket (långt) som det är | .868 | .059 | .867 | .006 |

- **Kyrkan har felet.** Fönsterluckorna låter kvar på den gamla platsen. När kyrkan tas bort tystnar de.
- **Moraklockan och ställverket har inte felet.** Ljudet är starkt på den nya platsen. Det svaga på den gamla är troligen den starka provkopian som hörs på 150 m, det är inte provat för sig. Röd och grå klocka har samma ljudkoppling som den blå men är inte mätta.
- **Trolig orsak, inte bevisad:** klockan och ställverket har ljudets läge i prefaben (`Offsets` i `StaticSoundComponent`). Kyrkan har det bara i spelets ljudprojekt (`offset 0 14 8.7`).
- Rättningar provade på kyrkan: starta om komponenten (`Deactivate`/`Activate`) hjälper inte. `AudioSystem.PlayEvent` som i `SO_SoundFollowComponent` ger inget ljud alls för händelser av typen Timer. Att lägga ljudkomponenten på ett eget osynligt föremål som byts ut efter en flytt **fungerar**: .115 före, .026 på gamla platsen, .115 på nya, .006 borttaget.

Slutprov 2027-01-01 med den färdiga filen (19:23 till 19:30 i Workbench, `ljud_prov.py slot ljud`). Högsta nivå:

| Kyrkan | Före flytt | Vid ljudets läge | Gamla platsen | Nya platsen | Borttagen eller riven |
|---|---|---|---|---|---|
| Som den var | .125 | .103 | .124 | .023 | .007 |
| Rättad, flyttad 150 m och vriden 90 grader | .131 | .201 | .026 | .107 | .015 |
| Rättad, riven | .130 | - | - | - | .006 |

- **På server, en klient i taget (19:11 till 19:18):** ljudet var borta från den gamla platsen (.025), kom tillbaka med kyrkan (.125) och tystnade när den togs bort (.011). En klient som kom in efter flytten hörde rätt. Den första klienten hade så starkt bakgrundsljud att den inte går att bedöma.
- Inga av kyrkans delar blev kvar efter flytt eller borttagning i Game Master, varken på servern eller hos klienterna. Tas grundfilen bort med skript blir delar av inredningen kvar. Det är inte nytt.
- **Fälla:** `plan.txt` delas av alla prov i `.tmp\miljo`. Skriv den i samma steg som startar provet, annars kör Workbench ett annat provs lista och ger ändå OK.
- **Fälla:** jämför bara objektets egna delar. Fjärilar, bin och banans linjer kommer och går av sig själva.

## Granska varje bild själv innan den visas (ägarens regel 2027-01-01)

Gäller alla objekt och alla trådar. Ägarens egna ord:

- "Sånt här måste du själv upptäcka när du tittar på de bilder som du tar. Kom ihåg det."
- "Objekten ska vara väl synliga och inte vara klippta eller hänga i luften eller sitta halvvägs ut i rummet, sväva osv."
- "Saker som ska stå på golvet ska stå på golvet/marken och inte sväva."

Så gör vi: gå igenom varje bild i full storlek, sak för sak, innan den visas eller arbetet kallas klart. Mät också i modellen: `tools\miljo\svavar.py` hittar delar som inte rör vid något.

## Etapp 3: delar som svävade (ärende 70, 2027-01-01)

- **Mätning:** `svavar.py` letar lösa delar med mer än 4 mm luft omkring sig. Mät på originalets `.blend`. I spelets `.fbx` är dolda ytor borttagna, så där visas också falska glapp.
- **Rättat i `.fbx` med `flytta_fbx.py`:** bara hörnens läge ändras, i alla tre avståndsmodellerna. Texturer och kollision är orörda.
  - Vårdkasen: 140 lösa kvistar och flisor ligger an.
  - Runda gravlyktan: ljuset når lyktans botten (glappet var 17 mm).
  - Glasskiosken: konserverna på översta hyllan, förklädet på kroken och konsolerna under luckan.
  - Sjömansminnet: 22 småstenar. Skogstrollet: 14 små trådar av mossa och rötter.
- **Lösa kräftskivelyktor:** `SO_Kraftlykta_1` till `5` hängde fritt i luften. Nu hänger de i en järnkrok som står i marken (`kraftkapp.py`, modellen `SO_Kraftkapp`). Linorna använder i stället `SO_Kraftlykta_Hang_1` till `5`, som inte finns i Game Master-listan.
- **Inget fel:** sjöjungfruns sten är hel och går 2,13 m under vattenytan. Den raka kanten på bilden är bottnen som möter stenen. Kumlets stenar ligger an i spelmodellen. Skåpluckorna i kiosken har 1 cm springa med flit.
- **Hittat på bilderna från Workbench, inte av mätningen:**
  - Runda gravlyktans fot var ihålig, marken syntes igenom. `flytta_fbx.py golv` lägger in golv och innervägg.
  - Kioskens förkläde hängde mitt för fönstret och kroken hade försvunnit i förenklingen. `krok` flyttar det till väggen bredvid och gör en ny krok.
  - Trollets rottrådar var avklippta av förenklingen, så att stumpar hängde fritt. `bort` tar bort allt tunt som inte sitter direkt i stam, gren, sten eller mark. En kedja av stumpar räknas inte som fäste.
- **Listbilder:** Workbenchs fönster har olika storlek från gång till gång. Beskärningen räknas nu från fönstrets storlek (`ruta` i `e3_prov.py`), annars kommer paneler med på bilden.
- **Provat i Workbench 2027-01-01:** varje bild granskad i full storlek, allt sitter fast. Kroken och lyktan försvinner när de tas bort, och vid rivning blir bara metallskrot kvar. Ingen körning på server.
- **Fälla:** saknas ett material i en ny `.fbx` frågar Workbench om "Deleted materials" när den stängs, och importen stoppas. Det betyder oftast att modellen är trasig. Gräset är fyrkanter, resten trianglar.

## Texturernas storlek (ärende 69, 2027-01-01)

Ägaren vill att modden bantas med minsta möjliga synliga skillnad (ersätter beslutet 2026-12-22 om full texturkvalitet). Version 1.0.13 var 1694 MB: texturer 1320, modeller 368.

- **Planen är `tools/bantning/plan.json`**, gjord av `plan.py` ur mätningarna i `matt.json`. Den säger största sida per bild och varför. 133 bilder är mindre, resten har kvar sin storlek. Modden går från 1697 till 1173 MB (summan av filerna som packas).
- **Originalen är kvar.** `.tif` har full storlek. Gränsen står som `MaxSize` i `.edds.meta`, så en bild görs stor igen genom att ta bort raden och bygga om med jobbet `rebuild`.
- **Kör inte `import_asset.py --texture` på en bild i planen:** den kan skriva om `.meta`. `python tools\bantning\banta.py kolla` och `tools\publicering\kontroll.py` stoppar om en bild blivit större än planen. Bakas en bild om med flit i annan storlek ändras raden i planen.
- **Ny textur:** 2048 räcker nästan alltid. 4096 bara för stora atlaser med text, varor eller fint korn. Över cirka 1000 pixlar per meter syns inte.
- **Tomma delar i en atlas fylls med en jämn färg** (`banta.py fyll`), då packas de nästan till ingenting. Det är bara gjort på bilder som var klara 2027-01-01, och använda bildpunkter är oförändrade.
- **Halveras inte:** sten med korn, små färgöar tätt ihop (de blöder ihop), sjöjungfruns hår, varor och liten text.
- **"Liten skillnad" i mätningen räcker inte vid låg täthet.** Vårdkasen, sjöjungfruns sten, runstenen och Residensstadens stenläggning blev suddiga på 1-2 meters håll och är återställda (`ORORD` i `plan.py`). Jämför alltid skärpan ruta för ruta i bilder före och efter, tagna nära.
