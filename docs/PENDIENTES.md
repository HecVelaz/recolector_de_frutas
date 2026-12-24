# Próximos pasos

Solo lo vigente. Lo hecho va a `BITACORA.md`; el detalle y lo viejo, en `PENDIENTES_HISTORIAL.md` (buscar con `grep` el código entre
paréntesis, no leerlo entero). Los «H» son de `auditoria/01_hallazgos.md`. Fecha límite: **a confirmar**. Estado: `ESTADO.md`.

## 0. Auditoría: corregir de a uno (corrección y prueba de cada «H», en el informe)
1. **H40, los ESP32 se comandan desde el mismo wifi:** regla de red en la Pi, la corre el usuario con `sudo`. **Falta su OK; va antes del
   próximo push** (repo público). Después, corregir `CLAUDE.md`, `DECISIONES.md` y `CONDICIONES_CONTROL.md`.
2. **Puente**, sin flashear: `s` mientras haya seta (H02), relanzarlo si se cae (H03), publicar desde otro hilo (H04), proteger los callbacks
   (H07) y no hacer homing con el brazo en la canasta (H05).
3. **Misiones:** pasar `auditoria/simulaciones/` a los tests (H53); después, maceta corrida (H30), sentido del regreso (H29), límite de 24 s
   (H33), planificadores (H35) y grabar el lidar (H32).
4. **App y agarre:** no cortar al cambiar de pestaña (H52), «Inactivo» (H43), foto al cerrar (H55), falso limón
   cuando está solo (H31).
5. **Giróscopo** sin el sesgo (H41) y, recién después, su rumbo en la odometría (H34).
6. **Firmware, todo en una sesión** (12 V apagados y OK del usuario): brazo, H01, H02, H06, H09, H10, H22 y H26; base, H10 y H13.
7. **Decide el usuario** (las tres, recomendadas): pausar hasta 20 s si se corta la red en vez de cancelar (H42), radio máximo de la misión
   (H08), tope de la marcha atrás (H15).
8. Comparar antes y después con `auditoria/mediciones/medir.py`; los valores del 23/12, en su README.

## 1. Afirmar la Hilera y el Recolector
0. **IMU sin datos** (24/12, desde que se prendió). Después, probar las piezas del 24/12: cierre vacío, limón chico, apagar y prender la visión, y un giro
   contra un tope. Que el puente no prenda la visión al cerrarse (`bridge.py:249`).
1. **Hilera de 3 árboles** (23/12, 20:58: 3 de 8; con 1 árbol anda):
   - **Maceta 2 no encontrada** (lidar a 222 cm): puede ser H30, alcanza con que esté 6 cm más lejos. Ver separación y posición reales.
   - **Limones que no se vieron al medir** después de un agarre vacío (árbol 1): ¿se cayeron o quedaron tapados? Mirar en el lugar.
   - **Limón «sin medir»** (árbol 1): fue a la grande; ver por qué faltó el tamaño.
   - Preguntar si el grande de las 20:24 (0,28 A antes de soltar) llegó a la canasta: define si ese valor es agarrado o perdido.
   - Colgar los limones a 36-56 cm del piso (dos estaban a 31).
   - Medir el medio ancho de la pinza abierta y el error del tronco (`TRUNK_SIDE_MM`, `TRUNK_DEPTH_MM`).
   - Que las imágenes de ROS no salgan de la Pi (Fast DDS solo por loopback): hoy hay que reiniciar el puente al cambiar de red.
2. **Filtro de altura en el Recolector estático** (36-56 cm, `zone_reason(..., height_only=True)`, hoy solo con `around`): propuesto el 23/12,
   **falta el OK del usuario**. Saca el falso limón chico (~26 cm del piso) y deja los dos reales (46 y 50). No subir la confianza: un limón
   tapado baja a 0,5-0,7.
3. **Filtro A con hojas atrás** (10-15 cm detrás, un solo limón, contra cinta): si `z` da ≥ 5 cm de más o salta, ganó el fondo: no iniciar.
   Preguntar si alguno de los agarres de las 14:30, 14:33 y 14:40 ya las tenía.
4. **Recolector:** en 2 de 3 misiones el lidar dejó de ver la maceta después de correrse (195 y 361 cm): centrarla mejor o ver por qué.
5. **Marca a «corregir»** (`ARTURITO_ARUCO=corregir` en `arrancar_pi.sh`) y 3-5 agarres con 2-3 limones a distintas alturas.
6. Falla B (el limón entero corrido ~7 cm, H57): guardar pares de imágenes y comparar la caja del limón entre las dos.
7. Corrección del ajuste fino: **no se toca** (2 de 2 centrados el 23/12). No copiar el resultado de `fin`.
8. `ia` saltó a 15-25 A con la pinza abierta justo antes de un corte de la S3 (23/12, 13:41): ver si se repite.
9. **Rodear árbol** con el brazo nuevo, en el piso, con espacio y con 2 paradas o más (H29).
10. **S3 muda:** anotar si volvió sola, con la seta o con `esptool` (firmware `base_ros_20261222_usb` sin confirmar).
11. **J3 cerca de 98°:** mirar si el antebrazo o una biela hacen tope o se flexionan; si fuerzan, bajar el máximo de J3.

## 2. Mediciones (las demás, en el plan de la auditoría, punto 3)
1. **Batería:** tester en el bus de 12 V contra voltímetro y app → `BATTERY_SCALE` (hoy 0,959; contra el voltímetro daría 0,989).
2. **Cinta contra la visión** a ~60, ~80 y ~100 cm (distancia; el tamaño ya coincide, corte 61 mm).
3. **Radio de rueda y trocha** (H16): 3 m en recto y 5 vueltas en el lugar, con cinta y una marca en el piso.
4. Del piso a la tapa de la caja: el programa supone 25,5 cm y la cinta sugiere ~29 (`ALT_A` y `FLOOR_Z`).
5. **Mástil:** posición real (`MASTIL` en `cinematica.py`, a ojo). Solo hace falta si la canasta va a 155°.
6. Chequeo rápido de las cámaras al empezar: `aruco_sesion.py foto` y comparar la marca (< 5 mm). Todavía no es un script.

## 3. Estabilidad del robot (0000v, 0000w)
1. **Cortes de enlace de la S3** (19 en 3 h, varios con el brazo quieto): probar otro cable USB corto u otro puerto.
2. **Control del brazo:** confirmar J2 con la prealimentación nueva; medir la de J3 (`probar_ff_j3.py`). J2 se pasó 0,9-1,9° en 34°, sin
   explicar. Después de la demo: compensar el peso según la pose y velocidad propia para J1.
3. Aviso en la app cuando la conexión con la Pi está lenta o en otra red.
4. Visión caída sin aviso y corridas que pierden imágenes (H44). `vision.sh`: limpiar los puertos vacíos de `/dev/shm` (preguntar antes).
5. HC-SR04 izquierdo: falló y volvió el 21/12, vigilar. Buzzer: probar cada bumper y la seta; por qué quedó sordo el 21/12.
6. Correa de J1. Lógica de los IBT-2 del brazo con buck propio (después de la demo).

## 4. Para la presentación
1. **Visión al sol, lo antes posible** (H56): 2-3 limones a 60-100 cm, sol y sombra, con las NoIR; color de los de la demo (0000z.2).
2. **Red de la demo:** probar `Galaxy` o el iPhone de Mathias afuera, con datos, y el Poco en la misma red.
3. **Hilera de punta a punta:** banderín → 2-3 árboles → 3 limones por árbol; la FSM de `mision` no habla con el puente (0000x #7).
   Despejar hojas delante de cada limón. Medir las macetas 2 y 3 (MEDIR).
4. El día antes: ensayo general afuera, video de respaldo y **hoja de recuperación de cada pieza**; repasar `checklist_demo.html`.

## 5. Software, si sobra tiempo
- Leer en el chip la variante del ACS712 (escala).
- `punta.py`: achicar `TIRON_J1`, exigir plegado medido antes del giro a la canasta (0000x #4) y revisar el camino igual que el
  firmware (0000y.6). Saltear planes a < 3-4° de un límite y reintentar una parada fallida: preguntar antes (0000y.7).
- `arrancar_pi.sh` puede dar bien con la WROOM muda o YOLO caído (0000x #9/#10). Vuelta al origen sin sensor atrás (#3).
- Prueba automática del "retrocedo 15 cm" de la Hilera (0000w.8). Buzzer: `mision` / `fin` desde el puente (0000z.1b).
- Pasar `20-brazo-coordinado` a `firmware/brazo` (000b) y el modelo medido de la punta a `brazo_ik` (8).
- Limón verde sin detectar. «Recolección» con la canasta chica, si hace falta. Limpieza de la auditoría: su plan, punto 5.

## 6. Hardware, entregas y repos
- Portafusible y Deans → XT60 de la LiPo (1). Peso y autonomía reales (5). Prisionero de la rueda derecha y falso contacto del
  encoder izquierdo, sin confirmar (2). TFmini-S: tensión y `SENSOR_AHEAD_MM` (0000z.7). Valores `MEDIR` del código.
- Manual: regenerar `manual.pdf` y subirlo a Drive; pies de foto a confirmar (0000y.11).
- R1 Entrega 7: video y rodamientos (00). R2 Entrega 4 en Drive: PB2020MI y divisor (0). Tarea VA, si no se entregó (2b).
- `potencia.html` (luz piloto, 18/12): confirmar que se republicó. Commitear de la Pi los CSV viejos del ajuste (0000w.7).
- Push de los tres repos cuando el usuario lo pida: `/verificar-robot` y H40 antes. Avisar a Mathias de los cambios de la misión.
- Preguntas a la cátedra: eje lineal de 1,2 m, GDL en R2, cajones, si exigen 4 bumpers (6, 9).
