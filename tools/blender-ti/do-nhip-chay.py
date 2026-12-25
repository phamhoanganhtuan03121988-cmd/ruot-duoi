import json,numpy as np
o=np.array(json.load(open('bob.json')))[:,0]; N=48; i1=34 # u<=.344 còn chạm đất
need=o[:i1]; a,b=need[-1],need[0]; T=np.empty(N); T[:i1]=need
va=0
for i in range(i1,N): q=(i-i1+1)/(N-i1+1); T[i]=a+(b-a)*q+4*q*(1-q)*.055
print('need',need[::3].round(3)); S=T.copy()
for _ in range(3): S=(np.roll(S,1)+2*S+np.roll(S,-1))/4
S[:i1]=np.maximum(S[:i1],need-.004) # không lún
t=S[::2].round(3).tolist(); print('BOB',t); f=np.interp(np.arange(N),np.arange(0,N+1,2),t+[t[0]]); print('lun max cm',((need-f[:i1]).max()*100).round(1),'ho max cm',((f[:i1]-need).max()*100).round(1)); json.dump(t,open('bob24.json','w'))
