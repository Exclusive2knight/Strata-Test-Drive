#!/bin/sh
# The worksite pack (construction machines, boats, roadwork items) -> props/ws/*.json, textured, split at the moving joints.
#   sh tools/import_worksite.sh <machines glb dir> <boats glb dir> <items glb dir>
# Each moving part is its own model in the same model space as the body; the body's "nodes" give every pivot's position.
V=$1; B=$2; R=$3; O=props/ws; I="python3 -I tools/import_tmodel.py"; X="--texdir props/tx --texmax 512"
mkdir -p $O
# Cat 320 excavator: body (tracks, undercarriage), house (slews), boom, stick, bucket
$I $V/cat_320_reference.glb $O/exc_body.json $X --skip 'Slew_Pivot'
$I $V/cat_320_reference.glb $O/exc_house.json $X --root Slew_Pivot --skip 'Boom_Pivot'
$I $V/cat_320_reference.glb $O/exc_boom.json $X --root Boom_Pivot --skip 'Stick_Pivot'
$I $V/cat_320_reference.glb $O/exc_stick.json $X --root Stick_Pivot --skip 'Bucket_Pivot'
$I $V/cat_320_reference.glb $O/exc_bucket.json $X --root Bucket_Pivot
# Cat 950 wheel loader: body, lift arms, bucket, a left and a right wheel
$I $V/cat_950_reference.glb $O/ldr_body.json $X --skip 'Loader_Lift_Pivot|Wheel_'
$I $V/cat_950_reference.glb $O/ldr_arm.json $X --root Loader_Lift_Pivot --skip 'Bucket_Pivot'
$I $V/cat_950_reference.glb $O/ldr_bucket.json $X --root Bucket_Pivot.001
$I $V/cat_950_reference.glb $O/ldr_wl.json $X --root Wheel_Front_L
$I $V/cat_950_reference.glb $O/ldr_wr.json $X --root Wheel_Front_R
# Cat CB13 roller: body and its two drums
$I $V/cat_cb13_reference.glb $O/rol_body.json $X --skip 'Drum_'
$I $V/cat_cb13_reference.glb $O/rol_drumf.json $X --root Drum_Front
$I $V/cat_cb13_reference.glb $O/rol_drumr.json $X --root Drum_Rear
# Cat AP655 paver: body (tracks), hopper wings, screed
$I $V/cat_ap655_reference.glb $O/pav_body.json $X --skip 'Hopper_Pivot|Screed_Pivot'
$I $V/cat_ap655_reference.glb $O/pav_hopper.json $X --root Hopper_Pivot
$I $V/cat_ap655_reference.glb $O/pav_screed.json $X --root Screed_Pivot
# Volvo A40 hauler: body, dump bed, a left and a right wheel
$I $V/volvo_a40_reference.glb $O/hau_body.json $X --skip 'Dump_Bed_Pivot|Wheel_'
$I $V/volvo_a40_reference.glb $O/hau_bed.json $X --root Dump_Bed_Pivot
$I $V/volvo_a40_reference.glb $O/hau_wl.json $X --root Wheel_3.1_L
$I $V/volvo_a40_reference.glb $O/hau_wr.json $X --root Wheel_3.1_R
# boats (not driveable): whole, origin on the waterline
for k in boston_whaler_280 yamaha_252se sea_ray_sundancer_320; do $I $B/${k}_reference.glb $O/boat_$k.json $X; done
# roadwork items
for k in road_plate_lifting_eyes concrete_drain_pipe corrugated_culvert utility_pipe_bundle cable_reel dewatering_pump road_saw tamping_rammer; do $I $R/$k.glb $O/item_$k.json --texdir props/tx --texmax 256; done
