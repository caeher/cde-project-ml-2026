"""Análisis estadísticos de la sección 5.12 de la tesina (Tablas 22 a 25): IC por texto y por hilo,
métricas por clase, comparaciones pareadas con Holm y FPR desagregada. Salida: reports/final/tesina_analisis.json
"""
import sys, os, json, numpy as np, pandas as pd
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R)); os.chdir(R)
from src import paths as P
from sklearn.metrics import f1_score, precision_recall_fscore_support, roc_auc_score, cohen_kappa_score
from scipy.stats import binomtest
from scipy.optimize import minimize_scalar
PR=str(R / 'runs' / 'tesina_probs'); rng=np.random.default_rng(42); NB=4000
D=P.DATASET; B=P.FROZEN_BANK
th=pd.read_csv(D/'test_hilos.csv',encoding='utf-8-sig'); bk=pd.concat([pd.read_csv(B/f'{k}.csv').assign(conj=k) for k in ['migrantes','externo2','militares','xenofobia']],ignore_index=True)
te=pd.read_csv(D/'test.csv'); va=pd.read_csv(D/'val.csv'); vh=pd.read_csv(D/'val_hilos.csv',encoding='utf-8-sig'); pr=pd.read_csv(P.AFFECTIVE_PROBE)
y=np.concatenate([th.label.values,bk.label.values]).astype(int)
cl=np.concatenate([np.where(th.hilo.str.startswith('busqueda_'),'j_'+th.ID.astype(str),th.hilo), 'b_'+bk.hilo.astype(str)])
jerga=np.concatenate([th.hilo.str.startswith('busqueda_').values,np.zeros(len(bk),bool)])
yv=np.concatenate([va.label.values,vh.label.values]).astype(int); yt=te.label.values.astype(int); af=(pr.tipo=='afectiva').values
MODS0={'roberta':'RoBERTuito v3.6.0','mbert':'mBERT v2','xlmr_hateval':'XLM-R Large HatEval (publicado)','xlmr_v2':'XLM-R Large v2 (comparador Tabla 16)','v340':'RoBERTuito v3.4.0'}
MODS={k:v for k,v in MODS0.items() if os.path.exists(f'{PR}/{k}__adv.npy')}
L=lambda m,s: np.load(f'{PR}/{m}__{s}.npy')
def f1m(a,b): return f1_score(a,b,average='macro',labels=[0,1,2,3],zero_division=0)
def prf(a,b): p,r,f,_=precision_recall_fscore_support(a,b,labels=[0,1,2,3],zero_division=0); return p,r,f
uc=np.unique(cl); idx_c={c:np.where(cl==c)[0] for c in uc}
def samples(kind):
    n=len(y)
    for _ in range(NB):
        if kind=='texto': yield rng.integers(0,n,n)
        else: yield np.concatenate([idx_c[c] for c in rng.choice(uc,len(uc))])
def boot(pred_list,stat,kind):
    out=[]
    for s in samples(kind): out.append(stat(*[p[s] for p in pred_list],y[s]))
    return np.array(out)
def ci(a): return [float(np.percentile(a,2.5,axis=0 if a.ndim==1 else 0)),float(np.percentile(a,97.5))] if a.ndim==1 else np.percentile(a,[2.5,97.5],axis=0).T.tolist()
def calib(p,T): z=np.log(np.clip(p,1e-12,1))/T; q=np.exp(z-z.max(1,keepdims=True)); return q/q.sum(1,keepdims=True)
def temp(p,yy):
    z=np.log(np.clip(p,1e-12,1))
    def nll(T): q=z/T; q=q-q.max(1,keepdims=True); return -(q-np.log(np.exp(q).sum(1,keepdims=True)))[np.arange(len(yy)),yy].mean()
    return float(minimize_scalar(nll,bounds=(0.5,5),method='bounded').x)
def ece(p,yy,b=15):
    c,k=p.max(1),p.argmax(1); e=0; bins=[]
    for lo in np.linspace(0,1,b+1)[:-1]:
        m=(c>lo)&(c<=lo+1/b)
        if m.any(): e+=m.mean()*abs((k[m]==yy[m]).mean()-c[m].mean()); bins.append([float(lo),float(lo+1/b),int(m.sum()),float(c[m].mean()),float((k[m]==yy[m]).mean())])
    return float(e),bins
def brier(p,yy): o=np.eye(4)[yy]; return float(((p-o)**2).sum(1).mean())
def mcnemar(a,b):
    bb=int((a&~b).sum()); cc=int((~a&b).sum()); return dict(b=bb,c=cc,p=float(binomtest(min(bb,cc),bb+cc,0.5).pvalue) if bb+cc else 1.0)
OUT={}; PRED={}; PROB={}
for m,nom in MODS.items():
    p=np.vstack([L(m,'testH'),L(m,'banco')]); pv=np.vstack([L(m,'val'),L(m,'valH')])
    T_fit=temp(pv,yv); T={'roberta':1.415,'v340':1.582}.get(m,1.0)
    pc=calib(p,T); k=p.argmax(1); PRED[m]=k; PROB[m]=pc
    pp,rr,ff=prf(y,k)
    r=dict(nombre=nom,n=len(y),f1=f1m(y,k),acc=float((k==y).mean()),prec=pp.tolist(),rec=rr.tolist(),f1_clase=ff.tolist())
    for kind in ['texto','hilo']:
        bs=boot([k],lambda a,yy:(lambda t:np.r_[t[2].mean(),t[0],t[1],t[2],(a[yy==0]!=0).mean()])(prf(yy,a)),kind)
        r[f'ic_{kind}']=dict(f1=ci(bs[:,0]),prec=ci(bs[:,1:5]),rec=ci(bs[:,5:9]),f1_clase=ci(bs[:,9:13]),fpr=ci(bs[:,13]))
    nt=y==0
    r['fpr']=float((k[nt]!=0).mean()); r['fpr_n']=[int((k[nt]!=0).sum()),int(nt.sum())]
    r['fpr_por_clase_predicha']={c:float((k[nt]==i).mean()) for i,c in zip([1,2,3],['OF','OD','AM'])}
    r['fpr_test_hilos']=float((k[:len(th)][th.label.values==0]!=0).mean()); r['fpr_banco']=float((k[len(th):][bk.label.values==0]!=0).mean())
    r['fpr_jerga_hilos']=[float((k[nt&jerga]!=0).mean()),int((nt&jerga).sum())]
    # test histórico por plataforma
    q=L(m,'test').argmax(1); r['f1_historico']=f1m(yt,q)
    for pl in te.Plataforma.unique():
        mk=(te.Plataforma==pl).values; r[f'historico_{pl}']=dict(n=int(mk.sum()),f1=f1m(yt[mk],q[mk]),fpr=float((q[mk&(yt==0)]!=0).mean()),n_nt=int((mk&(yt==0)).sum()))
    jt=te.n_jerga.fillna(0).values>0
    r['historico_fpr_jerga']=[float((q[(yt==0)&jt]!=0).mean()),int(((yt==0)&jt).sum())]; r['historico_fpr_sin_jerga']=[float((q[(yt==0)&~jt]!=0).mean()),int(((yt==0)&~jt).sum())]
    a=L(m,'probe').argmax(1); r['sonda']=dict(afectivas_ok=int((a[af]==0).sum()),n_af=int(af.sum()),insultos_ok=int((a[~af]!=0).sum()),n_ins=int((~af).sum()),fpr_afectivas=float((a[af]!=0).mean()))
    # calibración
    e0,_=ece(p,y); e1,bins=ece(pc,y); r['calibracion']=dict(T_usada=T,T_ajustada_val=T_fit,ece_sin=e0,ece_con=e1,brier_sin=brier(p,y),brier_con=brier(pc,y),bins=bins,
        ece_con_Tval=ece(calib(p,T_fit),y)[0],brier_con_Tval=brier(calib(p,T_fit),y))
    r['auroc']=float(roc_auc_score(y!=0,1-pc[:,0]))
    # umbral
    sw=[]
    for tau in np.round(np.arange(0.2,0.81,0.05),2):
        tox=(1-pc[:,0])>=tau; kk=np.where(tox,pc[:,1:].argmax(1)+1,0)
        sw.append(dict(tau=float(tau),f1=f1m(y,kk),fpr=float((kk[nt]!=0).mean()),recall_toxico=float((kk[~nt]!=0).mean()),rec_od=float((kk[y==2]==2).mean()),rec_am=float((kk[y==3]==3).mean())))
    r['umbral']=sw
    OUT[m]=r; print(nom,round(r['f1'],4),r['ic_texto']['f1'],r['ic_hilo']['f1'],'FPR',round(r['fpr'],3),'hist',round(r['f1_historico'],3),flush=True)
# pareadas
comp=[c for c in [('roberta','v340'),('roberta','mbert'),('roberta','xlmr_hateval'),('roberta','xlmr_v2'),('xlmr_hateval','mbert')] if c[0] in MODS and c[1] in MODS]
PAR={}
for a,b in comp:
    d=f1m(y,PRED[a])-f1m(y,PRED[b]); res=dict(delta=d)
    for kind in ['texto','hilo']:
        bs=boot([PRED[a],PRED[b]],lambda u,v,yy:f1m(yy,u)-f1m(yy,v),kind); res[f'ic_{kind}']=ci(bs); res[f'p_{kind}']=float(min(1,2*min((bs<=0).mean(),(bs>=0).mean())))
    res['mcnemar']=mcnemar(PRED[a]==y,PRED[b]==y); PAR[f'{a}_vs_{b}']=res
# Holm sobre McNemar (familia: 3 comparaciones de RoBERTuito con los demás + xlmr vs mbert)
ks=list(PAR); ps=np.array([PAR[k]['mcnemar']['p'] for k in ks]); o=np.argsort(ps); adj=np.zeros(len(ps)); run=0
for i,j in enumerate(o): run=max(run,(len(ps)-i)*ps[j]); adj[j]=min(1,run)
for k,v in zip(ks,adj): PAR[k]['mcnemar']['p_holm']=float(v)
psb=np.array([PAR[k]['p_hilo'] for k in ks]); o=np.argsort(psb); run=0; adj=np.zeros(len(ks))
for i,j in enumerate(o): run=max(run,(len(ks)-i)*psb[j]); adj[j]=min(1,run)
for k,v in zip(ks,adj): PAR[k]['p_hilo_holm']=float(v)
OUT['pareadas']=PAR; OUT['n_clusters']=dict(hilos=int(sum(1 for c in uc if not c.startswith('j_'))),tuits_jerga=int(sum(1 for c in uc if c.startswith('j_'))))
for k,v in PAR.items(): print(k,round(v['delta'],4),v['ic_texto'],v['ic_hilo'],v['mcnemar'])
json.dump(OUT,open(R / 'reports' / 'final' / 'tesina_analisis.json','w'),ensure_ascii=False,indent=1,default=float)
