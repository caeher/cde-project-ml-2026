# Análisis de la tesina y el paper

Estos scripts generan las cifras de la sección 5.12 de la tesina (Tablas 22 a 25), la auditoría humana de la Tabla 26 y la prueba pareada de la FPR.
Parten de los pesos publicados en Hugging Face, así que no hace falta reentrenar ningún modelo.

| Paso | Script | Salida |
|---|---|---|
| 1. Descargar los cinco modelos | `descargar_modelos.py` | `models/` |
| 2. Calcular las probabilidades de cada modelo en cada conjunto | `inferir.py roberta mbert xlmr_hateval xlmr_v2 v340` | `runs/tesina_probs/*.npy` |
| 3. IC por texto y por hilo, métricas por clase, pruebas pareadas con Holm y FPR desagregada | `analisis.py` | `reports/final/tesina_analisis.json` |
| 4. Prueba pareada de la FPR entre RoBERTuito y XLM-R Large con HatEval | `prueba_fpr.py` | `reports/final/tesina_prueba_fpr.json` |
| 5. Auditoría humana a ciegas en Argilla | `argilla.py` | `reports/final/tesina_auditoria_argilla.json` y `tesina_auditoria_argilla_etiquetas.csv` |

Todos los comandos se ejecutan desde la raíz del repositorio, por ejemplo:

```bash
python src/evaluation/tesina/descargar_modelos.py
python src/evaluation/tesina/inferir.py roberta mbert xlmr_hateval xlmr_v2 v340
python src/evaluation/tesina/analisis.py
python src/evaluation/tesina/prueba_fpr.py
python src/evaluation/tesina/argilla.py
```

`argilla.py` descarga la exportación de Argilla del dataset `caeher/sv_validacion_v2` de Hugging Face. También acepta, como argumento, la ruta de un archivo parquet local.

Los bootstrap usan una semilla fija (42) y 4,000 remuestreos. La prueba principal se agrupa en 80 conglomerados: los 15 hilos (9 de `test_hilos` y 6 del banco congelado) y cada uno de los 65 tuits de búsqueda de jerga como unidad propia.
