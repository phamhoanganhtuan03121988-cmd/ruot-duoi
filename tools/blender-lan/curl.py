# nắm tay: cuộn 4 ngón quanh khớp, gập ngón cái đè lên
GR=.74
def curl(o):
    p=co(o); e=np.empty(len(o.data.edges)*2,np.int64); o.data.edges.foreach_get('vertices',e); e=e.reshape(-1,2); d=np.array([.110,.084,-.99]); d/=np.linalg.norm(d); c=np.array([.3312,-.0216,.8452])+d*.042; l=np.array([-.253,-.961,-.11]); l-=d*(l@d); l/=np.linalg.norm(l); nm=np.cross(d,l)
    for s in (1,-1):
        sg=np.array([s,1,1]); r=p*sg-c; L,A,Nn=r@d,r@l,r@nm; side=(p[:,0]*s>0); fg=side&(L>.024)&(A<.038); lab=np.where(fg,np.arange(len(p)),-1); ee=e[fg[e[:,0]]&fg[e[:,1]]]
        while True:
            m=np.minimum(lab[ee[:,0]],lab[ee[:,1]]); old=lab.copy(); np.minimum.at(lab,ee[:,0],m); np.minimum.at(lab,ee[:,1],m)
            if (old==lab).all(): break
        ids=[k for k in np.unique(lab[fg]) if (lab==k).sum()>20]; ids.sort(key=lambda k:-A[lab==k].mean()); print('MIDfing',[(int((lab==k).sum()),L[lab==k].max().round(3)) for k in ids])
        kn=side&(L>-.004)&~fg&(A<.038)&(abs(Nn)<.05); own=np.full(len(p),-1); AC=np.array([A[(lab==k)&(L<.045)].mean() for k in ids])
        for i_,k in enumerate(ids): own[lab==k]=i_
        own[kn]=np.argmin(abs(A[kn][:,None]-AC[None]),1)
        for i_,k in enumerate(ids):
            v=own==i_; q1=lab==k; Lf=L[q1].max(); g=np.linspace(-.004,Lf+.004,200); sl=np.polyfit(L[q1],Nn[q1],2); cn=np.polyval(sl,np.maximum(L[v],0)); base=np.polyval(sl,0.)
            th=1.32*ss(-.004,.020,g)+1.62*ss(.40*Lf-.011,.40*Lf+.011,g)+.80*ss(.70*Lf-.009,.70*Lf+.009,g); th=th*GR*(.88,1,1.04,1.1)[i_]; dg=g[1]-g[0]; X=np.concatenate([[0],np.cumsum(np.cos(th[:-1])*dg)])+g[0]; Y=np.concatenate([[0],np.cumsum(np.sin(th[:-1])*dg)]); t=L[v]; off=Nn[v]-cn; tt=np.interp(t,g,th)
            af=np.polyfit(L[q1],A[q1],1); conv=-ss(.0,.03,t)*(np.polyval(af,t)-AC[i_])
            p[v]=(c+np.outer(np.interp(t,g,X)-np.sin(tt)*off*(1+.03*ss(.01,.03,t)),d)+np.outer(AC[i_]+(A[v]+conv-AC[i_])*(1+.08*ss(.01,.03,t)),l)+np.outer(base+np.interp(t,g,Y)+np.cos(tt)*off*(1+.03*ss(.01,.03,t)),nm))*sg
        r=p*sg-c; L,A,Nn=r@d,r@l,r@nm; tb=side&(A>.014)&(L<.008)&(L>-.075)&(own<0); b0=np.array([-.052,.030,.008]); v0=np.array([.055,.030,-.002]); v0/=np.linalg.norm(v0); v1=np.array([.056,-.006,.032]); v1/=np.linalg.norm(v1); an=math.acos(v0@v1); axr=np.cross(v0,v1); axr/=np.linalg.norm(axr)
        q=np.stack([L,A,Nn],1)[tb]-b0; w=ss(-.008,.026,q@v0)*ss(-.004,.003,A[tb]-(.024+(L[tb]+.04)*.45)); a_=an*w; co_,si_=np.cos(a_)[:,None],np.sin(a_)[:,None]; q2=q*co_+np.cross(axr,q)*si_+np.outer(q@axr,axr)*(1-co_)+b0; p[tb]=(c+q2@np.stack([d,l,nm]))*sg; print('MIDthumb',int(tb.sum()),round(an,2))
    hz=np.abs(p[:,2]-.80)<.075; dg=np.bincount(e.ravel(),minlength=len(p))
    for _ in range(2): S1=np.zeros_like(p); np.add.at(S1,e[:,0],p[e[:,1]]); np.add.at(S1,e[:,1],p[e[:,0]]); q=S1/dg[:,None]; p=np.where(hz[:,None],p+(q-p)*.30,p)
    setco(o,p)
