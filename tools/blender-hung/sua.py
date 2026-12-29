re_=np.min([np.linalg.norm(h-c,axis=1) for c in C],0); ax_=abs(h[:,0]); x_,y_,z_=h.T
wS=ss(1.25*R,1.7*R,re_)*(1-ss(24,17,ax_)*ss(-54,-48,z_)*ss(-6,-16,z_))*(1-ss(36,27,ax_)*ss(-82,-76,z_)*ss(-44,-50,z_))*ss(62,50,y_)*ss(-112,-104,z_)*ss(75,60,z_)
h=smf(h,16,wS*.9)

dn_=ss(2,-5,z_); re_=np.min([np.linalg.norm(h-c,axis=1) for c in C],0); h=smf(h,30,ss(1.13*R,1.35*R,re_)*ss(2.1*R,1.7*R,re_)*dn_*ss(40,25,y_)*ss(14,20,ax_)*.9)
