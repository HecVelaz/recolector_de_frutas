# Estado actual (al 2026-12-24)
Foto del estado. Historia: `BITACORA.md`; plan: `PENDIENTES.md`; presentación final **recalendarizada, fecha a confirmar** (16/12).
## Avance
- **El Recolector cosecha con el brazo nuevo:** 23/12, 5 de 5 en la canasta (55-59 cm de J1, 37-50 de alto).
- **Hilera de 3 árboles completa** (24/12): 4 de 5 vistos en 10 min 21 s, con la vuelta; 11 cierres y ninguno vacío en la noche (`INFORME_PRUEBAS_20261224.md`). **Rodear árbol: sin probar** con el brazo nuevo.
- **Punto de partida para comparar** (23/12): 164 s por limón, 7 de 27 cierres vacíos y 4 misiones cortadas por la red. Se repite con `auditoria/mediciones/medir.py`.
- **Chicos y grandes en canastas distintas**, según el tamaño que mide la visión; insiste hasta 6 veces con cada limón.
- **Filtro A de la distancia falsa: en la Pi** (`f0086d1` de `vision_estereo`); sin saltos con el limón quieto. **Falta con hojas atrás** (ahí puede ganar el fondo).
- **24/12, en la Pi y visto en el robot:** freno ante objetos (40 cm libres 1 s para seguir), planificador de 45 ms por plan, imagen anotada a pedido (H45), bumpers de adelante y derecho.
- **En la Pi, sin ver en el robot:** espera de la S3 callada (10 s, Móvil quieto), pinza vacía al cerrar (H54), corte si no avanza en 4 s, brazo sostenido al relanzar el puente. Pablo y Mathias trabajan sobre versiones sin lo del 23/12.
- **Auditoría técnica hecha, casi todo sin corregir:** 57 hallazgos y plan en `auditoria/01_hallazgos.md` (los «H» de acá). Graves: H01, H02 (a confirmar) y H40.
- **Siguiente:** causa de los cortes de la S3, decidir si el bumper corta o espera, H40 y la maceta corrida (H30). Orden en `PENDIENTES.md`, secciones 0 y 1.
- **Riesgos:** falla B de la visión (el limón entero corrido ~7 cm, parece buena); falsos limones de YOLO; la S3 pierde el enlace ~2 s cada 7-40 min, sin causa; soporte de las cámaras (se corrió dos veces); red; visión al sol sin probar.

## Cuidados hasta corregir la auditoría
- **Si el puente se cae o se traba, el brazo termina el movimiento y «Detener» no responde: solo sirve la seta** (H01). El puente no se relanza solo (H03).
- **Al soltar la seta, brazo despejado:** puede saltar 3-4° (H02, simulado).
- **Rodear árbol con 1 parada: no usarlo**, puede dar la vuelta entera al árbol (H29).
- **Durante una misión, no cambiar de pestaña en la app:** la cancela (H52). En la Pi, no correr `lanzar.sh`: reinicia las placas (H46).
- **Usar una red propia:** desde otro ROS 2 del mismo wifi se pueden comandar los ESP32 (H40).

## Brazo (WROOM, `pruebas-esp32/20-brazo-coordinado`, env `ros`)
- Cargado: `~/arturito-build/20261222_paralelogramo/firmware_ros_ff_j2.bin` (0x10000, 230400). **No flashear `firmware/brazo`** ni los anteriores
  al 22/12 (otra geometría). 12 V apagados, brazo **en reposo** (pierde el cero) y agente cerrado con TERM.
- Al terminar el 24/12 (02:13): en reposo. Si la Pi se apagó, **falta el homing**. En `pruebas-esp32`, rama `medir-ff-j3` (`probar_ff_j3.py`, sin correr).
- **Reposo** (3; 5,7; 63,4). **Canasta grande** (125,6; 8; 84), **chica** (95; 8; 84). J1 3-108; hasta 157 solo plegado (J2 4-12, J3 ≥ 80): no conoce el mástil.
- J2 3-47; J3 según la franja (`FRANJA_ARRIBA`: 86,5 con J2 en 8); alcance ≤ 70 cm; muñeca ≥ 7 cm sobre la tapa con J1 ≥ 53,5.
- **Homing:** ~22 s. **Nunca con el brazo en la canasta** (el puente no lo impide, H05): antes, «Brazo al reposo».
- Control: P de posición + PI de velocidad (0,549 / 4,0) + prealimentación, 100 Hz. Topes 30 / 20 / 20 °/s.
- Sacarlo sin la app: `python3 ~/scripts/brazo_al_reposo.py` (plan) y `--mover` (media velocidad).

## Calibración y agarre (`tools/`, en la Pi `~/scripts/20-brazo-coordinado/tools`)
- **ArUco 11 en la pinza:** `aruco_poses.py` → `aruco_sesion.py pasos_aruco.json` (Pi, en `~/fotos_aruco`; visión prendida, zona libre, seta) →
  `aruco_ajuste.py`. Vigente: `resultados/aruco_calib_20261222b` (35 poses, 1,5 mm). **Si se mueve una cámara o la marca, repetir.**
- Salen de ahí `modelo_biela.json`, `camara_brazo_aruco.json` y la calibración estéreo. Altura del piso = 255 mm + z (la cinta da ~3,5 cm más: medir la tapa).
- **Ajuste fino** (`ajuste_agarre.json`, 22:33): −0,7 adelante, −0,6 izquierda, +0,4 arriba cm. **Confirmado el 23/12, no tocarlo:** 7 puntos (53-68 cm,
  37-50 de alto, 18-38°) dan un error constante (`comparar_ajuste.py`). Puntos nuevos: `~/fotos_aruco/ajuste_app.py limon` →
  centrar con la app → `pinza` (con `AJUSTE_SESION`). Después de cambiarlo, reiniciar el puente.
- **Marca en cada agarre** (`gripper_marker.py`): `ARTURITO_ARUCO` = `medir` (hoy) o `corregir` (5-30 mm; con más, no entra). En `bridge.log`:
  `[marca: …]`; van 2,1 / 1,8 / 1,9 mm.
- Entrada de frente en 2 tramos (`PASO_ENTRADA` 100). Cerrada: `pz 1200`.

## Recolector, Rodear árbol e Hilera (`app/robot-bridge/collection_mission.py`)
- Antes de iniciar: visión prendida ~20 s, el limón en la lista y el lidar viendo la maceta. El Recolector cosecha todos los limones estables, sin filtro de altura.
- **Hilera:** lidar a **42-58 cm** de la maceta (ideal 50), parada a 60 cm de J1, alcance 53-63, hasta 36° adelante (más allá no lo ve la cámara: se reubica).
- **Recolector y Rodear:** lidar a 20-60 cm, se corren solos a 32-34; paran a 55 cm de J1 (zona 53-58). Escaneo de 8 s en todos.
- **Zona segura** (Rodear e Hilera, en la visión): 49-62 cm (64 en la Hilera), 8-43° adelante de J1, 36-56 cm del piso.
- **Tronco:** saltea el limón si queda antes que él y a < 7 cm de la línea de entrada (14 si está > 8 cm más allá; MEDIR).
- **Corriente de la pinza** (`ia`): ≥ 1,0 A agarró; < 0,2 A vacía (no va a la canasta, reintenta más lento); en el medio, sigue. Uno con 0,28 A (23/12) y otro con 0,32 A (24/12): sin confirmar si se cayeron.
- **Tamaño:** por la mancha amarilla, corte 61 mm; «sin medir» va a la canasta grande. «Recolección» suelta todo en la grande.
- «Brazo al reposo» con la visión prendida a mano se corta (Pi cargada): apagarla antes, con `parar_vision.sh`.
- **Hilera:** troncos a 80 cm, el primero a la izquierda; busca la maceta con el lidar; dos escaneos por árbol; vuelve por la derecha (~1,4 m).
- Reintentos: `PICK_TRIES` 6 (vacía o sigue en el árbol), `ARM_TRIES` 2 (falla del brazo). Informes en `data/missions/*.json` (UTC) y grabación `.db3` por misión.
- **Objeto adelante** (Hilera y Rodear): espera hasta 10 s; si sigue, saltea ese limón o reintenta 1 min. **Un bumper corta la misión en cualquier modo**: despejar, «Brazo al reposo» y enderezar el Móvil.
- **Batería:** corta si sigue < 10,5 V 3 s o al instante < 9,9 V. Escala 0,959 en duda.

## Base (S3)
- **Con la seta apretada, la IMU, los ultrasonidos y el lidar no dan datos** (`imu=SIN_DATOS`, `nan`): es normal (usuario, 24/12).
- Cargado: `~/firmware/base_ros_20261222_usb`. Tracción y nodo de los EN: bien. `BATERIA_BAJA` a 10,5 V es solo aviso.
- **Giros:** pide 90° y hace ~93 a la izquierda y ~88 a la derecha, por el sesgo del giróscopo (H41).
- **Muda («datos vencidos», `BUMPERS_TOO_OLD`):** la misión espera sola 10 s si el Móvil está quieto; si no vuelve, **apretar la seta 10-15 s** (se reinicia sola) y seguir con «Brazo al
  reposo» (el brazo conserva el cero). Último recurso, 12 V apagados: `esptool --chip esp32s3 --after watchdog-reset chip-id` y
  `~/scripts/agente_base.sh`. Anotar cuál funcionó.
## App y puente (`app/`)
- **App 0.18.6** (versionCode 55) en el Poco X6 Pro. `http://100.116.96.71:18006` (clave en `~/arturito-bridge-0.4.0/data/.connection-token`).
- **Si la Pi cambia de red, reiniciar el puente antes de usar el robot:** si no, manda ~5,7 MB/s por wifi y se pierde el enlace de supervisión.
- **Red `Galaxy`** en la Pi (prioridad 30) **y en el celular**, con datos móviles. Cambiar: `ssh -t … 'sudo bash ~/scripts/cambiar_wifi.sh <red>'`
  (vuelve sola si queda sin internet). Si están en redes distintas, va por un relay y corta. El laboratorio no sirve para mover el brazo.
- **Puente** en `~/arturito-bridge-0.9.0` (Python `~/arturito-bridge-0.4.1/.venv`). **Cargar un cambio:** copiar (guardar `.antes_*`), `pkill -f
  "^/home/r2d2/arturito-bridge-0.4.1/.venv/bin/python run_pi.py"` y `(nohup ./arrancar_pi.sh &)`. Suite: **226 OK** (24/12, en la notebook).
- La visión se prende con la pantalla Visión y se apaga 30 s después de salir (o `~/scripts/vision.sh`).
- **Agentes:** los relanza `vigilar_agentes.sh`. **Buzzer:** IO13; si queda sordo, `pkill -KILL` del nodo y relanzarlo.
- **TFmini-S:** `/range/lidar_izq`, lectura ≈ D − 27,3 cm (macetas 2 y 3: 21 cm de diámetro a 14 cm del piso, MEDIR). **ACS712:** `ia` en `/brazo/estado`, 1,1-2,6 A con limón; escala MEDIR.
## Visión (repo `HecVelaz/vision_estereo`)
- **Calibración `calibracion_mastil_20261222b`.** Control: desnivel de la marca < 1 px. Tamaño: 69 y 52 mm contra 70,9 y 52,2 reales; al sol, sin probar. Repo de la Pi al día con GitHub.
- 640×480, detector v4 ~3 img/s (en los escaneos de la misión, 1,55; H45), profundidad 0,40-1,15 m. Apagar: `~/vision_estereo/scripts/parar_vision.sh`. Algunas corridas pierden imágenes (H44).
- **ROS trabado al crear un nodo:** `fastdds shm clean` y borrar el `/dev/shm/fastrtps_port<N>` (sin `_el`) de 0 bytes. No cortar con KILL.
- `ros2 topic echo` se cuelga: usar `rclpy` con `FASTDDS_BUILTIN_TRANSPORTS=UDPv4 ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST`.
## Pi 5
- `r2d2@100.116.96.71` (Tailscale `r2d2-desktop`), fuente oficial de 27 W. Repo y puente en `2b54af3` (24/12, 01:46); solo le faltan los documentos del cierre.
