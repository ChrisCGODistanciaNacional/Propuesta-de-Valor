# Auditoría de técnicas de venta · v3 (06/12/2026)

Pedido de Christopher: auditar las técnicas de «📚 Proceso y Técnica Venta», ponerlas en el paso correcto sin duplicar,
mejorar los ejemplos, sumar técnicas del mercado que funcionen en educación y abrir cada una en una ventana gráfica
(«🎬 Cómo se usa»: cuándo, la frase, el tono, la forma, la llamada de ejemplo con el truco resaltado, señal de que funcionó y qué evitar).

Catálogo: `sync/tecnicas_v3.py` · se aplica con `sync/aplicar_tecnicas_v3.py`. Los títulos de tec_01…tec_17 no cambian
(se cruzan con la pestaña 🏆 TECNICAS del archivo I).

## Hallazgos de la auditoría (16 técnicas)
| Técnica | Paso | Hallazgo | Qué se hizo |
|---|---|---|---|
| 🎁 Entregue algo antes (tec_15) | 1 | El ejemplo «te dejo la malla… dame una respuesta» deja la venta para después (choca con «todo en la misma llamada»). | El «regalo» se entrega en la llamada: simulación de convalidación o el dato que buscaba, y se pide el siguiente paso. |
| 🕊️ Sensación de control (tec_12) | 1 | «No tienes que decidirlo ahora» sin pedir nada a cambio suena a despedida. | Se entrega el control y en la misma frase se pide qué necesita resolver. |
| 👥 Prueba social (tec_05) | 1 | Bien ubicada; ejemplos genéricos. | Caso parecido al cliente (horario, ciudad) en una frase y de vuelta a él. |
| 🪞 Espejo (tec_09) | 2 | Los ejemplos mezclaban el espejo con el beneficio («…por eso aplica a este beneficio»): eso ya es paso 3. | Espejo puro: sus palabras + «¿cierto?» + pregunta. |
| ✅ Pequeños «sí» (tec_10) | 2 | Bien ubicada; las preguntas no salían de lo que dijo el cliente. | Cada «sí» nace de algo que él dijo; tres antes de proponer. |
| 🎯 Ancla un número mayor (tec_03) | 3 | La explicación hablaba de pensión/admisión en soles (precios en stand-by desde el 26/11). | Se ancla con valor (taller que se paga aparte, ciclo que empieza en marzo), sin montos. |
| 🛡️ Mata la objeción (tec_08) | 3 | Bien ubicada. | Solo la objeción principal, con sus palabras + «por eso». |
| 🎓 Como si ya fuera suyo (tec_07) | 3 | Bien ubicada. | Escena de su día con posesivos. |
| 📖 Historia de otro cliente (tec_13) | 3 | En el mapa de respaldo figuraba en paso 1 y paso 3 (duplicada). | Solo paso 3. |
| 📉 Costo de no decidir (tec_11) | 3 | Costo genérico (ascenso, título). | El costo sale del «¿por qué ahora?» del cliente. |
| 🧠 Que concluya él (tec_01) | 4 | Bien ubicada. | Su respuesta se convierte en el argumento de cierre. |
| 🔀 Promueve la decisión (tec_04) | 4 | Bien ubicada. | «¿Hoy o mañana?» con la evaluación de admisión. |
| ⏳ Escasez verdadera (tec_06) | 4 | Bien ubicada. | Solo con dato vigente; si no lo tienes, no se usa. |
| ❓ Lo que falta para cerrar (tec_14) | 4 | Bien ubicada. | «Aparte de eso… lo único»: aísla. |
| 📅 Próximo paso (tec_16) | 4 | El ejemplo «¿Te llamo mañana para ver si…?» contradice la regla de la misma llamada. | El próximo paso es la fecha y hora de su evaluación, registrada en la llamada. |
| 🐛 Bichito de la curiosidad (tec_17) | 4 | Bien, pero sin dejar claro que primero se intenta cerrar. | Primero cerrar; solo si no puede, hora exacta + beneficio guardado. |

También se corrigieron 3 respuestas modelo de «Practica este paso» que agendaban otra llamada.

## Técnicas nuevas (17), del mercado y adaptadas a admisión a distancia
- **Paso 1 · Ganar confianza:** 🚪 Permiso de dos minutos · 🎣 Gancho en diez segundos · 🔀 Entra por donde te abran · 🙋 ¿Para ti o para alguien más?
- **Paso 2 · Identificar necesidades:** 🔎 Las 4 preguntas SPIN (Rackham) · 🏷️ Ponle nombre a la emoción (etiquetado, Chris Voss) · ⏰ ¿Por qué ahora? · 📏 Del 1 al 10 · 🧾 Resumen puente
- **Paso 3 · Solucionar problemas:** 🔄 «Y eso para ti significa…» (característica → beneficio) · 💬 Siente · Sentí · Encontré · ❔ Devuelve la objeción con una pregunta (diagnosticar la objeción real) · 🆚 Elige tú el terreno de comparación · ✅ Cierre parcial
- **Paso 4 · Cerrar:** 🧮 Cierre resumen · 🤫 Pide y calla · 🪜 Llave en mano

Total: 33 técnicas (7 · 7 · 10 · 9). Las nuevas aún no tienen columna en 🏆 TECNICAS: para que el supervisor pueda marcarlas como dominadas, agregar una columna por técnica con su título exacto.

## Cómo no se duplican
- Paso 2 «Del 1 al 10» descubre qué falta para decidir; paso 3 «Devuelve la objeción» diagnostica la objeción vaga antes de responder; paso 4 «Lo que falta para cerrar» aísla el último obstáculo antes de pedir el paso.
- Paso 2 «Resumen puente» cierra la indagación; paso 3 «Cierre parcial» confirma que cada objeción quedó resuelta; paso 4 «Cierre resumen» recapitula los «sí» para pedir la acción.

## 06/12/2026 · columnas en 🏆 TECNICAS
- Archivo I › 🏆 TECNICAS: 17 columnas nuevas S:AI con el título exacto de cada técnica nueva (sin emoji; el cruce ignora mayúsculas, tildes y símbolos) y casillas sin marcar, mismo formato que la columna R.
- `sync/README.md` y `sync/build_data.py` documentan el rango `'🏆 TECNICAS'!A1:AJ60`.
- PENDIENTE: el texto de la tarea programada «08 · ⭐ Calidad → Propuesta de Valor» (trig_01JGB9znj7uVz6y6bGUgYbid) todavía lee `A1:Z60`; hay que cambiarlo a `A1:AJ60` (el cambio automático fue rechazado por permisos). Mientras tanto, las marcas de las 17 técnicas nuevas no llegan a la página.

## Pendiente · manuales de uso (Slides)
- Christopher (06/12): los 3 manuales son bonitos pero le faltan ejemplos gráficos de cómo se usa cada parte. Él hará correcciones en los decks primero; luego versión final con mockups/capturas de uso en los 3. Decks: Proceso de Gestión 14b87825…, Propuesta de Valor 35936f7d…, Biblioteca e95cf74a… (copia local /home/claude/manuales, gen.py).
