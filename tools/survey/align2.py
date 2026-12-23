# line-based Manhattan alignment (vanishing directions)
import pycolmap, sys, numpy as np, cv2
cv2.setNumThreads(1)
r=pycolmap.Reconstruction(sys.argv[1])
P=[];C=[];T=[];E=[]
for p in r.points3D.values(): P.append(p.xyz);C.append(p.color);T.append(p.track.length());E.append(p.error)
P=np.array(P);C=np.array(C);T=np.array(T);E=np.array(E); names=[];Cc=[];Rcw=[]
for i in sorted(r.images.values(),key=lambda i:i.name):
    if not i.has_pose: continue
    q=i.cam_from_world(); R=q.rotation.matrix(); names.append(i.name);Cc.append(-R.T@q.translation);Rcw.append(R)
Cc=np.array(Cc);Rcw=np.array(Rcw); ts=np.array([int(n[2:7])/3 for n in names]); v=np.array([n[0] for n in names]); port=((v=='a')&(ts>101.5))|(v!='a')
u=np.where(port[:,None],-Rcw[:,0],-Rcw[:,1]); m=u.mean(0); m/=np.linalg.norm(m)
for _ in range(15):
    w=np.exp(-((1-u@m)/0.12)**2); m=(u*w[:,None]).sum(0); m/=np.linalg.norm(m)
guess=m; f,cx,cy,k1=1121.,960.,540.,.0142
lsd=cv2.createLineSegmentDetector(0); N=[];W=[]
for j in np.unique(np.linspace(0,len(names)-1,min(len(names),46)).astype(int)):
    im=cv2.imread('/tmp/house/sfm/images/'+names[j],0); im=cv2.resize(im,(960,540),interpolation=cv2.INTER_AREA); L=lsd.detect(im)[0]
    if L is None: continue
    L=L.reshape(-1,4)*2; ln=np.hypot(L[:,2]-L[:,0],L[:,3]-L[:,1]); o=ln>70; L=L[o];ln=ln[o]
    o=np.argsort(-ln)[:120]; L=L[o];ln=ln[o]
    def ray(x,y):
        a=(x-cx)/f;b=(y-cy)/f;r2=a*a+b*b;a=a/(1+k1*r2);b=b/(1+k1*r2); q=np.stack([a,b,np.ones_like(a)],1); return q
    n=np.cross(ray(L[:,0],L[:,1]),ray(L[:,2],L[:,3])); n/=np.linalg.norm(n,axis=1,keepdims=True)
    N.append(n@Rcw[j]); W.append(np.minimum(ln,500)/max(1,len(ln))**.5)
N=np.concatenate(N);W=np.concatenate(W); rng=np.random.default_rng(0)
def sc(U,tol): return (np.exp(-(U@N.T/tol)**2)*W).sum(1)
best=guess
for rad,tol in ((16,.02),(10,.015),(4,.01),(1.5,.006),(.5,.004)):
    U=best+np.tan(np.radians(rad))*rng.normal(size=(1200,3))*.6; U/=np.linalg.norm(U,axis=1,keepdims=True); U=np.concatenate([[best],U]); U=U[U@guess>np.cos(np.radians(22))]; best=U[sc(U,tol).argmax()]
up=best; vin=np.abs(N@up)<.01
a=np.cross(up,[1,0,0.]) if abs(up[0])<.9 else np.cross(up,[0,1,0.]); a/=np.linalg.norm(a); b=np.cross(up,a)
N2=N[~vin];W2=W[~vin]; th=np.radians(np.arange(0,90,.1)); X=np.cos(th)[:,None]*a+np.sin(th)[:,None]*b; Y=np.cross(up,X)
s=(np.exp(-(X@N2.T/.008)**2)*W2).sum(1)+(np.exp(-(Y@N2.T/.008)**2)*W2).sum(1); k=s.argmax()
th=th[k]; X=np.cos(th)*a+np.sin(th)*b; Y=np.cross(up,X)
yr=int(sys.argv[3]) if len(sys.argv)>3 else 0     # extra quarter turns
for _ in range(yr): X,Y=Y,-X
Rw=np.stack([X,Y,up])
print(f"tilt {np.degrees(np.arccos(up@guess)):.1f} vert {W[vin].sum()/W.sum():.2f} yawpeak {s[k]/np.median(s):.2f} yaw2 {(s[np.abs((np.arange(900)-k+450)%900-450)>30].max())/s[k]:.2f} frames {len(names)}")
np.savez(sys.argv[2],P=P@Rw.T,C=C,T=T,E=E,names=np.array(names),cam=Cc@Rw.T,R=np.einsum('nij,kj->nik',Rcw,Rw),Rw=Rw)
