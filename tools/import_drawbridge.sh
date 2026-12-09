#!/bin/sh
# The Chicago-style double-leaf drawbridge (owner's model) -> props/db/*.json, textured, split at everything that moves.
#   sh tools/import_drawbridge.sh <dir with chicago_drawbridge*.glb>
# Body (abutments, bridgehouses, approaches, lamps, gears), the two leaves, four barrier arms, four sidewalk gates, and the warning lenses
# in two flashing groups (left / right). Pivots are in the body's "nodes"; road along model Z, north end at -Z, road surface at y = 0.
D=$1; O=props/db; I="python3 -I tools/import_tmodel.py"; X="--texdir props/tx --texmax 1024"; G=$D/chicago_drawbridge_LOD1.glb
mkdir -p $O
$I $G $O/body.json $X --skip 'Leaf_|BarrierArm_|Pedestrian_Gate_|WarningLens_'
$I $G $O/leaf_n.json $X --root Leaf_North_Pivot
$I $G $O/leaf_s.json $X --root Leaf_South_Pivot
for g in South_In South_Exit North_In North_Exit; do $I $G $O/arm_$g.json $X --root BarrierArm_$g; done
for g in -1_-1 -1_1 1_-1 1_1; do $I $G $O/ped_$g.json $X --root Pedestrian_Gate_$g; done
$I $G $O/lens_l.json $X --only 'WarningLens_.*_L$'
$I $G $O/lens_r.json $X --only 'WarningLens_.*_R$'
