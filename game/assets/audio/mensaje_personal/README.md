# Audio del mensaje personal

Este es el audio real del mensaje secreto del sol. **No se genera audio ficticio,
TTS ni música de reemplazo**: el juego espera un archivo entregado por la persona
que prepara la sorpresa.

## Cómo agregarlo

1. Copiá el archivo en esta carpeta con uno de estos nombres:
   - `mensaje.mp3`
   - `mensaje.wav`
   - `mensaje.ogg`

2. El juego lo detecta automáticamente al abrir la ventana de la contraseña.

También podés asignar una ruta exacta en `game/config.js`:

```js
secretMessage: {
  audioFile: "./assets/audio/mensaje_personal/mensaje.mp3",
}
```

O pasar el archivo por URL (útil para pruebas locales):

```
http://localhost:8123/?audio=./assets/audio/mensaje_personal/mensaje.mp3
```

## Comportamiento

- Se reproduce completo y sin interrupciones después de validar la contraseña `solazo`.
- El ambiente sintetizado baja de volumen mientras dura el mensaje.
- La barra de progreso usa el tiempo real del archivo y el evento `ended`.
- Si el archivo no está disponible, el mensaje no se marca como reproducido.
  En desarrollo se muestra el aviso técnico y un botón para continuar sin audio;
  ese modo queda registrado como `audioSimulated` en el progreso.

Formatos soportados: MP3, WAV y OGG.
