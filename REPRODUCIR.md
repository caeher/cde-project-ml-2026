# Cómo reproducir los resultados

Esta guía reúne los pasos para reproducir los modelos y las cifras de la tesina *Análisis de discurso de odio en redes sociales en El Salvador* y de su paper. La versión que corresponde a esos documentos es el release [`v1.0-tesina`](https://github.com/caeher/cde-project-ml-2026/releases/tag/v1.0-tesina), archivado en Zenodo con DOI [10.5281/zenodo.24694234](https://doi.org/10.5281/zenodo.24694234).

Hay dos niveles:

- **Verificar** las cifras con los pesos publicados. No requiere GPU ni reentrenar (sección 3).
- **Reentrenar** los modelos desde los datos. Requiere una GPU de al menos 8 GB (sección 4).

## 1. Entorno

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Los scripts de `scripts/*.ps1` son para PowerShell en Windows. Cada uno indica en su encabezado qué comandos de Python ejecuta, así que pueden correrse también en Linux.

## 2. Datos

| Conjunto | Archivo | Textos |
|---|---|---|
| Entrenamiento (dataset v2.0.0) | `data/dataset/train.csv` | 20,028 |
| Validación | `data/dataset/val.csv` + `data/dataset/val_hilos.csv` | 2,773 |
| Prueba principal | `data/dataset/test_hilos.csv` + `data/evaluation/frozen_bank/*.csv` | 1,975 + 1,391 |
| Prueba histórica | `data/dataset/test.csv` | 460 |
| Batería adversarial | `data/dataset/test_adversarial.csv` | 144 |

El constructor del conjunto es `src/data/build_dataset_final.py`. `data/dataset/metadata.json` registra la composición, las huellas SHA-256 de las reservas de evaluación y la verificación de que ningún texto de entrenamiento aparece en validación ni en prueba. El historial de versiones está en `data/history/VERSIONS.md`.

**Anotación**

- Guía de anotación v2.0: `docs/guia_anotacion.md`.
- Instrucciones de los anotadores automáticos de la tercera ronda: `docs/prompts/anotacion_ronda3.md`.
- Lotes ciegos y salidas de los anotadores: `data/annotation/threads/blind/`. El consolidado se genera con `src/data/threads/consolidar_ronda3.py`.
- Auditoría humana a ciegas en Argilla: dataset `caeher/sv_validacion_v2` de Hugging Face.
- Revalidación humana de la Etapa I: `data/annotation/stage1/revalidacion_2026-11/`.

## 3. Verificar con los pesos publicados

| Modelo | Hugging Face |
|---|---|
| RoBERTuito v3.6.0 (modelo final) | [`cs21004/robertuito-toxicidad-sv`](https://huggingface.co/cs21004/robertuito-toxicidad-sv) |
| mBERT v2 (ensamble de 3 semillas) | [`caeher/mbert-toxicidad-sv-v2`](https://huggingface.co/caeher/mbert-toxicidad-sv-v2) |
| XLM-R Large con HatEval | [`TheArbite/xlmr-large-hateval-hate-speech-sv`](https://huggingface.co/TheArbite/xlmr-large-hateval-hate-speech-sv) |

Las revisiones exactas están en la Tabla 21 de la tesina. Para regenerar las cifras de la sección 5.12 (Tablas 22 a 26) y la prueba pareada de la FPR, sigue [`src/evaluation/tesina/README.md`](src/evaluation/tesina/README.md):

```bash
python src/evaluation/tesina/descargar_modelos.py
python src/evaluation/tesina/inferir.py roberta mbert xlmr_hateval xlmr_v2 v340
python src/evaluation/tesina/analisis.py
python src/evaluation/tesina/prueba_fpr.py
python src/evaluation/tesina/argilla.py
```

La comparación oficial de los modelos del equipo (Tabla 16) se repite con `scripts/evaluar_equipo_v2.ps1`.

## 4. Reentrenar

### RoBERTuito v3.6.0

1. Escribe la receta B de Optuna en `runs/mejor_b.args`:

   ```bash
   python scripts/crear_mejor_b.py
   ```

   La receta se lee de `reports/improvement/optuna_cv_hilo.json`: tasa de aprendizaje 3.92 × 10⁻⁵, 4 épocas, decaimiento 0.0060, calentamiento 11.6 %, peso de hilos 1.53 y factor de Odio y Amenazas 1.91.
2. Ejecuta los pasos 0 a 5 de `scripts/pipeline_v360.ps1`. Esos pasos:
   - arman `runs/val_v2.csv`;
   - entrenan el profesor con `src/train/entrenar_v5.py` y las semillas 42, 1337 y 2026;
   - ajustan su temperatura;
   - destilan tres estudiantes con `src/train/destilar.py` (α = 0.5, T = 1);
   - eligen la semilla por F1 en validación;
   - comparan el resultado con los criterios de adopción (`src/evaluation/comparar_v2.py`).

### mBERT v2

Son los pasos 6 y 7 de `scripts/pipeline_v360.ps1`. Comparan dos recetas fijadas antes de entrenar, eligen una solo con la validación y la entrenan con tres semillas. El plan está en `docs/improvement/PLAN_mBERT.md`.

### XLM-R Large con HatEval

Sigue [`notebooks/train/xlmr_hateval/README.md`](notebooks/train/xlmr_hateval/README.md). El notebook `ModeloFinal.ipynb` entrena con `data/external/hateval/train_merged_hateval.csv`. Los datos de HatEval tienen licencia CC BY-NC 4.0, así que el uso de este modelo debe limitarse a fines no comerciales.

## 5. Variaciones esperadas

Los entrenamientos fijan las semillas, pero el cómputo en GPU no es determinista. Por eso un reentrenamiento puede diferir en la tercera cifra decimal. La verificación con los pesos publicados (sección 3) sí reproduce las cifras de la tesina, salvo esas mismas diferencias de redondeo que la sección 5.12 explica.

## 6. Documentos

- Entregas de las etapas I y II: `docs/entregas/`.
- Informes técnicos de XLM-R (V4 y v5.1): `prototype/docs/`.
- Fichas e informes finales: `reports/final/`.
