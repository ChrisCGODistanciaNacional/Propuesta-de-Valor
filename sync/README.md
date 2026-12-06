# Sincronización de `data.json`

La página lee `data.json` (misma carpeta) para mostrar el diagnóstico por asesor. Este folder tiene todo lo que hace falta para regenerarlo; lo corre una tarea programada de Claude (11:00 y 18:00, hora de Lima) con los accesos de Christopher.

## Fuentes

| Archivo de entrada (`sync/inputs/`, no se sube al repo) | Rango que se lee | Spreadsheet |
|---|---|---|
| `feedback.json`  | `'🔰FEEDBACK'!A1:AB2000` | Archivo I · `1SJAgbcxpVXpRZ6_Vb4_VW1Pl9BJZMyR8cTH-hmvgdEE` (desde el 12/10/2026 trae una columna de Fortaleza y una de Oportunidades por etapa) |
| `tecnicas.json`  | `'🏆 TECNICAS'!A1:AJ60`  | Archivo I |
| `gen.json`       | `'🔰GEN'!A1:J56`        | Archivo I (tablero: lista de asesores del ranking; su mes en B6 solo se usa para avisar) |
| `ingmat.json`    | `'🧮ING/MAT'!A1:AW3000` | Archivo I (ingresantes/matriculados: matrículas del **mes en curso** por asesor con la misma fórmula del tablero — AE≠"PAGO PENDIENTE", E≠"DEVOLUCIÓN", AU=mes o AP=mes — pero siempre con el mes actual, aunque el tablero esté en otro mes) |
| `metas.json`     | `'🧮GC'!A1:J400`      | Archivo I (meta mensual de matrículas por asesor y mes) |
| `diasem.json` (opcional) | `'🔰DIA/SEM'!A19:IF23` | Archivo I (solo respaldo si falta gen.json) |
| `dashboard.json` | `'DASHBOARD'!B5:O90`    | Matriz_CGO_Distancia_2027-I · `1MaiDiBNBicpttRJs2oSAyKvbAD0nI963anN9wfYoeOM` (cuartil de calidad, mapa de calor, focos) |
| `checklist.json` (opcional) | `'✅ CHECKLIST'!A1:AZ80` | Archivo I (validación manual del supervisor) |

Cada archivo es el JSON tal cual lo devuelve el conector de Google Sheets (`{"range": ..., "values": [[...]]}`).

## Pasos

1. Guardar los rangos en `sync/inputs/`.
2. `python3 sync/build_data.py` → escribe `data.json` y `sync/pending.json`.
3. Si `pending.json` trae `casos` o `checklist` pendientes, Claude los escribe en `sync/casos_cache.json` / `sync/checklist_cache.json` (ver formato abajo) y vuelve a correr el paso 2.
4. Commit y push de `data.json` + los cachés.

## Formato de 🔰FEEDBACK (desde el 12/10/2026)

- Columnas por etapa: `Ganar confianza (15%) - Fortaleza`, `… - Oportunidades` (y lo mismo para Identificar necesidades, Solucionar problemas y Cerrar), más `FECHA DE EVA.` (fecha de la evaluación). Ya no se usan `Fortaleza principal`, `Brecha principal`, `FORTALEZAS` ni `OPORTUNIDADES`.
- **Regla para el área de calidad**: cada observación va en la columna de SU etapa; el comentario general va en `Evidencia / observación`. Una evaluación con texto solo en las columnas de "Cerrar" se lee como observación de Cerrar.
- Evaluaciones anteriores al cambio: sus textos generales quedaron en las columnas de "Cerrar"; el script las reconoce (fecha anterior al 13/10/2026 y solo "Cerrar" con texto) y usa `sync/legacy_feedback.json` (copia del formato anterior) para recuperar la fortaleza y brecha principal que etiquetó el supervisor.
- Por asesor y etapa el script deja `fortaleza`, `oportunidad`, `conclusion` (síntesis escrita por Claude para "Lo que observó tu supervisor"), `foco` (brecha principal: la etapa con oportunidad de menor %) y `fortalezaPrincipal`.

## Qué calcula `build_data.py`

- Historial por asesor ordenado por fecha (la "última llamada" es la más reciente por fecha, no la última fila).
- Por etapa: `pct` (última), `prev` (anterior), `delta`, `avg` (promedio de todas sus evaluaciones).
- Calidad promedio y cuartil (Q4 ≤ 74 · Q3 75–84 · Q2 85–94 · Q1 ≥ 95) desde la Matriz (o calculado si el asesor no está en ella).
- Matrículas del mes en curso contadas desde 🧮ING/MAT (el tablero 🔰GEN solo da la lista de asesores; si su selector de mes quedó en otro mes, no afecta), meta por asesor desde 🧮GC; el cuartil de matrículas es **relativo al equipo** (QUARTILE.INC de las matrículas del mes: Q1 ≥ percentil 75, Q2 ≥ mediana, Q3 ≥ percentil 25, Q4 el resto), igual que la columna "Cuartil" del tablero — `AVANCE_MODO = 'tablero'`. Respaldos con 🔰DIA/SEM: `'ritmo'` (meta prorrateada) o `'mes'` (umbral fijo Q1 ≥ 100 % · Q2 80–99 · Q3 70–79 · Q4 < 70). Cuadrante = cruce de ambos (🟢 verde, 🟡 amarillo, 🟠 naranja, 🔴 rojo); nivel gamificado en la página: 🌱 Promesa › ✨ Talento › ⭐ Estrella › 👑 Leyenda.
- Ranking: primero el cuadrante (🟢 › 🟡 › 🟠 › 🔴), dentro de cada uno el promedio entre calidad y avance (el avance cuenta hasta 150 %).
- Checklist: se leen las últimas 3 llamadas evaluadas de cada asesor (`VENTANA_CHECKLIST`); un ítem queda ✅ si la lectura más reciente que lo menciona dice "ok", 🔸 si dice "pendiente", y ◻️ si ninguna de las 3 lo menciona (si estaba ✅ en una llamada más antigua, se marca como retirado).
- Bloque `equipo`: mapa de calor (pauta), foco cualitativo, oportunidad, distribución por cuartiles, listas por cuadrante, ranking completo.
- Nombres: alias explícitos (`ALIASES`) + cruce por parecido (p. ej. "JOSTYN FLORES SOLANO" ↔ "Justyn Flores Solano"); el nombre canónico es el de 🔰FEEDBACK.

## Reglas de contenido (speeches de caso y textos de la página)

- **Precios en STAND-BY (26/11/2026)**: ningún ejemplo, opción, práctica ni técnica explica el precio, las cuotas o montos en soles. En su lugar se motiva con los ganchos (Ciclo Nexus, Taller de Excel certificado, Taller de Claude) y con que hay descuentos vigentes, para crear urgencia y decidir en la misma llamada. Cuando Christopher lo reactive, como máximo UN ejemplo explicará el precio. Plantillas en `sync/casos_genericos.json` (opciones sin precio).

- **Becas**: no se dan en el primer ciclo; desde el 2.º ciclo son concursables (semibeca por excelencia) solo si el alumno mantiene buen promedio. Nunca abrir ni preguntar por becas como gancho ("¿buscas una beca?") ni ofrecerlas como beneficio del primer ciclo: si el prospecto las menciona, responder con claridad y como motivación ("desde el segundo ciclo, si mantienes buen promedio, concursas a una semibeca"); si no, no tocar el tema.
- Nunca inventar montos, descuentos, fechas concretas ni beneficios: solo datos de la observación del supervisor o reglas generales presentes en `index.html`.

## Formato de los cachés

`casos_cache.json` (clave: `"<nombre del asesor>|<stage>"`, una entrada por etapa con texto del supervisor):
```json
{"stage": "paso3", "base": "<12 hex>", "conclusion": "síntesis de 1–2 frases de lo que observó el supervisor en esa etapa",
 "tecId": "tec_08", "tipo": "speech", "porQue": "...", "speech": "...",
 "dialogo": [{"quien": "asesor", "texto": "..."}, {"quien": "cliente", "texto": "..."}, {"quien": "asesor", "texto": "..."}]}
```
Toda etapa con texto necesita `conclusion`; `tecId/porQue/dialogo/speech` solo cuando la etapa tiene oportunidad (`pending.casos[].necesita` = `conclusion` o `conclusion+caso`).
`dialogo` es la conversación de ejemplo tipo WhatsApp (asesor a la izquierda, cliente a la derecha): 3 turnos del asesor (los párrafos del speech) con 2–3 respuestas cortas y realistas del cliente entre medio, coherentes con la observación del supervisor. `speech` = solo los turnos del asesor unidos por línea en blanco (es lo que copia el botón). Para `tipo: "accion"` no hay diálogo.
`checklist_cache.json` (clave: `base` de la LLAMADA evaluada = hash de asesor + fecha + textos):
```json
{"asesor": "Diana Carol Taipe Rojas", "fecha": "06/10/2026", "items": {"paso1_1": {"estado": "ok|pendiente|sin_evidencia", "evidencia": "..." }}}
```
`base` lo entrega `pending.json`; si la evaluación cambia, cambia la `base` y esa llamada (o etapa) vuelve a quedar pendiente. Las llamadas sin texto del supervisor no se piden: quedan sin evidencia.

## Tablero DIV-PRE · pestaña «Asesor Prueba» (desde el 14/10/2026)

`python3 sync/export_tablero.py` (después de `build_data.py`) reduce `data.json` a un documento por asesor (`sync/out/tablero/a-<slug>.json`, con etapas, foco, conclusiones, técnica, checklist e historial de evaluaciones) más `equipo.json`, y deja la lista en `sync/out/tablero/_index.json`. La tarea programada los sube con la herramienta ArtifactData (`action: batch`, `op: set`, colección `calidad`, `file_path` de cada archivo) a la base de datos del tablero `https://claude.ai/artifact/A6ZRmsZQJsjgBsE6wKNSXk`. El tablero cruza cada documento con sus asesores por nombre. `sync/out/` no se sube al repo.


## Hallazgos de calidad (⚙️ → 🔎 Ver hallazgos)

- `build_data.py` cuenta solo (sin criterio) los temas que más se repiten en las oportunidades de calidad,
  en los últimos 7 días y acumulado (`hallazgos.conteos` en data.json).
- La lectura cualitativa la escribe la tarea programada en `sync/hallazgos_cache.json` una vez al día
  (corrida de la tarde): titular, acciones de la semana e ítems por tipo (`mania`, `mala_practica`,
  `mala_costumbre`, `buena_practica`, `nueva_tecnica`) con `titulo`, `queVimos`, `veces`, `asesores`,
  `ejemplo`, `porQueImporta`, `accion` y `tecnica` (id de db.tecnicas o null).
- En los ítems negativos los nombres van solo en `asesores` (la página los muestra únicamente en modo edición).
- Fuentes: observaciones de 🔰FEEDBACK + auditorías en `sync/auditorias/` + fichas de la Propuesta de Valor,
  técnicas y mensajes de la Biblioteca de Mensajes como referencia de lo correcto.

## Conversaciones de ejemplo (casos_cache.json, casos_genericos.json, guion_inversion.md)

- **`sync/guion_conversaciones.md` es la doctrina de fondo y forma (Christopher, 03/11/2026) y manda sobre cualquier
  otra regla**: todo se resuelve en la misma llamada (nunca «¿ahora o más tarde?», «te llamo después» ni agendar otra
  llamada, ni con una segunda persona); el inicio es corto con el nombre del asesor en la primera frase y una pregunta
  puente; en paso 1, 2 y 3 nunca se despide, se transfiere a la encuesta ni se cierra la llamada: cada etapa termina con
  la pregunta que abre la siguiente; cada frase del asesor nace de lo que dijo el cliente e implica su vida personal;
  motivadores variados (meta personal, tiempo, Nexus/Excel, certificaciones progresivas, historia de otro alumno,
  control, pertenencia) y validaciones alternadas, no solo el descuento y «¿te hace sentido?»; la inversión se explica
  normal → conceptos → con beneficio, con el 10 % desde la primera cuota. Las 3 opciones de cada caso son 3 caminos
  distintos (en paso 1, uno es un abordaje alternativo). La tarea programada lo lee antes de escribir casos (pending.json
  lo recuerda en `LEER_PRIMERO`).

- Cada etapa con oportunidad lleva 3 formas de llevar la MISMA situación (`dialogo`/`speech` = opción 1; `variantes` = 2 más).
- `sync/guion_inversion.md` es el guion del supervisor para los casos de precio/inversión (tema `inversion`): pocos
  números, el ahorro de S/530 como gancho, Nexus y Taller de Excel sin costo por matricularse, y cierre en la misma
  llamada hacia la evaluación de admisión: «¿qué fecha podrías rendirla con normalidad, hoy o mañana, y accedes al beneficio?»
  (virtual, desde computadora o laptop con cámara); nunca «te llamo mañana».
- `sync/casos_genericos.json`: situación frecuente por etapa (con 3 opciones) para etapas < 75 % sin observación de calidad.

## Limpieza de lo que escribe calidad (17/11/2026, Christopher)

- **«✨ ENFOQUE DE MEJORA»**: es un cierre general que calidad pega al final de la columna de Cerrar. El script lo separa (`separar_enfoque`) y lo deja en `analisis[asesor].enfoque`; la página lo muestra solo en el paso foco de la última auditoría. El hash de la llamada (checklist) usa el texto tal cual, así que los cachés no se pierden.
- **Comentario copiado de otra evaluación**: si el saludo de «Evidencia / observación» nombra a otro asesor del equipo («¡Hola, Angelo!» en la fila de Jorge Luis), los textos de esa fila no se muestran (`_textoAjeno`), se avisa en `alertasDatos` y la página indica que se pidió corrección. El puntaje sí se usa.
- **Patrones del historial** (`stages[paso].patrones`): por etapa, los temas que se repiten en 2 o más auditorías del asesor, en lo que hizo bien (`TEMAS_BIEN`) y en lo que debe mejorar (`TEMAS_MEJORA`), con «n de total» y si aparece en la última.
- En la página, la tarjeta de auditoría quedó: 🔍 Lo que escuchó tu supervisor (bien / mejorar / enfoque / lo que se repite) · 📋 Lo que faltó del checklist + 💬 Preguntas para usar en este paso · 🏆 Cómo mejorarlo (técnica recomendada con su explicación y las conversaciones). «Recomendaciones que quedan» se retiró.
- Conversaciones: prohibido convertir la cuota en «soles al día» (ver `guion_conversaciones.md` y `guion_inversion.md`).

## Patrones v2 y casos de práctica por paso (20/11/2026, Christopher)

- `sync/patrones.py` define **señales propias de cada etapa** (por ahora Identificar necesidades): lo que repite mal, lo que repite bien y lo que calidad anotó en esa columna pero es de otro paso (inversión, admisión…). El total son las auditorías con texto en esa etapa. La página muestra bien / mal en dos columnas y marca «📍 Aquí se concentra» en la señal mala más repetida.
- `sync/practica_cache.json` (`"<asesor>|<paso>"`): «Lo que falló en tus llamadas y cómo resolverlo» = hasta 3 llamadas reales (qué pasó, qué falló de ese paso, diálogo corto que lo resuelve, regla) + 1 situación simulada. Se pide en `pending.json → practica` para la etapa foco o con menos de 75 %; mientras no se reescribe, se muestra la versión anterior.
