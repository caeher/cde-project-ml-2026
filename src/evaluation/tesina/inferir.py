"""Probabilidades de cada modelo oficial en cada conjunto (runs/tesina_probs/<modelo>__<conjunto>.npy).
Uso: python src/evaluation/tesina/inferir.py roberta mbert xlmr_hateval xlmr_v2 v340
"""
import sys, os, time, numpy as np, pandas as pd, torch
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R)); os.chdir(R)
from src.features.normalization import normalizar
from src import paths as P
from transformers import AutoTokenizer, AutoModelForSequenceClassification
torch.set_num_threads(2)
OUT=str(R / 'runs' / 'tesina_probs'); os.makedirs(OUT,exist_ok=True)
D=P.DATASET; B=P.FROZEN_BANK
bk=pd.concat([pd.read_csv(B/f'{k}.csv') for k in ['migrantes','externo2','militares','xenofobia']],ignore_index=True)
SETS={'testH':pd.read_csv(D/'test_hilos.csv',encoding='utf-8-sig').texto_original,'banco':bk.texto_original,
 'test':pd.read_csv(D/'test.csv').texto_original,'val':pd.read_csv(D/'val.csv').texto_original,
 'valH':pd.read_csv(D/'val_hilos.csv',encoding='utf-8-sig').texto_original,'probe':pd.read_csv(P.AFFECTIVE_PROBE).texto,
 'adv':pd.read_csv(D/'test_adversarial.csv').iloc[:,0] if 'texto' not in pd.read_csv(D/'test_adversarial.csv').columns else pd.read_csv(D/'test_adversarial.csv').texto}
MOD={'roberta':['models/v3.6.0/semilla_42/modelo'],'mbert':[f'models/mbert-toxicidad-sv-v2/semilla_{s}/modelo' for s in (42,1337,2026)],
     'xlmr_hateval':['models/xlmr_hateval'],'xlmr_v2':['models/xlmr_large_v2'],'v340':['models/v3.4.0/semilla_42/modelo']}
@torch.no_grad()
def run(dirs,textos):
    tok=AutoTokenizer.from_pretrained(dirs[0]); tx=[normalizar(str(t)) for t in textos]; o=np.argsort([len(t) for t in tx]); acc=np.zeros((len(tx),4))
    for d in dirs:
        m=AutoModelForSequenceClassification.from_pretrained(d).eval(); out=np.zeros((len(tx),4))
        for i in range(0,len(tx),32):
            idx=o[i:i+32]; enc=tok([tx[j] for j in idx],truncation=True,max_length=128,padding=True,return_tensors='pt')
            out[idx]=torch.softmax(m(**enc).logits.double(),-1).numpy()
        acc+=out/len(dirs); del m
    return acc
for name in sys.argv[1:]:
    for s,t in SETS.items():
        f=f'{OUT}/{name}__{s}.npy'
        if os.path.exists(f): continue
        t0=time.time(); np.save(f,run(MOD[name],t.tolist())); print(name,s,len(t),f'{time.time()-t0:.0f}s',flush=True)
