import sys,numpy as np
def um(A,B):
    ma,mb=A.mean(0),B.mean(0);S=(B-mb).T@(A-ma)/len(A);U,D,V=np.linalg.svd(S);d=np.diag([1,1,np.sign(np.linalg.det(U@V))]);R=U@d@V;s=np.trace(np.diag(D)@d)/((A-ma)**2).sum(1).mean();return s,R,mb-s*R@ma
def link(a,b):
    A=np.load(a);B=np.load(b);ia={n:i for i,n in enumerate(A['names'])};co=[(ia[n],j) for j,n in enumerate(B['names']) if n in ia]
    if len(co)<4: return None
    i,j=map(list,zip(*co));X=A['cam'][i];Y=B['cam'][j]
    s,R,t=um(X,Y);e=np.linalg.norm(s*X@R.T+t-Y,axis=1);o=e<=np.quantile(e,.7);s,R,t=um(X[o],Y[o]);e=np.linalg.norm(s*X@R.T+t-Y,axis=1)
    return s,R,t,len(co),np.median(e)/np.ptp(Y,axis=0).max(),np.degrees(np.arccos(np.clip(R[2,2],-1,1))),np.degrees(np.arctan2(R[1,0],R[0,0]))
if __name__=='__main__':
    k=sys.argv[1:]
    for i in range(len(k)):
        for j in range(i+1,len(k)):
            r=link(f'pl/{k[i]}.npz',f'pl/{k[j]}.npz')
            if r: print(k[i],'->',k[j],f'scale {r[0]:.4f} n {r[3]} err {r[4]:.4f} tilt {r[5]:.2f} yaw {r[6]:.2f}')
