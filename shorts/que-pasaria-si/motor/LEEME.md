# Motor de montaje de la serie

`motor.py` arma todos los shorts de la serie. Lo propio de cada video está en su `montaje/short.json`.

- Voces de toda la serie (ElevenLabs, modelo eleven_v4): Narrador = "Juan Pablo" (`N.mp3`), Historiador = "Marcelo Ojeda" (`H.mp3`), ambas de la cuenta del canal. El Narrador abre con la pregunta y se alternan; no se usa ninguna otra voz. Se graban sin indicaciones de ánimo, con parecido 0,95 y estabilidad 0,6, para que suenen como las voces guardadas.
- Sonido: solo las dos voces y la música de fondo, sin efectos (`ambiente` en 0). El short 04 conserva un sonido suave de mar.
- Pistas de música, hechas en ElevenLabs: `musica-tension.mp3` (con percusión, 110 pulsos por minuto; shorts 01, 02 y 04) y `musica-calma.mp3` (piano y pulso suave, 84 pulsos por minuto, para temas de tono más relajado; short 03). Quedan guardadas en el historial de esa cuenta.
- Se ejecuta desde una carpeta que contenga `short.json`, las voces, la pista de música e `img/`.
- `short.json`:
  - `lineas`: personaje, pista, texto con `|` entre subtítulos, inicio de cada palabra en la pista y fin de la última.
  - `tomas`: por línea, `[palabra en que entra, imagen, zoom inicial, zoom final, foco inicial, foco final, efectos, etiqueta opcional]`. Cada foco es un punto `[x, y]` de 0 a 1.
  - Efectos: `lluvia`, `rayo`, `fuego`, `humo`, `niebla`, `polvo`, `smog` (con `londres` para el tono amarillo y `denso`), `sirena`, `temblor` (cámara que tiembla; con `leve`, menos), `reloj` (cuenta regresiva, definida en `cuenta`) y `tapa` (esquema de la inversión térmica, definido en `tapa`).
  - La imagen `BARRAS` dibuja el gráfico definido en `barras`, con dos o tres barras y una `nota` opcional bajo el título.
  - La imagen `ENERGIA` compara dos sismos definidos en `energia`: un punto y un círculo con áreas a escala. Los radios van en `radios` (chico y grande): cada grado de magnitud multiplica el área por 31,6. Sin `radios`, usa una diferencia de 4 grados. `y` e `ynota` mueven los textos.
  - La imagen `MAPA` dibuja un círculo de distancia con los puntos definidos en `mapa`.
  - `mar`: `[línea inicial, línea final, "ola" o "lejos"]`, para el ruido del maremoto o un oleaje suave.
  - `musica`: `pista` es el archivo y `tramos` los trozos que se usan, `[inicio, fin]` en segundos de la pista, o un número para dejar un silencio; así el golpe cae en el corte que uno quiera. Volumen en dB: `pausa` es la música respecto de la voz cuando nadie habla; `voz`, cuánto más baja mientras hablan; `ambiente`, el volumen de los efectos. La curva solo afecta a la música.
  - `pausas`, `etiquetas`, `titulos`, `tormenta` y `calma` (de qué línea a qué línea suena cada ambiente).
- Las voces van tal como salen de ElevenLabs: el motor no las acelera, filtra ni comprime, solo les ajusta un volumen fijo. Si el short pasa de un minuto, se recorta el guion.
- Uso: `motor.py plan` (tiempos), `motor.py foto 3.5` (cuadro de prueba), `motor.py audio` (mezcla), `motor.py render` (tramos de video en `seg/`).
- Unir: `ffmpeg -f concat -safe 0 -i seg/l.txt -i mezcla.wav -map 0:v -map 1:a -c:v libx264 -crf 24 -maxrate 6M -bufsize 12M -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart -shortest salida.mp4`
- Los audios, las imágenes y los videos no están en el repositorio.
