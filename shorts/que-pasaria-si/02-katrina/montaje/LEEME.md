# Montaje del short

`motor.py` sirve para cualquier short de la serie: todo lo propio de cada video está en `short.json`.

- Voces (ElevenLabs, modelo eleven_v4): Narrador = "Loko Pepe" (`hNqeH7Wflw48bjzFSP93`), Historiador = "Mike Goldberg" (`hQ7Dpr0nOLkaeh25iknP`). `N.mp3` es la toma del Narrador, `H.mp3` la del Historiador y `M.mp3` una frase del Historiador grabada aparte.
- `short.json`:
  - `lineas`: personaje, pista, texto con `|` entre subtítulos, inicio de cada palabra en la pista y fin de la última.
  - `tomas`: por línea, `[palabra en que entra, imagen, zoom inicial, zoom final, foco x, foco y, efectos, etiqueta opcional]`. Efectos: `lluvia`, `rayo`, `niebla`, `polvo`. La imagen `BARRAS` dibuja el gráfico definido en `barras`.
  - `pausas`, `etiquetas`, `titulos` y `tormenta` (de qué línea a qué línea suena la tormenta).
- Uso: `motor.py plan` (tiempos), `motor.py foto 3.5` (cuadro de prueba), `motor.py audio` (mezcla), `motor.py render` (tramos de video en `seg/`).
- Unir: `ffmpeg -f concat -safe 0 -i seg/l.txt -i mezcla.wav -map 0:v -map 1:a -c:v libx264 -crf 24 -maxrate 6M -bufsize 12M -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -shortest salida.mp4`
- `musica.wav` se genera con `musica.py` del short 01. Los audios, las imágenes y el video no están en el repositorio.
