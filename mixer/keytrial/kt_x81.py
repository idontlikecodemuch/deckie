#!/usr/bin/env python3
"""Key look X81 (no verdict): when two keys are shown, can a second reader say which one? On F's songs where X79's rule shows
a pair and the stated key is one of the two (776). Every reading was already held; the trained tie-breakers are fitted
on F itself in ten folds, so they say what can be learned, not what could ship.
  python kt_x81.py"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kt_x74 as A, kt_x79 as X, kt_x78 as K, kt_x35 as X35, kt_x63 as K63
F=[str(s['id']) for s in X35.have()]; v2=K63.fmakv2(); y=np.array([v2[i] for i in F]); n=np.arange(len(y)); Z=np.load(A.cache('x74_F.npz')); w=np.load(A.cache('x75_first.npz')); whole,first=w['whole'],w['first']; R=np.load(A.cache('x76_F.npz'))['R']; ch=R[:,0]; E=np.load(A.cache('x35_read.npz')); C=np.load(A.cache('chunks_F.npz'))
P=X.blend(whole,ch,X.WEIGHTS); a,q,_,_=K.shown(P); one=P[n,a]>=X.CUTS[0]; two=~one&(P[n,a]+P[n,q]>=X.CUTS[1]); inside=(y==a)|(y==q); I=two&inside; t=(y==a).astype(float)
print('pairs shown',two.sum(),'right key inside',I.sum(),'first of the two right',round(100*t[I].mean(),1))
L=lambda p: np.log(np.maximum(p,1e-6)); d=lambda M: (M[n,a]-M[n,q])
lp=lambda M: M-np.logaddexp.reduce(M,1)[:,None]
votes=np.array([ (lambda c: np.mean(c[:,a[k]]>c[:,q[k]])-.5)(C['P'+i]) if 'P'+i in C.files else 0 for k,i in enumerate(F)])
end=np.array([ (lambda c: np.log(np.maximum(c[-1],1e-6))[a[k]]-np.log(np.maximum(c[-1],1e-6))[q[k]])(C['P'+i]) if 'P'+i in C.files else 0 for k,i in enumerate(F)]) if (C[C.files[0]]>=0).all() else np.array([ C['P'+i][-1][a[k]]-C['P'+i][-1][q[k]] if 'P'+i in C.files else 0 for k,i in enumerate(F)])
sc=lambda M: L(M) if (M>=0).all() else lp(M)
c=dict(blend=d(L(P)),shipped=d(L(whole)),chords=d(ch),chords_unordered=d(R[:,1]),**{'another model '+k:d(sc(E[k])) for k in ('1','2','3','400')},pieces_vote=votes,first20=d(L(first)),last_piece=end)
for k,v in c.items(): print(f'  {k:22s} alone picks right {100*np.mean((v[I]>0)==t[I]):.1f}')
kind=np.c_[(a%12!=q%12)&(a//12==q//12)&((q-a)%12==7),(a//12==q//12)&((q-a)%12==5),(a//12!=q//12)&(a<12),(a//12!=q//12)&(a>=12)].astype(float)
def fit(G,t,r):
    b=np.zeros(G.shape[1])
    for _ in range(30): m=1/(1+np.exp(-G@b)); b+=np.linalg.solve((G*(m*(1-m))[:,None]).T@G+r*np.eye(len(b)),G.T@(t-m)-r*b)
    return b
fold=np.random.default_rng(5).integers(0,10,len(y)); base=(c['blend']>0)
def judge(G,r,train):
    G=G/(G[train].std(0)+1e-9); s=np.zeros(len(y))
    for k in range(10): b=fit(G[train&(fold!=k)],t[train&(fold!=k)],r); s[fold==k]=G[fold==k]@b
    ok=((s>0)==t)[I]; return ok,s
def say(nm,ok): print(f'  {nm:52s} {100*ok.mean():.1f}  minus the blend',X.f(A.boot(ok.astype(float)-t[I])))
kn=lambda ks: np.c_[[c[k] for k in ks]].T
m4=['another model '+k for k in ('1','2','3','400')]
few=kn(['blend','shipped','chords','chords_unordered','pieces_vote','last_piece']+m4)
# a specialist: the picture lined up on each of the two keys
cand=Z['cand']; pa=(cand==a[:,None]); pq=(cand==q[:,None]); hv=pa.any(1)&pq.any(1); ia,iq=pa.argmax(1),pq.argmax(1); D1=Z['spectrum'][n,ia]-Z['spectrum'][n,iq]; D2=Z['inner'][n,ia]-Z['inner'][n,iq]; print('  both keys in the lined-up pictures',round(100*hv[I].mean(),1)); 
allp=inside&hv; I2=I&hv
def spec(nm,G,r,train):
    ok,s=judge(G,r,train); full=np.where(hv[I],ok,t[I]>0); say(nm,full); return s

for nm,ks in (('blend refitted alone',['blend']),('+ first 20 seconds only',['blend','first20']),('+ four more models (a second read)',['blend']+m4),('+ pieces and ending',['blend','pieces_vote','last_piece']),('+ everything but the first 20 seconds',list(c)[:0]+['blend','shipped','chords','chords_unordered','pieces_vote','last_piece']+m4)): say(nm,judge(np.c_[kn(ks),kind],1,I)[0])
spec('specialist on the two pictures, close calls, no opening',np.c_[D1,D2,kind,few],300,I2)
spec('the same, leads under 2',np.c_[D1,D2,kind,few],300,allp&(np.abs(c['blend'])<2))
e=np.mean([c[k] for k in m4],0); print('four models averaged, alone',round(100*np.mean((e[I]>0)==t[I]),1)); al=np.mean([((c[k]>0)==t)[I] for k in m4+['shipped','chords']],0); print('all six readers wrong together on',round(100*np.mean(al==0),1),'of pairs; all right',round(100*np.mean(al==1),1))
for nm,m in (('fifths',kind[:,:2].any(1)),('relatives',kind[:,2:].any(1))): print(nm,(I&m).sum(),'first right',round(100*t[I&m].mean(),1))
