# Testpunkter för det samlade speltestet: kyrkan (SO_Kyrka_0 i SO_Test_GM, x 1560 z 2805, yaw 270)

1. Ytterdörrarna (vapenhuset, tornets västsida) ska slå UTÅT. Härlett, ej sett i spel. Slår de inåt: kör
   `SO_DOOR_FLIP=0 python tools/kyrka/gen_kyrka.py` och bygg om.
2. Gå in genom vapenhuset, förbi dopfunten och bokbordet, och hela mittgången fram till altaret: inget i vägen,
   mattorna (3 st Carpet_02) ligger plant utan att man snubblar/fastnar.
3. Sidogångarna vid krukväxterna i de främre hörnen och korstolarna i absiden: går att passera.
4. Tavlor/bonader/psalmtavla/altartavla sitter mot väggen (inte svävande, inte inne i väggen), inget över fönster.
5. Läktaren (trappa/stege i tornet): nåbar som i vanilla.
6. Rivning: kyrkan ska falla till den vita ruinen (SO_Kyrka_Landsort_Ruin), möblering och tavlor försvinner/faller.
7. På avstånd (300+ m): fjärr-LOD vit med mörkt tak, fönster syns som i vanilla.
