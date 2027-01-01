# VIVO: motor propio para animales (sin Blender)
Python + tarjeta gráfica (moderngl). Cada foto = media de varias pasadas rápidas: de ahí salen sombras suaves, desenfoque y movimiento borroso.

| Fichero | Qué hace |
|---|---|
| `malla.py` | cuerpos: lista de elipsoides → una sola piel (`Campo(L,vox).piel()`), tubos, tornos |
| `huesos.py` | esqueleto, brazos que llegan a un punto, `camina()` = el pie de apoyo no patina |
| `ajolote.py` / `pulpo.py` | los animales. **Para uno nuevo, copiar `pulpo.py`** |
| `rana.py` | rana que actúa: salta, sujeta cosas, párpados, cejas, boca, se congela |
| `bosque.py` | bosque con estaciones: pinos, troncos, hierba, flores, suelo, copos, cuadro de foto |
| `videos/rana/` | **plantilla de un reel completo**: `GUION.md`, `voz.py` → `tiempo.py` → `mezcla.py` → `film.py` |
| `sombras.py` | materiales y luz. Piel de cualquier color = material 10 (color en `tint`), ojo = 11 |
| `motor.py` | cámara, luces, dibujo, texto encima (`texto`), `Video` (mp4 con audio opcional) |
| `ejercito.py` | planos del reel del ejército | 
| `color_agx.npy` | tabla de color de Blender, sacada UNA vez con `saca_lut.py` |

```
python -X utf8 ejercito.py foto 30,110 8            # fotos junto a las de Blender
python -X utf8 ejercito.py video 0-423 out/x.mp4 540 4    # borrador
python -X utf8 ejercito.py video 0-423 out/x.mp4          # final 1080x1920, 8 pasadas
python -X utf8 color.py                              # el color del mp4 = el de la foto
```
Medido el 31-dic-2026 (RTX 4060, con Minecraft abierto), 1080x1920: Blender 4,5-5,4 s/foto (24 muestras); motor 0,11 s (8 pasadas) o 0,21 s (16); borrador 540x960 0,04 s.
## Un reel nuevo, paso a paso (la rana: 27 s de vídeo, 65 s de render final)
1. `videos/<nombre>/voz.py`: frases con voz gratis. 2. `tiempo.py`: cuándo empieza cada frase; el vídeo sigue al audio.
3. `mezcla.py`: voz + canción (apagada y luego abierta) + efectos. 4. `film.py hoja x.jpg 2`: dos fotos por plano, para mirar.
5. `film.py video x.mp4 540 8` (borrador, 18 s) y `film.py video x.mp4 1080 16` (final). Con voz nueva: `voz/<letra>.wav` y repetir 2-5.

## Mandos nuevos (31-dic)
| Mando | Qué hace |
|---|---|
| `m.cielo=dict(uHor,uCen,uNub,uModo=(1,nubes,estrellas,primavera))` | cielo libre de día o noche; primavera 0-1 derrite la nieve del suelo |
| instancia[7] = 10 + hielo (0-1) | la piel (10-12) se congela de abajo arriba |
| quinto dato en `dibuja`: `(malla,sitios,sombra,espejo,alfa)` | transparente sin grano (ver el corazón por dentro) |
| `m.imagen(0 o 1,foto)` + material 40/41 | foto en un objeto; con `luz=1` disco que brilla (luna) |
| materiales 14, 32, 33, 34, 36 | hielo, suelo nieve-hierba, madera, pino, hierba y flores |

## Regla de los rayos (Samu, 31-dic)
- La luz del visor es una **franja horizontal tan ancha como la rendija**, no un tubo: `rana.franja(cabeza, largo, color)`.
- Sale **siempre perpendicular al visor**: va adonde mira la cabeza. Para apuntar a algo se gira la cabeza, nunca el rayo.
- Por eso, cara y objetivo **no salen en el mismo plano**: de frente se ve el rayo, y para ver la luna la cámara va detrás del animal.
- `ejercito.py` aún usa el tubo redondo antiguo (`rayos`): cambiarlo antes de reutilizarlo.

## Anticipación y pregunta abierta (Samu, 31-dic; ejemplo: `videos/rana`, v3)
- La pregunta del gancho **no se responde nunca**, ni con la voz ni con la imagen (ojos cerrados, corazón parado).
- Antes de la locura: la foto empieza del revés y se gira, `Rana.rodilla(k)` lo arrodilla, se quita el visor (`saca`) y entonces se proyecta.
- Sin visor, la luz sale de los ojos: `franja(..., cx=±.222, ancho=.098)`, una por ojo. Sigue la regla de los rayos.

## Piezas nuevas de la rana (v4)
- `bolsillo()`: bolsillo cosido en la barriga. `Film.sacar(k)`: la foto sale de él y crece. `Rana.rodillas(k)`: cae sobre las dos rodillas.
- Manos y objetos: la mano se aparta y agarra **desde fuera**; si va recta a su sitio, atraviesa la foto.
- Subtítulos: no borrar una frase si la siguiente empieza en menos de 0,3 s (se comía la siguiente).

- Proyectada larga: algo nuevo cada 2 s. `Film.luna(k,j)` cambia el recuerdo de la luna; `Film.pareja(otro)` hace la foto de dos. En `m.cam` el tercer número es la focal: más alto = más cerca.

## Romper un personaje en pedazos (31-dic)
- `rana.trozos()`: parte el campo de distancia del cuerpo en celdas; cada trozo es macizo. Fuera la piel pintada, dentro material 42 (carne helada). Un hueso por trozo, un solo dibujo. 7 s la primera vez, luego caché.
- `Film.rompe()` calcula una vez vuelo y botes; `Film.roto(t)` da las posiciones. Cámara lenta = paso de tiempo más corto los primeros 0,4 s.

**Falta:** la chica (`ella.py`), las células, el vapor y el visor que cae: siguen solo en Blender. Pies con sombra de contacto más floja y suelo con menos relieve que Blender.
**Lecciones de la rana:** la pupila sigue la curva del ojo (si no, atraviesa el párpado); los dedos no deben pesar en el hueso del tronco (se estiran); planos muy cerca con f/2 dejan rayas de fondo: usar f/5; en la noche, ningún tronco delante de la luna.
**Lecciones:** (1) ffmpeg cambia el color si no se le dice bt709 también en la ENTRADA. (2) Los pesos de los huesos van ordenados de mayor a menor. (3) Lo caro son los puntos: versiones ligeras para los de lejos. (4) Dibujar antes la profundidad lo hizo más lento (159 contra 127 ms).
