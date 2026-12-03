# Revalidación humana a ciegas del corpus de la Etapa I (noviembre de 2026)

Este directorio documenta la repetición de la validación humana del corpus de la Etapa I. La tesina y el paper la citan con κ = 0.649.

## Por qué se repitió

El informe de la Etapa I reporta 79.0 % de acuerdo y κ = 0.467. Los registros individuales de aquella validación no se conservaron, así que esas cifras no pueden verificarse. Por eso, dos integrantes del equipo volvieron a etiquetar una muestra del corpus.

## Procedimiento

- **Muestra:** 524 registros del corpus depurado de la Etapa I, estratificados por la clase original con 131 por clase: No Tóxico (NT), Lenguaje Ofensivo (OF), Discurso de Odio (OD) y Amenazas/Violencia (AM). De ellos, 325 son de X y 199 de Facebook.
- **Revalidadores:** Willian Chávez y Cristian Escalante, con 262 registros cada uno. Ningún registro se asignó a la persona que lo había etiquetado en la Etapa I.
- **A ciegas:** cada revalidador vio solo el texto, en una hoja de Excel con las cuatro clases. No vio la etiqueta original ni quién la puso. La clave para unir las respuestas con la etiqueta original quedó fuera de las hojas.
- **Criterio:** la Guía de anotación v2.0 (`docs/guia_anotacion.md`). En caso de duda genuina se eligió la clase menos severa, y se marcó la columna `duda`.

## Archivo `revalidacion_etapa1_524.csv`

| Columna | Contenido |
|---|---|
| `id_etapa1` | ID del registro en el corpus de la Etapa I |
| `codigo` | Código de la muestra (`E1-<fila>`) |
| `plataforma` | X o Facebook |
| `etiqueta_original` | Etiqueta de la Etapa I (NT, OF, OD, AM) |
| `anotador_original` | Anotador de la Etapa I, codificado (E1-A, E1-B, E1-C) |
| `etiqueta_revalidacion` | Etiqueta nueva, puesta a ciegas |
| `revalidador` | Quién revalidó |
| `duda` | 1 si el revalidador marcó duda |
| `comentario` | Justificación breve del revalidador, cuando la dio |

El archivo no incluye el texto de las publicaciones, por los términos de uso de X y Facebook. El texto se entrega a investigadores que lo soliciten, como indica la tesina.

## Resultados

| | n | Acuerdo | κ de Cohen |
|---|---|---|---|
| Total | 524 | 73.7 % | 0.649 |
| Revalidó Cristian | 262 | 85.1 % | 0.778 |
| Revalidó Willian | 262 | 62.2 % | 0.422 |

κ por clase (uno contra el resto): NT 0.469, OF 0.683, OD 0.615, AM 0.836. El desacuerdo se concentró en comentarios futbolísticos que la Etapa I había etiquetado como Discurso de Odio.

Para recalcular:

```python
import pandas as pd
from sklearn.metrics import cohen_kappa_score
d = pd.read_csv("revalidacion_etapa1_524.csv")
print(cohen_kappa_score(d.etiqueta_original, d.etiqueta_revalidacion))  # 0.649
```
