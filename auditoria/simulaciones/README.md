# Simulaciones de la auditoría (23/12/2026)

Corren el **código real** de `app/robot-bridge/collection_mission.py` y del firmware del brazo contra un mundo simulado con reloj
virtual. No usan ROS, Gazebo ni el robot. El brazo y la visión están simplificados: sirven para ver recorridos y decisiones, no
precisión. Los hallazgos están en `../01_hallazgos.md`.

## Cómo correrlas

Hace falta el repo `pruebas-esp32` al lado de este. Desde esta carpeta:

```bash
python3 -m venv --system-site-packages ~/.venv-sim        # NumPy y OpenCV salen del sistema
~/.venv-sim/bin/pip install -r ../../app/robot-bridge/requirements.txt
~/.venv-sim/bin/python sA_regreso.py
```

La del sostén del brazo es C++, desde `sosten/`:

```bash
F=../../../../pruebas-esp32/20-brazo-coordinado
g++ -std=gnu++20 -O1 -I. -I$F/lib/Articulacion -I$F/include sim.cpp $F/lib/Articulacion/Articulacion.cpp -o /tmp/sosten && /tmp/sosten
```

## Qué muestra cada una

Resultados con el código del 23/12 (`960addc`). **Al corregir un hallazgo, su salida tiene que cambiar.**

| Archivo | Qué muestra hoy | Hallazgo |
|---|---|---|
| `sA_regreso.py` | Rodear árbol con 1 parada: si faltan +0,008° recorre 4,28 m; si faltan −0,008°, nada | H29 |
| `sR.py r1` (o `r2`, `r4`, `rec`) | Misiones completas al azar: con 1 parada, 7 de 40 dan la vuelta al árbol | H29 |
| `sB1.py` | Hilera con la maceta 2 más lejos: a 5 cm cosecha 9 de 9; a 6 cm, ninguno en ese árbol | H30 |
| `sB2.py`, `sB3.py` | Maceta 2 corrida a lo largo; maceta 3 más lejos y cómo vuelve | H30, H33 |
| `sB4.py` | Lo mismo con la corrección propuesta (lidar hasta 0,90 m) | H30 |
| `sC_limite.py` | Límite fijo de 24 s: llega a 2,2 m, no a 2,3 m | H33 |
| `sE1.py`, `sE2.py` | Hilera con la trocha mal configurada, sin y con el rumbo del giróscopo | H34 |
| `sF_tronco.py`, `sF2.py` | Error del tronco estimado con los limones, y acotado con el lidar | H38 |
| `sG_estable.py` | Un falso limón visto en el 20 % de las imágenes pasa el filtro el 92 % de las veces si está solo | H31 |
| `sH_pool.py` | Muere el proceso de los planificadores y no se recupera | H35 |
| `sosten/` | Brazo corrido 0,5-1° con la seta apretada: salta unos 3° al volver los 12 V. **Motor estimado, no medido** | H02, H06 |

`mundo.py` simula la base, el lidar y el reloj; `hilera.py` y `rodear.py`, los árboles y los limones.
