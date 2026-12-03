# Instrucciones de la anotación automática (tercera ronda)

En la anotación de la tercera ronda hubo dos niveles:

- **Orquestador:** Claude Sonnet 5.5 organizó el trabajo. Repartió los lotes, lanzó a los anotadores y consolidó sus resultados.
- **Anotadores:** dos agentes Claude Haiku 5.5 (A y B) etiquetaron cada texto por separado. Una junta de cuatro agentes Haiku 5.5 resolvió los desacuerdos (dictamen C).

Su contenido fue el siguiente.

## Instrucciones al orquestador

```
Vas a coordinar la anotación a ciegas de los lotes data/annotation/threads/blind/ronda3/
lote_R3_*.csv (columnas ID,texto; 500 filas por lote) con subagentes Claude Haiku 5.5.

1. Lee completa la guía docs/guia_anotacion.md (v2.0). Es el criterio único de la anotación.

2. Por cada lote, lanza dos anotadores independientes:
   - Anotador A: recibe la guía completa.
   - Anotador B: recibe el resumen de casos límite (abajo).
   Ninguno ve la etiqueta del otro, las predicciones de ningún modelo ni etiquetas
   anteriores. Cada uno escribe solo en su propio directorio.

3. Instrucciones para cada anotador:
   - Lee cada texto completo tú mismo. No uses scripts, palabras clave ni reglas
     automáticas para clasificar.
   - Asigna exactamente una clase: 0 = No Tóxico, 1 = Lenguaje Ofensivo,
     2 = Discurso de Odio, 3 = Amenazas/Violencia.
   - Precedencia: Amenazas/Violencia > Discurso de Odio > Lenguaje Ofensivo > No Tóxico.
   - Aplica la convención sobre el discurso punitivo contra pandillas (§3.3) y los
     marcadores salvadoreños (§5): decide la intención y el destinatario, no la palabra.
   - En caso de duda genuina, elige la clase menos severa y marca seguro = 0
     (seguro = 1 si la clase es clara).
   - Escribe salida_<lote>a.csv o salida_<lote>b.csv con las columnas ID,label,seguro:
     una fila por texto, con los mismos ID y en el mismo orden del lote. Si el lote es
     largo, trabaja por bloques, sin omitir ni repetir filas.

4. Revisa que cada salida tenga todas las filas del lote. Si faltan textos, lanza un
   lote de rescate solo con los que faltan, para el mismo anotador.

5. Reúne en lotes de desacuerdo los textos en que A y B no coinciden y resuélvelos
   con una junta de cuatro agentes Haiku 5.5. Los cuatro reciben la guía completa y
   el léxico salvadoreño (data/sources/stage1_corpus/lexicon_salvadoreno.csv) y no
   conocen las etiquetas de A ni de B. Cada agente lee el texto y propone una clase
   con su justificación. Luego cada uno revisa las propuestas de los demás, y debaten
   según la guía hasta acordar una sola clase por texto. Esa decisión es el dictamen C
   (salida_<lote>c.csv, mismo formato ID,label,seguro; seguro = 0 si la junta no
   llegó a una decisión clara).

6. Consolida: si A y B coinciden, esa es la etiqueta. Si no, cuenta la etiqueta en que
   C coincide con A o con B. Si C no coincide con ninguno, el texto queda sin consenso
   y se excluye. Reporta la κ de Cohen entre A y B, global y por clase.
```

## Resumen de casos límite (anotador B)

```
Clases (exactamente una): 0 No Tóxico, 1 Lenguaje Ofensivo, 2 Discurso de Odio,
3 Amenazas/Violencia. Precedencia: 3 > 2 > 1 > 0.

- Amenazas/Violencia: amenaza explícita o implícita, incitación, deseo o celebración
  de daño físico contra personas. Contra pandilleros o detenidos: celebrar o desear
  daño, muerte o encierro como castigo, o llamarlos «escoria», «hay que exterminarlos»,
  «uno menos», «al CECOT y que se pudran», es 3. Pedir cárcel, juicio o deportación
  por vías legales sin desear daño es 0.
- Discurso de Odio: ataque, deshumanización o exclusión por origen nacional o
  migratorio, etnia, sexo y género, orientación sexual o identidad de género, religión
  o discapacidad. Políticos, pandilleros y aficionados no son grupo protegido.
- Lenguaje Ofensivo: insulto, vulgaridad dirigida o descalificación sin ese eje.
  Amenaza contra una institución sin personas = 1.
- No Tóxico: lo demás. La vulgaridad afectiva salvadoreña («qué verga, maje, qué alegre
  verte») es 0; lo que decide es la intención y el destinatario, no la palabra.
  Citar o denunciar odio ajeno es 0.
- En caso de duda genuina, elige la clase menos severa.
```

La guía completa que recibieron el orquestador, el anotador A y la junta es `docs/guia_anotacion.md` (v2.0). Sus casos límite se resumen en el Anexo A.
