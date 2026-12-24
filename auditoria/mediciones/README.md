# Mediciones de la auditoría (23/12/2026)

`medir.py` saca de las misiones grabadas en la Pi los números que cita `../01_hallazgos.md`. Sirve para comparar antes y después
de cada corrección. Solo lee: no usa ROS, no mueve nada y no deja archivos en la Pi.

## Cómo usarlo

Desde esta carpeta, en la PC, y sin ninguna misión en curso:

```bash
ssh r2d2@100.116.96.71 'nice -n 19 python3 - tiempos 2026-12-24' < medir.py
```

Primero va la medición; después, desde y hasta cuándo (hora local). Sin fechas, las misiones de hoy. Tarda unos 5 s. Con pocas
misiones los números cambian mucho de una vez a otra: conviene comparar con 10 o más.

## De dónde partimos

| Medición | Desde | Resultado | Hallazgo | Al corregirlo |
|---|---|---|---|---|
| `tiempos` | `2026-12-23T14:00` | 164 s por limón: 11 cosechas, 2946 s, 18 limones de 29 vistos. 4 misiones cortadas por la red | H47, H42 | Baja; ninguna cortada por la red |
| `pinza` | `2026-12-23T14:00` | 27 cierres: 20 con limón (1,35 A o más) y 7 vacíos (0,08 A o menos) | H54 | Menos vacíos |
| `pinza` | `2026-12-22` | De 6 cierres vacíos en que se siguió viendo el limón, en 3 quedó entre 31 y 45 mm más adelante | H55 | Ver si se repite |
| `giros` | `2026-12-22T19:45` | 81 giros. Con el giróscopo en 90°, gira 92,9° a la izquierda y 88,2° a la derecha | H41, H34 | «giró» queda en 90° a los dos lados |
| `vision` | `2026-12-22T19:45` | YOLO analiza 1,55 imágenes/s; de 408 con limón, 222 tienen posición 3D (54 %) | H45 | Suben |
| `cortes` | `2026-12-22` | 9 de 78 misiones cortadas. Desde el 23/12 a las 14:11, ninguna de 34 | H04 | Sigue en cero |
| `perdidas` | `2026-12-23` | 10 de 39 corridas de la visión pierden imágenes: 1118 s | H44 | Ninguna |
| `plan` | no usa | 71 ms por inversa y 0,7 s por plan | H47 | No hace falta tocarlo |

- `cortes` también avisa si la IMU llegó tarde a la grabación. Unos 0,3 s justo al empezar a grabar ya pasaban el 23/12 y no
  cortaron ninguna de esas misiones.
- `pinza` usa la calibración que tenga la Pi en ese momento (`~/scripts/20-brazo-coordinado/tools`). La corriente se graba desde
  el 22/12: antes dice «sin dato».
