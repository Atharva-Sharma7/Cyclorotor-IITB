"""Linear static FEA (10-node tets) of the real v21.1 cartridge solid, intact and with lightening windows."""
import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[k]="1"
import ctypes; k32=ctypes.windll.kernel32; k32.SetPriorityClass(ctypes.c_void_p(-1),0x4000)
import sys, math, numpy as np, gmsh
from scipy import sparse
from scipy.sparse.linalg import splu
Z=(270.5,340.5)
def stadium(o,w,z0,z1,ang):
    r=w/2; t=[(3,o.addBox(10,-r,z0+r,12,w,z1-z0-w)),(3,o.addCylinder(10,0,z0+r,12,0,0,r)),(3,o.addCylinder(10,0,z1-r,12,0,0,r))]
    t,_=o.fuse([t[0]],t[1:]); o.rotate(t,0,0,0,0,0,1,math.radians(ang)); return t
VAR={"intact":[],
 "3x14x34":[(14,297,331,a) for a in (30,150,270)],
 "6x8x30":[(8,299,329,a) for a in (0,60,120,180,240,300)],
 "3x10x30":[(10,299,329,a) for a in (30,150,270)]}
E,nu=69000.,.33; G=E/2/(1+nu); lam=E*nu/(1+nu)/(1-2*nu)
D=np.zeros((6,6)); D[:3,:3]=lam; D[np.arange(3),np.arange(3)]+=2*G; D[np.arange(3,6),np.arange(3,6)]=G
def run(name,h):
    gmsh.initialize(); s=gmsh.option.setNumber; s("General.Verbosity",1); s("General.NumThreads",1)
    o=gmsh.model.occ; v=o.importShapes(sys.argv[1]); keep=[x for x in v if abs(o.getMass(*x)-9848.52)<.1]; assert len(keep)==1
    o.remove([x for x in v if x not in keep],recursive=True)
    for w,a,b,an in VAR[name]: keep,_=o.cut(keep,stadium(o,w,a,b,an))
    o.synchronize(); assert len(keep)==1; mass=o.getMass(*keep[0])*2.7e-3
    s("Mesh.MeshSizeMax",h); s("Mesh.MeshSizeMin",.6); s("Mesh.MeshSizeFromCurvature",14); s("Mesh.ElementOrder",2); s("Mesh.SecondOrderLinear",1)
    gmsh.model.mesh.generate(3); ids,xyz,_=gmsh.model.mesh.getNodes(); X=np.array(xyz).reshape(-1,3)
    idx=np.zeros(int(ids.max())+1,int); idx[ids.astype(int)]=np.arange(len(ids))
    et,_,en=gmsh.model.mesh.getElements(3); assert list(et)==[11]; el=idx[np.array(en[0]).astype(int)].reshape(-1,10)
    gmsh.finalize()
    C=X[el[:,:4]]; M=np.concatenate([np.ones(C.shape[:2]+(1,)),C],2); g=np.linalg.inv(M)[:,1:,:].transpose(0,2,1); vol=abs(np.linalg.det(M))/6
    a,b=.5854101966249685,.1381966011250105; Bs=[]
    for q in np.full((4,4),b)+(a-b)*np.eye(4):
        d=[(4*q[i]-1)*g[:,i] for i in range(4)]
        # gmsh tet10 edge order
        d+=[4*(q[i]*g[:,j]+q[j]*g[:,i]) for i,j in ((0,1),(1,2),(2,0),(3,0),(2,3),(1,3))]
        B=np.zeros((len(el),6,30))
        for n,dn in enumerate(d):
            x,y,z=dn.T; c=3*n
            B[:,0,c]=x;B[:,1,c+1]=y;B[:,2,c+2]=z;B[:,3,c]=y;B[:,3,c+1]=x;B[:,4,c+1]=z;B[:,4,c+2]=y;B[:,5,c]=z;B[:,5,c+2]=x
        Bs.append(B)
    ke=sum(np.matmul(B.transpose(0,2,1),np.matmul(D,B))*(vol/4)[:,None,None] for B in Bs)
    dof=np.stack([3*el,3*el+1,3*el+2],2).reshape(len(el),30); N=3*len(X); used=np.zeros(N,bool); used[dof.ravel()]=True
    K=sparse.coo_matrix((ke.ravel(),(np.repeat(dof,30,1).ravel(),np.tile(dof,(1,30)).ravel())),shape=(N,N)).tocsc(); del ke
    r=np.hypot(X[:,0],X[:,1]); fix=np.zeros(len(X),bool)
    for an in (90,210,330):
        p=22.5*np.array([math.cos(math.radians(an)),math.sin(math.radians(an))])
        fix|=(abs(np.hypot(X[:,0]-p[0],X[:,1]-p[1])-1.35)<.02)&(X[:,2]>289.5)&(X[:,2]<292.2)
    fix|=(X[:,2]>=275)&(X[:,2]<=289.6)&(r>16.98)  # bonded in the plate bore
    assert fix.sum()>20; free=used&~np.repeat(fix,3)
    lu=splu(K[free][:,free],permc_spec="MMD_AT_PLUS_A",diag_pivot_thresh=0,options=dict(SymmetricMode=True))
    seat=[(abs(r-16)<.02)&(X[:,2]>=a-1e-6)&(X[:,2]<=a+7+1e-6) for a in (267.,337.)]
    stress_mask=np.zeros(len(el),bool); zc=C[:,:,2].mean(1); stress_mask[(zc>294)&(zc<336)]=True
    out=[]
    for ang in (0,30,60,90):
        u=np.array([math.cos(math.radians(ang)),math.sin(math.radians(ang)),0])
        def solve(Rl,Ru):
            f=np.zeros((len(X),3))
            for m,R in zip(seat,(Rl,Ru)):
                w=np.maximum((X[m,:2]@u[:2])*np.sign(R),0); f[m]+=np.outer(R*w/w.sum(),u)
            U=np.zeros(N); U[free]=lu.solve(f.ravel()[free]); return U
        hi=100*(-40-Z[0])/70; U=solve(100-hi,hi); D2=U.reshape(-1,3)@u
        lo,up=D2[seat[0]].mean(),D2[seat[1]].mean(); shift=(lo+(up-lo)/70*(-40-Z[0]))/100
        hi=sum(F*(z-Z[0]) for F,z in ((100,-40),(16.5,129),(-130,354)))/70; U=solve(100+16.5-130-hi,hi)
        vm=[]
        for B in Bs:
            S=(B@U[dof][:,:,None])[:,:,0]@D
            vm.append(np.sqrt(.5*((S[:,0]-S[:,1])**2+(S[:,1]-S[:,2])**2+(S[:,2]-S[:,0])**2)+3*(S[:,3:]**2).sum(1)))
        vm=np.max(vm,0); out.append((shift,vm[stress_mask].max(),float(np.percentile(vm[stress_mask],99.5))))
    o=np.array(out); return mass,len(X),o
base={}
for h in [float(x) for x in sys.argv[2].split(",")]:
    for n in VAR:
        m,nn,o=run(n,h)
        if n=="intact": base[h]=(m,o)
        m0,o0=base[h]
        print(f"h{h} {n:9s} {m:6.2f} g saved {m0-m:5.2f} nodes {nn} | shift {o[:,0].max():.5f} mm/N, added {(o[:,0]-o0[:,0]).max():.5f} = {100*(o[:,0]-o0[:,0]).max()/.0426:.2f} % of c_total | vM mid max {o[:,1].max():.1f}, p99.5 {o[:,2].max():.1f} MPa",flush=True)
