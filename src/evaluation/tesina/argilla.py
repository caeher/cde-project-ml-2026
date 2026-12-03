"""Auditoría humana a ciegas en Argilla (sección 3.2 y Tabla 26 de la tesina): κ entre personas, humano–LLM y F1 con etiqueta humana.
Salida: reports/final/tesina_auditoria_argilla.json
"""
import pandas as pd, numpy as np, json, itertools, collections
from sklearn.metrics import cohen_kappa_score, f1_score, precision_recall_fscore_support, confusion_matrix
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]
# Exportación de Argilla publicada en Hugging Face: datasets/caeher/sv_validacion_v2
from huggingface_hub import hf_hub_download
d=pd.read_parquet(sys.argv[1] if len(sys.argv) > 1 else hf_hub_download('caeher/sv_validacion_v2', 'data/train-00000-of-00001.parquet', repo_type='dataset'))
D=str(R / 'data' / 'dataset') + '/'
ref=pd.concat([pd.read_csv(D+f,encoding='utf-8-sig').assign(conj=f[:-4]) for f in ['test_hilos.csv','val_hilos.csv']])
ref=ref.set_index('ID')
U={'53f1bd5a-cddc-442c-b4ba-141e26de7b47':'A1','2a4df086-430c-42bd-9456-75fe695a28a4':'A2','71f8b0e4-cc85-4d6c-acc1-1313834d0868':'A3'}
rows=[]
for _,r in d.iterrows():
    resp={U[u]:int(l) for u,l,s in zip(r['label.responses.users'],r['label.responses'],r['label.responses.status']) if s=='submitted' and l is not None}
    rows.append(dict(ID=r.id,conj=r['metadata.conjunto'][0],hilo=r['metadata.hilo'][0],**resp))
h=pd.DataFrame(rows).set_index('ID')
h['llm']=ref.loc[h.index,'label'].values
print('match ref ids', h.llm.notna().mean(), 'n',len(h))
out={}
names=['NT','OF','OD','AM']
# pairwise kappa
for a,b in [('A1','A2'),('A1','A3'),('A2','A3')]:
    m=h[[a,b]].dropna()
    if len(m)<10: continue
    k=cohen_kappa_score(m[a],m[b]); ag=(m[a]==m[b]).mean()
    pc={names[c]:round(cohen_kappa_score(m[a]==c,m[b]==c),3) for c in range(4)}
    out[f'{a}-{b}']=dict(n=len(m),kappa=round(k,3),acuerdo=round(ag,3),por_clase=pc)
# pooled first-two-responses kappa
def first2(r):
    v=[r[x] for x in ['A1','A2','A3'] if pd.notna(r[x])]; return v[:2]
p=h.apply(first2,axis=1); p1=p.str[0]; p2=p.str[1]
ok=p.str.len()>=2
out['pooled']=dict(n=int(ok.sum()),kappa=round(cohen_kappa_score(p1[ok],p2[ok]),3),acuerdo=round((p1[ok]==p2[ok]).mean(),3),
  por_clase={names[c]:round(cohen_kappa_score(p1[ok]==c,p2[ok]==c),3) for c in range(4)})
# human consensus: majority of submitted votes
def cons(r):
    v=[int(r[x]) for x in ['A1','A2','A3'] if pd.notna(r[x])]
    c=collections.Counter(v).most_common()
    if len(c)==1 or c[0][1]>c[1][1]: return c[0][0]
    return np.nan
h['hum']=h.apply(cons,axis=1)
out['consenso_humano']=dict(con_consenso=int(h.hum.notna().sum()),sin_consenso=int(h.hum.isna().sum()))
m=h.dropna(subset=['hum'])
out['llm_vs_humano']=dict(n=len(m),kappa=round(cohen_kappa_score(m.hum,m.llm),3),acuerdo=round((m.hum==m.llm).mean(),3))
pr,rc,f,s=precision_recall_fscore_support(m.hum,m.llm,labels=[0,1,2,3],zero_division=0)
out['llm_por_clase']={names[c]:dict(precision=round(pr[c],3),recall=round(rc[c],3),f1=round(f[c],3),n_humano=int(s[c])) for c in range(4)}
out['matriz_humano_x_llm']=confusion_matrix(m.hum,m.llm,labels=[0,1,2,3]).tolist()
out['dist_llm_muestra']=h.llm.value_counts().sort_index().to_dict()
out['dist_humano']=m.hum.value_counts().sort_index().to_dict()
for a in ['A1','A2','A3']:
    x=h.dropna(subset=[a]); out[f'{a}_vs_llm']=dict(n=len(x),acuerdo=round((x[a]==x.llm).mean(),3),kappa=round(cohen_kappa_score(x[a],x.llm),3),dist=x[a].value_counts().sort_index().astype(int).to_dict())
# models on test_hilos human subset, weighted by stratum (llm label) sampling fraction
th=pd.read_csv(D+'test_hilos.csv',encoding='utf-8-sig')
T=1.415
mods={'roberta':'RoBERTuito v3.6.0','v340':'RoBERTuito v3.4.0','mbert':'mBERT v2','xlmr_hateval':'XLM-R HatEval','xlmr_v2':'XLM-R v2'}
mt=m[m.conj=='test_hilos']
idx=th.reset_index().set_index('ID').loc[mt.index,'index'].values
N=th.label.value_counts(); nS=mt.llm.value_counts(); w=mt.llm.map(lambda c:N[c]/nS[c]).values
res={}
for k,nm in mods.items():
    P=np.load(f'{R}/runs/tesina_probs/{k}__testH.npy'); pred=P[idx].argmax(1)
    res[nm]=dict(f1_humano=round(f1_score(mt.hum,pred,average='macro'),4),f1_llm=round(f1_score(mt.llm,pred,average='macro'),4),
       f1_humano_pond=round(f1_score(mt.hum,pred,average='macro',sample_weight=w),4),f1_llm_pond=round(f1_score(mt.llm,pred,average='macro',sample_weight=w),4),
       f1_clase_humano=[round(x,3) for x in f1_score(mt.hum,pred,average=None,labels=[0,1,2,3])])
out['modelos_test_hilos']=dict(n=len(mt),res=res)
# bootstrap CI for roberta f1 human (weighted) by thread
rng=np.random.default_rng(42); P=np.load(f'{R}/runs/tesina_probs/roberta__testH.npy'); pred=P[idx].argmax(1)
hil=mt.hilo.values; uh=np.unique(hil); bs=[];bd=[]
P2=np.load(f'{R}/runs/tesina_probs/v340__testH.npy')[idx].argmax(1)
for _ in range(4000):
    sel=np.concatenate([np.where(hil==x)[0] for x in rng.choice(uh,len(uh))])
    bs.append(f1_score(mt.hum.values[sel],pred[sel],average='macro',sample_weight=w[sel]))
out['ic_roberta_f1_humano_pond_cluster']=[round(np.percentile(bs,2.5),3),round(np.percentile(bs,97.5),3)]
out['hilos_test']=len(uh)
json.dump(out,open(R / 'reports' / 'final' / 'tesina_auditoria_argilla.json','w'),indent=1,ensure_ascii=False)
print(json.dumps(out,indent=1,ensure_ascii=False))
h.to_csv(R / 'reports' / 'final' / 'tesina_auditoria_argilla_etiquetas.csv')
