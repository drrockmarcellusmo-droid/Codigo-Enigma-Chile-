# ¿Qué pasaría si el terremoto de Chile de 2010 golpeara Shanghái?

Short hipotético. Las imágenes son recreaciones hechas con IA y el video lo dice en pantalla.

## Datos y fuentes

| Frase del guion | Respaldo |
|---|---|
| 27 de febrero, magnitud 8,8, tres minutos, 525 muertos | 525 personas muertas y 25 desaparecidas. [Wikipedia, 2010 Chile earthquake](https://en.wikipedia.org/wiki/2010_Chile_earthquake) |
| Allí viven casi veinticinco millones de personas | 24,87 millones en el censo de 2020 y 24.854.100 residentes a fines de 2025, según el [gobierno de Shanghái](https://english.shanghai.gov.cn/) |
| Más que en todo Chile | Censo 2024: 18.480.432 personas censadas. [INE](https://www.ine.gob.cl/sala-de-prensa/prensa/general/noticia/2025/03/28/the-first-results-of-the-2024-census-18-480-432-people-enumerated-in-chile-and-an-increasing-trend-in-population-aging) |
| Cincuenta mil edificios altos | 49.492 edificios de 24 a 100 metros y 930 de más de 100 metros. [China Daily, 2017](https://govt.chinadaily.com.cn/s/201710/31/WS5b77fef5498e855160e8a88f/shanghai-has-nearly-1-000-skyscrapers-census.html) |
| Suelo blando que amplifica el movimiento | Unos 280 metros de suelo blando en promedio, que actúa "como una lupa". [Gobierno de Shanghái, 2024](https://www.shio.gov.cn/TrueCMS/shxwbgs/voices/content/20240403221455302.htm). La gelatina es una comparación nuestra |
| Unos ciento treinta mil muertos; con construcción como la chilena, seis mil | Estimación propia. Ver "Cómo se calcularon las muertes" |
| Allá es casi imposible | Shanghái está lejos de grandes fallas activas y no reúne condiciones para un sismo fuerte, según un investigador de su oficina sismológica. [Wenhui Bao, 2015](https://www.whb.cn/zhuzhan/kandian/20150804/34719.html) |
| El mayor sismo registrado fue de 4,8, en 1624 | 1 de septiembre de 1624, el mayor con epicentro en tierra dentro de la ciudad. Unas fuentes dan 4,75 y otras 4,8. [Huanqiu](https://china.huanqiu.com/article/4DJY1a5bowj) |
| El de Chile liberó un millón de veces más energía | Cálculo propio: cada grado de magnitud libera unas 31,6 veces más energía, y 10^(1,5 × 4) = 1.000.000 |

Las fuentes chinas y la del INE se consultaron mediante extractos de buscador, porque no se podían abrir desde el entorno de trabajo.

## Cómo se calcularon las muertes

No encontramos ningún estudio que calcule las muertes de un 8,8 en Shanghái. La cifra es una estimación propia con el modelo empírico PAGER del Servicio Geológico de Estados Unidos (USGS), que relaciona la intensidad de la sacudida con la proporción de personas que mueren en cada país.

- Fórmula: tasa = Φ(ln(intensidad / θ) / β). [Código oficial](https://github.com/usgs/pager/blob/master/losspager/models/emploss.py)
- Parámetros de China: θ = 10,328811 y β = 0,100058. De Chile: θ = 19,786773 y β = 0,259531. [Archivo oficial](https://github.com/usgs/pager/blob/master/losspager/data/fatality.xml)
- Población: 24.854.100 personas, todas expuestas a la misma intensidad.

| Intensidad | Con la tasa de China | Con la tasa de Chile |
|---|---|---|
| VII | 1.300 | 800 |
| **VIII (la del video)** | **132.500** | **6.000** |
| VIII½ | 640.000 | 14.100 |
| IX | 2.100.000 | 29.800 |

Se eligió VIII porque es la intensidad que el USGS asignó a Concepción en 2010; el Servicio Sismológico chileno le dio IX ([Wikipedia](https://en.wikipedia.org/wiki/2010_Chile_earthquake)).

## Para tener en cuenta

- El resultado cambia muchísimo con la intensidad elegida, como muestra la tabla. Conviene presentarlo como "unos ciento treinta mil, según una estimación", nunca como un pronóstico.
- El modelo se calibró con terremotos pasados, muchos con edificios antiguos. Podría exagerar para el Shanghái actual, que construye con normas sísmicas.
- El modelo no separa tsunami, incendios ni licuefacción del suelo. En Chile, parte de las 525 muertes fue por el tsunami.
- "Construcción como la chilena" resume la tasa de Chile en el modelo, que también refleja la respuesta de la gente y la historia sísmica del país.
- El 4,8 de 1624 es el mayor con epicentro dentro de la ciudad. Shanghái también ha sentido sismos más grandes ocurridos lejos o en el mar.
- El 27 de febrero es el aniversario del terremoto: buena fecha para volver a difundir el video.

## Al publicar

Marcar en YouTube Studio que el video tiene contenido alterado o generado con IA.
