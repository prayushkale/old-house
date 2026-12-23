# puts a colmap model into the metric house frame: X right (facing house), Y into house, Z up, facade plane Y=0, ground ~0
import pycolmap,sys,numpy as np
sys.path.insert(0,'/tmp/house'); from sim import um
def load(d):
    r=pycolmap.Reconstruction(d); P=[];C=[];T=[];E=[]
    for p in r.points3D.values(): P.append(p.xyz);C.append(p.color);T.append(p.track.length());E.append(p.error)
    n=[];c=[];R=[]
    for i in sorted(r.images.values(),key=lambda i:i.name):
        if i.has_pose: q=i.cam_from_world();M=q.rotation.matrix();n.append(i.name);c.append(-M.T@q.translation);R.append(M)
    return dict(P=np.array(P),C=np.array(C),T=np.array(T),E=np.array(E),names=np.array(n),cam=np.array(c),R=np.array(R))
def apply(m,s,A,t):
    return dict(m,P=s*m['P']@A.T+t,cam=s*m['cam']@A.T+t,R=np.einsum('nij,kj->nik',m['R'],A))
def fit(m,ref,t0=None):
    ia={n:i for i,n in enumerate(m['names'])}; co=[(ia[n],j) for j,n in enumerate(ref['names']) if n in ia]
    i,j=map(list,zip(*co)); X=m['cam'][i];Y=ref['cam'][j]; s,A,t=um(X,Y)
    for _ in range(4):
        e=np.linalg.norm(s*X@A.T+t-Y,axis=1); o=e<=max(np.quantile(e,.75),1e-6); s,A,t=um(X[o],Y[o])
    # rotation refined from camera orientations (more reliable than short baselines)
    M=np.einsum('nji,njk->ik',ref['R'][j][o],m['R'][i][o]); U,_,V=np.linalg.svd(M); A2=U@np.diag([1,1,np.linalg.det(U@V)])@V
    dev=np.degrees(np.arccos(np.clip((np.trace(A2.T@A)-1)/2,-1,1)))
    t2=np.median(Y[o]-s*X[o]@A2.T,axis=0); e2=np.linalg.norm(s*X@A2.T+t2-Y,axis=1)
    print(f'  fit n={len(co)} scale={s:.4f} med_err={np.median(e):.3f} rot_dev={dev:.2f} err_rot={np.median(e2):.3f}')
    return apply(m,s,A,t)
def save(m,f): np.savez(f,**m)
