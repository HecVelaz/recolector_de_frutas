# Auditoría técnica de Arturito R2D2: hallazgos

Corte del 23/12/2026. **Diagnóstico terminado:** 57 hallazgos (H01 a H57). Al final están las pruebas corridas, lo que quedó
sin revisar y el plan de mejora.
No se cambió código, no se flasheó ni se reinició ninguna placa, y no se movió el robot.

**Cómo leer esto**
- **De dónde sale la evidencia:** lectura del código; pruebas y simulaciones en una copia local; y registros, grabaciones y estado
  de la Pi, consultados sin escribir nada en ella. El punto 3 de cada hallazgo dice cuál es su caso. "A confirmar" = el mecanismo
  está en el código, pero su efecto real es una deducción.
- **Para repetirlo:** las simulaciones están en `auditoria/simulaciones/` y las mediciones de la Pi, en `auditoria/mediciones/`.
- Repos: **[R]** `recolector_de_frutas` (`main`, 960addc) · **[P]** `pruebas-esp32` (`medir-ff-j3`, a8f4a20; el firmware
  es el mismo que en `main`) · **[V]** `vision_estereo` (`main`, f0086d1).
- "Brazo" = `[P] 20-brazo-coordinado/`, el firmware que usa el robot. "Puente" = `[R] app/robot-bridge/`.
- Prioridades: **P0** crítico de seguridad · **P1** afecta el funcionamiento · **P2** mejora funcional, estabilidad o
  rendimiento · **P3** mantenibilidad y documentación.
- Toda corrección de firmware exige flashear: 12 V apagados y autorización previa.

## Índice

| ID | Prior. | Hallazgo | Se resuelve con |
|---|---|---|---|
| H01 | P0 | El brazo termina el movimiento aunque el puente se caiga | Firmware + puente; validar en el robot |
| H02 | P0 a confirmar | El sostén del brazo acumula potencia con los 12 V cortados | Puente (parcial) y firmware; validar en el robot |
| H40 | P0 | Los ESP32 se pueden comandar desde cualquier ROS 2 de la misma red wifi | Una regla de red en la Pi (con sudo), sin flashear; probar desde otra PC |
| H03 | P1 | Nadie vigila ni relanza el puente | Software en la Pi |
| H04 | P1 | Un `publish()` trabado frena todo el puente, incluido «Detener» | Software |
| H05 | P1 | El homing no comprueba si el brazo está en la canasta | Software |
| H06 | P1 | Al cortarse el agente se energizan articulaciones sueltas | Firmware |
| H07 | P1 | Una excepción en un callback apaga la telemetría hasta reiniciar | Software |
| H08 | P1 | La misión autónoma se evalúa como manual: la regla de la geocerca nunca actúa | Decisión + software |
| H29 | P1 | Rodear árbol con 1 parada: el regreso puede dar la vuelta entera al árbol | Software (una línea); simulado |
| H30 | P1 | Hilera: una maceta 6 cm más lejos de lo previsto no se encuentra y se pierde el árbol | Software; simulado; validar en el robot |
| H31 | P1 | El filtro de «limón estable» no filtra cuando el falso es el único a la vista | Software (dos líneas del localizador); simulado |
| H41 | P1 | El giróscopo se usa sin descontar su sesgo: pide 90° y gira 93° a la izquierda u 88° a la derecha | Software en la Pi; medido en 81 giros reales |
| H42 | P1 | Un segundo sin red cancela la misión entera | Decisión + software (puente y app) |
| H56 | P1 | La visión nunca se probó al sol, y la demo es afuera | Prueba afuera, lo antes posible; después, software |
| H09 | P2 a confirmar | Respuestas del brazo que se pierden sin aviso | Firmware + puente |
| H10 | P2 | Ningún firmware informa qué versión corre | Firmware; mientras tanto, comparar hashes |
| H11 | P2 | La evidencia completa se rearma a 50 Hz | Medir primero; software |
| H12 | P2 | Un solo hilo ROS para seguridad e imágenes | Medir primero; software |
| H13 | P2 | Batería baja: la base solo avisa | Firmware + medición |
| H14 | P2 | Superficies que no devuelven eco = camino libre | Medición física |
| H15 | P2 | Marcha atrás a ciegas | Software (límites) |
| H16 | P2 | Radio de rueda y trocha sin medir | Medición física |
| H17 | P2 | Constantes del brazo sin medir | Medición física |
| H18 | P2 | `ARQUITECTURA.md` describe una interfaz que el robot no usa | Documentación |
| H19 | P2 | Documentos con poses y calibraciones anteriores al 22/12 | Documentación |
| H20 | P2 | Brazo manual: hasta 0,6-0,9 s de movimiento sin órdenes | Decisión ya tomada; volver a medir |
| H32 | P2 | La grabación de cada misión no incluye el lidar ni los ultrasonidos laterales | Software (una línea) |
| H33 | P2 | Los tramos rectos tienen un límite fijo de 24 s, sin importar la distancia | Software; simulado |
| H34 | P2 | La odometría toma el rumbo de las ruedas y los giros se cierran con el giróscopo | Software en la Pi; simulado; validar en el robot |
| H35 | P2 | Si se cae el proceso de los planificadores, no hay más planes hasta reiniciar el puente | Software; comprobado |
| H36 | P2 | «(verificado)» quiere decir «no se lo vio», no «está en la canasta» | Software (texto y conteo) |
| H43 | P2 | La app dice «Inactivo» mientras el brazo sale de la canasta | Software (una letra) |
| H44 | P2 | Algunas corridas de la visión pierden imágenes todo el tiempo | Medir primero en la Pi: causa sin determinar |
| H45 | P2 | Casi la mitad de las imágenes con limón no llega a tener posición 3D | Software (detector); medir antes y después |
| H46 | P2 | `lanzar.sh` reinicia las placas sin confirmar que los 12 V estén apagados | Borrarlo de la Pi o exigir confirmación |
| H47 | P2 | 164 s por limón: lo que más conviene atacar son los intentos fallidos | Prioridades medidas; depende de otros hallazgos |
| H52 | P2 | Cambiar de pestaña durante una misión la cancela sin preguntar | Software (app, dos líneas) |
| H53 | P2 | La simulación de Gazebo no prueba lo que corre el robot | Software: sumar a los tests el simulador de esta auditoría |
| H54 | P2 | La pinza vacía se detecta a los 10 s, cuando a los 2 s ya se sabe | Software; medido en 27 cierres reales |
| H55 | P2 a confirmar | Después de un cierre vacío, el reintento apunta al mismo punto | Software + prueba en el robot; primero, una foto al cerrar |
| H57 | P2 | Nada detecta cuando la distancia de todo el limón sale corrida | Software; faltan imágenes de un caso para probarlo |
| H21 | P3 | Tres valores distintos para «cerrar la pinza» | Medición + software |
| H22 | P3 | `pz <us>` da la vuelta por encima de 65 535 | Firmware |
| H23 | P3 | Autorización con caracteres no ASCII: 500 en vez de 401 | Software |
| H24 | P3 | El modo solo brazo sigue exigiendo el dato de los bumpers | Software |
| H25 | P3 | API de ArUco que desapareció en OpenCV 4.7 | Software |
| H26 | P3 | `EncoderPCNT` duplicado, con una carrera ya corregida en la otra copia | Firmware |
| H27 | P3 | `lanzar_puente.sh` quedó obsoleto | Borrarlo |
| H28 | P3 | Comentarios que contradicen el código | Documentación |
| H37 | P3 | El Recolector sin limones no vuelve a donde arrancó | Software |
| H38 | P3 | El tronco de Rodear árbol se estima con los limones aunque el lidar ya lo acota | Software; simulado |
| H39 | P3 | Cabos sueltos en las misiones | Software |
| H48 | P3 | Las compilaciones dependen de versiones sin fijar | Software |
| H49 | P3 | El buzzer gasta 14 % de un núcleo sin sonar | Software |
| H50 | P3 | Qué no cubren las pruebas | Software |
| H51 | P3 | Cabos sueltos en la app, la visión y el brazo | Software |

---

## P0

### H01 · P0 · El brazo termina el movimiento aunque el puente se caiga
1. **Dónde:** Brazo `src/main.cpp:1042` e `include/config.h:186`; `[R] docs/ARQUITECTURA.md:74`.
2. **Problema:** el hombre muerto de 300 ms cuida solo el joystick (`jv`). `mv`, `mvp`, `j` y `h` siguen hasta el final
   sin que nadie los supervise.
3. **Evidencia:** `JOY_HOMBRE_MUERTO_MS` se usa solo en la rama del joystick. El firmware reacciona a la pérdida del
   *agente* micro-ROS (`src/capa_ros.cpp:113`; ping cada 500 ms, 3 sin respuesta: `[R] firmware/lib/EnlaceMicroRos/EnlaceMicroRos.h:11`),
   no a la del puente. `ARQUITECTURA.md:74` afirma lo contrario: "sin comando por 300 ms → mantiene posición y frena".
4. **Escenario:** la misión manda un `mv`; el proceso del puente muere o se traba y el agente sigue vivo.
5. **Consecuencias:** el brazo completa el recorrido y «Detener» en la app no hace nada. Solo queda la seta.
6. **Gravedad:** P0.
7. **Corrección:** latido opcional en el firmware: si el puente empezó a mandar un latido (p. ej. cada 200 ms) y falta
   1 s, ejecutar `s` solo en las articulaciones en movimiento. Opcional, para no romper el uso por serie. Alternativa
   sin flashear: que un proceso aparte en la Pi mande `s` si el puente no responde; es más lenta y depende de la Pi.
8. **Prueba:** test nativo del latido. En el robot, a baja velocidad y con una persona en la seta: `kill -STOP` al
   puente en medio de un `mv` y medir cuánto tarda en parar.
9. **Dependencias:** H03 y H04 (son las dos formas de llegar acá), `physical_control.py`, herramientas de `tools/`.

### H02 · P0 a confirmar · El sostén del brazo acumula potencia con los 12 V cortados
1. **Dónde:** Brazo `lib/Articulacion/Articulacion.cpp:465-471` y `:13`; `include/config.h:231,237` (J2) y `:270,277` (J3).
2. **Problema:** la WROOM no sabe que se apretó la seta. Si una articulación queda apenas corrida, el integrador del
   sostén sigue creciendo contra un motor sin tensión.
3. **Evidencia:** `uHold_ += khi·TS·e`, con tope en ±`dutyMax`. J2 y J3: `khi` = 8 %/(°·s), `dutyMax` = 70 %. Actúa con el
   error entre `bandaInt` (0,2° en J2; 0,1° en J3) y 1,5° (`REENTRADA_GRADOS`). Con 1° de error, de 0 a 70 % tarda unos 9 s;
   menos si ya sostenía peso. **Simulado** con el `Articulacion.cpp` y el `config.h` reales y un motor aproximado: si nadie mueve el
   brazo, no pasa nada. Si J2 o J3 se corren entre 0,5° y 1° durante 10 s sin tensión, al volver los 12 V saltan de 3 a 4° a
   20-38 °/s (unos 4 cm en la pinza); después el lazo las recupera. Con más corrimiento actúa la protección «sin cuentas» y no saltan.
4. **Escenario:** seta apretada con el brazo sosteniendo; el peso o una mano lo corren un poco; pasan unos segundos y se suelta.
5. **Consecuencias:** al volver la tensión, el motor arranca con mucha más potencia que la necesaria: tirón inesperado.
   No ocurre si la articulación quedó firme (freno, duty 0) ni en J1 (autobloqueo). Puede que las reductoras no dejen
   que se corra: por eso está a confirmar.
6. **Gravedad:** P0 si se confirma (movimiento al rearmar la parada de emergencia).
7. **Corrección:** primero, sin flashear: mientras la base informe `SETA`, el puente manda `s` una vez por segundo, así la
   referencia sigue al brazo y el error queda en cero (en la simulación, el salto desaparece). No mandarla si hay articulaciones
   sueltas: `s` las energiza (H06). Después, en el firmware: no integrar si hay duty alto y ninguna
   cuenta de encoder durante 1 s. El umbral debe superar el 44-48 % que J2 necesita para despegar (`config.h:243`).
   No hace falta tocar `khi` ni `dutyMax`.
8. **Prueba:** la simulación ya está hecha. En el robot falta ver si la reductora deja que el brazo se corra: seta 10 s en una pose
   despejada, sin tocarlo, soltar y medir el salto en grados con la telemetría.
9. **Dependencias:** estado de la base (S3), puente. Es el pendiente 0000x #1 de `[R] docs/PENDIENTES.md:58`.

### H40 · P0 · Los ESP32 se pueden comandar desde cualquier ROS 2 de la misma red wifi
1. **Dónde:** `[R] app/robot-bridge/arrancar_pi.sh:29` y `vigilar_agentes.sh:9`. Lo dan por resuelto `[R] CLAUDE.md:29`,
   `docs/DECISIONES.md:16` y `app/android-app/CONDICIONES_CONTROL.md:45`.
2. **Problema:** los agentes micro-ROS arrancan con `ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST`, pero la ignoran. Esa variable la
   interpreta la capa de ROS 2, y el agente usa Fast DDS directamente. Hoy la única protección es que cada PC de la red la tenga puesta.
3. **Evidencia:** leída en la Pi el 23/12. Los dos agentes son los únicos con el puerto 7400 (descubrimiento del dominio 0) abierto
   en todas las interfaces, y hay suscripciones al grupo 239.255.0.1 en `wlan0`. El puente, el buzzer y el daemon de ROS, con la
   misma variable, no lo abren. El ejecutable del agente no contiene ese nombre. El cortafuegos está apagado
   (`/etc/ufw/ufw.conf`: `ENABLED=no`). Antecedente: el 28/09 la simulación encontró el brazo real por la red
   (`[R] ros2_ws/src/simulacion/README.md:273`).
4. **Escenario:** otro grupo del curso, o una terminal propia sin el `export`, en el mismo wifi y con el dominio por defecto.
   `/cmd_vel` es de los nombres más usados en ROS.
5. **Consecuencias:** puede armar y mover la base, o mover el brazo, sin pasar por la app. El puente, limitado a `LOCALHOST`,
   probablemente ni lo vea.
6. **Gravedad:** P0. Necesita que el wifi deje hablar a los equipos entre sí; un hotspot de celular suele permitirlo.
7. **Corrección:** cerrar esos puertos hacia afuera, sin tocar código:
   `sudo iptables -I INPUT ! -i lo -p udp --dport 7400:7700 -j DROP`. Se pierde al reiniciar: una vez probada, dejarla en un servicio
   de arranque. No afecta SSH ni la app (van por TCP). Sin sudo, un paliativo: `XRCE_DOMAIN_ID_OVERRIDE=42` en los agentes y
   `ROS_DOMAIN_ID=42` en el resto; evita choques accidentales, no el acceso.
8. **Prueba:** con los 12 V apagados, `ros2 topic list` desde otra PC en el mismo wifi y sin la variable. Antes de la regla debería
   mostrar `/cmd_vel` (confirma el hallazgo); después, no. Comprobar que la app siga funcionando.
9. **Dependencias:** simulación, H46; corregir los tres documentos del punto 1.

---

## P1

### H03 · P1 · Nadie vigila ni relanza el puente
1. **Dónde:** Puente `arturito.service:8-9`, `arrancar_pi.sh:63`, `vigilar_agentes.sh:2-5`.
2. **Problema:** si el puente se cae, no vuelve solo.
3. **Evidencia:** el servicio es `oneshot` con `RemainAfterExit=yes`, así que systemd lo da por bueno aunque el proceso
   muera después; el puente se lanza con `nohup setsid … &`; el vigilante solo mira los agentes micro-ROS.
4. **Escenario:** una excepción, falta de memoria o un `kill` durante una misión.
5. **Consecuencias:** la app queda sin conexión hasta que alguien entre por SSH, y se da el caso de H01.
6. **Gravedad:** P1.
7. **Corrección:** sumar el puente a `vigilar_agentes.sh`: si `GET /health` (`bridge.py:458`) falla dos veces seguidas,
   anotar y relanzar. Cubre caída y cuelgue con el mecanismo que ya existe. Alternativa más formal: unidad de systemd
   propia con `Restart=on-failure`, que no detecta cuelgues.
8. **Prueba:** en la Pi, con los 12 V apagados: matar el puente, medir cuánto tarda en volver y comprobar que al
   arrancar no manda ningún movimiento.
9. **Dependencias:** H01, reconexión de la app. Relacionado: 0000x #9/#10 (`PENDIENTES.md:57`).

### H04 · P1 · Un `publish()` trabado frena todo el puente, incluido «Detener»
1. **Dónde:** Puente `bridge.py:183-193`, `physical_control.py:387-417`, `ros_base_output.py:40`.
2. **Problema:** se publica en ROS de forma síncrona dentro del lazo asyncio, el mismo que atiende HTTP, WebSocket y la
   supervisión.
3. **Evidencia:** la cadena de llamadas no tiene hilo ni límite de tiempo. Ya pasó: el puente se trabó ~1 s
   (`[R] docs/bitacora/2026-11.md:416`) y más de 0,3 s el 23/12 (`docs/BITACORA.md:421`). Se atribuyó a grabar `/cmd_vel` y
   se sacó de la grabación. Los registros lo confirman: el 22 y 23/12 cortó 9 misiones («Se interrumpió el control…», «dejó de
   confirmar…», datos `TOO_OLD`) y en las 34 posteriores al cambio, ninguna. En una de ellas las placas seguían mandando todo
   (30 lecturas del frente en los 3 s previos): el atrasado era el puente. Se corrigió la causa conocida, no la fragilidad.
4. **Escenario:** Fast DDS demora un `publish()` por un suscriptor lento.
5. **Consecuencias:** la base frena sola por el watchdog de la S3 (300 ms); el brazo sigue (H01) y «Detener» queda en cola.
6. **Gravedad:** P1.
7. **Corrección:** publicar desde un hilo propio con una cola de un solo lugar (gana la última orden) y registrar los
   atrasos del lazo. **No** pasar `/cmd_vel` a `BEST_EFFORT` solo en el puente: la S3 se suscribe en modo `RELIABLE`
   (`[R] firmware/base/src/capa_ros.cpp:242`) y dejaría de recibir órdenes.
8. **Prueba:** local, sin hardware: un publicador falso que duerme 1 s; `/health` debe responder en menos de 100 ms y la
   parada del brazo debe salir.
9. **Dependencias:** H01, misiones, watchdog de la base.

### H05 · P1 · El homing no comprueba si el brazo está en la canasta
1. **Dónde:** Puente `physical_control.py:97-100` y `:547-559`; Brazo `src/main.cpp:1339-1352`, `include/config.h:93`.
2. **Problema:** la regla "nunca con el brazo en la canasta" existe solo por escrito (`[R] docs/ESTADO.md:18`).
3. **Evidencia:** antes de mandar `h`, `home_lift_needed` mira que haya ceros y el ángulo de J2; J1 no se mira nunca.
4. **Escenario:** se pide homing con el brazo en la canasta grande (J1 125,6°) o en la chica (J1 95°).
5. **Consecuencias:** golpe contra la canasta o la caja. Con cero, la protección PLEGADO corta recién cuando J3 ya se
   empezó a desplegar, y en la chica no actúa porque J1 está por debajo de 111° (podría cortar antes la regla de la caja:
   sin probar). Sin cero, el firmware no puede saber dónde está.
6. **Gravedad:** P1: daño mecánico, a velocidad de homing y con el operador presente.
7. **Corrección:** en el puente. Con ceros: si J1 está sobre la zona de la caja, responder 409 con "Primero, «Brazo al
   reposo»"; usar el límite que ya tiene la regla de la caja, sin inventar otro. Sin ceros: pedir en la app la
   confirmación de que el brazo está fuera de la canasta.
8. **Prueba:** tests del puente con J1 en 125,6 y 95 (409 y ningún `h` enviado) y en 3 (se envía).
9. **Dependencias:** app (mensaje y confirmación), `brazo_al_reposo.py`. No requiere flashear.

### H06 · P1 · Al cortarse el agente se energizan articulaciones que estaban sueltas
1. **Dónde:** Brazo `src/capa_ros.cpp:113` y `src/main.cpp:1201-1207`.
2. **Problema:** al perder el agente se ejecuta `s`, que habilita y sostiene las tres articulaciones, también las que el
   operador había soltado con `x`.
3. **Evidencia:** el bucle llama a `reiniciarEstado()` y `sostenerAqui()` sin mirar el modo. La protección PLEGADO sí lo
   mira (`main.cpp:1347`: `modo() != Suelta`).
4. **Escenario:** brazo suelto para trabajar en él, o por una falla; se desconecta el USB, se reinicia la Pi o se cierra
   el agente.
5. **Consecuencias:** a los ~1,5 s los motores toman fuerza sin orden de nadie. Sostienen en el lugar, no recorren.
6. **Gravedad:** P1 (no P0 porque no hay desplazamiento).
7. **Corrección:** en el camino del corte, saltear las que están en `Suelta`. El `s` manual queda igual.
8. **Prueba:** en banco: `x`, cerrar el agente y comprobar en el estado que siguen sueltas. Repetir con el brazo
   sosteniendo: debe seguir sostenido.
9. **Dependencias:** procedimiento de cierre (el agente se cierra con TERM) y H02.

### H07 · P1 · Una excepción en un callback apaga la telemetría hasta reiniciar
1. **Dónde:** Puente `ros_source.py:270-275`, `:267-268` y `:176-190`.
2. **Problema:** cualquier excepción dentro de un callback termina para siempre el hilo de ROS.
3. **Evidencia:** el `try` envuelve todo el bucle de `spin_once`; al salir, solo guarda el nombre de la excepción.
   `detections` convierte imágenes y mide limones sin protección propia.
4. **Escenario:** una imagen dañada o un error de OpenCV en un solo cuadro.
5. **Consecuencias:** `ROS_UNAVAILABLE` (`control_gate.py:98-99`): se corta la misión y no hay mando hasta reiniciar el
   puente a mano. Falla hacia el lado seguro, pero sin el detalle del error para diagnosticarlo.
6. **Gravedad:** P1.
7. **Corrección:** envolver cada callback al suscribirse: registrar el error completo y seguir con el próximo mensaje.
8. **Prueba:** test local: un callback que falla una vez; `available` sigue en verdadero y el mensaje siguiente se procesa.
9. **Dependencias:** visión, misiones, estado que muestra la app.

### H08 · P1 · La misión autónoma se evalúa como manual: la regla de la geocerca nunca actúa
1. **Dónde:** Puente `control_gate.py:100-101`, `bridge.py:409`, `physical_control.py:257-259`.
2. **Problema:** hay una regla que bloquea el modo autónomo sin geocerca, pero nadie le informa que el modo es autónomo.
3. **Evidencia:** `geofence_enforced` es siempre `False`, y `blockers()` llama a `evaluate()` sin `mode`, que por defecto es
   manual, también durante una misión.
4. **Escenario:** misión al aire libre con odometría errada o una marca mal leída.
5. **Consecuencias:** la zona de trabajo no está limitada, aunque el código da a entender que sí. La misión acota cada tramo
   (≤ 1,5 m al reubicarse, ≤ 20 cm marcha atrás), pero no la distancia total al inicio.
6. **Gravedad:** P1.
7. **Corrección:** decidir una de dos. Recomendada: radio máximo por odometría desde el inicio de la misión, reutilizando
   `floor_geofence.py`, y pasar `mode=AUTONOMOUS`. Si no: borrar la regla y documentar que la zona la cuida el operador.
8. **Prueba:** tests: misión fuera del radio → se detiene con el motivo; sin geocerca → `GEOFENCE_NOT_ENFORCED`.
9. **Dependencias:** H16 (odometría), misiones, app.

### H29 · P1 · Rodear árbol con 1 parada: el regreso puede dar la vuelta entera al árbol
1. **Dónde:** Puente `collection_mission.py:537` (llamada) y `:999-1001` (cálculo).
2. **Problema:** con menos de 4 paradas el regreso es «en sentido horario»: si el rumbo que falta es positivo, por mínimo que
   sea, se le restan 360°. Con 1 parada el robot ya está en el lugar y ese rumbo es casi cero, con cualquier signo.
3. **Evidencia:** simulado con el código real. Si faltan +0,008° (un pulso de encoder), recorre 4,28 m en 121 s, con un giro de
   180° al lado del árbol; si faltan −0,008°, no se mueve. En misiones completas simuladas con 1 parada: 7 de 40 dieron la vuelta.
   Con 2 y 4 paradas no pasa (54 corridas), ni con 3 en el regreso solo. Los tests actuales no lo ven: la odometría simulada queda exactamente en cero.
4. **Escenario:** Rodear árbol con 1 parada (la app deja elegirla) y una reubicación, o la mínima vibración, antes de volver.
5. **Consecuencias:** movimiento largo que nadie espera, justo en la opción pensada para "poco espacio". Lo cubren el ultrasonido del
   frente, los bumpers y la seta.
6. **Gravedad:** P1.
7. **Corrección:** decidir el sentido con lo que se espera desandar, −90° × (paradas − 1): entre el rumbo que falta y ese mismo
   ± 360°, usar el más cercano. Con 1 parada queda siempre el giro corto; con 2 y 3 no cambia nada.
8. **Prueba:** test con +5° y −5° de desvío y 1 parada: los dos deben girar 5° y recorrer 0 m. **Hasta corregirlo, no usar 1 parada.**
9. **Dependencias:** app (selector de paradas), odometría (H34).

### H30 · P1 · Hilera: una maceta 6 cm más lejos de lo previsto no se encuentra y se pierde el árbol
1. **Dónde:** Puente `collection_mission.py:175` (`LIDAR_TRUST_M`), `:206`, `:220`, `:793-801` (búsqueda) y `:676-680` (tronco supuesto).
2. **Problema:** son dos errores encadenados. El lidar solo acepta lecturas de hasta 60 cm, pero desde el 23/12 la Hilera trabaja con la
   maceta a 50 y las macetas 2 y 3 son más chicas: su lectura normal es 54,4 cm y quedan 5,6 de margen. Y si no la encuentra, supone
   el tronco respecto de donde quedó el robot, que ya se pasó 35 cm buscando.
3. **Evidencia:** misión completa simulada con el código real. Maceta 2 corrida 5 cm: 9 de 9 limones. Corrida 6 cm: **0 de 3 en ese
   árbol**, con el tronco supuesto 38 cm más adelante del real. Coincide con lo que pasó en el robot (`[R] docs/BITACORA.md:464`:
   "no encontró la maceta (lidar a 222 cm)… salió «del otro lado del tronco»"), pero falta confirmar que la causa haya sido esta (H32).
   En las misiones guardadas el lidar encontró la maceta en 10 de 11 búsquedas; la que falló fue esa: 1 limón visto y 0 cosechados.
   Segunda forma: si al empezar la búsqueda ya la ve (maceta 25 cm más cerca de la 1), avanza 20 cm a ciegas y la pierde (error de 41 cm).
4. **Escenario:** macetas puestas a ojo, o el robot corrido unos centímetros al llegar al árbol 2.
5. **Consecuencias:** se pierden todos los limones de ese árbol. Es el primer pendiente del proyecto (`PENDIENTES.md`, 0.0).
6. **Gravedad:** P1.
7. **Corrección:** (a) tope propio para la Hilera, por ejemplo 0,90 m: en la simulación recupera 9 de 9 con la maceta hasta 20 cm
   corrida; (b) si igual no aparece, volver al punto previsto y ubicar el tronco en la línea de la hilera (`row` + 80 cm por árbol),
   no desde la pose actual; (c) si ya la ve al empezar, avanzar de a 5 cm hasta el otro borde y tomar el medio.
8. **Prueba:** tests con la maceta a ±12 cm de costado y ±25 cm a lo largo. En el robot, sin brazo: anotar qué lee el lidar con la
   maceta a 55, 62, 70 y 85 cm, y comprobar que detrás de los árboles no haya nada a menos de 1 m.
9. **Dependencias:** H32 (sin grabar el lidar no se puede confirmar), H34, medidas de las macetas (`MEDIR`).

### H31 · P1 · El filtro de «limón estable» no filtra cuando el falso es el único a la vista
1. **Dónde:** `[V] ros_pkgs/yolo_ros/yolo_ros/localizador_node.py:64` y `:83`; Puente `collection_mission.py:1605`, `:479`, `:691` y `:2563`.
2. **Problema:** el escaneo pide que el limón aparezca en el 60 % de las imágenes, pero el localizador no publica nada cuando no ubica
   ninguno. Las imágenes vacías no se cuentan y el porcentaje sale inflado.
3. **Evidencia:** los dos `return` tempranos del localizador. Simulado con la función real `group_lemons`: un falso limón visto en
   el 20 % de las imágenes se acepta el 0 % de las veces si hay otro limón a la vista y el **92 %** si está solo.
4. **Escenario:** árbol ya cosechado o sin limones, con un reflejo o una hoja que YOLO marca de a ratos.
5. **Consecuencias:** el brazo va a buscar un limón que no existe; con «insistir hasta agarrar» son hasta 6 intentos de ~1 min. Los falsos
   limones ya figuran como riesgo en `[R] docs/ESTADO.md:10`.
6. **Gravedad:** P1.
7. **Corrección:** que el localizador publique siempre `/limon/todos`, vacío si no hay ninguno. El puente ya sabe leer una lista vacía y
   la cuenta sola. Antes, revisar que `punta.py` también la acepte.
8. **Prueba:** test con 20 imágenes, 4 con el falso y 16 vacías: ningún limón. En el robot: escaneo de un árbol sin limones, 10 veces.
9. **Dependencias:** visión, `punta.py`, tiempo de espera `NO_LEMON_S`.

### H41 · P1 · El giróscopo se usa sin descontar su sesgo: pide 90° y gira 93° a la izquierda u 88° a la derecha
1. **Dónde:** Puente `ros_source.py:78` y `collection_mission.py:1548`; base `src/main.cpp:452` (comando `cal`).
2. **Problema:** quieto, el giróscopo marca −0,45 °/s. El firmware lo corrige con `cal`, pero ningún script ni el puente lo mandan,
   y el puente integra la lectura cruda.
3. **Evidencia:** 81 giros de más de 60° grabados el 22 y 23/12. A la izquierda marca 90,5° y gira 92,9°; a la derecha marca 90,4° y
   gira 88,2°. Control independiente: sin el sesgo, las ruedas difieren lo mismo a los dos lados (1,033 y 1,032); con él, no (1,06 y 1,01).
4. **Escenario:** cada giro de Rodear árbol, Hilera y reubicación (duran unos 5 s).
5. **Consecuencias:** 2,3° de error por giro, que a 60 cm son 2,4 cm; se suma cuando los giros son para el mismo lado.
6. **Gravedad:** P1.
7. **Corrección:** en `ros_source.py`: con la base quieta más de 1,5 s según la odometría, promediar la velocidad de giro, guardarla
   y restarla al integrar. Probada sobre esas grabaciones, se pudo medir antes en 39 de los 81 giros, y ahí difiere 0,02° como máximo
   de usar el sesgo de toda la misión (en todo el historial, 270 de 451 y 0,14°). En los demás la grabación no tiene un rato quieto antes
   del giro. El puente lo tendría si mide desde que arranca, pero eso no está probado. No alcanza con mirar
   «el segundo anterior» a cada giro: a veces la base todavía se mueve y el error llega a 8,8°. Más simple, pero peor: mandar `cal`
   al arrancar, con la base quieta; se pierde si la S3 se reinicia.
8. **Prueba:** test con una IMU falsa de −0,5 °/s. En el robot: 4 giros de 90° a cada lado contra una marca en el piso, antes y después.
9. **Dependencias:** H16 y H34, que no se puede aplicar sin esto.

### H42 · P1 · Un segundo sin red cancela la misión entera
1. **Dónde:** Puente `collection_mission.py:1477` y `:1497`; app `ui/screens/PhysicalControlScreen.kt:186-212`.
2. **Problema:** que el robot frene si se pierde el celular es correcto y ya está decidido (`[R] docs/DECISIONES.md:194`). Pero además
   se cancela la misión: la app a 1 s sin respuesta y el puente a 1,25 s.
3. **Evidencia:** el 23/12, entre las 18:55 y las 21:01, 4 de 11 corridas de Hilera terminaron así: una a los 144 s y otra
   llevando el limón a la canasta. La bitácora encontró dos causas de red (`docs/BITACORA.md:447`); desde las 20:04, ninguna de 6.
4. **Escenario:** un corte breve de wifi durante la demo al aire libre.
5. **Consecuencias:** se pierde la corrida y hay que volver a ubicar el robot.
6. **Gravedad:** P1.
7. **Corrección:** dejar el freno en 1,25 s, como está, y cambiar solo lo que sigue: quedar en pausa (base en cero, el brazo
   termina su tramo y sostiene) hasta 20 s. Si vuelve la misma app, continúa; si no, termina como hoy. La app tiene que reintentar
   durante ese tiempo en vez de cancelar. **Requiere tu decisión:** no alarga el tiempo de frenado, pero el robot retoma solo.
8. **Prueba:** tests con el latido cortado 3 s (sigue) y 25 s (termina). En el robot: apagar el wifi del celular 5 s con la base quieta.
9. **Dependencias:** H01, H04.

### H56 · P1 · La visión nunca se probó al sol, y la demo es afuera
1. **Dónde:** `[R] docs/PENDIENTES.md:47` y `docs/ESTADO.md:64`; `[V] launch/camaras_comun.py:40-53`.
2. **Problema:** las cámaras NoIR no filtran el infrarrojo, y el sol tiene mucho: cambia el color y el brillo del limón y de las hojas.
   Nadie midió cómo responden ahí YOLO y el estéreo.
3. **Evidencia:** figura como pendiente en los dos documentos. La exposición y el balance de blancos quedan en automático. En la
   bitácora no hay ninguna prueba al sol. Tampoco hay registro de con qué fotos se entrenó el modelo en uso (v4, 20/11): el
   de versiones termina en la v3.
4. **Escenario:** la demo, con sol directo, contraluz o sombra de hojas.
5. **Consecuencias:** sin limones detectados, o con falsos, ninguna misión sirve.
6. **Gravedad:** P1.
7. **Corrección:** medir antes de cambiar nada. Si falla, en este orden: elegir hora y lugar con sombra; fijar exposición y balance de
   blancos con los controles de la cámara; reentrenar con esas mismas fotos. Y anotar de dónde salió la v4.
8. **Prueba:** afuera, a la hora de la demo, 2 o 3 limones a 60-100 cm, al sol y a la sombra: limones vistos, falsos y distancia contra
   cinta, en 30 imágenes de cada caso. De paso, el lidar contra la maceta a 30-60 cm al sol.
9. **Dependencias:** H31, H45, H57.

---

## P2

### H09 · P2 a confirmar · Respuestas del brazo que se pierden sin aviso
1. **Dónde:** Brazo `src/capa_ros.cpp:114-119`, `src/main.cpp:66` y `:1446`; `[R] firmware/lib/EnlaceMicroRos/EnlaceMicroRos.h:87`.
2. **Problema:** un aviso de llegada o de error puede perderse y nadie se entera.
3. **Evidencia:** se ignora el resultado de `rcl_publish` y se borra el texto igual; la cola de 24 mensajes descarta si está
   llena (decisión anotada en el código, para no bloquear el control); el texto se corta en 1024 caracteres.
4. **Escenario:** enlace cargado justo cuando el brazo informa `LLEGO` o `MV_ERROR`.
5. **Consecuencias:** la misión no lo tolera: espera hasta 90 s (`collection_mission.py:1679-1699`, `MV_TIMEOUT`), da por fallido un
   movimiento bueno y ese agarre se pierde.
6. **Gravedad:** P2: no hay casos registrados.
7. **Corrección:** borrar el texto solo si se publicó bien y sumar un contador de mensajes perdidos en `/brazo/estado`. En la
   misión, confirmar la llegada también con los ángulos del estado.
8. **Prueba:** test con una publicación que falla; en el robot, contador en 0 tras 10 ciclos de agarre.
9. **Dependencias:** misiones, `punta.py`.

### H10 · P2 · Ningún firmware informa qué versión corre
1. **Dónde:** Brazo `src/` y `platformio.ini`; `[R] firmware/base/src/` y `platformio.ini`.
2. **Problema:** no hay forma de preguntarle a una placa qué firmware tiene; se depende de lo anotado a mano.
3. **Evidencia:** no aparece versión, fecha de compilación ni commit en las fuentes. Además, el binario local del brazo
   (438 480 bytes, sha256 `5fa4a80a5fe7…`) es del 22/12 21:09 y el último commit que toca ese firmware (bb88b9f) es de las
   21:48: no está probado que coincidan. Tampoco se comparó con el de la Pi.
4. **Escenario:** alguien flashea uno de los binarios anteriores al 22/12, que siguen guardados y no se deben usar
   (`[R] docs/ESTADO.md:13`).
5. **Consecuencias:** límites o ceros de otra geometría sin ningún aviso.
6. **Gravedad:** P2.
7. **Corrección:** una línea con `__DATE__ " " __TIME__` en el mensaje de arranque y en el estado de cada placa. Mejor
   aún, el hash del commit. Mientras tanto, comparar hashes por SSH (solo lectura).
8. **Prueba:** el estado muestra la versión y coincide con el binario anotado en `ESTADO.md`.
9. **Dependencias:** `/pi-sync`, `/verificar-robot`, app si se quiere mostrar.

### H11 · P2 · La evidencia completa se rearma a 50 Hz
1. **Dónde:** Puente `bridge.py:183-193` y `:396`, `physical_control.py:253`, `:394` y `:456-457`, `telemetry.py:31-33`.
2. **Problema:** cada ciclo copia y evalúa toda la telemetría, y cada orden de velocidad de la misión lo repite.
3. **Evidencia:** `tick()` → `blockers()` → `snapshot()` con `deepcopy`, cada 20 ms; `mission_velocity()` vuelve a llamar a `tick()`.
4. **Escenario:** misión con visión activa, cuando la CPU de la Pi está más cargada.
5. **Consecuencias:** posible atraso en el mismo lazo que manda velocidad. **Sin medir**: puede ser despreciable.
6. **Gravedad:** P2.
7. **Corrección:** solo si la medición lo justifica: armar una evidencia por ciclo y pasarla con el argumento `evidence=`, que
   `blockers()` ya acepta, o bajar la supervisión a 20 Hz.
8. **Prueba:** medir p50 y p99 de `tick()` y el % de CPU del proceso, antes y después, en la Pi.
9. **Dependencias:** H04, misiones.

### H12 · P2 · Un solo hilo ROS para la telemetría de seguridad y las imágenes
1. **Dónde:** Puente `ros_source.py:50` y `:176-193`.
2. **Problema:** el mismo ejecutor de un hilo atiende el estado de la base y procesa imágenes y estéreo.
3. **Evidencia:** `SingleThreadedExecutor` único para todas las suscripciones.
4. **Escenario:** video y detección activos durante un movimiento.
5. **Consecuencias:** si una imagen demora, los datos de la base envejecen y se corta el mando con `_TOO_OLD`. No encontré
   ningún corte documentado que se deba a esto.
6. **Gravedad:** P2.
7. **Corrección:** medir primero. Si la visión suma más de 100 ms, pasar las imágenes a otro hilo.
8. **Prueba:** edad máxima de cada dato con y sin video, 5 min cada una.
9. **Dependencias:** visión, H07.

### H13 · P2 · Batería baja: la base solo avisa
1. **Dónde:** `[R] firmware/base/lib/BaseLogica/SeguridadBase.cpp:23` y `SeguridadBase.h:14`; Puente `control_gate.py:131-132`.
2. **Problema:** por debajo de 10,5 V la S3 marca `BATERIA_BAJA` y no limita nada; el corte depende del puente.
3. **Evidencia:** la bandera solo se informa (`src/capa_ros.cpp:211`). Es una decisión documentada (`docs/ESTADO.md:47`).
4. **Escenario:** manejo sin el puente, o el puente trabado.
5. **Consecuencias:** descarga de más de la LiPo 3S y caídas de tensión con el brazo sosteniendo.
6. **Gravedad:** P2.
7. **Corrección:** en la S3, bajar la velocidad máxima con batería baja y frenar en un segundo umbral, con histéresis como la
   del vuelco. El umbral se elige midiendo la tensión con carga.
8. **Prueba:** tests nativos de `BaseLogica`; en el robot, registro de tensión en marcha y con el brazo cargado.
9. **Dependencias:** divisor de batería, umbrales del puente (comprobar que coincidan).

### H14 · P2 · Superficies que no devuelven eco = camino libre
1. **Dónde:** `[R] firmware/lib/HCSR04/HCSR04.cpp:52-54`, `firmware/base/lib/BaseLogica/SeguridadBase.cpp:65-71`.
2. **Problema:** el eco larguísimo se toma como "nada al alcance". Es correcto en general, pero hojas, tela o superficies
   inclinadas también pueden no devolver eco.
3. **Evidencia:** eco largo → `INFINITY` → no frena. El sensor desconectado sí está bien resuelto: sin pulso → `NAN` → bloquea.
4. **Escenario:** el follaje de un arbolito o la pierna de una persona frente al robot.
5. **Consecuencias:** no baja la velocidad ni para; queda el bumper frontal.
6. **Gravedad:** P2. Es un límite del sensor, no un error del código.
7. **Corrección:** medir y, según el resultado, bajar la velocidad de las misiones cerca de los árboles.
8. **Prueba:** maceta, arbolito, pierna con pantalón y cartón a 45°, a 0,2, 0,5 y 1 m: % de lecturas sin obstáculo.
9. **Dependencias:** misiones, bumper frontal.

### H15 · P2 · Marcha atrás a ciegas
1. **Dónde:** `[R] firmware/base/src/capa_ros.cpp:193-194`.
2. **Problema:** no hay ningún sensor atrás.
3. **Evidencia:** los tres bumpers son frente, izquierda y derecha; el HC-SR04 mira adelante. Ya está anotado en `docs/PENDIENTES.md:57`.
4. **Escenario:** regreso al origen o un retroceso de la misión con alguien detrás.
5. **Consecuencias:** choque sin detección.
6. **Gravedad:** P2.
7. **Corrección:** sin comprar nada: tope de velocidad y de distancia en reversa, girar antes de volver cuando haya lugar y
   avisar con el buzzer antes de retroceder.
8. **Prueba:** test del tope en reversa; ensayo con una caja de cartón detrás.
9. **Dependencias:** misiones, buzzer.

### H16 · P2 · Radio de rueda y trocha sin medir
1. **Dónde:** `[R] firmware/base/include/base_config.h:41-44`.
2. **Problema:** 0,075 m y 0,40 m son estimaciones marcadas `MEDIR`.
3. **Evidencia:** los comentarios del propio archivo. Además, en 81 giros reales las ruedas anotan 3,2 % más que el giróscopo sin
   sesgo, igual a los dos lados: daría una trocha efectiva de unos 0,413 m. Es un indicio y no una medición, porque la escala del
   giróscopo tiene su propia tolerancia (unos ±3 %). El 13/11 ya se había visto algo parecido: unos 2° de más cada 90°
   (`[P] 25-teleop-pi/tools/movimiento.py:4`).
4. **Escenario:** cualquier avance o giro por odometría.
5. **Consecuencias:** error proporcional en distancias (radio) y giros (trocha), que se acumula en Rodear árbol e Hilera.
6. **Gravedad:** P2.
7. **Corrección:** medir con cinta y con el inflado real, y ajustar con un ensayo. No cambiar los valores antes.
8. **Prueba:** 2 m en línea recta ×5 y 5 vueltas en el lugar en cada sentido: error medio y dispersión.
9. **Dependencias:** H08, misiones, simulación (falta ver si usa las mismas medidas).

### H17 · P2 · Constantes del brazo sin medir
1. **Dónde:** Brazo `include/config.h:33-35` (`FRANJA_ABAJO`), `:74-75` (`CAJA_ARRIBA`), `:200` (paso de J1), `:229-231` (tope de J2 en
   50°), `:272` (prealimentación de J3); `lib/CorrientePinza/CorrientePinza.h:10` (`MV_POR_A`).
2. **Problema:** límites y ganancias calculados o provisorios desde el cambio de geometría del 22/12.
3. **Evidencia:** marcados `MEDIR` o `PROVISORIO` en el código.
4. **Escenario:** poses cerca de un límite o carga distinta de la probada.
5. **Consecuencias:** se rechazan poses válidas o queda menos margen que el supuesto. Si el ACS712 no es el de 30 A, los
   amperes informados están mal (66 mV/A contra 100 o 185); el corte de pinza vacía (< 1 A) sirve igual mientras se
   haya elegido con el mismo factor.
6. **Gravedad:** P2.
7. **Corrección:** medir en este orden: J3 (`probar_ff_j3.py`, ya escrito y sin correr), tope de J2, tablas de franja y caja, chip
   del ACS712 (se lee a simple vista).
8. **Prueba:** repetibilidad y pico de velocidad antes y después; despeje con cinta en las poses límite.
9. **Dependencias:** `punta.py`, zona de agarre del puente, H19.

### H18 · P2 · `ARQUITECTURA.md` describe una interfaz que el robot no usa
1. **Dónde:** `[R] docs/ARQUITECTURA.md:74` y `:88-94`; `[R] ros2_ws/src/mision/mision/nodo_mision.py:16-21`, `:91` y `:107`.
2. **Problema:** los tópicos documentados son los de la simulación, no los del robot.
3. **Evidencia:** el documento lista `/brazo/joint_cmd`, `/pinza/*` y `/limones/*`; el robot usa `/brazo/comando` y `/brazo/estado` (texto) y
   `/limon/todos`.
4. **Escenario:** alguien lanza `mision` en la Pi con el robot encendido.
5. **Consecuencias:** ese nodo publica `/cmd_vel` a 10 Hz siempre y pide armar la base. El puente detecta otro publicador y no
   habilita su mando (`physical_control.py:262`), pero no frena al otro. Sin probar.
6. **Gravedad:** P2.
7. **Corrección:** tabla corta de la interfaz real, y marcar `mision`, `brazo_ik` y `firmware/brazo` como simulación o históricos.
8. **Prueba:** comparar la tabla con `ros2 topic list -t` en la Pi (solo lectura).
9. **Dependencias:** aislamiento de la simulación, que falta verificar.

### H19 · P2 · Documentos con poses y calibraciones anteriores al 22/12
1. **Dónde:** `[P] notas/ESTADO.md:21`, `:58-59`, `:62` y `:64`; `[V] docs/ESTADO.md:19`; `[V] CLAUDE.md:57`.
2. **Problema:** dos de los tres repos muestran como vigente un estado viejo.
3. **Evidencia:** reposo `mv 3 17 4` contra el actual (3; 5,7; 63,4) (`[R] docs/ESTADO.md:16`); binario del 21/12 contra el del 22/12
   (`:13`); app 0.11.1 contra 0.18.6; calibraciones `…20261221` y `calibracion_mastil/` contra `…20261222b` (`[V] config/camaras.yaml:29`).
4. **Escenario:** alguien manda esa pose. El cero de J2 se corrió unos 30° (`config.h:229`), así que ya no es la misma postura.
5. **Consecuencias:** movimiento a una pose no prevista, o tiempo perdido con la calibración equivocada.
6. **Gravedad:** P2.
7. **Corrección:** cambiar esas líneas por un enlace a `[R] docs/ESTADO.md` y al `camaras.yaml`, sin copiar números.
8. **Prueba:** sumar a `/verificar-robot` la búsqueda de esas cadenas viejas.
9. **Dependencias:** los tres repos.

### H20 · P2 · Brazo manual: hasta 0,6-0,9 s de movimiento sin órdenes
1. **Dónde:** Puente `physical_control.py:40` y `:398-413`; Brazo `include/config.h:186`.
2. **Problema:** si se corta el wifi, el puente repite la última orden del joystick hasta 0,6 s; si además muere el puente,
   se suman los 0,3 s del firmware.
3. **Evidencia:** `ARM_LEASE = .6`, `ARM_REPEAT = .1`; `JOY_HOMBRE_MUERTO_MS = 300`.
4. **Escenario:** el operador suelta el joystick justo cuando se corta la red.
5. **Consecuencias:** unos 4-7° de más, según lo documentado.
6. **Gravedad:** P2: es una decisión consciente, por los cortes de wifi.
7. **Corrección:** mantenerla. Si la red mejora, bajar `ARM_LEASE`; no conviene cambiarla a ciegas.
8. **Prueba:** apagar el wifi de la tablet con el brazo en movimiento lento y medir los grados de más.
9. **Dependencias:** app, red.

### H32 · P2 · La grabación de cada misión no incluye el lidar ni los ultrasonidos laterales
1. **Dónde:** Puente `collection_mission.py:2126-2128` y `:788-810`.
2. **Problema:** falta justo el sensor del que depende encontrar la maceta.
3. **Evidencia:** la lista grabada tiene `/range/frente`, pero no `/range/lidar_izq`, `/range/izq` ni `/range/der`. La búsqueda tampoco anota
   lo que leyó en cada paso: solo queda la última lectura.
4. **Escenario:** la Hilera del 23/12 (3 de 8): no hay forma de saber si la maceta 2 estaba a 62 cm o no estaba.
5. **Consecuencias:** el principal problema abierto no se puede diagnosticar después; hay que repetirlo en el robot.
6. **Gravedad:** P2.
7. **Corrección:** sumar los tres tópicos (son livianos) y anotar en los eventos la lectura de cada paso de `pot_search`.
8. **Prueba:** `ros2 bag info` de una misión muestra mensajes en los tres.
9. **Dependencias:** H30. No agregar `/cmd_vel`: se sacó por el corte del puente (H04).

### H33 · P2 · Los tramos rectos tienen un límite fijo de 24 s, sin importar la distancia
1. **Dónde:** Puente `collection_mission.py:1521` y `:1545`.
2. **Problema:** a 0,10 m/s alcanza para ~2,2 m; marcha atrás, a 0,06 m/s, para 1,35 m. Un tramo más largo se corta por tiempo.
3. **Evidencia:** simulado con el código real: 2,2 m sí, 2,3 m no; −1,35 m sí, −1,4 m no. La vuelta de la Hilera de 3 árboles mide
   184 cm (20,4 s) y, si no encuentra la maceta 3, 218 cm (24,3 s): sin margen, y en el robot las ruedas pueden ir algo más lento.
   El arco sí calcula su límite según la distancia (`:1153`).
4. **Escenario:** regreso de la Hilera, o del Recolector después de varias reubicaciones.
5. **Consecuencias:** la misión termina en «no completó el movimiento», con el robot a mitad del regreso.
6. **Gravedad:** P2.
7. **Corrección:** `limit = monotonic() + 10 + 2 * abs(value) / 1000 / top` en los rectos, como en el arco.
8. **Prueba:** test de 3 m hacia adelante y 1,5 m hacia atrás con la base simulada.
9. **Dependencias:** H30.

### H34 · P2 · La odometría toma el rumbo de las ruedas y los giros se cierran con el giróscopo
1. **Dónde:** `[R] firmware/base/lib/BaseLogica/Diferencial.cpp:42-47`; Puente `ros_source.py:78` y `:86`, `collection_mission.py:1548`.
2. **Problema:** son dos rumbos distintos. Cada giro de 90° es bueno según el giróscopo, pero la odometría lo anota con el error de la
   trocha, que está sin medir, y con ese rumbo se ubican el inicio, la hilera y los limones guardados.
3. **Evidencia:** Hilera simulada con la trocha real 5 % distinta de la configurada: termina a 28 cm y 13° del inicio; con 10 %, a
   54 cm y 25°. Con el rumbo del giróscopo, 0 cm en los dos casos. El proyecto ya lo había aprendido en la simulación de septiembre
   ("odometría de ruedas desviada 13 cm → rumbo del giróscopo", `[R] docs/bitacora/2026-09.md:127`), pero no se pasó al robot.
   Medido en 81 giros reales: la diferencia es de 3,2 %, más el sesgo del giróscopo (H41).
4. **Escenario:** cualquier misión con varios giros.
5. **Consecuencias:** no afecta la cosecha en cada árbol (el lidar vuelve a ubicarlo); sí el regreso al inicio y los limones
   recordados después de reubicarse (~1° por cada 20° girados, con 5 % de error).
6. **Gravedad:** P2.
7. **Corrección:** **primero H41**: con el sesgo de hoy, usar el rumbo del giróscopo toda la misión lo desviaría 27° por minuto.
   Después, en `ros_source.py` y sin flashear: rearmar la posición con el avance de las ruedas y el rumbo del giróscopo ya
   corregido. Como mínimo, medir la trocha (H16).
8. **Prueba:** test con trocha falsa de +10 %. En el robot: 4 giros de 90° y comparar el rumbo de `/odom` con el del giróscopo; después,
   cuadrado de 1 m y distancia al punto de partida, antes y después.
9. **Dependencias:** H41 (obligatoria), H16.

### H35 · P2 · Si se cae el proceso de los planificadores, no hay más planes hasta reiniciar el puente
1. **Dónde:** Puente `collection_mission.py:1558-1569`.
2. **Problema:** el proceso aparte se crea una sola vez; si muere, el puente sigue usando el grupo roto.
3. **Evidencia:** comprobado en la notebook: después de matar ese proceso, los tres pedidos siguientes dan `BrokenProcessPool`.
4. **Escenario:** falta de memoria con la visión prendida, o un `kill` de más.
5. **Consecuencias:** fallan todas las misiones, y también «Brazo al reposo» y «A la canasta», con un mensaje en inglés.
6. **Gravedad:** P2.
7. **Corrección:** en `plan()`, ante `BrokenExecutor`: poner `self._pool = None`, crear otro y reintentar una vez.
8. **Prueba:** el mismo ensayo como test: matar el proceso y que el pedido siguiente responda.
9. **Dependencias:** memoria de la Pi, H03.

### H36 · P2 · «(verificado)» quiere decir «no se lo vio», no «está en la canasta»
1. **Dónde:** Puente `collection_mission.py:903-912`.
2. **Problema:** después de un agarre dudoso, si la visión no ve el limón, se lo cuenta como cosechado y verificado.
3. **Evidencia:** la rama `not remaining[index][3]` no distingue entre arrancado, caído al piso, tapado por hojas o sin profundidad. La
   corriente entre 0,2 y 1 A queda como «dudoso» y sigue de largo (`:1360-1374`).
4. **Escenario:** la pinza golpea el limón y cae al piso; o una hoja lo tapa después del toque.
5. **Consecuencias:** el informe cuenta limones que no están. Ya hay dos casos sin resolver en `PENDIENTES.md:9-11`.
6. **Gravedad:** P2: afecta la medición del rendimiento y la presentación, no la seguridad.
7. **Corrección:** decir «agarrado» solo con ≥ 1 A antes de soltar; si fue dudoso, «probable (sin confirmar)», contado aparte.
8. **Prueba:** test con corriente dudosa y sin limón a la vista. En el robot: 10 agarres contando a mano lo que hay en la canasta.
9. **Dependencias:** escala del ACS712 (H17), app.

### H43 · P2 · La app dice «Inactivo» mientras el brazo sale de la canasta
1. **Dónde:** Puente `collection_mission.py:1719`; app `ui/screens/CollectionPreparation.kt:119`.
2. **Problema:** el estado está mal escrito (`'INTERVINIEND'`), y la app muestra «Inactivo» para todo estado que no conoce.
3. **Evidencia:** está desde el 25/11 (`39609a4`). En las 303 misiones guardadas ocurrió 159 veces: 1716 s en total.
4. **Escenario:** cada vez que J1 sale de la canasta (3 a 26 s).
5. **Consecuencias:** el estado contradice al mensaje de abajo, que sí avisa. Quien mire solo el estado puede acercarse con J1 girando.
6. **Gravedad:** P2.
7. **Corrección:** agregar la «O». En la app, mostrar los estados desconocidos tal cual llegan.
8. **Prueba:** test que revise que todo `update()` use un estado válido, y otro en la app con un estado inventado.
9. **Dependencias:** ninguna.

### H44 · P2 · Algunas corridas de la visión pierden imágenes todo el tiempo
1. **Dónde:** `[V] launch/limon.launch.py:32`; registros `~/logs/start_limon_*.log` de la Pi.
2. **Problema:** entre la cámara y el rectificador se pierden imágenes, de una cámara o de la otra según la corrida.
3. **Evidencia:** el 23/12 pasó en 10 de 39 corridas, y en las otras 29 nunca: 1118 s con pérdida, en los que llegaron 2905 de 11 216
   imágenes. El 2/12, 1108 s; el 30/11 y el 21/12, cero. Además, en 5,6 h la Pi descartó 36 764 paquetes por buffer UDP lleno, casi todos
   de los nodos de visión (el puente, 59). **No lo pude reproducir en la PC**, ni con UDP ni con memoria compartida.
4. **Escenario:** misión con la visión en una de esas corridas.
5. **Consecuencias:** menos pares estéreo: se tarda más en medir y hay menos imágenes para descartar falsos limones.
6. **Gravedad:** P2.
7. **Corrección:** primero, medir de a una cosa: (a) `FPS = 5` en vez de 10, porque YOLO y SGBM no pasan de 3 por segundo; (b) visión
   lanzada desde la app, que hereda `FASTDDS_BUILTIN_TRANSPORTS=UDPv4` del puente, contra `arrancar_pi.sh`, que no la pone; (c) sacar la
   suscripción del puente a `/disparity` (`ros_source.py:207`, 1,2 MB por imagen), que solo se usa para saber que llega.
   Mientras tanto: contar los avisos a los 2 minutos de arrancar y relanzar la visión si hay.
8. **Prueba:** segundos con pérdida y posiciones 3D por segundo, tres arranques de cada variante, con la base quieta.
9. **Dependencias:** H31 (con `/limon/todos` vacío, el puente ya no necesita `/disparity`), H45.

### H45 · P2 · Casi la mitad de las imágenes con limón no llega a tener posición 3D
1. **Dónde:** `[V] ros_pkgs/yolo_ros/yolo_ros/detector_node.py:42-45` y `localizador_node.py:49-52`.
2. **Problema:** YOLO y la disparidad eligen cada uno su imagen, y el localizador une solo las que tienen el mismo sello de tiempo.
3. **Evidencia:** 28 escaneos reales del 22 y 23/12: YOLO analizó 1,55 imágenes por segundo. De 408 con limón, 222 (54 %) tuvieron
   posición 3D: 0,93 por segundo. Una parte puede ser rechazo del localizador; con lo grabado no se puede separar.
4. **Escenario:** todos los escaneos y mediciones.
5. **Consecuencias:** hay que mirar más tiempo: 16 s de escaneo por árbol, 5,6 s para medir cada limón y 8,1 s para ver si quedó.
6. **Gravedad:** P2.
7. **Corrección:** que el detector analice la imagen que corresponde a la última disparidad: guardar las últimas 8 y elegir por sello,
   como ya hace el puente (`ros_source.py:12`). No gasta más CPU. Techo de la mejora: de 0,93 a 1,55 por segundo. De paso, no dibujar
   `/yolo/left/image_annotated` si nadie la mira (`get_subscription_count()`).
8. **Prueba:** con la base quieta y 3 limones, posiciones 3D por segundo y CPU, antes y después. Acortar los tiempos recién con ese dato.
9. **Dependencias:** H31, H44.

### H46 · P2 · `lanzar.sh` reinicia las placas sin confirmar que los 12 V estén apagados
1. **Dónde:** `[P] 25-teleop-pi/tools/lanzar.sh:25`, `:35` y `:49-51`. Sigue copiado en la Pi.
2. **Problema:** reinicia la S3 sin preguntar, y también la WROOM si no hay terminal (`resp=s`). Además corta los agentes con KILL.
3. **Evidencia:** lectura. Contradice dos reglas propias: apagar los 12 V antes de reiniciar un ESP32 (`[R] CLAUDE.md`) y no cortar
   con KILL (`docs/ESTADO.md:66`). El mismo script avisa que "con 12 V encendidos el puente flota durante el reset".
4. **Escenario:** alguien usa el teleop viejo con el robot energizado.
5. **Consecuencias:** entradas de los puentes H sin control durante el reinicio.
6. **Gravedad:** P2: la app lo reemplazó, pero sigue a mano.
7. **Corrección:** borrarlo de la Pi, o pedir que se escriba «12 V apagados» antes de cada reinicio, y no reiniciar sin terminal.
8. **Prueba:** correrlo sin terminal, con los 12 V apagados: no tiene que reiniciar nada.
9. **Dependencias:** H27, H40.

### H47 · P2 · 164 s por limón: lo que más conviene atacar son los intentos fallidos
1. **Dónde:** Puente `collection_mission.py:69`, `:233-237` y las pausas fijas (`:1185`, `:1468`, `:1556`).
2. **Problema:** no es un error: es el presupuesto real de tiempo, para decidir qué optimizar.
3. **Evidencia:** 11 corridas terminadas del 23/12 desde las 14 h: 2946 s, 18 limones en la canasta de 29 vistos. Medianas: ir frente
   al limón 10 s, medirlo 5,6, entrar 6,5, plegar 6,5, mirar si quedó 8,1; volver de la canasta al reposo, 24-26 s por árbol. Desde
   que mide hasta que sale con el limón, 37 s. Un intento que cierra vacío cuesta 49 s, y hubo 7 en 27. **El planificador no
   pesa:** 0,7 s por plan y 71 ms por inversa, medidos en la Pi (el comentario de `punta.py` que habla de 9 a 11 s quedó viejo).
4. **Escenario:** cualquier misión.
5. **Consecuencias:** la Hilera de 3 árboles del 23/12 llevó casi 12 minutos.
6. **Gravedad:** P2.
7. **Corrección:** en este orden: (a) los cierres vacíos. El brazo no es el problema: la marca de la pinza quedó a 1-6 mm de lo
   calculado, igual con limón (19 casos) que sin él (6). Lo más probable es que empuje el limón al entrar (H55); mientras tanto,
   detectarlo antes (H54); (b) H44 y H45, y después acortar los escaneos; (c) revisar los
   ~5 s de espera que quedan después de que el brazo ya llegó al reposo. `REST_SPEED` a 0,5 tiene motivo (J2 se pegaba): no tocarlo.
8. **Prueba:** la misma cuenta en 10 corridas (`auditoria/mediciones/medir.py`, `tiempos` y `pinza`): segundos por limón e intentos
   fallidos sobre el total.
9. **Dependencias:** H44, H45, H54, H55.

### H52 · P2 · Cambiar de pestaña durante una misión la cancela sin preguntar
1. **Dónde:** App `ui/RobotApp.kt:71-78` y `:225-230`; `ui/screens/PhysicalControlScreen.kt:178-219`.
2. **Problema:** el latido de la misión vive dentro de la pantalla «Control». Al tocar otra pestaña esa pantalla se destruye, y su
   cierre le manda «detener» al puente.
3. **Evidencia:** lectura. `navigate()` no mira si hay una misión activa. De las 303 misiones guardadas, 28 terminaron «por el
   operador»; el puente no distingue el botón «Parar» de este caso, así que no se sabe cuántas fueron por esto.
4. **Escenario:** en la demo, alguien toca «Visión» o «Estado» para mostrar la cámara o los sensores.
5. **Consecuencias:** el robot frena a mitad de la corrida y hay que empezar de nuevo. Es una falla segura, pero nadie la espera.
6. **Gravedad:** P2.
7. **Corrección:** lo más simple: en `navigate()`, si `bridge.telemetry?.collection?.active` es verdadero, no cambiar de pestaña y
   avisar «Detené la misión para salir de Control». La alternativa completa es subir el latido a `RobotApp`, para poder mirar las
   otras pestañas sin cortar nada.
8. **Prueba:** en el robot, iniciar el Recolector y tocar «Estado» durante el escaneo, con la base quieta: la misión tiene que seguir.
9. **Dependencias:** H42 (mismo código).

### H53 · P2 · La simulación de Gazebo no prueba lo que corre el robot
1. **Dónde:** `[R] ros2_ws/src/simulacion/launch/sim.launch.py:111` y `:138`; `ros2_ws/src/mision/`;
   `ros2_ws/src/brazo_ik/brazo_ik/cinematica.py:23-35`.
2. **Problema:** el robot corre la misión de `collection_mission.py`, con órdenes de texto. Gazebo corre otra (`nodo_mision`), que
   habla por `/brazo/joint_cmd` y `/pinza/cierre`, dos tópicos que el firmware del brazo no escucha.
3. **Evidencia:** los archivos citados y `[P] 20-brazo-coordinado/src/capa_ros.cpp:75`. El brazo simulado también es otro: hombro a
   150 mm contra 165 del real, y otros ceros y límites. Las 88 pruebas de `ros2_ws` pasan, pero cubren ese otro código.
4. **Escenario:** cambiar una misión y confiar en que la simulación la cubre.
5. **Consecuencias:** los errores de recorrido aparecen en el robot. H29, H30 y H33 salieron de un simulador chico en Python que corre
   el código real, escrito para esta auditoría; ni Gazebo ni las 209 pruebas del puente los ven.
6. **Gravedad:** P2.
7. **Corrección:** no rehacer Gazebo. Pasar ese simulador (`auditoria/simulaciones/`) a `app/robot-bridge/tests/` y correr ahí Recolector, Rodear árbol e Hilera
   con desvíos. Marcar `mision` y `brazo_ik` como simulación de las entregas (H18).
8. **Prueba:** con el código de hoy, los casos de H29, H30 y H33 tienen que fallar; con cada corrección, pasar.
9. **Dependencias:** H18, H29, H30, H33, H50.

### H54 · P2 · La pinza vacía se detecta a los 10 s, cuando a los 2 s ya se sabe
1. **Dónde:** Puente `collection_mission.py:2187` (`grip_checks`) y `:1335`.
2. **Problema:** la corriente de la pinza se mira recién después de tirar, girar la muñeca, arrastrar con J1 y salir del árbol.
3. **Evidencia:** 27 cierres grabados el 23/12 desde las 14 h. Mediana de la corriente entre 1 y 3 s después de cerrar: con limón,
   1,35 A o más (20 cierres); vacía, 0,08 A o menos (7). O sea que en los vacíos la pinza nunca tuvo el limón: no es que se le escapó al tirar.
4. **Escenario:** cada cierre vacío: 7 de 27 intentos ese día.
5. **Consecuencias:** unos 8 s perdidos por intento y un arrastre sin limón dentro del árbol, que mueve las ramas y los otros limones.
6. **Gravedad:** P2.
7. **Corrección:** partir el plan también después de cerrar y esperar 2 s: con menos de `GRIP_NO_A`, abrir y salir por donde entró.
   Dejar además el control actual, que detecta otra cosa: que el limón se suelte en el camino.
8. **Prueba:** test con `ia` en cero a los 2 s: no debe llegar a «Tirar». En el robot: un cierre sin limón, y medir el tiempo hasta el
   nuevo intento, antes y después.
9. **Dependencias:** H47.

### H55 · P2 a confirmar · Después de un cierre vacío, el reintento apunta al mismo punto
1. **Dónde:** Puente `collection_mission.py:955` (reintento más lento, mismo objetivo).
2. **Problema:** si la pinza cierra vacía, el robot vuelve a entrar más despacio, pero al mismo lugar. Eso sirve si falló por azar, no
   si la pinza empuja el limón hacia adelante.
3. **Evidencia:** grabaciones del 23/12. En los dos reintentos sobre el mismo limón con la base quieta, la punta cerró a 1 y 4 mm del
   intento anterior: uno agarró y el otro volvió a cerrar vacío. La puntería no explica la falla: el brazo llega igual de bien
   en los aciertos (H47). **Indicio:** en 3 de los 6 cierres vacíos del 22 y 23/12 en que la cámara siguió viendo el limón, este quedó
   entre 31 y 45 mm más adelante de donde se lo midió; en los 16 con limón, nunca más de 16 mm. Son pocos casos.
4. **Escenario:** limón que cuelga suelto y cede cuando lo toca la pinza.
5. **Consecuencias:** hasta 6 intentos iguales, de unos 49 s cada uno.
6. **Gravedad:** P2.
7. **Corrección:** primero, guardar la imagen de la cámara izquierda en el momento de cerrar: con 5 fallas se ve la causa. Si se confirma,
   que solo el reintento avance 2 cm más, dentro de los límites que ya revisa el planificador. No tocar el ajuste fino medido.
8. **Prueba:** 10 limones colgados sueltos, con y sin el avance extra: cierres vacíos sobre el total.
9. **Dependencias:** H47, H54.

### H57 · P2 · Nada detecta cuando la distancia de todo el limón sale corrida
1. **Dónde:** `[V] ros_pkgs/yolo_ros/yolo_ros/localizar.py:16-20` y `:64-66`.
2. **Problema:** el filtro elige entre grupos de profundidad dentro de la caja. Si todo el limón sale corrido hay un solo grupo, y pasa.
3. **Evidencia:** `[R] docs/BITACORA.md:403`: el limón se midió a 61,3 cm durante 100 s, con unos 1100 puntos, cuando la pinza y la
   cinta daban 68,7. Un solo caso registrado.
4. **Escenario:** limón con poca textura u hojas con un patrón repetido.
5. **Consecuencias:** la pinza cierra 7 cm antes del limón, y repetir la medición da lo mismo.
6. **Gravedad:** P2.
7. **Corrección:** un control independiente, solo para el limón elegido: buscar su recorte de la imagen izquierda en la derecha, sobre la
   misma fila (`cv2.matchTemplate`), y comparar las disparidades. Esos 7 cm son unos 12 px, así que alcanza con un umbral de 3 o 4.
8. **Prueba:** guardar los dos cuadros en cada medición hasta tener un caso corrido: el control debe rechazarlo y aceptar los buenos.
9. **Dependencias:** H45, H56.

---

## P3

### H21 · P3 · Tres valores distintos para «cerrar la pinza»
1. **Dónde:** Brazo `src/servos.cpp:2` (1200 µs) y `src/main.cpp:834` (ayuda: 1250); Puente `physical_control.py:166` (0 % = 1250).
2. **Problema:** `pz c` cierra a 1200 µs y el deslizador de la app en 0 % llega a 1250.
3. **Evidencia:** las tres líneas citadas.
4. **Escenario:** cerrar con el deslizador en lugar del botón.
5. **Consecuencias:** aprieta menos, y la corriente medida puede no ser comparable con el corte de 1 A.
6. **Gravedad:** P3.
7. **Corrección:** elegir el valor con la pinza y un limón, y usar uno solo.
8. **Prueba:** corriente a 1200 y 1250 µs, con y sin limón.
9. **Dependencias:** misión (pinza vacía), app.

### H22 · P3 · `pz <us>` da la vuelta por encima de 65 535
1. **Dónde:** Brazo `src/servos.cpp:43-48`.
2. **Problema:** avisa que recorta, pero solo corrige los negativos antes de convertir a 16 bits.
3. **Evidencia:** `(uint16_t)us` sin tope superior: 66036 pasa a ser 500 µs, que es pinza abierta.
4. **Escenario:** un número mal escrito a mano. El puente no genera esos valores.
5. **Consecuencias:** la pinza se abre cuando el mensaje dice otra cosa.
6. **Gravedad:** P3.
7. **Corrección:** `us = constrain(us, v.minUs, v.maxUs)` antes de convertir.
8. **Prueba:** `pz 66036` debe ir al máximo.
9. **Dependencias:** ninguna.

### H23 · P3 · Autorización con caracteres no ASCII: 500 en vez de 401
1. **Dónde:** Puente `bridge.py:280`.
2. **Problema:** `hmac.compare_digest` con textos no ASCII lanza `TypeError`.
3. **Evidencia:** compara dos `str` sin codificar. Sin ejecutar.
4. **Escenario:** un cliente manda una cabecera con acentos.
5. **Consecuencias:** error 500 y ruido en el registro. No permite entrar.
6. **Gravedad:** P3.
7. **Corrección:** comparar los dos valores con `.encode()`.
8. **Prueba:** test con `Authorization: Bearer ñ` → 401.
9. **Dependencias:** ninguna.

### H24 · P3 · El modo solo brazo sigue exigiendo el dato de los bumpers
1. **Dónde:** Puente `control_gate.py:83-85`, `:105` y `:129-130`.
2. **Problema:** con `require_front=False` se perdona que el dato sea viejo, pero igual tiene que valer 0.
3. **Evidencia:** la línea 129 no mira `require_front`; si falta el dato, `None != 0` bloquea.
4. **Escenario:** la S3 recién reconectada, sin bumpers publicados, y se quiere mover solo el brazo.
5. **Consecuencias:** bloqueo que el comentario de la función dice evitar.
6. **Gravedad:** P3.
7. **Corrección:** aplicar esa condición solo si `require_front`, o corregir el comentario si el bloqueo es deseado.
8. **Prueba:** test con bumpers sin dato y `require_front=False`.
9. **Dependencias:** homing, app.

### H25 · P3 · API de ArUco que desapareció en OpenCV 4.7
1. **Dónde:** Puente `gripper_marker.py:35`.
2. **Problema:** usa `cv2.aruco.DetectorParameters_create()`.
3. **Evidencia:** esa función se quitó en OpenCV 4.7; hoy anda si la Pi usa la versión de Ubuntu 24.04 (4.6). No lo comprobé en la Pi.
4. **Escenario:** alguien instala un `opencv-python` nuevo con pip.
5. **Consecuencias:** se pierde la medición de la marca de la pinza.
6. **Gravedad:** P3.
7. **Corrección:** usar `DetectorParameters()` si la función vieja no existe, o fijar la versión en los requisitos.
8. **Prueba:** test de detección sobre una imagen sintética con la versión instalada.
9. **Dependencias:** requisitos del puente, agarre.

### H26 · P3 · `EncoderPCNT` duplicado, con una carrera ya corregida en la otra copia
1. **Dónde:** `[P] 06-motor-36gp555/lib/EncoderPCNT/` (líneas 86-91), enlazado en Brazo `platformio.ini:17`; `[R] firmware/lib/EncoderPCNT/` (59-60).
2. **Problema:** el brazo usa la copia vieja, con una carrera posible al cruzar 32 000 cuentas.
3. **Evidencia:** la copia de [R] lee el contador y el acumulador dentro de una sección crítica; la de [P] documenta la ventana.
4. **Escenario:** no se alcanza en el brazo: 125° × 123,6 cuentas/° ≈ 15 450.
5. **Consecuencias:** ninguna hoy; riesgo si se reutiliza en una rueda.
6. **Gravedad:** P3.
7. **Corrección:** apuntar el enlace a `[R] firmware/lib/EncoderPCNT` la próxima vez que se flashee por otro motivo.
8. **Prueba:** `pio test` y `pio run`; homing y repetibilidad iguales.
9. **Dependencias:** proyectos de [P] que usan la copia de `06`.

### H27 · P3 · `lanzar_puente.sh` quedó obsoleto
1. **Dónde:** Puente `lanzar_puente.sh:6-7`.
2. **Problema:** arranca una versión vieja con otra configuración.
3. **Evidencia:** usa los entornos 0.4.1 y 0.4.0, no fija `FASTDDS_BUILTIN_TRANSPORTS=UDPv4` y pisa `bridge.log` con `>`; el vigente es
   `arrancar_pi.sh:61-64`, que acumula el registro.
4. **Escenario:** alguien lo usa por el nombre.
5. **Consecuencias:** vuelve el problema de Fast DDS ya resuelto y se pierde el registro de cortes.
6. **Gravedad:** P3.
7. **Corrección:** borrarlo.
8. **Prueba:** buscar que nada lo llame y arrancar con `arrancar_pi.sh`.
9. **Dependencias:** ninguna.

### H28 · P3 · Comentarios que contradicen el código
1. **Dónde:** `[R] firmware/base/include/capa_ros.h:8`; Puente `arrancar_pi.sh:68`.
2. **Problema:** el primero documenta 4 bumpers con otro orden de bits; el segundo ubica el buzzer en el GPIO 27.
3. **Evidencia:** el código publica 3 (bit 0 frente, 1 izquierda, 2 derecha: `src/capa_ros.cpp:193-194`) y el buzzer está en el GPIO 13
   (`[R] ros2_ws/src/mision/mision/nodo_buzzer.py:1`).
4. **Escenario:** alguien decodifica los bits o cablea según el comentario.
5. **Consecuencias:** lado equivocado o pin equivocado.
6. **Gravedad:** P3.
7. **Corrección:** actualizar los dos comentarios.
8. **Prueba:** ninguna especial.
9. **Dependencias:** ninguna.

### H37 · P3 · El Recolector sin limones no vuelve a donde arrancó
1. **Dónde:** Puente `collection_mission.py:516-520`.
2. **Problema:** si el escaneo no encuentra limones, termina sin deshacer el corrimiento que hizo para acercarse a la maceta.
3. **Evidencia:** el `return` sale antes del bloque «regreso al origen» (`:553-562`), que sí corre cuando hay limones.
4. **Escenario:** maceta a 55 cm: se corre ~22 cm hacia el árbol y termina ahí.
5. **Consecuencias:** el robot queda en otro lugar que el que espera el operador.
6. **Gravedad:** P3.
7. **Corrección:** en ese caso, seguir hasta el regreso en vez de salir.
8. **Prueba:** test sin limones con el lidar en 0,55: la posición final es la inicial.
9. **Dependencias:** ninguna.

### H38 · P3 · El tronco de Rodear árbol se estima con los limones aunque el lidar ya lo acota
1. **Dónde:** Puente `collection_mission.py:2387-2397` y `:487-495`.
2. **Problema:** a lo largo del robot, el tronco sale solo del promedio de los limones vistos.
3. **Evidencia:** simulado: con un solo limón, error mediano de 85 mm y máximo de 205. Si el lidar lee la maceta, el tronco está
   seguro a menos de ~11 cm de su línea (191 mm delante de J1): acotarlo a ±10 cm baja la mediana a 51 mm.
4. **Escenario:** primer escaneo con uno o dos limones de un mismo lado de la copa.
5. **Consecuencias:** el arco queda descentrado y el lidar puede no caer sobre la maceta en la parada siguiente.
6. **Gravedad:** P3: en las 24 vueltas simuladas de 4 paradas no hizo fallar ninguna.
7. **Corrección:** limitar el valor a 191 ± 100 mm.
8. **Prueba:** test con un limón a 36° adelante: el tronco no pasa de 291 mm.
9. **Dependencias:** posición del lidar (`SENSOR_AHEAD_MM`, `MEDIR`).

### H39 · P3 · Cabos sueltos en las misiones
1. **Dónde:** Puente `collection_mission.py:434` y `:571-573`; `:2142-2143`; `bridge.py:223-230`.
2. **Problema:** tres restos menores: la variable `paused` nunca se activa (código muerto); si el grabador ignora la señal de cierre, la
   misión queda esperando sin límite; y el lazo de la visión a pedido solo atrapa `OSError`, así que un `TimeoutExpired` lo termina.
3. **Evidencia:** las líneas citadas. Además, si el puente muere, `ros2 bag record` sigue grabando solo, sin límite de tamaño.
4. **Escenario:** Pi muy cargada, o caída del puente en medio de una misión.
5. **Consecuencias:** «Detené el mando antes de iniciar» hasta reiniciar el puente, o la tarjeta que se llena de a poco.
6. **Gravedad:** P3.
7. **Corrección:** borrar `paused`; `kill()` a los 4 s de `terminate()`; atrapar también `subprocess.SubprocessError`; al arrancar, cerrar
   grabadores huérfanos (nodo `arturito_registro_mision`).
8. **Prueba:** test con un grabador que ignora las señales: la tarea termina igual.
9. **Dependencias:** H03.

### H48 · P3 · Las compilaciones dependen de versiones sin fijar
1. **Dónde:** `[R] firmware/base/platformio.ini:9` y `:57`; `[P] 20-brazo-coordinado/platformio.ini:8` y `:32`.
2. **Problema:** `platform = espressif32` y `micro_ros_platformio` van sin versión. Tampoco están anotadas las de Ultralytics y NCNN.
3. **Evidencia:** los archivos. Hoy los dos firmwares compilan sin avisos, con lo que esta PC ya tiene descargado.
4. **Escenario:** compilar en otra PC o reinstalar la Pi antes de la presentación.
5. **Consecuencias:** un firmware distinto del probado, o que no compila.
6. **Gravedad:** P3.
7. **Corrección:** fijar las versiones instaladas (`pio pkg list`) y guardar el `pip freeze` de `~/yolo_env`.
8. **Prueba:** compilar en una carpeta limpia y comparar el tamaño del binario.
9. **Dependencias:** H10.

### H49 · P3 · El buzzer gasta 14 % de un núcleo sin sonar
1. **Dónde:** `[R] ros2_ws/src/mision/mision/nodo_buzzer.py:134`.
2. **Problema:** un timer de 100 Hz corre siempre, aunque no haya nada que tocar.
3. **Evidencia:** 14,3 % de promedio en 5,6 h: más que los dos agentes micro-ROS juntos (5,5 %). También corren sin uso
   `plymouthd` (3,5 %) y el escritorio gráfico (`gnome-shell`, 4,3 % de la memoria).
4. **Escenario:** siempre que la Pi está prendida.
5. **Consecuencias:** CPU que la visión podría usar.
6. **Gravedad:** P3.
7. **Corrección:** crear el timer al empezar un sonido y cancelarlo al terminar. Si nadie usa el escritorio, arrancar sin él.
8. **Prueba:** `top` durante un minuto antes y después; los sonidos tienen que salir igual.
9. **Dependencias:** ninguna.

### H50 · P3 · Qué no cubren las pruebas
1. **Dónde:** `[V] ros_pkgs/yolo_ros/test/`; `[P] 20-brazo-coordinado/platformio.ini` (`lib_ignore = Articulacion`).
2. **Problema:** `yolo_ros` da siempre en rojo por 28 errores de estilo, y así una falla real pasa inadvertida. Y el controlador que mueve
   el brazo (`Articulacion.cpp`) no tiene ninguna prueba.
3. **Evidencia:** corridas del 23/12 (tabla del final).
4. **Escenario:** un cambio en las ganancias o en el sostén del brazo.
5. **Consecuencias:** el error aparece recién en el robot.
6. **Gravedad:** P3.
7. **Corrección:** ajustar el largo de línea y las comillas en la configuración de flake8, y sumar como prueba nativa la simulación de H02
   (`auditoria/simulaciones/sosten/`).
8. **Prueba:** la suite en verde; al sacar a propósito la corrección de H02, tiene que fallar.
9. **Dependencias:** H02.

### H51 · P3 · Cabos sueltos en la app, la visión y el brazo
1. **Dónde:** y 2. **Problema:**
   - App `PhysicalControlScreen.kt:271`: sin lectura del brazo, el aviso de homing muestra «J2 17° · J3 4°»; el reposo es 5,7° y 63,4°.
   - App `RobotApp.kt:43` y `network_security_config.xml:6`: dirección inicial 192.168.1.159:8001, pero el mando solo acepta USB o Tailscale.
   - `[P] trayectoria.py:43-46`: tablas de la franja del 30/11 que dicen «como config.h»; cambiaron el 22/12 y las usa `repetibilidad.py`.
   - `[V] detector_node.py:27` y `yolo_node.py:21`: ruta fija a `/home/r2d2/yolo26n.pt`.
   - Puente `collection_mission.py:1844`: la corrección por la marca calcula una inversa (71 ms en la Pi) dentro del lazo. Entra en los
     220 ms del mando, pero conviene pasarla al proceso de los planificadores antes de usar el modo `corregir`.
   - App `BridgeConnection.kt:188` y `:208`: el aviso «Revisá la clave de conexión» nunca se muestra; lo tapa uno genérico.
   - `[V] calibrar_estereo.py:33` y `:368`: `calcular` escribe por defecto sobre la calibración en uso, que ya tiene la corrección con el
     ArUco. Se recupera con git, pero conviene que cree una carpeta con la fecha.
   - `[P] ajuste_app.py:22` y `:90`: una medición pendiente de otro día se junta con la primera de hoy y crea un punto falso.
   - `[V] scripts/start_cameras.sh`: corta las cámaras con KILL, contra la regla del proyecto.
3. **Evidencia:** lectura; el tiempo, medido en la Pi.
4. **Escenario:** el de cada punto.
5. **Consecuencias:** información equivocada o herramientas que ya no reflejan el robot.
6. **Gravedad:** P3.
7. **Corrección:** actualizar cada valor; en `trayectoria.py`, importar las tablas de `cinematica.py`, que coinciden con el firmware.
8. **Prueba:** las suites existentes.
9. **Dependencias:** H28, H39.

---

## Revisado y sin problemas

- **Base:** seta → motores libres, desarme y comando anulado; watchdog de 300 ms; vuelco con histéresis; falla de rueda; cada
  sesión arranca desarmada; HC-SR04 sin pulso bloquea el avance.
- **Puente:** escucha solo en la propia máquina o en la IP de Tailscale, token en archivo protegido, no acepta mando si hay otro
  publicador, ROS limitado a `LOCALHOST`.
- **Brazo:** el firmware es idéntico en `main` y `medir-ff-j3`; el controlador `BTS7960` es igual en los dos repos.
- **Tópicos:** la calidad de servicio del puente es compatible con la de las dos placas.
- **Cinemática:** `cinematica.py` y `config.h` tienen los mismos límites y la misma franja. En 234 puntos alcanzables de la zona de
  trabajo, la inversa y la directa coinciden (0,00 mm) y no hay singularidades cerca (condición máxima del jacobiano: 3,9).
- **Planificador:** 44 planes al azar, ninguno rechazable por la regla de la caja del firmware.
- **Lo instalado en la Pi** es lo de los repos: puente, herramientas del brazo, ArUco y visión. El firmware de la base guardado ahí
  corresponde al código. El del brazo tiene los mismos parámetros de control y límites que el código, con 16 bytes menos.
- **Calibración:** la autoprueba de `aruco_ajuste.py`, el método vigente, recupera la posición de la marca con 0,8 mm de error. En el
  robot, la marca de la pinza queda a 1-6 mm de lo calculado.
- **App:** sin claves en git, token en almacenamiento privado y sin copia de respaldo.

## Pruebas corridas (23/12, en una copia local, sin hardware)

| Prueba | Resultado |
|---|---|
| Puente, `unittest` | 209 bien. Cobertura 74 %: misiones 85 %, `physical_control.py` 82 %, `bridge.py` 62 %, `ros_source.py` 36 % |
| Puente, pruebas de humo (red, base por HTTP, salida ROS) | 3 bien, la de red contra un puente simulado |
| `pio test -e native`: base / `firmware/brazo` / `20-brazo-coordinado` | 21 / 18 / 8 bien |
| `pio run -e ros`: base y brazo | Compilan sin avisos. RAM 20,7 % y 15,8 %; flash 7,2 % y 33,4 % |
| `ros2_ws`, `colcon test` | 88 bien |
| `yolo_ros`, `pytest` | 17 bien, 1 salteada, **1 falla: flake8, 28 errores de estilo** (H50) |
| App Android, `testDebugUnitTest` | 37 bien |

Ninguna de estas pruebas valida el robot físico.

## Estado de las secciones 3 a 11

Las nueve están revisadas. Lo que quedó abierto en cada una:

- **3. Arquitectura e integración:** `navegacion.py` y `recorrido.py` de `mision`, que solo usa la simulación, no se leyeron a fondo.
- **4. Firmware:** `firmware/brazo`, que no está en el robot, solo se probó. No encontré por qué el binario del brazo guardado en la
  Pi mide 16 bytes menos que el que se compila hoy.
- **5. Brazo:** no se hizo un ensayo de repetibilidad; los datos salen de los agarres reales.
- **6. Visión:** faltan la causa de H44 y todo lo que sea al sol (H56). No se leyeron las herramientas de medición de `[V]`
  (`comparar_profundidad.py`, `guia_limon.py`, `medir_*.py`).
- **7. Navegación y misiones:** las correcciones propuestas están simuladas, no probadas en el robot.
- **8. Seguridad:** no se probaron en el robot la seta, la caída del puente ni el reinicio de la Pi. H40 está sin probar desde otra PC.
- **9. App y puente:** conexión, mando, avisos, estados y geocerca, leídos. El dibujo de las pantallas, por encima.
- **10. Rendimiento:** no se midió el consumo de energía.
- **11. Pruebas y calidad:** tabla de arriba. Las carpetas históricas de `[P]` (01 a 19, 26 y 28) no se revisaron.

## Plan de mejora

Ordenado por prioridad. Cada renglón se puede aplicar y probar por separado. **Nada de esto está hecho.**

### Ya, sin cambiar nada

- No usar Rodear árbol con 1 parada (H29).
- Al soltar la seta, tener el brazo despejado: puede saltar 3 o 4° (H02).
- Durante una misión, no tocar otra pestaña de la app (H52).
- No correr `lanzar.sh` en la Pi (H46).
- Probar la visión al sol (H56). Es lo que más puede cambiar el resto del plan.

### 1. Solo software, sin flashear

| Orden | Qué | Hallazgos |
|---|---|---|
| 1 | Cerrar los puertos de los agentes hacia la red | H40 |
| 2 | Puente: `s` mientras haya seta, relanzarlo si se cae, publicar desde otro hilo, proteger los callbacks, homing con el brazo en la canasta | H02, H03, H04, H07, H05 |
| 3 | Sumar a los tests el simulador de esta auditoría (`auditoria/simulaciones/`), antes de tocar las misiones | H53 |
| 4 | Misiones: sentido del regreso, maceta corrida, límite de 24 s, planificadores caídos | H29, H30, H33, H35 |
| 5 | App: no cortar al cambiar de pestaña; estado mal escrito | H52, H43 |
| 6 | Agarre: corriente a los 2 s, foto al cerrar, lista de limones vacía | H54, H55, H31 |
| 7 | Giróscopo sin sesgo y, recién después, su rumbo en la odometría | H41, H34 |
| 8 | Visión: más posiciones 3D por segundo y control de la distancia | H45, H57 |
| 9 | Grabar el lidar y los ultrasonidos laterales; corregir el texto «verificado» | H32, H36 |

### 2. Firmware, todo en una sesión

Con tu autorización, los 12 V apagados, una placa por vez y el binario actual guardado para poder volver atrás.

- **Brazo:** H01, H02, H06, H09, H10, H22 y H26. Antes, sumar la simulación del sostén a las pruebas nativas (H50).
- **Base:** H10 y H13.

### 3. Medición física

| Qué medir | Cómo | Hallazgos |
|---|---|---|
| Radio de rueda y trocha | 3 m en recto y 5 vueltas en el lugar, con cinta y una marca en el piso | H16 |
| J3, tope de J2, franja y caja | `probar_ff_j3.py` y el resto de los `MEDIR` del brazo | H17 |
| Cierre de la pinza | Con un limón grande y uno chico | H21 |
| Tensión de la batería con carga | Con el robot andando | H13 |
| Eco de los ultrasonidos | Tela, follaje y maceta a 20-60 cm | H14 |
| Parada del brazo en manual | Repetir la medición de 0,6-0,9 s | H20 |

### 4. Validación en el robot

1. **Red (H40):** desde otra PC en el mismo wifi, con los 12 V apagados, antes y después de la regla.
2. **Seguridad (H01, H02):** seta 10 s con el brazo despejado; después de flashear, caída del puente con el brazo en movimiento.
3. **Recorrido (H30, H41):** maceta corrida 6, 10 y 20 cm; cuatro giros de 90° a cada lado contra una marca.
4. **Agarre (H55):** 10 limones colgados sueltos, con y sin el avance extra.
5. **Visión (H44):** tres arranques de cada variante, contando las imágenes perdidas.
6. **Cierre (H47):** 3 Hileras seguidas sin intervenir. Para comparar, el 23/12: 164 s por limón, 7 cierres vacíos de 27 intentos y 4
   de 11 corridas cortadas por la red.

### 5. Puede esperar

- Documentación y limpieza: H18, H19, H23 a H25, H27, H28, H37 a H39, H48, H49 y H51.
- H11 y H12, solo si la medición los justifica.

### Decisiones tuyas

- **H42, corte de red:** ¿pausar hasta 20 s y retomar, o seguir cancelando? Recomiendo la pausa: el freno sigue igual, a 1,25 s.
- **H08, zona permitida:** recomiendo un radio máximo por odometría desde el inicio de la misión.
- **H15, marcha atrás:** recomiendo un tope de velocidad y de distancia.
