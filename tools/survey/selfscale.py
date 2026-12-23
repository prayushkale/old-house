# rescale each manhattan-aligned segment so phone height above its floor = 1.48 m, floor z = 0; print wall planes
import sys,numpy as np
from scipy.spatial import cKDTree
for k in sys.argv[1:]:
    z=dict(np.load(f'/tmp/house/pl/{k}.npz'));g=(z['T']>=3)&(z['E']<1.8);P=z['P'][g];c=z['cam'];ext=np.ptp(c,axis=0).max()
    # floor = strongest low horizontal layer below cameras
    d=np.median(c[:,2])-P[:,2]; near=np.min(np.linalg.norm(P[:,None,:2]-c[::4,None,:2].transpose(1,0,2),axis=2),axis=1) if len(P)*len(c)<4e7 else np.zeros(len(P))
    R=np.percentile(np.abs(d),60)*1.2+1e-6
    h=np.histogram(d[(near<R*2)&(d>0)],np.linspace(0,np.percentile(d,99.5),160)); s=np.convolve(h[0],[.25,.5,.25],'same')
    # prefer the lowest strong layer
    th=s.max()*0.45; i=[j for j in range(len(s)) if s[j]>=th]; j=max(i); j=max(range(max(0,j-3),j+1),key=lambda q:s[q]); H=(h[1][j]+h[1][j+1])/2
    S=1.48/H; z['P']=z['P']*S; z['cam']=z['cam']*S; off=np.array([0,0,1.48-np.median(z['cam'][:,2])]); z['P']+=off; z['cam']+=off
    np.savez(f'/tmp/house/pl/S_{k}.npz',**z); P=z['P'][g]; P=P[(P[:,2]>-.3)&(P[:,2]<4.5)]
    out=[]
    for a in range(2):
        q=P[(P[:,2]>.15)&(P[:,2]<2.7)]; q=q[np.abs(q[:,a]-np.median(z['cam'][:,a]))<7]; b=np.arange(q[:,a].min(),q[:,a].max()+.04,.04);n,_=np.histogram(q[:,a],b);n=np.convolve(n,[.5,1,.5],'same');bs=np.convolve(n,np.ones(31)/31,'same')
        pk=[(n[i],b[i]+.02) for i in range(2,len(n)-2) if n[i]==n[i-2:i+3].max() and n[i]>1.8*bs[i]+7]; out.append('xy'[a]+': '+' '.join(f'{v:.2f}({int(m)})' for m,v in sorted(sorted(pk,reverse=True)[:12],key=lambda t:t[1])))
    print(k,f'H={H:.2f} S={S:.3f}',' | '.join(out))
