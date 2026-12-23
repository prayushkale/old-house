# ortho.py npz out.jpg axis offset u0 u1 v0 v1 ppu [side] [t0 t1] [mode]
# axis x|y|z = plane normal; u,v = remaining axes (x-plane: u=y v=z ; y-plane: u=x v=z ; z-plane: u=x v=y)
import sys, numpy as np, cv2, pathlib
def ortho(npz,axis,off,u0,u1,v0,v1,ppu,side=0,t0=-1,t1=1e9,mode='mean',nmax=14,vid=None,ret_n=False,maxdist=1e9,power=2.0):
    z=np.load(npz); cam=z['cam']; R=z['R']; n=z['names']; t=np.array([int(x[2:7])/3 for x in n])
    ax='xyz'.index(axis); W=int((u1-u0)*ppu);H=int((v1-v0)*ppu)
    uu,vv=np.meshgrid(u0+(np.arange(W)+.5)/ppu, v1-(np.arange(H)+.5)/ppu)
    X=np.zeros((H,W,3),np.float32); o=[a for a in range(3) if a!=ax]; X[...,ax]=off; X[...,o[0]]=uu; X[...,o[1]]=vv
    f,cx,cy,k=1121.0,960.0,540.0,0.0142
    small=X[::max(1,H//24),::max(1,W//24)].reshape(-1,3); sc=[]
    for i in range(len(n)):
        if t[i]<t0 or t[i]>t1 or (vid and n[i][0]!=vid): sc.append(0); continue
        d=cam[i,ax]-off
        if side and np.sign(d)!=side: sc.append(0); continue
        Y=(small-cam[i])@R[i].T; ok=Y[:,2]>0.05; p=Y[:,:2]/np.maximum(Y[:,2:],1e-3); px=p*f+[cx,cy]
        ins=ok&(px[:,0]>10)&(px[:,0]<1910)&(px[:,1]>10)&(px[:,1]<1070)
        dd=np.linalg.norm(small-cam[i],axis=1); cosn=np.abs(d)/dd
        dens=(cosn/dd**2)*ins*(dd<maxdist); sc.append(dens.mean())
    sc=np.array(sc); order=[i for i in np.argsort(-sc) if sc[i]>0]
    # spread picks over time so coverage is broad
    cov=np.zeros(len(small)); pick=[]
    for i in order:
        if len(pick)>=nmax: break
        if any(n[i][0]==n[j][0] and abs(t[i]-t[j])<0.6 for j in pick): continue
        pick.append(i)
    acc=np.zeros((H,W,3),np.float32);ws=np.zeros((H,W),np.float32);st=[];sw=[];ref=None
    for i in pick:
        Y=(X-cam[i].astype(np.float32))@R[i].T.astype(np.float32); zc=Y[...,2]; a=Y[...,0]/np.maximum(zc,1e-3); b=Y[...,1]/np.maximum(zc,1e-3); r2=a*a+b*b; dd=1+k*r2
        mx=(a*dd*f+cx).astype(np.float32); my=(b*dd*f+cy).astype(np.float32)
        bad=(zc<0.05)|(r2>1.6)
        im=cv2.imread('/tmp/house/sfm/images/'+n[i]).astype(np.float32)
        I=cv2.remap(im,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT)
        e=np.minimum(np.minimum(mx,1920-mx),np.minimum(my,1080-my)).clip(0,120)/120; e[bad]=0
        dist=np.linalg.norm(X-cam[i].astype(np.float32),axis=2); c=np.abs(cam[i,ax]-off)/dist
        w=(e*(c/dist**2)**power*(dist<maxdist)).astype(np.float32)
        if ref is not None:
            m=(w>0)&(ws>0)
            if m.sum()>200:
                g=np.median((acc[m]/ws[m][:,None]+6)/(I[m]+6),axis=0).clip(.4,2.5); I=I*g
        ref=1
        if mode=='median': st.append(I);sw.append(w>0)
        acc+=I*w[...,None]; ws+=w
    if mode=='median' and st:
        S=np.stack(st);M=np.stack(sw);S[~M]=np.nan
        out=np.nanmedian(S,axis=0); out=np.nan_to_num(out)
    else: out=acc/np.maximum(ws,1e-9)[...,None]
    out=np.clip(out,0,255).astype(np.uint8)
    if ret_n: return out,[n[i] for i in pick],ws
    return out
def grid(im,u0,u1,v0,v1,ppu,step=1.0,color=(0,255,255)):
    im=im.copy(); H=im.shape[0]
    k=np.ceil(u0/step)*step
    while k<=u1: x=int((k-u0)*ppu); cv2.line(im,(x,0),(x,H),(0,0,255) if abs(k-round(k))<1e-6 else (90,60,160),1); cv2.putText(im,f'{k:g}',(x+2,12),0,.42,color,1); k+=step
    k=np.ceil(v0/step)*step
    while k<=v1: y=int((v1-k)*ppu); cv2.line(im,(0,y),(im.shape[1],y),(255,255,0),1); cv2.putText(im,f'{k:g}',(2,y-3),0,.42,color,1); k+=step
    return im
if __name__=='__main__':
    a=sys.argv; f=lambda i:float(a[i])
    kw={}
    for s in a[10:]:
        k,v=s.split('='); kw[k]=v if k in('mode','vid') else (int(v) if k in('side','nmax') else float(v))
    st=kw.pop('step',1.0)
    im=ortho(a[1],a[3],f(4),f(5),f(6),f(7),f(8),f(9),**kw)
    fl=kw.get('side',0)
    cv2.imwrite(a[2],grid(im,f(5),f(6),f(7),f(8),f(9),st))
