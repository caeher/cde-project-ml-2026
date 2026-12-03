"""Escribe runs/mejor_b.args (receta B de Optuna) a partir de reports/improvement/optuna_cv_hilo.json.
pipeline_v360.ps1 y PLAN_mBERT.md leen ese archivo, y runs/ no se versiona."""
import json
from pathlib import Path
R = Path(__file__).resolve().parents[1]
m = json.load(open(R / 'reports' / 'improvement' / 'optuna_cv_hilo.json', encoding='utf-8'))['mejor']
(R / 'runs').mkdir(exist_ok=True)
a = f"--lr {m['lr']} --epocas {m['epocas']} --wd {m['wd']} --warmup {m['warmup']} --peso_hilos {m['peso_hilos']} --peso_clase_extra {m['peso_clase_extra']}"
(R / 'runs' / 'mejor_b.args').write_text(a, encoding='utf-8'); print(a)
