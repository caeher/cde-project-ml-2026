"""Prueba pareada de la FPR entre RoBERTuito v3.6.0 y XLM-R Large con HatEval en la prueba principal (sección 5.12).
Bootstrap por texto y por hilo de la diferencia de FPR, y McNemar sobre los textos No Tóxico.
Requiere runs/tesina_probs (src/evaluation/tesina/inferir.py roberta xlmr_hateval).
"""
import sys, json
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import binomtest
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R))
from src import paths as P

th = pd.read_csv(P.DATASET / 'test_hilos.csv', encoding='utf-8-sig')
bk = pd.concat([pd.read_csv(P.FROZEN_BANK / f'{k}.csv') for k in ['migrantes', 'externo2', 'militares', 'xenofobia']], ignore_index=True)
y = np.concatenate([th.label.values, bk.label.values]).astype(int)
cl = np.concatenate([np.where(th.hilo.str.startswith('busqueda_'), 'j_' + th.ID.astype(str), th.hilo), 'b_' + bk.hilo.astype(str)])
pred = lambda k: np.concatenate([np.load(R / 'runs' / 'tesina_probs' / f'{k}__{s}.npy') for s in ('testH', 'banco')]).argmax(1)
a, b = pred('roberta'), pred('xlmr_hateval'); nt = y == 0
fa, fb = (a != 0) & nt, (b != 0) & nt
n10, n01 = int((fa & ~fb).sum()), int((~fa & fb).sum())
rng = np.random.default_rng(42); idx = np.where(nt)[0]
bt = [fb[s].mean() - fa[s].mean() for s in (rng.choice(idx, len(idx)) for _ in range(4000))]
uc = np.unique(cl); g = {c: np.where(cl == c)[0] for c in uc}; bh = []
for _ in range(4000):
    s = np.concatenate([g[c] for c in rng.choice(uc, len(uc))]); m = nt[s]; bh.append(fb[s][m].mean() - fa[s][m].mean())
out = {'fpr_roberta': float(fa[nt].mean()), 'fpr_xlmr_hateval': float(fb[nt].mean()), 'diferencia': float(fb[nt].mean() - fa[nt].mean()),
       'ic_texto': np.percentile(bt, [2.5, 97.5]).round(3).tolist(), 'ic_hilo': np.percentile(bh, [2.5, 97.5]).round(3).tolist(),
       'solo_roberta': n10, 'solo_xlmr': n01, 'p_mcnemar': float(binomtest(n10, n10 + n01).pvalue), 'n_no_toxico': int(nt.sum()), 'conglomerados': len(uc)}
print(json.dumps(out, indent=1))
json.dump(out, open(R / 'reports' / 'final' / 'tesina_prueba_fpr.json', 'w'), indent=1)
