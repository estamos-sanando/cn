# Validación de las 13 pruebas obligatorias

Fecha: 16 de diciembre de 2026  
Entorno: Windows + Chromium, servidor local `python serve_game.py 8123`, URL `http://127.0.0.1:8123/?dev=1&v=14`.  
Suite estática: `python blender/scripts/stage10_qa_verifier.py` → **185 verificaciones, 0 errores**.

La corrida final se hizo con `localStorage` limpio para descartar residuos de pruebas anteriores. El audio entregado es `game/assets/audio/mensaje_personal/mensaje.mp3` (MP3 real con cabecera ID3, 101,25 segundos), normalizado a -16 LUFS para que la voz se escuche con claridad; el contenido es exactamente el mismo archivo entregado, sin regenerar ni reemplazar.

## Resultado general

| # | Prueba | Resultado | Evidencia |
|---|--------|-----------|-----------|
| 1 | El sol 3D aparece en escena 2 y reemplaza la pieza | ✅ PASS | [05_sol_escena2.jpeg](./capturas/05_sol_escena2.jpeg) |
| 2 | Hover: más brillo, partículas y «EL MENSAJE ESTÁ AQUÍ» | ✅ PASS | [06_sol_hover.jpeg](./capturas/06_sol_hover.jpeg) |
| 3 | Ventana de contraseña con textos y campo enmascarado | ✅ PASS | [07_password.jpeg](./capturas/07_password.jpeg) |
| 4 | Error exacto sin revelar la contraseña | ✅ PASS | [08_password_error.jpeg](./capturas/08_password_error.jpeg) |
| 5 | `solazo` aceptada con mayúsculas y espacios | ✅ PASS | [09_audio_reproduciendo.jpeg](./capturas/09_audio_reproduciendo.jpeg) |
| 6 | Audio personal completo hasta `ended` | ✅ PASS | [09_audio_reproduciendo.jpeg](./capturas/09_audio_reproduciendo.jpeg) |
| 7 | Cierre del mensaje y texto «El mensaje ha llegado a su destino» | ✅ PASS | [10_regreso_listo.jpeg](./capturas/10_regreso_listo.jpeg) |
| 8 | Sol habilitado solo después del mensaje + guarda anti-duplicado | ✅ PASS | [10_regreso_listo.jpeg](./capturas/10_regreso_listo.jpeg) |
| 9 | Regreso cinematográfico con flash y transición temporal | ✅ PASS | [11_transicion_solar.jpeg](./capturas/11_transicion_solar.jpeg) |
| 10 | Llegada al cumpleaños con Doc Brown y torta, sin mujer ni robot | ✅ PASS | [12_regreso_cumpleanos.jpeg](./capturas/12_regreso_cumpleanos.jpeg) |
| 11 | Diálogo de Doc Brown y narrador exactos | ✅ PASS | [12_regreso_cumpleanos.jpeg](./capturas/12_regreso_cumpleanos.jpeg) |
| 12 | Escena final sin mujer ni robot, con protagonista y Doc | ✅ PASS | [12_regreso_cumpleanos.jpeg](./capturas/12_regreso_cumpleanos.jpeg) |
| 13 | Cierre habilitado por la torta, velas apagadas y pantalla final | ✅ PASS | [13_cierre.jpeg](./capturas/13_cierre.jpeg) |

**Resumen: 13 pruebas completas, 0 pendientes.**

## Detalle técnico de lo verificado

1. **Sol 3D:** `solarMessage.root` visible en escena 2, `Interactive_TemporalPiece.visible === false`, luz puntual propia (`PointLight`) y rayos instanciados (`InstancedMesh`). No se cargó `visitor_future.glb`.
2. **Hover:** `hover === true`, `hoverAmount === 1`, opacidad de chispas `0.67`, hotspot visible con el texto `EL MENSAJE ESTÁ AQUÍ`.
3. **Contraseña:** título `UN MENSAJE PARA VOS`, subtítulo `Hay algo esperando del otro lado del tiempo`, instrucción exacta, `input[type=password]`, botones `DESBLOQUEAR` y `CANCELAR`.
4. **Error:** estado `PASSWORD_ERROR`, mensaje exacto `Esa no es la contraseña. El mensaje sigue protegido`, campo vacío y enmascarado.
5. **`solazo`:** se envió `  SoLaZo  `; estado `PASSWORD_ACCEPTED`, feedback `CONTRASEÑA CORRECTA`, subtítulo `Tenés un mensaje esperando`.
6. **Audio real:** el reproductor detectó `mensaje.mp3` y descartó los candidatos WAV/OGG inexistentes. La reproducción arrancó sola tras validar la contraseña, con desbloqueo silencioso dentro del mismo gesto para Safari/iOS, estado `AUDIO_PLAYING`, texto `REPRODUCIENDO MENSAJE...` y progreso real sobre 101,25 s. Se muestreó el avance en 1,5 s, 35,3 s, 65,3 s y 99,3 s sin cortes ni reinicios.
7. **Fin del mensaje:** el evento `ended` se disparó a los 101,25 s con el elemento en pausa y la barra al 100 %. El reproductor mostró `El mensaje ha llegado a su destino` y, tras 1,7 s, se ocultó y pasó a `RETURN_READY`. El progreso guardado quedó con `audioCompleted: true` y `audioCompletedAt`; en la corrida limpia no existe `audioSimulated`.
8. **Regreso:** `RETURN_READY`, `returnReady: true`, hint `TOCÁ EL SOL PARA REGRESAR`. Un segundo `handleSunReturn()` no cambia el estado `RETURN_TRANSITION`.
9. **Transición:** flash solar activo durante `RETURN_TRANSITION`; al terminar, escena 4 y estado `BIRTHDAY_RETURNED`.
10. **Llegada:** Doc Brown presente, torta presente, velas encendidas, sin `TemporalCompanion_Mesh`, sin `VisitorFuture_Mesh` y sin caché `visitor`.
11. **Diálogos:** Doc Brown `«¡Por fin! ¡Pensé que te habías perdido en otra época!»`; después el narrador con el texto exacto.
12. **Final:** el escenario no contiene mujer ni robot; protagonista y Doc siguen en escena.
13. **Torta:** hotspot `SOPLAR LAS VELAS`, velas ocultas tras la interacción, pantalla final abierta y `completed: true`.

## Sobre el modo desarrollo sin audio

La ruta de contingencia sigue existiendo para el caso de que el archivo falte: aviso `CONTENIDO PENDIENTE` solo con `?dev=1`, botón para continuar sin audio y registro de `audioSimulated` sin marcar `audioCompleted`. Fue validada antes de recibir el archivo y ya no forma parte del recorrido esperado.

No se creó ningún audio de reemplazo, TTS ni pista ficticia.
