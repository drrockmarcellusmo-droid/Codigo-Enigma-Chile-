# Montaje del short

- Voces (ElevenLabs, modelo eleven_v4): Narrador = "Loko Pepe" (`hNqeH7Wflw48bjzFSP93`), Historiador = "Mike Goldberg" (`hQ7Dpr0nOLkaeh25iknP`). Un audio por personaje, `N.mp3` y `H.mp3`, con `[long pause]` entre frases.
- `lineas.json`: guion por frase. `palabras.json`: inicio de cada palabra según ElevenLabs. `subt.json`: división de subtítulos.
- `musica.py`: genera el fondo ambiental. `montar.py plan` calcula los tiempos y `montar.py render` crea los tramos de video.
- Las imágenes van en `img/` con los nombres que aparecen en `ESC`, dentro de `montar.py`. Los audios y las imágenes no están en el repositorio.
