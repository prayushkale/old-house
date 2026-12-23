# usage: sfm4.py out kind threads sel...   sel like a:364-398
import pycolmap, sqlite3, pathlib, time, sys
R=pathlib.Path('/tmp/house/sfm'); t0=time.time()
out=R/sys.argv[1]; out.mkdir(exist_ok=True); kind=sys.argv[2]; th=int(sys.argv[3]); sel=sys.argv[4:]
con=sqlite3.connect(f'file:{R}/db.db?mode=ro',uri=True); names=[n for (n,) in con.execute('select name from images order by name')]; con.close()
def ok(n):
    for s in sel:
        v,r=s.split(':'); 
        if n[0]!=v: continue
        a,b=map(float,r.split('-')); t=int(n[2:7])/3
        if a<=t<=b: return True
    return not sel
use=[n for n in names if ok(n)]
if kind=='global':
    o=pycolmap.GlobalPipelineOptions(); o.image_names=use; o.num_threads=th; o.random_seed=1; o.min_num_matches=18
    m=o.mapper; m.num_threads=th; m.global_positioning.use_gpu=False; m.bundle_adjustment.ceres.use_gpu=False
    m.keep_max_num_tracks=260000; m.track_required_tracks_per_view=300
    m.bundle_adjustment.refine_focal_length=False; m.bundle_adjustment.refine_extra_params=False
    m.bundle_adjustment.ceres.auto_select_solver_type=True
    m.bundle_adjustment.ceres.solver_options.max_num_iterations=40
    rec=pycolmap.global_mapping(str(R/'db.db'),str(R/'images'),str(out),o)
else:
    o=pycolmap.IncrementalPipelineOptions(); o.image_names=use; o.num_threads=th; o.random_seed=1; o.min_num_matches=12
    o.ba_refine_focal_length=False; o.ba_refine_extra_params=False; o.ba_use_gpu=False
    o.min_model_size=12; o.multiple_models=True; o.max_num_models=3; o.max_runtime_seconds=int(__import__("os").environ.get("MAXT","100")); o.ba_global_frames_ratio=1.3; o.ba_global_points_ratio=1.3; o.ba_global_max_num_iterations=25; o.ba_local_max_num_iterations=15
    m=o.mapper; m.init_min_num_inliers=50; m.init_min_tri_angle=6; m.abs_pose_min_num_inliers=18; m.abs_pose_min_inlier_ratio=0.15; m.init_max_forward_motion=0.98; m.max_reg_trials=4
    rec=pycolmap.incremental_mapping(str(R/'db.db'),str(R/'images'),str(out),o)
for k,r in rec.items(): print('MODEL',k,r.num_reg_images(),r.num_points3D(),flush=True)
print('MAPPED',time.time()-t0,flush=True)
