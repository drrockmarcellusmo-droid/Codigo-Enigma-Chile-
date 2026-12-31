# Motor de montaje de la serie

`motor.py` arma cualquier short de la serie desde el 02. Lo propio de cada video está en su `montaje/short.json`.

- Voces desde el short 04 (ElevenLabs, modelo eleven_v4): Narrador = "Juan Pablo", Historiador = "Marcelo Ojeda", ambas de la cuenta del canal. El Narrador abre con la pregunta y se alternan; no se usa ninguna otra voz. Se graban sin indicaciones de ánimo, con parecido 0,95 y estabilidad 0,6, para que suenen como las voces guardadas.
- Voces de los shorts 02 y 03: Narrador = "Loko Pepe" (`hNqeH7Wflw48bjzFSP93`), Historiador = "Mike Goldberg" (`hQ7Dpr0nOLkaeh25iknP`). `N.mp3` es la toma del Narrador y `H.mp3` la del Historiador. En el short 02, `M.mp3` es una frase del Historiador grabada aparte.
- Se ejecuta desde una carpeta que contenga `short.json`, las voces, `musica.wav` (desde el short 04, una pista con percusión hecha en ElevenLabs; antes, el fondo de `musica.py` del short 01) e `img/`.
- `short.json`:
  - `lineas`: personaje, pista, texto con `|` entre subtítulos, inicio de cada palabra en la pista y fin de la última.
  - `tomas`: por línea, `[palabra en que entra, imagen, zoom inicial, zoom final, foco inicial, foco final, efectos, etiqueta opcional]`. Cada foco es un punto `[x, y]` de 0 a 1.
  - Efectos: `lluvia`, `rayo`, `niebla`, `polvo`, `smog` (con `londres` para el tono amarillo y `denso`), `sirena`, `reloj` (cuenta regresiva, definida en `cuenta`) y `tapa` (esquema de la inversión térmica, definido en `tapa`).
  - La imagen `BARRAS` dibuja el gráfico definido en `barras`.
  - `mar`: `[línea inicial, línea final, "ola" o "lejos"]`, para el ruido del maremoto o un oleaje suave.
  - `musica`: volumen en dB. `pausa` es la música respecto de la voz cuando nadie habla; `voz`, cuánto más baja mientras hablan; `ambiente`, el volumen de los efectos. La curva solo afecta a la música.
  - `pausas`, `etiquetas`, `titulos`, `tormenta` y `calma` (de qué línea a qué línea suena cada ambiente).
- Las voces van tal como salen de ElevenLabs: el motor no las acelera, filtra ni comprime, solo les ajusta un volumen fijo. Si el short pasa de un minuto, se recorta el guion.
- Uso: `motor.py plan` (tiempos), `motor.py foto 3.5` (cuadro de prueba), `motor.py audio` (mezcla), `motor.py render` (tramos de video en `seg/`).
- Unir: `ffmpeg -f concat -safe 0 -i seg/l.txt -i mezcla.wav -map 0:v -map 1:a -c:v libx264 -crf 24 -maxrate 6M -bufsize 12M -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -shortest salida.mp4`
- Los audios, las imágenes y los videos no están en el repositorio.
