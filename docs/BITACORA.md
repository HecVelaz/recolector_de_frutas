# Bitácora

Mes en curso. Los meses anteriores están en `docs/bitacora/AAAA-MM.md` (buscar con `grep -rn`).
Las entradas nuevas se agregan al final con `cat >>`, sin leer el archivo entero. El estado vigente está en `docs/ESTADO.md`.

## 2026-12-01

Desde hoy, estabilizar para la demo del 4/12: cambios mínimos y con respaldo.
- **Pi sincronizada:** el puente de `~/arturito-bridge-0.9.0` tenía `collection_mission.py` sin lo del 28/11
  (`START_LIDAR_M`, corte sin camino seguro del brazo, `NameError` de `retried`) y `API_V1.md` viejo; nada propio de la
  Pi (salvo `lanzar_puente.sh`, traído al repo en `e07a3aa`; `origen_guardado.json` queda afuera). Respaldo
  `*.antes_20261201`, `/verificar-robot`, `/pi-sync`, copia al puente y reinicio: arrancó bien, archivos con el mismo sha256.
- **App 0.15.9** (`37ca57a`): pantalla siempre encendida con la app abierta (`FLAG_KEEP_SCREEN_ON`). En el Poco
  (HyperOS) la suspensión llega hasta 10 min y por adb vuelve a 10; al apagarse, la pausa suelta el mando y corta la tarea.
- **Homing de J1 a pulsos (vibraba la pinza):** los hace el firmware (el puente manda una sola `h`). Las trayectorias
  del 10-11/11 a 1,5 °/s: J1 se pega hasta ~30 % de duty, se dispara a ~6 °/s, se vuelve a pegar con ~18 %, cada
  0,3-0,5 s (fricción estática > de marcha con el PI; no es el empujón de arranque, que en J1 es 0, ni el PWM, 20 kHz).
  `/brazo/estado` a 10 Hz (`~/logs/homing_j1_20261201_1033.txt`): sin cero (1,5 °/s) quieta el 29 %; con cero (3 °/s)
  1,4-4,9 °/s, y el usuario vio vibrar la pinza en los dos.
  Cambio (pedido del usuario, solo la opción 1): `CFG_J1.homingVelRapida` 3 → 8 °/s. Flasheada la app con 12 V
  apagados (`~/arturito-build/20261201_homing_j1_8/`; respaldo de la flash completa `respaldo_wroom_20261201_antes.bin`,
  su app igual a `firmware_ros_plegado64.bin`; copia en `pruebas-esp32/.../resultados/`). Resultado
  (`homing_j1_8_20261201_1044.txt`): dos homing con cero desde 34,7 y 42,8° a 8,0 °/s parejos (p10-p90 7,4-8,7),
  nunca quieta; sin cortes. El usuario: "funciona mucho mejor, lo dejamos así". De los 5 homing previstos se
  midieron 2 en la grabación.
  Queda: el 1.er homing después de prender sigue a 1,5 °/s (a pulsos): `homingAcelerar()` para J1 sin cero, después de la demo.
- **Rodear árbol, estabilizado (solo ese modo; constantes al principio de `collection_mission.py`):**
  - Zona segura del ajuste fino (tabla de los 11 puntos en la visión: 51,9-61,2 cm, 4,0-46,1°, 34,6-54,2 cm; ±2 cm,
    ±5°, ángulo desde 8°). Parada a 61 cm (`AROUND_STOP_RADIUS_MM`, `AROUND_REACH_MM` 585-635): plan de agarre en 54 de
    54 casos (58,5/61/63,5 cm × 10/25/45° × 35-56 cm del piso).
  - Arranque con el lidar: no arrancaba leyendo 32 o 34 cm (`float32`: 0,31999999 < 0,32) → ±1 mm. Después, a pedido
    del usuario, Rodear árbol se corrige solo a 32-34 (arranca con 25-40; un reintento; si no, escanea igual).
  - 1.ª prueba (11:40, 2 de 3): P1 dos al 1.º y 2.º intento; P2 se cortó al plegar ("J2 se mueve al revés" con J3
    50 → 64) y el firmware rechazó la canasta ("J1 pasada 108°"); P3 salteado "muy cerca" porque la reubicación eligió
    "59 cm sin moverse" (no hace rectos < 5 cm); P4 "del otro lado del tronco" (la regla usaba el punto de agarre, ~5 cm
    más lejos que el limón). Arreglos: la reubicación simula los pasos reales (`lemon_after`) y descarta lo que no
    queda en alcance; la regla del tronco, con el centro según la visión (`vision_xy`).
  - Plegado a 63 en un tramo aparte "plegar" a `vel 0.25` (`punta.py` `PLEGADO_Q3`, `VEL_TRAMO`; el puente lo respeta
    en `run_task`). 5 `soltar` seguidos con `punta_plegado63.py` y el firmware serie: OK. Después, en la tarea.
  - **2.ª prueba (12:26): 3 de 3 en 4 paradas, sin ningún corte del brazo** (cinco plegados). Dos al 2.º intento: uno
    "agarrado" que se cayó (la verificación lo vio en el árbol) y uno que pasó cerca; el usuario: a veces las ramas
    frenan la pinza. Lidar corregido en las 4 paradas (38 → 32, 27 → 34, 29 → 34).
  - Suite del puente: 155 OK (con el `punta.py` real, viejo y nuevo; una prueba vieja no conocía `j 3 55.0`).
- **Agente de la base caído (11:25):** `BadParamException ... deserialize(bool)` (byte corrupto por el USB de la S3) →
  "Datos vencidos" en la app. Relanzado con `~/scripts/agente_base.sh`, sin resetear la placa (log en
  `~/logs/agente_base_caido_20261201.log`).
- Respaldos en la Pi: `collection_mission.py.antes_20261201`, `.antes_{zona,lidar,tronco,plegado63}_20261201` y
  `punta.py.antes_plegado63_20261201`.
- **Tarde (Recolector y Rodear árbol, a pedido del usuario):**
  - **Lidar en los dos modos:** arranca con 20-60 cm (antes 25-40 en Rodear árbol; el Recolector solo con 32-34 y sin
    moverse, decisión del 28/11 que se revierte) y se corre solo a 32-34 con 2 reintentos (cada corrección extiende
    `run_until` 60 s). `START_LIDAR_M` eliminado.
  - **Escaneo de 8 s** como mínimo en los dos modos (`AROUND_SCAN_SECONDS`, en `start_scan`; la app manda 3).
  - **Alcance y zona más angostos en Rodear árbol:** en la 2.ª parada quiso agarrar un limón lejos y fallaban los que
    no quedaban a ~67 cm (lo que muestra la app es la distancia a la cámara). Con los 11 puntos del ajuste fino, lo que
    hace falta adelante crece ≈ +0,55 cm por cm de distancia (R² 0,60; error típico 1,4 cm contra 2,2 con el +8 fijo;
    LOO 1,8): a 58-59 cm en la visión la pinza quedaba ~2 cm corta. `AROUND_REACH_MM` 585-635 → 595-625 y
    `ZONA_SEGURA_DIST_MM` 499-632 → 520-580. La recta no se aplicó (plan B, después de la demo).
  - **Homing:** a las 13:29 el cero de J1 se había corrido −0,82° en 1 h: la correa no es la causa principal.
  - **Entrada desde abajo** (`punta.py`, firmware serie): con la pinza horizontal entra 8 cm abajo y sube vertical
    (`ENTRADA_ABAJO_MM` 80, `PASO_SUBIDA` 30); en los videos (VID_20261201_142423/143309) pasaba de largo y el limón
    quedaba sobre la muñeca → meta 6 cm atrás (`ABAJO_ATRAS_MM` 60): 3 de 3 (VID_20261201_144015). Comando
    `abajo <mm> [<atrás>]`. A < ~55 cm de J1 no hay salida ("no puede retroceder ni 1 cm"): opción B del usuario,
    mensaje "no se puede agarrar desde abajo: muy cerca de J1" y no se intenta.
  - **Recolector completo con todo lo nuevo: anduvo** (usuario).
  - Suite del puente: 157 OK (pruebas nuevas: reubicación 610/550 y sin movimiento, tronco por la visión, pinza corta,
    lidar en float32 y con 2 reintentos, arranque 20-60 en los dos modos, escaneo de 8 s, `VEL_TRAMO`).
  - **Puente trabado en `rclpy.create_node`** (~15:56): 19 puertos de Fast DDS abandonados en `/dev/shm` (probable:
    `ros2 topic echo` colgados de `arrancar_pi.sh`, cuyo `timeout` va sin `-k`, y procesos cerrados con `kill -9`).
    Diagnóstico con `PYTHONFAULTHANDLER` y `timeout -s ABRT`; arreglo: `parar_vision.sh`, `fastdds shm clean`,
    `arrancar_pi.sh`. Volvió a pasar y lo arregló reiniciar la Pi. Con la Pi recién prendida (carga 5,5) el homing se
    cortó: esperar 1-2 min. Propuesto (sin hacer): `timeout -k 2 3` en los `ros2 topic echo` de `arrancar_pi.sh`.
  - **Buzzer (H8) conectado y probado:** VCC al pin 17 (3V3, para no poner dos cables en el tornillo del pin 1 del
    GPS), GND pin 9, I/O pin 13 (GPIO 27); `gpio=27=op,dh` ya estaba. Suenan `listo`, `mision`, bumpers y seta. Nuevo
    aviso `obstaculo` (3 pips) con cualquier HC-SR04 a < 0,20 m (donde frena la base), despejado a 0,25 m. Subido a la
    Pi (`nodo_buzzer.py.antes_20261201`, `colcon build --packages-select mision`); se lanza a mano.
  - `pi5.html`: buzzer cableado (dibujo del módulo y del header) y el LiDAR va a la WROOM, no a la Pi; `todo.html`
    republicado. Página "Puesta a punto Arturito" (lista por día hasta el viernes y recetas si algo falla):
    https://claude.ai/artifact/DUvrsVFUvDwZ3sF2YppoPC (privada).
  - Respaldos en la Pi: `collection_mission.py.antes_*` de cada paso y `punta.py.antes_*`.
- **Noche (Claude, sin tocar el robot salvo el arranque):**
  - `arrancar_pi.sh` lanza el buzzer si no corre (`4999b1a`; el `pgrep` con `[n]odo_buzzer` se encontraba a sí mismo
    en el comando de ssh: patrón anclado `^/usr/bin/python3 .*/lib/mision/nodo_buzzer`) y `timeout -k 2` en los
    `ros2 topic echo` del resumen (`fdc7ea0`). Probados en la Pi corriendo solo esos bloques; respaldos
    `arrancar_pi.sh.antes_{buzzer,k2}_20261201`. Falta verlo en un arranque real (que suene "listo" al prender).
  - **Manual v1.3** (`b32c133`): capítulo de la demo reescrito (lidar, Recolector, Rodear árbol, agarre desde abajo,
    buzzer, recetas del día), estado y plan hasta el 4/12, diagnóstico con 8 fallas nuevas, visión, firmware y placas.
    **Fotos** (`ebe37f9`, `fc6dd2a`): ~100 de `docs/fotos`, `~/Imágenes/{brazo,Lidar}`, `~/Documentos/arturito.jpeg` y
    las entregas de R1 y R2, achicadas a 1400 px por `docs/manual/armar_galeria.py` (lista con los pies); sin las
    capturas de tiendas, los `.avif` ni `camara.pdf`. Corregido: la foto del IBT-2 y el gráfico de lazo abierto
    estaban cruzados, y las respuestas de J1/J3 eran de la simulación. **Capítulo 17 "Cálculos y ensayos de las
    entregas"** (`2f1b6bd`): lo de las entregas que faltaba (E5 lazo abierto, E6 torques/ganancias/validación, E7/E9
    diseño final y pinza, R2 E4 tracción, R2 E7 protecciones y geocerca, cumplimiento de objetivos). 105 páginas.
  - **Resumen de las entregas** (`c4583bf`, `fc6dd2a`): `docs/resumen_entregas/resumen_entregas.pdf`, una hoja por
    entrega (R1 1-9, R2 1-8) con la consigna, lo hecho, lo que cambió y fotos de lo que nombra. Fechas reales de R1 E7
    (18/10) y E8 (01/11) según la tabla de la E9 (los `.md` las tienen cruzadas).
  - R1 **Entrega 9** (27/11) bajada de Drive y commiteada (`87e4982`). PDFs del manual y del resumen en git
    (`c3f861c`, pedido del usuario). Todo con push.


## 2026-12-02 — De vuelta al agarre de frente con un ajuste fino nuevo, Hilera en el robot, "Brazo al reposo" y batería con filtro
- **Hilera** (tarea nueva del puente y de la app, pedido del usuario): 1-3 limoneros a 80 cm, el primero a la
  izquierda; en cada uno lidar → escaneo → cosecha como Rodear árbol; avanza siempre hacia adelante y vuelve al inicio
  por la derecha. App **0.16.0** con "Modo Recolector estático" e Hilera 1/2/3. Homing: si J2 está muy abajo (< 6,5°)
  sube con el joystick antes del `h` (corte "saldría de la franja").
- **Agarre, mañana y tarde (`punta.py`):** entrada en pasos de 2,5 cm (`PASO_ENTRADA`), espera a las tres articulaciones
  firmes (`e` 3/4, hasta 3 s) antes de cerrar (paso `firme` en `run_task`); no desplegar J3 a 55 en medio de una entrada
  desde abajo dentro de la franja (`above_band`); el Recolector se reubica otra vez (hasta 2) si al medir el limón quedó
  fuera de su zona. Análisis de agarres fallidos: entraba de frente a 45-46 cm y empujaba el limón (ajuste fino +8 cm).
- **Sesión del ArUco** (ID 11, 4x4, 33,6 mm, en el costado de la pinza: 89 mm a la derecha y 19 arriba de la muñeca):
  24 poses, la cámara derecha lo ve en todas; el estéreo da el lado 4 % largo (35,0). La punta del modelo queda
  horizontal (±2°) y la altura bien (4 mm); "adelante" depende de la altura (−31,8 mm cada 10 cm). Se aplicó como
  corrección (`ADELANTE_POR_ALTURA` −0,318) y a la noche se sacó (0): no coincidía con el ajuste fino a mano.
  Resultados: `pruebas-esp32/20-brazo-coordinado/resultados/aruco_pinza_20261202/` (`resultado.txt`).
- **Muestras con la pinza centrada a mano** (`calib_pinza.py`): el ajuste fino del 30/11 mandaba la pinza 8-12 cm de
  más adelante y 1-5 a la izquierda. El usuario pidió **volver a agarrar de frente, horizontal** (sin entrada desde
  abajo: `ENTRADA_ABAJO_MM` 0, `FRENTE_MIN_MM` 0) y rehacer el ajuste fino.
- **Ajuste fino nuevo sin flashear el firmware serie** (`tools/ajuste_app.py`): el usuario centra la pinza con el
  joystick de la app, se guardan los ángulos (`pinza`) y la medición del limón (`limon`), en cualquier orden. 7 puntos
  (45-57 cm de J1, 38-50 cm del piso; 4 del ArUco + 3): `ajuste fin` → adelante 0, izquierda +1,5, arriba +4,0 cm
  (±2,5 / ±2,5 / ±1,4). Después, a pedido del usuario: 1 cm a la derecha (+0,5) y 1,75 cm menos adentro (−1,75).
  El de 30/11 en `resultados/ajuste_viejo/` de la Pi. **Recolector: 1 de 1, verificado** con el ajuste nuevo.
- **Para sacar la pinza del limón:** `tools/brazo_al_reposo.py --salir --mover` (retrocede recto con J1 quieta y va al
  reposo con el plan de `punta.py`, a media velocidad).
- **App 0.16.1:** J1 giró sola 51 s hasta el tope de 108° (el firmware la frenó): el botón quedaba "apretado" si se
  deshabilitaba durante una recuperación del enlace. `HeldControl` con `pointerInput` (soltar, cancelar o deshabilitar =
  soltado). **App 0.16.2:** botón **"Brazo al reposo"** en el control del brazo (puente `POST /api/v1/mission/arm_rest`:
  `start_return(arm_only=True)`, camino de `punta.py`, sin mover el Móvil). El homing quedaba trabado con J1 en 2,92°
  ("Fuera de rango: J1 entre +3,0°"): la recuperación y `arm_to_rest` usan J1 ≥ 3.
- **Hilera en el robot (noche), lo que falló y se arregló:**
  - Salteaba todo "muy lejos (63-64 cm)": con el ajuste nuevo (0 adelante) la parada a 61 cm caía fuera de la zona
    segura (52-58 en la visión) → Rodear y Hilera paran a **55 cm** (53-58) y la zona de distancia pasa a **45-62**
    (los 7 puntos ±2; la visión ve 2-3 cm más lejos que el punto de agarre).
  - Llegaba pegado al árbol 2: avanzaba paralelo desde donde lo dejaron las reubicaciones → `row_goto`: al punto de la
    línea de la hilera (pose del árbol 1 después del lidar) en diagonal hacia adelante.
  - El lidar no veía la maceta 2 → `pot_search`: para 20 cm antes, avanza de a 5 cm hasta verla y su radio hasta el
    medio. Si la pierde al correrse de costado: retrocede 15 cm y la busca otra vez.
  - Vio 1 de 2 limones (YOLO, en la grabación de la misión: uno solo en todos los cuadros) → **dos escaneos por árbol**
    (el segundo 20 cm más adelante; el mismo limón a < 6 cm cuenta una vez). Después: **2 de 2 en el árbol 1**.
  - "Del otro lado del tronco" con un limón delante del tronco → la regla del tronco usa el punto de agarre, no la
    visión cruda.
- **Base:** el agente de la S3 se cayó dos veces ("Unexpected byte value in Cdr::deserialize(bool)") y una vez la S3
  quedó muda con el agente vivo (12 V apagados, `esptool chip-id` y `agente_base.sh`). **Batería:** un pico del brazo la
  bajaba de 10,5 V y cortaba → corta si sigue debajo de 10,5 V **3 s** o al instante debajo de **9,9 V**; el aviso
  `BATERIA_BAJA` de la S3 ya no es crítico (`control_gate.battery_low`).
- **Visión caída sin aviso:** el puente creía que estaba prendida y no la relanzaba (`vision_paused` False sin
  procesos); se lanzó a mano con `~/scripts/vision.sh`. Sin arreglar.
- Suite del puente: **174 OK** (2 salteadas). Sin commit hasta el cierre; la Pi quedó apagada con todo cargado
  (respaldos `*.antes_*_20261202` en `~/arturito-bridge-0.9.0` y en `tools/`).

## 2026-12-03 — `/pi-sync`, ajuste fino nuevo con 9 puntos, caídas de la Pi y hotspot para la demo

- **Pi por Tailscale.** La copia `~/recolector_de_frutas` estaba en `eb62ad1`: el puente, los docs y 3 fotos del 2/12
  eran versiones viejas (ninguno editado en la Pi). Se sincronizó a **`16f7dd4`** (`.commit` actualizado).
- El puente que corre es `~/arturito-bridge-0.9.0` (`arrancar_pi.sh`, `run_pi.py` con el venv de 0.4.1), no la copia
  del repo: sus `bridge.py`, `collection_mission.py`, `control_gate.py` y `physical_control.py` ya eran iguales a
  `16f7dd4` (`cmp`). Sin cambios en `ros2_ws/src` ni en `firmware/`: no se compiló ni se flasheó nada.
- **Ajuste fino nuevo** (el soporte de las cámaras se movió al sacar el power bank). `~/fotos_aruco/ajuste_app.py`
  ampliado (viejo en `.antes_20261203`; no está en ningún repo): CSV por sesión `resultados/ajuste_app_<fecha>.csv`
  (no empieza con `ajuste_2`: `ajuste fin` de `punta.py` no lo mezcla), `limon` dice dónde está (cm de J1, piso,
  ángulo, distancia al ojo izquierdo), cada punto se compara con el promedio de los anteriores (RARO > 2,5 cm),
  `borrar N` (a `.descartados`) y `fin` con el error de cada punto y la comparación con el vigente. Respaldo del de
  ayer: `ajuste_viejo/ajuste_agarre_20261202_2130.json`. Correrlo con `FASTDDS_BUILTIN_TRANSPORTS=UDPv4
  ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST` (como el puente).
  - Puntos 1-3 (mañana): adelante +6,7 / +0,8 / +6,8 (+8,4 / +2,5 / +8,6 respecto del ajuste de ayer); del 4 en
    adelante −1,8 a +1,5. **El soporte se corrió y volvió cerca de donde estaba ayer alrededor del primer reinicio**:
    los 3 primeros, descartados (`.descartados`; todo en `.con_1a7`). El usuario fijó el soporte; el limón del punto 7
    medido otra vez: 3-4 mm de diferencia.
  - La comparación con el metro (distancia ojo izquierdo → cara del limón: +0,9 / +6,5 / +1,7 / +5,4 cm) no sirvió:
    medidas aproximadas en un árbol. La altura sí coincide (±1-2,6 cm, peor lejos).
  - **9 puntos** (38-50 cm del piso, 45-62 cm de J1, 15-37°): **adelante −2,1 (±2,4), izquierda +2,0 (±0,7), arriba
    +4,1 (±0,9) cm**, todo constante. Respecto del de ayer: −0,4 / +1,5 / +0,1. El punto a 45 cm de J1 da −5,3 (el
    único raro); uno a 50,7 cm no confirmó una tendencia con la distancia; se dejó (sin él, adelante −2,8 ±1,8).
    **Aplicado a las 14:26** (copia en `ajuste_viejo/ajuste_agarre_20261203_9puntos.json`). El puente lo lee al
    empezar cada misión (`load_planners` → `punta.cargar_ajuste()`). Verificación del usuario: "funcionó" (Hilera y
    Recolector, sin contar intentos).
- **Caídas de la Pi** (3 reinicios del usuario):
  - **Puente colgado** dos veces (~12:50 y 12:59:53) en `publisher.publish` de `/brazo/comando` (traza de la
    vigilancia del lazo, `physical_control.send`); ~14:00 el proceso murió (causa sin saber: puede haber sido el
    `parar_vision.sh` que corrí a las 14:01). Relanzado a mano con el comando de `arrancar_pi.sh`.
  - **Visión trabada:** el puente la apaga al entrar al control manual y la prende cuando la app pide video
    (`VISION_ON_DEMAND`); al relanzarla quedaba sin publicar. `fastdds shm clean` encontró 14 segmentos y 10-12
    puertos zombis. Lanzarla a mano confunde al puente (cree que se está apagando: "video en espera"): apagarla con
    `parar_vision.sh` y que la prenda el puente (entrar y salir del control manual).
  - **S3 muda** a las 13:48 (`ODOM_TOO_OLD`, que también frena el brazo): 12 V apagados, agente parado,
    `esptool --chip esp32s3 ... --after watchdog-reset chip-id`, `agente_base.sh` → volvió.
  - **WROOM sin sesión** desde ~13:30 (`/brazo/estado` sin publicador, agente vivo): relanzar el agente del brazo
    (lo corrió el usuario con `!`; el clasificador de permisos me bloqueó los `pkill` + relanzar) → sin homing.
  - `ros2 topic echo/hz --no-daemon` necesita el tipo (`... /brazo/estado std_msgs/msg/String`) o dice "Could not
    determine the type". `pgrep -f` sin `^` coincide con el propio comando de ssh.
- **Red para la demo:** hotspot del iPhone de Mathias (la Pi lo tiene con prioridad 20; FIUNA 0, LabEquiposMedicos 10).
  Hotspot prendido antes que la Pi (si no, el puente queda en 127.0.0.1), "Maximizar compatibilidad", datos móviles.
- **ArUco:** se decidió usarlo como chequeo de que la cámara no se movió (3-4 poses fijas contra una referencia), no
  en el ajuste. **El script del chequeo no se escribió todavía** y la referencia no se grabó.


## 2026-12-03 (tarde) — Pi en el hotspot, cortes de la S3 moviendo el brazo, batería a 3,5 s y vigilante de agentes; presentación final el 17/12

- **Fecha nueva:** la presentación final es el **jueves 17/12** (no el 4/12). Plan propuesto: semana 1 estabilidad
  (cortes de la S3, puente/visión, buck de los IBT-2 del brazo), semana 2 agarre (ajuste según distancia, reubicarse a
  61 cm) e Hilera de punta a punta, 16/12 ensayo general (`PENDIENTES.md`, bloque 0000v).
- **Red:** la Pi ya estaba en "iPhone de Mathias" (`wlan0` 172.20.10.2, 67 %), puente en `100.116.96.71:18006`.
  El Poco no estaba en el hotspot: salía por Internet (misma IP pública que la notebook) → Tailscale directo pero
  **184 ms** y "Se perdió el enlace de mando" (16:16, 16:31: 3 s sin mandos, `SESSION_LEASE`). Poner la tablet/celular
  en el mismo hotspot.
- **Cortes de la S3** (`~/logs/agente_base.log`, `destroy_session` → `establish_session` en ~0,1 s, clave nueva):
  16:15, 16:23, 16:24, 16:25, **16:34:06, 16:34:29, 16:34:51** (justo en el homing arrancado a 16:32:44) y 16:36;
  después ninguno (homing de 16:58 limpio). Sin desconexión USB en el kernel, `throttled=0x0`; `/base/estado` dice
  `pings_fallidos=127 cortes=5`. Hipótesis (sin medir): ruido de los motores del brazo sobre el USB o la masa de la S3.
- **`BATTERY_TOO_OLD` cortó los dos homings:** `/battery` sale a **1 Hz** (`BATERIA_CADA` 50 × 20 ms) y el límite
  era 1250 ms: una muestra perdida o una reconexión alcanza. Odometría (25 Hz) e IMU (50 Hz) se recuperan solas.
  → `control_gate.py`: `battery` **3500 ms** (3 muestras; el filtro de batería baja ya espera 3 s).
- **`vigilar_agentes.sh`** (nuevo, lo lanza `arrancar_pi.sh`): cada 5 s, agente muerto con la placa en el USB → lo
  relanza; agente vivo sin sesión > 10 s → solo lo anota en `~/logs/vigilar_agentes.log` (reiniciar la placa va con
  los 12 V apagados). Probada la lectura del log real (`establish`/`destroy`); el relanzado, sin probar.
- **Pruebas:** el `.venv` de `app/robot-bridge` es de Windows; se corrieron en la Pi sobre una copia en `/tmp`
  (`~/arturito-bridge-0.4.1/.venv/bin/python -m unittest discover -s tests`): **174 OK**.
- **En la Pi:** copiados `control_gate.py`, `arrancar_pi.sh`, `vigilar_agentes.sh` (iguales a `3ad30d2` antes), puente
  relanzado 16:53:57 (traza de "vigilancia del lazo" al arrancar: inofensiva). Homing del usuario a las 16:58: anduvo
  (sin cortes de la S3 en ese momento: el cambio de la batería quedó sin probar con un corte real).
- `ssh ... arrancar_pi.sh` no vuelve (los procesos de fondo heredan la sesión): lanzarlo con `(nohup ... &)`.
- Commit `72e256d`.


## 2026-12-04 — R1 Entrega 9 (vista 3D del espacio de trabajo en Colab) y sensor de corriente ACS712 en la pinza

- **R1 Entrega 9** (commits `1799a7e` … `7279ff0`): cambios de Colab del 4/12 (Fig. 3 de 90 mm por lh3, pinza en
  color). Espacio de trabajo real: se probó plotly dentro de los controles (en Colab salía en blanco) y `FigureWidget`
  (no mostró nada); quedó **matplotlib con giro e inclinación por deslizadores** (`3e48ac6`). `armar_cuaderno.py`
  oculta en Colab las celdas con `# @title` (cellView form): 6 celdas ocultas en la E9.
- **Clasificación por tamaño:** la consigna de R1 (`[2026S2] TPF_DescripcionGeneral.txt`) pide "al menos dos cajones,
  según su tamaño". Sigue fuera del mínimo (`ARQUITECTURA.md` §10) y la E9 la declara no implementada. Hacerla sería
  diámetro = ancho_px · Z / f con un umbral y una segunda posición de soltar; falta un 2.º cajón al alcance.
- **Sensor de corriente:** el usuario consiguió un módulo **ACS712** (fotos en `docs/fotos/sensor_de_corriente/`;
  variante 05B/20A/30A sin leer: MEDIR). Uso: corriente del **servo de apertura** para confirmar el agarre y no
  apretar de más. Conexión decidida: IP+ ← riel de 6 V, IP− → rojo del servo de apertura, VCC 5 V, GND común,
  **OUT → 10 k en serie → GPIO 15, 20 k de GPIO 15 a GND** (2,5 V → 1,67 V; sin divisor puede pasar los 3,3 V).
  Pines libres de la WROOM revisados: el 13 ya es del TFmini-S (el `pins.h` viejo decía "reserva"); el 12 no sirve
  (en alto al arrancar la flash pasa a 1,8 V); 15 es ADC2 (sin WiFi; el brazo va por USB) y en alto solo silencia el log.
  Quedan libres el 2 (LED, arranque) y el 5 (sin ADC).
- Documentado en `placa_wroom.html` (sección `h-acs`, bloque en el cableado con el divisor, plano con D15 y puntos en
  los rieles), `conexiones.html`, `potencia.html`, `checklist_brazo.html`, `CONEXIONES.md`, manual `05_placas.tex`;
  regla nueva en `armar_todo.py` y `todo.html` regenerado. Republicadas potencia, conexiones, placa_wroom y todo en
  sus links. Capturas revisadas con Brave headless por DevTools (Firefox snap no arranca). Commit `60db9be`.
- Prueba propuesta: `pruebas-esp32/28-corriente-acs712` desde `23-servos-wroom` (respaldar la flash de la WROOM antes);
  después integrarlo en `20-brazo-coordinado`. Prompt entregado al usuario.


## 2026-12-18 — Vuelta al lab (~2 semanas sin luz por la tormenta): luz piloto y limones pequeños

- **Luz piloto** instalada en el panel trasero, al lado del selector WEG (`docs/fotos/luz piloto/`): ojo de buey LED
  ámbar de 12 V (Ø 19 mm visible, 30 mm con el aro, 22 mm de alto; cables amarillo y negro). En la foto del 18/12
  prende con el selector. Va a la **salida del selector** (bus de 12 V y GND): prendida = motores con tensión; se apaga con la seta.
- **Limones pequeños** nuevos, impresos en 3D (`docs/fotos/limones_pequenhos/`): **42,6 mm** de ancho, **52,2 mm**
  de largo. Los **grandes** de siempre (`docs/fotos/limones_grandes/`): **50,9 mm** de ancho, **70,9 mm** de largo.
  Base para la clasificación por tamaño (consigna R1, dos cajones): umbral ~47 mm de ancho o ~61 mm de largo; el
  ancho de la caja de YOLO depende de cómo cuelgue el limón. `recorrido.py` sigue con `diametro_limon = 0.06`.


## 2026-12-21 — Limón grande / chico en el puente y la app, cámaras corridas y calibración estéreo sin tablero

- **Clasificación por tamaño** (`app/robot-bridge/vision_3d.py`): lado mayor de la caja de YOLO × (Z + 25 mm) / f, mediana de
  hasta 9 imágenes por limón (mínimo 3), sin cajas cortadas por el borde ni Z < 45 cm. `size` y `size_mm` en la telemetría,
  etiqueta sobre el video (chico en magenta) y en la lista de la app **0.17.0**. No cambia la cosecha. El lado mayor separa
  mejor que el menor o la diagonal (medido en 97 misiones grabadas). Corte 72 mm, sacado de las grabaciones del 2-3/12
  (cámaras corridas): provisorio. Pruebas: puente 178 OK (en la Pi), app compilada con pruebas y lint OK.
- **Las cámaras se movieron entre sí:** diferencia vertical tras rectificar 0 px en las fotos del 12/11, −8,5 px en las del
  2/12 y **+11,3 px** hoy (1867 puntos). El limón grande a ~1,3 m salía a 86 cm y "chico". El ajuste fino del 2-3/12 y la
  zona segura se midieron así; puede explicar parte de la variación de los agarres (sin confirmar).
- **Recalibrado sin tablero** (no había): intrínsecos y baseline del 12/11, y el giro relativo (−1,00°, −0,78°, +0,50°) por
  mínimos cuadrados con puntos SIFT de la escena → 0,17 px de mediana. Control con limones de medida conocida: chico
  46×48 mm (real 42,6×52,2), grande 53×67 (real 50,9×70,9). Supone que la distancia entre cámaras no cambió. En
  `vision_estereo/config/calibracion_mastil_20261221`, activa en la Pi (`camaras.yaml.antes_20261221`).
- **Resultado con el arbolito a ~83 cm:** grande 77 mm y chico 59 mm, 11 lecturas seguidas iguales. El verde no se detectó.
  A ~1,3 m el chico tenía confianza 0,29 (mínimo 0,40).
- **Puente y detector trabados al arrancar (Fast DDS):** el puente se arregló con `parar_vision.sh`, `fastdds shm clean` y
  `arrancar_pi.sh`. El detector y el localizador, no: esperaban `/dev/shm/fastrtps_port7009`, de **0 bytes** (creado 17:20,
  proceso cortado), que `fastdds shm clean` no borra. Receta: visión apagada, `fuser` para confirmar que nadie lo usa, y
  borrar el `fastrtps_port<N>` de 0-1 bytes y su `sem.fastrtps_port<N>_mutex`; después `~/scripts/vision.sh` (con la app
  abierta el puente cree que la visión sigue prendida y no la relanza).
- Respaldos en la Pi: `~/arturito-bridge-0.9.0/*.antes_tamano_20261221`.
- **App 0.17.0 instalada en el Poco** (18:13). El celular se conecta como Xiaomi (`2717`) y la regla udev solo tenía Google
  (`18d1`): línea nueva en `/etc/udev/rules.d/51-android.rules` y volver a enchufar. Falta verla en pantalla con la visión.
- **`/pi-sync`:** Pi en `581517a` (72 archivos; sin cambios en `ros2_ws/src` ni `firmware/`: nada compilado ni flasheado).
  `vigilar_agentes.sh` del 16/12 copiado al puente (`.antes_20261221`); sigue corriendo el viejo hasta el próximo arranque.
  `vision_estereo` pasado a la Pi con `git bundle` (sin push).
- Commits: recolector `2c35619`, `70d621b`, `581517a`; vision_estereo `5bf1022`. Sin push.
- **Batería en la app (18:18):** mostraba 11,51 y 12,71 V con 11,9 en el voltímetro de la caja. `/battery` durante 30 s: 24
  lecturas de ~12,03 V y 4 saltos a ~13,27 (× 0,959 = los dos valores de la app). Causa probable, sin confirmar: una sola
  muestra del ADC por lectura en la S3. Los saltos reiniciaban los 3 s del corte por batería baja. Arreglo en el puente
  (`battery_volts` en `ros_source.py`: mínimo entre la lectura y la mediana de 5; las bajadas pasan al instante), 180 pruebas
  OK, **sin copiar a la Pi**. La escala no se tocó: el 25/11 el tester dio 11,8 con 12,31 de la placa y hoy el voltímetro de
  la caja da 11,9 con 12,03; falta medir con el tester.
- **Noche, retomado:** `/verificar-robot` (pruebas, compilaciones y `colcon test` OK; fallas menores: dos PDF versionados de
  más de 5 MB y `ESTADO.md` en 80 líneas), `/pi-sync repo` (Pi en `52fc0aa`) y `ros_source.py` cargado en el puente (18:26,
  respaldo `ros_source.py.antes_20261221_bateria`). Todavía no se vio descartar un salto de batería en uso.
- **HC-SR04 izquierdo inválido:** 122 de 122 lecturas en NaN (ningún pulso de eco) con los otros dos bien. Más tarde, 71 de 71
  válidas (~1,13 m); no quedó anotado qué se tocó: si vuelve, mirar el conector y el divisor del GPIO 12.
- **Corriente de la pinza en la app (pedido del usuario):** `pruebas-esp32/20-brazo-coordinado` lee el ACS712 (GPIO 15) en una
  tarea propia (1 lectura por ms, media de 100 ms) y suma `ia=<A>` a `/brazo/estado`. Cero único por arranque con la pinza
  suelta 5 s y el agente conectado; si el ADC2 lee los ~480 mV de más (DTR inactiva), no hay cero y no se informa. El puente no
  cambió. App **0.18.1**: corriente en el renglón de "Apertura" (se tiene que ver mientras se mueve la barra), en el tablero y
  en las tareas; velocidad medida (odometría, solo avance) en Control del móvil y en las tareas de recolección.
- **WROOM flasheada (18:53, 12 V apagados):** `~/arturito-build/20261221_corriente/`. A 460800 el respaldo falló ("Corrupt
  data"); a 230400, bien (196 s), e igual al `homing_j1_8` esperado. Pinza suelta: −0,02 a 0,02 A. **Funciona en el robot**
  (usuario); no se anotaron los valores con limón.
- **Contexto:** la sesión del 21/12 llegó a ~274.000 tokens (arrancó en ~50.000), sobre todo por leer archivos enteros. `PENDIENTES.md`
  recortado a lo vigente (copia íntegra en `PENDIENTES_HISTORIAL.md`) y regla nueva en `CLAUDE.md`.
- **Tracción sin girar (desde las 19:12, la primera falla de rueda de todo `bridge.log`):** en vivo, base armada y sin bloqueos, pedido
  de 4 y 11 cm/s, medido 0, `FALLA atasco` alternando derecha e izquierda. Con `firmware/base/scripts/probar_motores.py` (nuevo:
  comando `d`, 25 % fijo, sin flashear) tampoco giró ninguna. Firmware de la S3 comparado con el del 21/11: idéntico.
- **Vuelta atrás a pedido del usuario** (para descartar el firmware): WROOM con `homing_j1_8` y app 0.17.0 en el Poco. Lo nuevo queda en
  `main` (`e1afeff`), en `pruebas-esp32` (`830fc33`) y en la Pi (`20261221_corriente/`). Falta repetir la prueba de las ruedas.
- **Tracción arreglada (noche):** prueba nueva `pruebas-esp32/29-ruedas-s3` (S3 sin ROS, teclas por serie), cargada desde la Pi en
  0x10000: tampoco giraba, ni a 50 %, así que la falla estaba de la S3 para afuera. Era el **nodo flojo donde se unen los R_EN / L_EN de
  los dos IBT-2** (usuario, con el tester: EN ↔ nodo y nodo ↔ 38 con continuidad, EN ↔ 38 sin). Arreglado, giró con la prueba.
- Al volver a enchufar el USB, la S3 quedó muda (probable modo descarga): `esptool --after watchdog-reset read-mac` la arrancó.
- **Cargado después, 12 V apagados:** S3 `base_ros_20261121_sin_r`, WROOM `firmware_ros_corriente.bin` y app 0.18.1 en el Poco. Las dos
  placas con sesión; `ia` ≈ 0 con la pinza quieta. Falta confirmar la tracción con la app.
- **Buzzer sordo:** a las 22:18:38 avisó `enlace` por las dos placas y no escuchó más, con las dos publicando (el brazo no cortó sesión). Hilos
  trabados en futex, probable Fast DDS; no salió ni con SIGTERM. Registro en la Pi: `~/logs/buzzer_sordo_20261221.log`.
- **Buzzer con PWM por hardware:** sonaba áspero (PWM por software de `lgpio`). Con `chrt -f 20` mejoró; se pasó el I/O de IO27 a **IO13 (pin
  33)**: `dtoverlay=pwm,pin=13,func=4,clock=6144000` (con el reloj por defecto, 100 MHz, `failed to get clock rate`) y `buzzer-pwm.service`,
  que da el canal a `r2d2`. "Suena genial" (usuario). Comparación: `~/scripts/probar_buzzer_hw.py`. 7 pruebas OK. En el registro, 23:28:
  14 avisos de obstáculo y **una** emergencia; no quedó anotado qué bumpers se probaron.
- **Cortes de la S3:** la placa contaba 3 a las 22:24 y 11 a las 23:28; en el log del agente, 4 desde las 22:42 (el último, 23:07:56).

## 2026-12-22 — Brazo con paralelogramo, calibración con el ArUco (1,5 mm), agarre verificado y S3 que se destraba sola
Commits: `02a9f64`, `f4a9661`, `e1d6334` (este repo) y `437955b`, `bb88b9f`, `d703119` (`pruebas-esp32`).
- **Brazo reimpreso, paralelogramo 350/95:** cero de J2 corrido ~25°. Franja medida con el joystick (`limites_20261222_153132.csv`), reposo
  (3; 5,7; 63,4), alcance máximo 70 cm. Suite del puente adaptada (`.antes_20261222_paralelogramo` en la Pi).
- **Canasta:** botón «A la canasta» (app 0.18.2, `mission/arm_basket`). Primero (105,6; 8; 84), después **125,6** (usuario: bien). J1 pasa de
  108° solo plegado (J2 4-12, J3 ≥ 80), hasta 157. Pedido de 155 sin hacer: a 125° hay 8 cm al mástil (cinta), en 135-139 el modelo daba
  ~2,5. El botón va con los tres ejes a la vez (15 s); las misiones pliegan primero.
- **Homing sin cero:** a 5 y 8 °/s como con cero (antes 1,5, a tirones): 51 → 22 s. El flanco se toma despacio igual.
- **Cortes del homing y del joystick: era la red.** `LabEquiposMedicos` (2,4 GHz, canal 1, cargado) dejaba huecos de hasta 6 s, también desde la
  notebook. La app cancelaba el homing con **un** aviso perdido y el puente frenaba el joystick a los 0,22 s. App 0.18.3 (WifiLock de baja
  demora) y 0.18.4 (tolera ~1,8 s en el homing); puente: `HOME_LEASE` 2 s, `ARM_LEASE` 0,6 s (solo brazo). Red **`Galaxy`** (canal 11):
  12 ms típico. El Poco como hotspot no sirvió: sin datos de Tigo, y sin internet Tailscale no une.
- **Calibración con el ArUco 11 de la pinza** (33,6 mm; 13 cm detrás y 11 al costado del centro de la pinza): `aruco_poses.py`, `aruco_sesion.py`
  (Pi, visión prendida) y `aruco_ajuste.py`. Resuelve a la vez geometría, cámara → brazo y giro entre cámaras. 1.ª, 27 poses: **1,3 mm** (el 2/12,
  25). 2.ª, con el soporte fijado, 35 poses: 1,5 mm, peor 2,8. J2 gira +4 a 7 %, J3 −4 %, J1 lo que marca (el 8 % de más era a ojo).
  **Con J3 > 75° el antebrazo baja menos** (1,2° a 85, 7,3° a 98): ¿tope o flexión? sin ver. Resultados en `aruco_calib_20261222{,b}/`.
- **Las cámaras se corrieron entre sí** 3,5 px desde el 21/12 y ~2 más entre las 20:02 y las 20:40; reiniciar la visión cambia ~0,5. Soporte
  fijado por el usuario a la noche. Calibraciones `calibracion_mastil_20261222` y `…22b` (vigente).
- **Ajuste fino, 3 limones** (`ajuste_app_20261222_aruco.csv`): coinciden en ±0,4 / 0,1 / 0,5 cm. Después, viendo dos agarres, el usuario pidió
  2 cm más adentro y 1,5 a la derecha: **−0,7 adelante, −0,6 izquierda, +0,4 arriba cm**. Fuera las correcciones viejas de altura (0,718; 1,43).
- **Recolector:** 21:26, completo, cortado a la vuelta por la S3 muda; 22:30, dos; **22:33, 1 de 1 en la canasta, verificado, 90 s**. Entrada en 2
  tramos (eran 8 de 2,5 cm: a pulsos).
- **La marca en cada agarre** (`gripper_marker.py`, antes del último tramo; las tres tareas): modo «medir». Tres agarres: 2,1 / 1,8 / 1,9 mm.
- **J2 pegada al subir:** «Brazo al reposo» a vel 1 cortó 6 veces («no sigue la trayectoria»); a 0,5 llegó, con J2 quieta 1,2 s. Botón a 0,5.
  `probar_ff_j2.py`: prealimentación − de 22/8 a 35/25, despega en 0,68 s y no 1,28 (una medición de cada una). Ganancias sin tocar.
- **S3 muda dos veces** (18:24 y 21:28): 0 bytes por el USB, sin desconexión en el kernel, relanzar el agente no alcanza. Causa probable (código de
  HWCDC): apaga la interrupción de transmitir y la rehabilita una sola vez. Firmware nuevo: la reactiva cada 2 s sin agente y, con 10 s sin enlace
  **y la seta apretada 2 s**, se reinicia. 21 pruebas. **Sin confirmar en una falla real.** Cortes de enlace: 19 en 3 h, varios con el brazo quieto.
- **ROS trabado en la Pi:** `/dev/shm/fastrtps_port7019` de 0 bytes (de una lectura mía cortada con KILL) dejó colgados al detector y a todo nodo
  nuevo. Borrarlo lo resolvió. Leer estado con un script de `rclpy`, no con `ros2 topic echo`.
- **Flasheado a la noche:** S3 `~/firmware/base_ros_20261222_usb`, WROOM `20261222_paralelogramo/firmware_ros_ff_j2.bin`. Suite del puente: 187 OK.
- Tracción con la app y nodo de los EN: bien y firme (usuario).

## 2026-12-23 — Zona segura de agarre recalculada con el brazo nuevo (teórica, sin aplicar)
Rama `zona-segura-brazo-nuevo`. Solo cálculo: no se movió el robot, no se tocó la Pi ni `collection_mission.py`.
- **`app/robot-bridge/zona_agarre.py`** (nuevo, ~40 s en la notebook): para cada limón como lo mide la visión, pose con `cinematica.problemas()`,
  regla de la caja del firmware (`CAJA_ARRIBA`, que el modelo no tiene), ±2 cm de margen y plan completo de `punta.planear_agarre`.
- **Propuesta (zona vieja → nueva):** distancia 45-62 → **49-62 cm**; ángulo 8-51 → **8-43°**; altura 32,6-56,2 → **36-56 cm** del piso.
  - 49: más cerca no hay salida, porque `planear_salida_max` no retrocede a menos de 420 mm de J1 (medido con el brazo viejo; el nuevo tiene
    poses válidas hasta 310 mm: se podría bajar, sin probar).
  - 43°: con más, el arrastre de J1 (+5°) pasa de 53,5° y con el limón a ≤ 40 cm del piso rige la caja: el planificador da plan y **el firmware
    lo rechazaría con el limón agarrado**. Es cálculo: no se vio en el robot.
  - 36 y 56: a 34 cm el margen se pierde desde 54 cm de J1; a 56 hay margen desde 53. En la parada (53-59 cm) todo 36-56 tiene plan y margen.
  - 62 se mantiene: el cálculo da 66 (a 40-60 cm de alto), pero las poses del ArUco llegan a 61,5 cm.
- **Cobertura de la calibración:** las 35 poses del ArUco ponen la pinza a 39-61 cm de J1, 1-38° y 37-55 cm del piso: casi toda la zona nueva.
  La cámara (centro del limón a ≥ 35 px del borde) ve hasta ~40° a 50 cm y ~34° a 62.
- **Falta validar el ajuste fino:** sus 3 puntos están a 59-62 cm, 18-29° y 40-50 cm de alto; ninguno a la distancia de la parada (53-58).
- Suite de la misión en una copia (entorno temporal, 93 pruebas): con la zona vieja OK; con la nueva falla 1, porque su limón simulado está a
  34 cm del piso (z 80): subirlo al aplicar el cambio.
- `HEIGHT_CM` (33, 64) también es del brazo viejo; solo se usa para filtrar y explicar acercamientos sin plan. Sin tocar.
- **Aplicada en la rama** (aprobada por el usuario, sin validar con limones ni `/pi-sync`): `ZONA_SEGURA_*` 490-620 mm, 8-43°, 360-560 mm. Limón
  simulado de la prueba de z 80 a 140. Suite completa en la notebook (entorno temporal): **187 OK**.
- **`app/robot-bridge/comparar_ajuste.py`** (nuevo): con el CSV de los puntos dice si el ajuste fino constante alcanza o cambia con la distancia, la
  altura o el ángulo. Criterio propuesto, no medido: ≤ 1,5 cm del promedio; tendencia solo si baja ≥ 30 % el error con puntos no usados.
- **Ajuste fino con 7 puntos** (6 lugares y una repetición; `docs/diagnosticos/ajuste_app_zona_20261223.csv`): 53-68 cm de J1, 37-50 cm de alto (según la
  visión), 18-38°. `comparar_ajuste.py`: **CONSTANTE** en las tres direcciones (peor apartado 0,7 / 1,2 / 1,1 cm). Sin probar: 49-52 cm, más de
  50 cm de alto y menos de 18°. Dos puntos están fuera de la zona (66 y 68 cm).
  - Respecto del vigente, en promedio: −0,3 adelante, **+1,5 izquierda**, +1,1 arriba cm. Repetir el mismo limón cambió 0,1 / 0,0 / 1,2 cm. Los 1,5
    son los que el usuario corrió a la derecha el 22/12 viendo dos agarres: a mano dio igual los dos días. **El vigente no se cambió:** decide un agarre real.
  - Descartado un punto (45,7 cm; 32 de alto): la visión dio la distancia falsa.
- **Distancia falsa de la visión, con poca dispersión:** el mismo limón, quieto, saltó entre 61 y 47 cm de la cámara (lugar 1) y entre 68 y 61 (el
  descartado: la pinza y la cinta dieron ~69). La de 47 tenía 20-40 px de profundidad contra ~1700; la de 61, ~1100: contar píxeles no alcanza.
  Sin hojas adelante en la imagen del lugar 1; causa probable, sin confirmar: el limón liso. Un agarre así queda ~6 cm corto.
- **Alturas:** la cinta da unos 3-4 cm más que el programa (ojo izquierdo 59,5 contra 56,1; limones 50 / 46,6 y 54 / 49,7). Probable: la tapa no está a
  25,5 cm (`ALT_A`, `FLOOR_Z`). No afecta el agarre; la zona 36-56 serían ~39-59 cm reales.
- Marca de la pinza contra los encoders: 2,9 mm en reposo y 5,3 mm a media sesión. Ni las cámaras ni el cero de J1 se corrieron.
- **«Brazo al reposo» cortado 3 veces** ("Se interrumpió el control de la recolección"), con la visión prendida a mano y carga 7 en la Pi. Los avisos del
  celular llegaban bien: el lazo del puente se atrasó más de 0,22 s. Se indicó apagar antes la visión; causa probable, sin confirmar.
- **Zona nueva en el robot (13:20):** rama unida a `main`, suite 187 OK, `/verificar-robot` sin fallas de código, `/pi-sync` y `collection_mission.py` copiado a
  `~/arturito-bridge-0.9.0` (respaldo `.antes_20261223_zona`); puente reiniciado con el brazo en reposo. **La zona segura solo rige en Rodear árbol e
  Hilera:** el Recolector no la mira (`zone_reason(view) if around`), usa la parada de 53-58 cm.
- **Distancia falsa, dos fallas** (registros de `localizador_node` de hoy, 1558 líneas, una por segundo):
  - **A, grupo chico adelante:** `localizar.posicion` elige el grupo más cercano con ≥ 15 puntos. 86 de 198 lecturas a 46 cm con 15-62 px, contra 110 a
    60 cm con 1500-2060; y más de un minuto seguido a 58,6 con ~90 px (el limón, a 73). Estable: pasa los controles de la misión. En una copia, pedir
    al grupo ≥ 1/3 de los puntos del más grande pasa las 14 pruebas viejas y 2 nuevas (la de hoy y la de hojas detrás del 26/11).
  - **B, el limón entero corrido:** ~61,3 cm con ~1100 px durante 100 s; la pinza y la cinta dan ~68,7. Un solo caso. Contar puntos no lo detecta;
    idea: comparar la caja entera del limón entre las dos imágenes. Faltan imágenes de un caso así para probarlo.
- **Agarres reales con el Recolector: 2 de 2, la pinza cerró centrada** (usuario). La corrección del ajuste fino **no se cambia**. 13:32, limón a 59 cm de J1
  y 37 cm de alto (visión), marca 4,5 mm, verificado en la canasta. 13:39, 57 cm y 45 cm, marca 1,7 mm; se reubicó solo (6° y 6 cm atrás).
  - La segunda tarea se cortó después de soltar el limón, al volver al reposo: `RANGE_FRONT_TOO_OLD` (datos de la base vencidos). «Brazo al reposo»
    lo terminó bien a las 13:42. Antes, a las 13:39:17, otro inicio se cortó con "dejó de confirmar que el mando está disponible".
  - En el último medio segundo antes de ese corte, `ia` saltó de 0,2 a 15-25 A con la pinza abierta. Sin explicar (escala sin calibrar).
- **Filtro A guardado, sin aplicar:** `docs/diagnosticos/filtro_a_localizar_20261223.patch` (cambio y 2 pruebas para `vision_estereo`): 16 OK en una copia.
- **Cierre:** commits `99ecf11`, `6596f08`, `3d3345a`, `d10063c`, `e075803`; en `pruebas-esp32`, `43204ee` y `a8f4a20` (rama `medir-ff-j3`). Para repetir puntos:
  `source /opt/ros/jazzy/setup.bash`, `export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST FASTDDS_BUILTIN_TRANSPORTS=UDPv4 AJUSTE_SESION=<nombre>` y, en
  `~/fotos_aruco`, `ajuste_app.py limon` / `pinza` / `borrar N`. `pinza` no comprueba el homing: mirar antes que `/brazo/estado` diga `c=111`.

### 23/12, tarde — filtro A en el robot, corte del puente al mover la base y 2 agarres más
- **Filtro A aplicado** en `vision_estereo` (`f0086d1`, pusheado) y en la Pi; `yolo_ros` compilado con la visión apagada; 16 pruebas OK en las dos.
  flake8 da 28 avisos, los mismos que antes. En la Pi, los archivos de calibración sin commitear eran idénticos a los de `28467ea`: repo al día.
  - Grabaciones del 22/11 (`datos/validacion_profundidad_20261122`): el limón objetivo no cambia en 154 imágenes. Falla A agregada a mano en 100: antes
    0 bien, ahora 100. Caso natural (otra caja de `prueba_0`, 6 imágenes): de ~40,5 cm (15-30 px) a ~77,5 (91-162 px).
  - **Riesgo, en una escena armada:** limón de 120 puntos a 76 cm y fondo a 88: con 348 gana el limón, con 372 gana el fondo.
- **Corte al correrse hacia la maceta (13:39:17 y 14:10:35), «dejó de confirmar que el mando está disponible»:** el lazo del puente se trabó > 0,3 s en
  `publish` de `/cmd_vel` (`Timeout (0:00:00.300000)` en `bridge.log`), en el primer comando a la base, 1,5-2,5 s después de conectarse el grabador
  de la misión. La base seguía `ARMADA seguridad=ok` y no quedó grabado ningún `/cmd_vel`. Causa probable, sin confirmar: el grabador, recién
  suscripto a `/cmd_vel`. **Se sacó `/cmd_vel` de la grabación** (`collection_mission.py`; suite 187 OK; en la Pi desde las 14:18, respaldo
  `.antes_20261223_cmdvel`). Desde entonces, 3 misiones con movimiento de la base (5 correcciones con el lidar) sin trabas.
- **Recolector estático, 3 de 3 verificados en la canasta (5 de 5 en el día):** 14:30, limón a 58 cm de J1 y 46 de alto, marca 1,9 mm; 14:33, 55 cm y 50 de alto, marca
  3,7 mm, después de avanzar 9 cm; 14:40, 57 cm y 47 de alto, marca 3,3 mm. En las mediciones de agarre la visión no saltó (~70, ~67 y ~69 cm). Sin medida de cinta; no consta si había hojas atrás.
- **Falso positivo de YOLO (14:33):** «limón chico» a ~26 cm del piso y 56 de J1, confianza 0,41-0,72 (el real a la vista, 0,82-0,93), profundidad estable
  (~73 cm, 500-590 px). Se descartó solo porque J2 necesitaba 56° (máximo 47). De 14:36 a 14:39, otra igual de estable (76 cm, 0,40-0,52), con ese como único limón en el log.
- Otros inicios: 14:23, «sin limones» por arrancar antes de que la visión estuviera lista (tarda ~20 s); 14:32, el lidar leía 318 cm. En el de las 14:33, el
  lidar pasó de 35 a 195 cm al correrse (perdió la maceta); en el de las 14:40, de 41 a 30, a 35 y a 361.
- Suite del puente: `python3 -m venv --system-site-packages <dir>`, `pip install -r requirements-lock.txt` y `python -m unittest` por archivo en
  paralelo (~35 s; casi todo es `test_collection_mission`).

### 23/12, tarde y noche — Hilera real a 50 cm, tamaño por color, dos canastas y la red
- **Corriente de la pinza en la misión** (`05368f8` y después): al salir del árbol y antes de soltar, mediana de 10 lecturas de `ia`. Vacía: abre, no va a la canasta y reintenta
  con la entrada más lenta. Baja antes de abrir: avisa «se soltó». Medido: grande 2,0-2,6 A; chico 1,1-1,8 A, con ratos de 0,4-0,5 A aunque esté agarrado
  (hasta 4 s); vacía, ≤ 0,11 A. Umbrales: ≥ 1,0 A agarró; < 0,2 A vacía (antes 0,4); en el medio, dudoso y sigue. No sirve para el tamaño (un chico dio 2,20 A).
- **Hilera con el lidar a 42-58 cm** (antes 32-34): la primera corrida perdió 79 s acomodándose. Parada a 60 cm de J1, alcance 53-63, zona hasta 64.
- **Limón fuera de la cámara:** 2 de 3 porque uno quedaba a 48-51° adelante de J1. `MAX_BEARING_DEG` = 36: si queda más adelante, se reubica. Siguiente corrida, 3 de 3.
- **Tamaño por la mancha amarilla** (`vision.py`, HSV) y no por la caja de YOLO: la caja daba 82 y 79 mm; el color, 69 y 52 (reales 70,9 y 52,2). Corte: 61 mm (antes 72).
- **Dos canastas:** los chicos se sueltan en (95; 8; 84), punto marcado por el usuario; los grandes, en (125,6; 8; 84). Vale para Recolector, Rodear e Hilera; «Recolección»
  suelta todo en la grande. Botones «Canasta grande» y «Canasta chica»: `POST /api/v1/mission/arm_basket_small`, app **0.18.6** (la 0.18.5 sumó el lidar en cada modo).
- **Regla del tronco** (`beyond_trunk`): comparaba solo la distancia de costado, que vale con el Móvil paralelo. Girado 55°, salteó un grande a 61 cm de J1 que estaba al
  lado del tronco. Ahora mira la recta J1 -> limón: el tronco antes que el limón y a < 7 cm (14 si está > 8 cm más allá). Los 7 y 8 son MEDIR.
- **Insistir hasta agarrar** (pedido del usuario): `PICK_TRIES` 6 si cerró vacía o sigue en el árbol; `ARM_TRIES` 2 si falla el brazo; el que falló va después de los otros.
- **«Se perdió enlace de supervisión (timeout)», dos causas:** el wifi del laboratorio (corte de las 19:49) y, en un hotspot, la propia Pi. El puente arrancado en una red y pasado
  a otra mandaba 5,7 MB/s por `wlan0` (muy probablemente las imágenes de `/left/image_rect`, que recibe desde hoy, hacia la IP vieja). Reiniciado el puente: 10 KB/s; ping al celular de 154 a
  36 ms de media (máximo, 470 a 133). Medir: dos lecturas de `/sys/class/net/wlan0/statistics/tx_bytes`.
- **Corridas de Hilera:**

  | Fin | Árboles | En canasta / vistos | Nota |
  |---|---|---|---|
  | (1.ª) | 1 | 1 de 3 | 79 s acomodando el lidar |
  | (2.ª) | 1 | 2 de 3 | 5 min 7 s; una vacía y reintento lento bien |
  | (3.ª) | 1 | 3 de 3 | con el ángulo máximo |
  | 19:49 y 19:58 | 1 | cortadas | red; en la primera, un chico agarrado camino a su canasta |
  | 20:07 | 1 | 1 de 2 | chico a su canasta; el grande, salteado por la regla vieja del tronco |
  | 20:24 | 1 | 3 de 3 | 52, 69 y 52 mm; el grande bajó de 2,2 a 0,28 A al girar J1: sin confirmar si se cayó |
  | 20:58 | **3** | **3 de 8** | versión final; 11 min 49 s, volvió 208 cm |
  | 21:01 | 1 | 1 de 1 | 51 mm; 2 min 44 s; lidar de 41 a 55 cm |

- **La de 3 árboles, en detalle:** árbol 1, 1 de 3: una vacía y después ya no lo vio, otro no se vio al medir y el agarrado quedó «sin medir», así que fue a la canasta grande.
  Árbol 2, 0 de 1: no encontró la maceta (lidar a 222 cm), cerró vacía y al medir de nuevo salió «del otro lado del tronco», sin insistir. Árbol 3, 2 de 4: 53 y 49 mm a la
  chica (el segundo, al 2.º intento); los otros dos, a 31 cm del piso, fuera de la zona. Marca de la pinza: 2,2 a 6,2 mm en las dos últimas corridas.
- **Pruebas:** puente 209 OK (en la notebook); app 37 OK, compilada e instalada por adb. En la Pi, los cinco `.py` del puente son iguales al repo (md5). Respaldos `.antes_20261223_*`
  (`corriente`, `hilera50`, `angulo`, `tamano`, `canastas`, `tronco`, `insistir`). Sin revisión de Codex.

### 23/12, noche — Auditoría técnica integral: 57 hallazgos, sin corregir nada todavía
- **Qué se hizo:** revisión de los tres repos (firmware, brazo, visión, misiones, puente, app y pruebas) y, solo lectura, de las grabaciones, los registros y el estado de la
  Pi. No cambió código, no se flasheó y no se movió el robot. Informe con índice y plan de mejora: `auditoria/01_hallazgos.md` (3 P0, 12 P1, 27 P2, 15 P3).
- **Los P0:** el brazo termina el `mv` aunque el puente se caiga (H01); con la seta apretada, el sostén junta potencia y al soltarla el brazo puede saltar 3-4° (H02: simulado, a
  confirmar en el robot); los ESP32 se pueden comandar desde otro ROS 2 del mismo wifi, porque el agente micro-ROS ignora `ROS_AUTOMATIC_DISCOVERY_RANGE` (H40).
- **Medido en las grabaciones del 22 y 23/12:** 164 s por limón (11 cosechas, 18 limones de 29 vistos); 7 cierres vacíos de 27 (≤ 0,08 A; con limón, ≥ 1,35); en 81 giros, pide 90° y
  hace 92,9 a la izquierda y 88,2 a la derecha, por el sesgo del giróscopo; YOLO, 1,55 imágenes/s en los escaneos, y el 54 % de las que tienen limón llega a posición 3D; 10 de
  39 corridas de la visión pierden imágenes, sin causa encontrada. Planificador: 0,7 s por plan y 71 ms por inversa.
- **Corte del puente al mover la base, resuelto:** 9 misiones cortadas entre el 22 y el 23/12, y ninguna en las 34 que siguieron a sacar `/cmd_vel` de la grabación (14:11).
- **Simulado con el código real:** si la maceta está 6 cm más lejos de lo previsto, la Hilera no la encuentra y pierde el árbol (H30; coincide con la maceta 2 de las 20:58, sin
  confirmar que haya sido eso). Rodear árbol con 1 parada puede dar la vuelta entera (H29). En 3 de los 6 cierres vacíos en que se siguió viendo el limón, quedó 31-45 mm más adelante (H55).
- **Quedó en el repo, con README:** `auditoria/simulaciones/` (misiones y sostén del brazo) y `auditoria/mediciones/medir.py`, para comparar antes y después de cada corrección. Desde esa
  carpeta y sin misión en curso: `ssh r2d2@100.116.96.71 'nice -n 19 python3 - tiempos 2026-12-24' < medir.py` (2 a 5 s).
- **Pruebas** (en una copia): puente 209 OK, cobertura 74 %; `pio test` 21 / 18 / 8 (base, `firmware/brazo`, `20-brazo-coordinado`); `pio run -e ros` de base y brazo sin avisos;
  `colcon test` 88; app 37; `yolo_ros` 17 OK, 1 salteada y 1 falla (flake8, 28 de estilo).
- El `.venv` de `app/robot-bridge` es de Windows (vino con la carpeta de Mathias): en esta PC no sirve, usar uno aparte.
- **Commits:** `abf95dc` (informe y simulaciones) y `5b78d80` (mediciones; corrige H41 y H55). Sin push: conviene cerrar H40 antes, porque el repo es público. Sin revisión de Codex.
  Sin decidir: H42 (pausar si se corta la red), H08 (radio máximo) y H15 (marcha atrás).

### 24/12 — Cinco piezas de la versión de Pablo, en la notebook (faltan la Pi y el robot)
- **De dónde salen:** un zip de Pablo (hecho desde `9e846ea`) y la revisión de ese zip que pasó Mathias (contra `3037c9f`, que no está en nuestros repos). Ninguna de las dos
  versiones tiene lo del 23/12: hay **tres versiones divergentes**. No se instaló el paquete; se pasaron piezas sueltas, ajustadas con las grabaciones de la Pi (solo lectura).
- **Móvil:** `drive_step` y `drive_arc` cortan si en 4 s no avanza 5 mm o 1° en el sentido pedido. Antes empujaba 24 s y, yendo al revés, daba el avance por bueno. En los 986
  movimientos grabados del 1 al 23/12 no habría cortado ninguno; el peor, 3,2 s sin avanzar, en un giro.
- **Pinza vacía al cerrar (H54):** 4 lecturas seguidas < 0,2 A entre 0,7 y 2,0 s; la abre, sale por los puntos de la entrada y reintenta. En los 36 cierres grabados del 22 y
  23/12: las 10 vacías, a 1,3-1,5 s, y ningún limón. Con limón espera 0,7 s más (mediana). Pablo usaba < 1 A y dejaba juntar lecturas separadas por un corte.
- **Planificador** (`cinematica.py`): 48 planes completos iguales a los de antes, unas 7 veces más rápido en la notebook.
- **Puente:** al arrancar, si el brazo se mueve sin mando, manda `s` una vez (`hold_orphan`). Con el puente real en un ROS aislado y una placa simulada, llega a los 5 s. El
  puente sigue sin relanzarse solo (H03).
- **Visión:** la imagen anotada se dibuja solo si alguien la mira (H45). A los 30 s de prenderla mira si están las cámaras y, si no, la apaga y la prende otra vez (de 471 arranques
  grabados, 462 tardaron < 10 s). Falla propia corregida: si se volvía a prender mientras `parar_vision.sh` trabajaba, a los 5 s mataba también a la recién lanzada.
- **Pruebas:** puente 218 OK (9 nuevas); `yolo_ros` 18 OK, 1 salteada y la falla de estilo de siempre (28); 11 simulaciones de la auditoría, iguales antes y después. Sin `/pi-sync`,
  sin probar en el robot y sin revisión de Codex.
- **Sin tomar:** tamaño por la caja de YOLO, corriente 2/1 A al llegar a la canasta, automático sin conexión, división en módulos, app 0.19.0 y firmware `ros_sesion` (al relanzar el
  puente, el brazo queda bloqueado tanto tiempo como se había usado; arreglo: `hubo_ = false` en `armar()`).
- **Commits:** `dd867cf` acá, `de79578` en `pruebas-esp32` (rama `medir-ff-j3`) y `16c8666` en `vision_estereo`. Sin push. Para Mathias y Pablo, `~/Descargas/arturito_23dic.bundle`: los
  12 commits del 23/12, sin estas piezas; no subirlo a GitHub hasta cerrar H40.
- **En la Pi (24/12, 00:38), con la seta apretada y sin mover nada:** repo sincronizado y, con respaldo `.antes_20261224_piezas`, `bridge.py`, `collection_mission.py` y
  `physical_control.py` en el puente, `cinematica.py` en `~/scripts/20-brazo-coordinado/tools` y `detector_node.py` en `~/vision_estereo`. Mismo md5. Puente reiniciado, sin errores ni
  comandos al brazo. No cambió firmware ni paquetes de ROS: no se flasheó ni se compiló.
- **Planificador en la Pi:** 658 → 45 ms por plan (mediana de 5), con los mismos planes.
- **Visto al sincronizar:** la IMU, los ultrasonidos y el lidar no daban datos por la seta apretada (usuario): no es una falla. Al reiniciar el puente, la visión puede quedar lanzada dos veces, porque el viejo la prende al cerrarse (`bridge.py:249`): pasó en 6 de 186 reinicios. No explica H44 (el 23/12 fue una sola vez).

### 24/12, 00:45 a 02:14 — Hilera completa de 3 árboles, freno corregido, espera de la S3 y bumpers
- **Informe para compartir** (12 corridas, tiempo de cada acción, los 11 agarres, paso a paso): `INFORME_PRUEBAS_20261224.md`. Copia para Pablo en `~/Descargas`. Hay videos (usuario).
- **Hilera de 3 árboles completa** (01:50:47): 4 de 5 vistos en 621 s con la vuelta, 155 s por limón; la del 23/12, 3 de 8 en 709 s. El quinto colgaba a 32 cm del piso.
  Antes: 2 de 3 (1 árbol, cortada), 2 de 2 en 250 s (1 árbol) y 3 de 4 en 382 s (3 árboles, cortada en el 2).
- **Pinza:** 11 cierres, ninguno vacío (22 y 23/12: 7 de 27); el control al cerrar no confundió ningún limón. Dudosos de 0,63 a 0,89 A que estaban agarrados; uno de
  0,32 A antes de soltar (01:56:45), sin confirmar si cayó en la canasta. Marca de 0,8 a 7,4 mm, en `medir`.
- **Tiempos:** 88 s por limón (9 con la secuencia completa); volver el brazo de la canasta al reposo, 24 s cada vez.
- **El Móvil avanzó con algo adelante** (01:07:28; lo frenaron con el bumper): frenaba a < 35 cm, pero arrancaba con una sola lectura mayor, y al girar no miraba. Ahora pide
  40 cm libres durante 1 s, espera hasta 10 s y, girando, frena a < 15 cm. En las 37 frenadas grabadas, 45 cm salteaba un limón. **Visto en el robot** (02:12:20): 34 cm, esperó 1,9 s y siguió.
- **Cortes de la S3:** 00:58:39, 01:09:19, 01:16:23, 01:30:47 y 02:13:05; dos cortaron misiones, con el Móvil quieto. Paran todos los temas de golpe y vuelven a los ~2 s, desarmada. Cambiar
  de puerto USB (01:01) no lo arregló y el kernel no registra nada: causa sin encontrar.
- **La misión espera a la S3** hasta 10 s con el Móvil quieto (`BASE_LOST_S`), y la rearma cuando todos los datos son posteriores al silencio. Corta igual andando, en manual, con la
  seta, por el brazo o si cambió la odometría. Ensayo con el control y la misión reales y placas de mentira en ROS: vuelve en ~5 s. **En el robot no se vio:** el corte de las 02:13 fue sin misión.
- **Corte por supervisión** (01:49:00): más de 1,25 s sin latidos del celular en `Galaxy`; la Pi contestaba en 10 ms. Con un ping cada 0,25 s, ningún hueco en los 10 min siguientes. Sin causa.
- **Bumpers:** derecho (02:10:33, girando a 29°/s: frenó en ~0,2 s) y adelante (02:12:50). Cualquiera corta la misión, también con el Móvil quieto y el brazo trabajando.
  Después del derecho quedó torcido 16° y 4 intentos no arrancaron (lidar a 273 cm).
- **Batería:** 11,6 → 11,3-11,4 V en 1 h 10; `/battery` da picos sueltos de +1 V cuando se mueve el Móvil.
- **Commits:** `9f8d933` (freno) y `2b54af3` (espera de la S3), en la Pi desde la 01:21 y las 01:46, con respaldos `.antes_20261224_obstaculo` y `.antes_20261224_s3`. Puente **226 OK**, y las pruebas
  notan los 12 errores metidos a propósito. Sin revisión de Codex. Cierre a la tarde, sin la Pi: sin `/pi-sync` (solo le faltan documentos) ni `/verificar-robot`.
- **Subido después del cierre, a pedido del usuario:** en este repo, los cuadernos de R2 (5/6 v1.4, 7 v1.2 y 8 v1.3 borrador; `5bc13b0`), las fotos del 21 y 22/12 (`5ec1281`) y el STL del brazo largo (`c4a9505`).
  En `pruebas-esp32`, rama `medir-ff-j3` (sin pasar a `main`): marcas ArUco de 30 y 35 mm (`1c3d8bb`), fotos de ceros y finales de carrera y detector v4 (`8ba255d`, `4783196`). Quedan solo en la
  notebook el video `20_20_24.mp4` y el respaldo de la WROOM del 01/12 (puede tener la clave del wifi).
