# Informe de pruebas — Arturito R2D2, noche del 24/12/2026

Hilera de limoneros con el robot real, de 00:45 a 02:14. Las pruebas se grabaron en video: todas las horas de este informe son
las del reloj de la Pi, para poder ubicar cada momento.

## 1. Resumen

- **Primera Hilera completa de la noche, con 3 árboles: 4 limones en 10 min 21 s**, de 5 vistos y con la vuelta al inicio incluida (01:50:47).
  Son 155 s por limón. La única otra de 3 árboles que había terminado, la del 23/12, sacó 3 de 8 vistos en 11 min 49 s (236 s por limón).
- **11 cierres de pinza y ninguno vacío.** En los 11 llegó hasta soltar sobre la canasta, y la cámara confirmó que 10 limones ya no
  estaban en el árbol; en el otro, una falla cortó la misión justo cuando lo verificaba. El 22 y 23/12 hubo 7 cierres vacíos de 27.
- **Tiempo medio por limón: 88 s** desde que lo mide (o se reubica) hasta que verifica el árbol (9 limones con la secuencia completa).
- **Tres problemas cortaron misiones:** el enlace de la placa de la base (2 veces), el celular que perdió contacto (1) y un objeto adelante
  que el robot no respetó (1, frenado a mano con el bumper).
- **Dos correcciones hechas y cargadas en el momento:** el frenado ante objetos, ya comprobado en el robot, y la espera cuando la placa de
  la base se queda sin datos, probada solo en simulación.
- **Bumpers:** funcionan el de adelante y el derecho. Falta el izquierdo.

## 2. Condiciones

| | |
|---|---|
| Robot | Base en T con 2 motores, brazo RRR con pinza, 2 cámaras (estéreo + YOLO), lidar a la izquierda, 3 ultrasonidos, 3 bumpers |
| Escena | 1 o 3 arbolitos en maceta, alineados, troncos a 80 cm |
| Distancia a la maceta | Lidar entre 42 y 58 cm; si no, la Hilera se corrige sola |
| Altura útil del limón | 36 a 56 cm del piso |
| Batería | LiPo 3S: 11,6 V a las 00:54 y 11,3 a 11,4 V a las 02:02, sin recargar |
| Red | Hotspot de un celular, con la Pi y el celular de la app conectados ahí |
| App | 0.18.6 |

## 3. Todas las corridas

| # | Hora | Modo | Resultado | Duración | Cómo terminó |
|---|---|---|---|---|---|
| 1 | 00:55:20 | Hilera, 1 árbol | 2 limones de 3 vistos | 3 min 20 s | Cortada: la placa de la base dejó de dar datos (00:58:39) |
| 2 | 01:03:29 | Hilera, 1 árbol | 2 de 2 | 4 min 10 s | Frenada a mano con el bumper (01:07:38), con 23 cm por hacer |
| 3 | 01:24:26 | Hilera, 3 árboles | 3 de 4; no llegó al árbol 3 | 6 min 22 s | Cortada: la placa de la base dejó de dar datos (01:30:47) |
| 4 | 01:48:09 | Hilera, 3 árboles | 0 de 2 | 51 s | Cortada: la Pi y el celular quedaron más de 1,25 s sin contacto |
| **5** | **01:50:47** | **Hilera, 3 árboles** | **4 de 5** | **10 min 21 s** | **Completa, volvió al inicio** |
| 6 | 02:01:27 | Recolector (1 parada) | Sin limones estables | 24 s | Terminó normal, sin nada para cosechar |
| 7 | 02:10:20 | Hilera, 3 árboles | Prueba de bumper | 13 s | Bumper derecho (02:10:33) |
| 8 a 11 | 02:10:50 a 02:11:11 | Hilera (1) y Recolector (3) | No arrancaron | 1 a 2 s cada una | El Móvil había quedado torcido unos 16° y el lidar no veía la maceta (leía 273 cm) |
| 12 | 02:11:49 | Hilera, 3 árboles | Prueba de freno y bumper | 1 min | Bumper de adelante (02:12:50) |

Tiempo por limón, contando el total de la corrida: 125 s en la 2, 127 s en la 3 y 155 s en la 5. No son del todo comparables: la 2 es de un solo árbol y
la 3 no incluye el tercer árbol ni la vuelta.

## 4. La corrida completa (01:50:47), por partes

| Parte | Tiempo | % |
|---|---|---|
| Cosechar 4 limones | 7 min 10 s | 69 % |
| Pasar de árbol, 2 veces | 1 min 15 s | 12 % |
| Escanear los 3 árboles | 1 min 7 s | 11 % |
| Volver al inicio (2,6 m) | 49 s | 8 % |
| **Total** | **10 min 21 s** | |

Cada limón, en segundos:

| Acción | Árbol 1 (52 mm) | Árbol 2 (51 mm) | Árbol 2 (sin medir) | Árbol 3 (51 mm) |
|---|---|---|---|---|
| Reubicar el Móvil | 8 | 8 | 7 | no hizo falta |
| Medirlo con las cámaras | 3 | 3 | 3 | 3 |
| Ir frente al limón | 7 | 19 | 20 (y 5 para salir de la canasta) | 15 |
| Entrar de frente | 6 | 14 | 9 | 14 |
| Controlar la marca, cerrar y tirar | 11 | 16 | 12 | 13 |
| Salir, llevarlo a la canasta y soltar | 30 | 34 | 35 | 37 |
| Verificar si quedó en el árbol | 9 | 3 | 4 | 8 |
| Volver el brazo al reposo | 23 | no (seguía en el árbol) | 25 | 25 |
| **Total** | **97** | **96** | **121** | **116** |

El quinto limón, en el árbol 1, quedó afuera porque colgaba a 32 cm del piso.

## 5. Cuánto tarda cada acción

Promedio de todas las corridas de la noche con la secuencia registrada:

| Acción | Promedio | Entre | Muestras |
|---|---|---|---|
| Homing del brazo | 23 s | | 1 |
| Escaneo (dos por árbol) | 8,5 s | 4 y 10 | 16 |
| Correrse 20 cm para el segundo escaneo | 4,4 s | | 7 |
| Reubicar el Móvil para un limón | 8 s | 7 y 9 | 9 |
| Medir el limón con las cámaras | 4 s | 2 y 7 | 12 |
| Ir frente al limón | 16 s | 6 y 20 | 6 |
| Entrar de frente | 10 s | 6 y 14 | 6 |
| Controlar la marca, cerrar y tirar | 13 s | 11 y 16 | 6 |
| Salir, llevarlo a la canasta y soltar | 33 s | 28 y 37 | 6 |
| Verificar si quedó en el árbol | 7 s | 3 y 9 | 9 |
| Volver el brazo de la canasta al reposo | 24 s | 23 y 25 | 5 |
| Avanzar hasta el árbol siguiente | 9 s | 8,6 y 9,5 | 3 |
| Buscar la maceta con el lidar | 15 s | 10 y 19 | 3 |
| Corregir la distancia a la maceta | 15 s | | 2 |

**Dónde se puede ganar tiempo:** llevar el limón a la canasta y volver al reposo suman casi 1 minuto cuando hay que cambiar de árbol. Solo la
vuelta al reposo fueron 72 s de los 621 de la corrida completa.

## 6. Los 11 agarres

La pinza mide su corriente en tres momentos. Con 1 A o más cuenta como agarrado, con menos de 0,2 A como vacía, y en el medio como dudoso y sigue.
«Marca» es la diferencia entre dónde está la pinza y dónde se calculó.

| # | Corrida | Marca | Al cerrar (4 lecturas, A) | Al salir del árbol | Antes de soltar | Tamaño y canasta |
|---|---|---|---|---|---|---|
| 1 | 1 | 1,5 mm | 2,54 · 2,39 · 2,10 · 2,76 | 2,27 | 2,25 | 68 mm, grandes |
| 2 | 1 | 5,0 mm | 1,83 · 1,95 · 1,67 · 0,61 | 1,27 | 1,60 | 51 mm, chicos (sin verificar por el corte) |
| 3 | 2 | 2,3 mm | 1,95 · 2,11 · 2,11 · 2,21 | 2,12 | 2,22 | 66 mm, grandes |
| 4 | 2 | 7,4 mm | 1,56 · 1,46 · 1,51 · 1,39 | 0,67 (dudoso) | 1,16 | 52 mm, chicos |
| 5 | 3 | 2,8 mm | 2,21 · 2,18 · 2,43 · 2,97 | 2,26 | 2,23 | 65 mm, grandes |
| 6 | 3 | 6,7 mm | 1,87 · 2,33 · 1,69 · 1,58 | 1,95 | 1,10 | 49 mm, chicos |
| 7 | 3 | 1,7 mm | 1,24 · 1,17 · 1,94 · 1,48 | 1,89 | 0,76 (dudoso) | 52 mm, chicos |
| 8 | 5 | 2,6 mm | 1,80 · 2,20 · 1,96 · 1,67 | 1,41 | 0,89 (dudoso) | 52 mm, chicos |
| 9 | 5 | 0,8 mm | 2,24 · 1,52 · 1,81 · 2,39 | 0,77 (dudoso) | 1,12 | 51 mm, chicos |
| 10 | 5 | 3,0 mm | 3,04 · 3,29 · 2,10 · 2,90 | 2,42 | **0,32 (dudoso)** | Sin medir, grandes |
| 11 | 5 | 1,2 mm | 2,41 · 1,22 · 1,52 · 1,84 | 1,75 | 0,63 (dudoso) | 51 mm, chicos |

**A confirmar con el video:** si el limón 10 cayó de verdad en la canasta de los grandes, cerca de las 01:56:45. Fue la lectura más baja de la noche, y la cámara solo
confirma que ya no estaba en el árbol. Con ese dato se sabe si el límite de 0,2 A está bien.

## 7. Problemas y soluciones

### 7.1 La placa de la base (ESP32-S3) pierde el enlace con la Pi
- **Qué pasó:** dejan de llegar de golpe todos los datos de la base y a los 2 s vuelven solos, con la base desarmada. Fue a las 00:58:39, 01:09:19, 01:16:23,
  01:30:47 y 02:13:05. Cortó las corridas 1 y 3; en las otras tres no había misión.
- **Qué se descartó:** el puerto USB (se cambió a las 01:01 y siguió), una desconexión USB (el sistema no registró ninguna) y el ultrasonido (sin lecturas perdidas en
  3769). **La causa sigue sin encontrarse.**
- **Solución:** si el Móvil está quieto, la misión espera hasta 10 s, el brazo sigue con lo suyo y al volver los datos la base se habilita sola. Si el
  Móvil está andando, si se aprieta la seta o si la base aparece en otro lugar, corta como antes.
- **Tiempo:** 13 min entre el pedido y el robot funcionando (01:33 a 01:46). Commit `2b54af3`.
- **Estado:** pasó las 226 pruebas automáticas y un ensayo con placas simuladas, donde volver le llevó unos 5 s. **En el robot no se vio todavía:** el único corte posterior fue sin misión.

### 7.2 El robot avanzó con un objeto adelante
- **Qué pasó:** en la corrida 2, volviendo al inicio (01:07:28), el ultrasonido vio el objeto a 34 cm, pero el Móvil volvió a avanzar. Se lo frenó con el bumper.
- **Causa:** era del programa, no del sensor. Frenaba con algo a menos de 35 cm, pero volvía a arrancar con una sola lectura apenas mayor (medía entre 36 y 41 cm).
  Además, al girar en el lugar no miraba el sensor.
- **Solución:** para volver a arrancar pide 40 cm libres durante 1 s seguido, y al girar también frena con algo a menos de 15 cm. Los valores se eligieron repasando
  las 37 frenadas grabadas: con 45 cm habría salteado un limón de la Hilera del 23/12.
- **Tiempo:** 7 min entre el pedido y el robot funcionando (01:14 a 01:21). Commit `9f8d933`.
- **Estado: comprobado en el robot.** En la corrida 12 (02:12:20) vio algo a 34 cm, esperó quieto y siguió 1 s después de que lo sacaron. Perdió 1,9 s.

### 7.3 La Pi y el celular quedaron sin contacto
- **Qué pasó:** en la corrida 4 (01:49:00) los avisos del celular se demoraron más de 1,25 s, que es el límite de seguridad, y la misión se cortó con el brazo entrando al limón.
- **Causa:** sin determinar entre el wifi y el celular. La Pi respondía bien (10 ms) y en los 10 minutos siguientes no hubo ningún hueco.
- **Solución:** ninguna todavía. Se tocó «Brazo al reposo» y se arrancó de nuevo: 1 min 47 s entre el corte y la corrida 5. Conviene tener la app abierta en pantalla y el celular cerca del robot.

### 7.4 Después de un bumper, la misión no arranca
- **Qué pasó:** cuatro intentos seguidos (corridas 8 a 11) terminaron en 1 a 2 s.
- **Causa:** el bumper derecho cortó a mitad de un giro, el Móvil quedó torcido y el lidar apuntaba al lado de la maceta.
- **Solución:** enderezarlo a mano, paralelo a la hilera. Al arrancar, el lidar tiene que leer entre 20 y 60 cm.

### 7.5 Limones fuera de alcance
- Uno del árbol 1 colgaba a 32 cm del piso y quedó salteado: el programa solo toma los de 36 a 56 cm. **Solución:** colgarlo más alto.

## 8. Prueba de obstáculos y bumpers

| Hora | Qué se probó | Qué hacía el robot | Resultado |
|---|---|---|---|
| 02:10:33 | Bumper derecho | Girando a 29°/s | Frenó en unos 0,2 s y cortó la misión |
| 02:12:20 | Objeto a 34 cm, sensor de adelante | Por correrse 20 cm | Esperó, y siguió 1 s después de que lo sacaron |
| 02:12:50 | Bumper de adelante | Móvil quieto hacía 10 s, brazo yendo al limón | El brazo se detuvo 1,5° después y cortó la misión |

**Cómo resuelve hoy un objeto adelante:**
- **Si lo ve el sensor** (Hilera y Rodear árbol): espera hasta 10 s. Si no lo sacan, saltea ese limón o ese escaneo; si iba a otro árbol o de vuelta, reintenta durante 1 minuto y ahí termina.
- **Si toca un bumper:** corta la misión en cualquier modo. Hay que despejar, tocar «Brazo al reposo» e iniciar de nuevo.

**Para mejorar:** en la prueba del bumper de adelante el Móvil estaba quieto, así que cortar no evitaba ningún choque y se perdió la corrida. Se propuso que, con el Móvil quieto,
el brazo termine lo suyo, y que andando espere a que suelten el bumper. **Falta decidirlo:** hoy el bumper también sirve para frenar todo a mano.

## 9. Piezas de la versión de Pablo: cómo anduvieron

| Pieza | Resultado |
|---|---|
| Planificador más rápido | De 658 a 45 ms por plan en la Pi, con los mismos planes. Se usó en todos los agarres |
| Pinza vacía detectada al cerrar (ajustada a 0,2 A) | No confundió ningún limón en 11 cierres. **No hubo ningún cierre vacío, así que falta ver ese caso** |
| Imagen de la visión solo si alguien la mira, y apagado solo | Detecta bien (2,3 imágenes/s) y se apaga al salir de la pantalla |
| Corte si el Móvil no avanza en 4 s | No cortó ningún movimiento bueno. Falta probarlo contra un tope |
| Sostener el brazo al relanzar el puente | Sin probar en el robot: en los reinicios el brazo ya estaba quieto |

## 10. Qué falta

1. Ver la espera de la placa de la base en el robot, con una misión en marcha.
2. Encontrar la causa de esos cortes.
3. Bumper izquierdo, cierre vacío y giro contra un tope.
4. Decidir si el bumper corta o espera (sección 8) y qué hacer cuando se pierde el celular.
5. Confirmar el limón 10 con el video.
6. Repetir la Hilera de 3 árboles: una sola corrida completa no alcanza para dar un tiempo promedio.

## 11. Datos y código

- **Repositorio:** `recolector_de_frutas`, rama `main`, commits `dd867cf` (piezas de Pablo), `9f8d933` (freno) y `2b54af3` (espera de la placa).
- **Archivos cambiados durante la noche:** `collection_mission.py` y `physical_control.py`, en `app/robot-bridge/`, con sus pruebas.
- **Grabaciones de cada corrida:** en la Pi, `~/arturito-bridge-0.4.0/data/missions/`: un `.json` con los pasos (en hora UTC, sumar 3 h a la local) y un `.db3` con los sensores.

| Corrida | Archivo |
|---|---|
| 1 | `recolector-62afaacd…` |
| 2 | `recolector-ca00f4a7…` |
| 3 | `recolector-d2c99f06…` |
| 4 | `recolector-0bc211f1…` |
| 5 | `recolector-ad2ebe27…` |
| 6 | `recolector-5866c1ce…` |
| 7 | `recolector-5f75cba3…` |
| 12 | `recolector-9c519cfe…` |

## Anexo: paso a paso

Hora de inicio de cada paso, cuánto duró y qué hacía. De la corrida 1 solo quedaron las horas principales: primer limón, cierre 00:56:27 y canasta 00:57:07;
segundo, cierre 00:57:59 y canasta 00:58:31; corte 00:58:39.

### Corrida 2: Hilera de 1 árbol
```text
01:03:29    2.1 s  Hilera de 1 limonero(s): empieza por el árbol 1.
01:03:31    8.2 s  Árbol 1: escaneo 1 de 2 de 8 s con el Móvil quieto.
01:03:39    4.4 s  Árbol 1: me corro 20 cm para mirar el árbol desde otro lado.
01:03:43    8.9 s  Árbol 1: escaneo 2 de 2 de 8 s con el Móvil quieto.
01:03:52    0.0 s  Árbol 1: lista guardada: 2 limón(es); se cosechan todos, de a uno.
01:03:52    4.0 s  Árbol 1: midiendo el limón 1 de 2 con estéreo.
01:03:56    0.5 s  Ajustando la pinza
01:03:57   15.4 s  Ir frente al limón
01:04:12   13.0 s  Entrar de frente
01:04:25    6.1 s  Marca de la pinza a 2 mm de lo calculado
01:04:31    2.2 s  Ajustando la pinza
01:04:33    2.9 s  Tirar
01:04:36    0.5 s  Girando la muñeca
01:04:37    1.4 s  Arrastrar con J1
01:04:38    5.4 s  Salir de frente
01:04:44    1.5 s  Girando la muñeca
01:04:45    6.4 s  A la canasta
01:04:52    6.5 s  Plegar
01:04:58   14.4 s  A la canasta
01:05:12    0.6 s  Ajustando la pinza
01:05:13    8.9 s  Árbol 1: ¿quedó el limón 1 en el árbol? Midiendo con estéreo.
01:05:22    7.9 s  Árbol 1: reubicando el Móvil para el limón 2 de 2: girar 24° a la izquierda y avanzar 14 cm
01:05:30    3.0 s  Árbol 1: midiendo el limón 2 de 2 con estéreo.
01:05:33    0.0 s  Desplegar
01:05:33    5.1 s  Sacando J1 de la canasta
01:05:38    0.5 s  Ajustando la pinza
01:05:38   19.9 s  Ir frente al limón
01:05:58    5.3 s  Entrar de frente
01:06:04    4.5 s  Marca de la pinza a 7 mm de lo calculado
01:06:08    2.1 s  Ajustando la pinza
01:06:10    2.9 s  Tirar
01:06:13    0.5 s  Girando la muñeca
01:06:14    1.3 s  Arrastrar con J1
01:06:15    3.1 s  Salir de frente
01:06:18    1.5 s  Girando la muñeca
01:06:20    2.7 s  A la canasta
01:06:22    6.6 s  Plegar
01:06:29    9.5 s  A la canasta
01:06:38    0.5 s  Ajustando la pinza
01:06:39    4.1 s  A la canasta
01:06:43    8.3 s  Árbol 1: ¿quedó el limón 2 en el árbol? Midiendo con estéreo.
01:06:51    0.2 s  Brazo al reposo
01:06:51   25.2 s  Sacando J1 de la canasta
01:07:17   10.7 s  Volviendo al inicio (hacia afuera): 30 cm en recto.
01:07:27    1.1 s  Volviendo al inicio (por el costado): 32 cm en recto.
01:07:28    9.8 s  Obstáculo adelante a 34 cm: esperando que se despeje.
01:07:38    0.0 s  Volviendo al inicio (hacia la hilera): 23 cm en recto.
01:07:38    0.0 s  La Hilera se detuvo durante regreso al inicio. BUMPER_ACTIVE_OR_UNKNOWN Árbol 1 (lado A): vistos 2, cosechados 2, salteados 0. agarrado: hecho, grande…
```

### Corrida 3: Hilera de 3 árboles; faltan los pasos cortos del brazo
```text
01:24:26    1.7 s  Hilera de 3 limonero(s): empieza por el árbol 1.
01:24:27    8.8 s  Árbol 1: escaneo 1 de 2 de 8 s con el Móvil quieto.
01:24:36    4.4 s  Árbol 1: me corro 20 cm para mirar el árbol desde otro lado.
01:24:40    8.9 s  Árbol 1: escaneo 2 de 2 de 8 s con el Móvil quieto.
01:24:49    0.0 s  Árbol 1: lista guardada: 2 limón(es); se cosechan todos, de a uno.
01:24:49    5.8 s  Árbol 1: midiendo el limón 1 de 2 con estéreo.
01:26:11    8.4 s  Árbol 1: ¿quedó el limón 1 en el árbol? Midiendo con estéreo.
01:26:19    8.4 s  Árbol 1: reubicando el Móvil para el limón 2 de 2: girar 34° a la izquierda y avanzar 14 cm
01:26:27    2.4 s  Árbol 1: midiendo el limón 2 de 2 con estéreo.
01:26:30    5.2 s  Sacando J1 de la canasta
01:27:44    4.0 s  Árbol 1: ¿quedó el limón 2 en el árbol? Midiendo con estéreo.
01:27:48    0.2 s  Brazo al reposo
01:27:48   23.1 s  Sacando J1 de la canasta
01:28:11    8.8 s  Avanzando al árbol 2: 30 cm en recto.
01:28:20    9.6 s  Árbol 2: buscando la maceta con el lidar (de a 5 cm).
01:28:29    3.7 s  Árbol 2: encontré la maceta: avanzo 8 cm hasta su medio.
01:28:33    8.2 s  Árbol 2: escaneo 1 de 2 de 8 s con el Móvil quieto.
01:28:41    4.4 s  Árbol 2: me corro 20 cm para mirar el árbol desde otro lado.
01:28:46    4.0 s  Árbol 2: escaneo 2 de 2 de 8 s con el Móvil quieto.
01:28:50    0.5 s  Árbol 2: lista guardada: 2 limón(es); se cosechan todos, de a uno.
01:28:50    8.4 s  Árbol 2: reubicando el Móvil para el limón 1 de 2: girar 29° a la izquierda y avanzar 16 cm
01:28:59    6.8 s  Árbol 2: midiendo el limón 1 de 2 con estéreo.
01:30:00    6.4 s  Árbol 2: ¿quedó el limón 1 en el árbol? Midiendo con estéreo.
01:30:07    7.7 s  Árbol 2: reubicando el Móvil para el limón 2 de 2: girar 20° a la izquierda y avanzar 12 cm
01:30:14    4.1 s  Árbol 2: midiendo el limón 2 de 2 con estéreo.
01:30:18    5.2 s  Sacando J1 de la canasta
01:30:24    0.5 s  Ajustando la pinza
01:30:24   18.3 s  Ir frente al limón
01:30:42    5.1 s  Entrar de frente
01:30:47    0.0 s  Árbol 2: RANGE_FRONT_TOO_OLD Sigue con el siguiente.
01:30:47    0.0 s  La Hilera se detuvo durante regreso del brazo al reposo. RANGE_FRONT_TOO_OLD Árbol 1 (lado A): vistos 2, cosechados 2, salteados 0. agarrado: hecho, g…
```

### Corrida 4: cortada por el celular
```text
01:48:09    2.2 s  Hilera de 3 limonero(s): empieza por el árbol 1.
01:48:12    9.5 s  Árbol 1: escaneo 1 de 2 de 8 s con el Móvil quieto.
01:48:21    4.3 s  Árbol 1: me corro 20 cm para mirar el árbol desde otro lado.
01:48:25    8.3 s  Árbol 1: escaneo 2 de 2 de 8 s con el Móvil quieto.
01:48:34    0.2 s  Árbol 1: lista guardada: 1 limón(es); se cosechan todos, de a uno.
01:48:34    9.3 s  Árbol 1: reubicando el Móvil para el limón 1 de 1: girar 27° a la izquierda y avanzar 11 cm y girar 2° a la derecha
01:48:43    3.3 s  Árbol 1: midiendo el limón 1 de 1 con estéreo.
01:48:47    0.5 s  Ajustando la pinza
01:48:47    6.2 s  Ir frente al limón
01:48:53    6.0 s  Entrar de frente
01:48:59    1.0 s  Marca de la pinza a 2 mm de lo calculado
01:49:00    0.0 s  La Hilera se detuvo durante cosecha. Se perdió la supervisión de Arturito Árbol 1 (lado A): vistos 2, cosechados 0, salteados 1 (fuera de la zona segu…
```

### Corrida 5: Hilera completa; pasos de 3 s o más
```text
01:50:47    2.0 s  Hilera de 3 limonero(s): empieza por el árbol 1.
01:50:49    8.7 s  Árbol 1: escaneo 1 de 2 de 8 s con el Móvil quieto.
01:50:58    4.4 s  Árbol 1: me corro 20 cm para mirar el árbol desde otro lado.
01:51:02    8.9 s  Árbol 1: escaneo 2 de 2 de 8 s con el Móvil quieto.
01:51:11    0.2 s  Árbol 1: lista guardada: 1 limón(es); se cosechan todos, de a uno.
01:51:11    7.9 s  Árbol 1: reubicando el Móvil para el limón 1 de 1: girar 26° a la izquierda y avanzar 12 cm
01:51:19    2.9 s  Árbol 1: midiendo el limón 1 de 1 con estéreo.
01:51:23    6.5 s  Ir frente al limón
01:51:29    5.9 s  Entrar de frente
01:51:35    4.5 s  Marca de la pinza a 3 mm de lo calculado
01:51:46    3.3 s  Salir de frente
01:51:51    3.3 s  A la canasta
01:51:55    7.2 s  Plegar
01:52:02    9.7 s  A la canasta
01:52:12    4.1 s  A la canasta
01:52:16    9.0 s  Árbol 1: ¿quedó el limón 1 en el árbol? Midiendo con estéreo.
01:52:25   22.7 s  Sacando J1 de la canasta
01:52:48    8.6 s  Avanzando al árbol 2: 29 cm en recto.
01:52:57   15.9 s  Árbol 2: buscando la maceta con el lidar (de a 5 cm).
01:53:13    3.7 s  Árbol 2: encontré la maceta: avanzo 8 cm hasta su medio.
01:53:16    8.3 s  Árbol 2: escaneo 1 de 2 de 8 s con el Móvil quieto.
01:53:25    4.4 s  Árbol 2: me corro 20 cm para mirar el árbol desde otro lado.
01:53:29    8.1 s  Árbol 2: escaneo 2 de 2 de 8 s con el Móvil quieto.
01:53:37    0.1 s  Árbol 2: lista guardada: 2 limón(es); se cosechan todos, de a uno.
01:53:37    7.7 s  Árbol 2: reubicando el Móvil para el limón 1 de 2: girar 30° a la izquierda y avanzar 9 cm
01:53:45    3.1 s  Árbol 2: midiendo el limón 1 de 2 con estéreo.
01:53:48   18.7 s  Ir frente al limón
01:54:07   13.5 s  Entrar de frente
01:54:21    9.0 s  Marca de la pinza a 1 mm de lo calculado
01:54:37    5.9 s  Salir de frente
01:54:44    6.5 s  A la canasta
01:54:50    6.6 s  Plegar
01:54:57    8.8 s  A la canasta
01:55:06    4.1 s  A la canasta
01:55:11    2.9 s  Árbol 2: ¿quedó el limón 1 en el árbol? Midiendo con estéreo.
01:55:13    6.6 s  Árbol 2: reubicando el Móvil para el limón 2 de 2: girar 4° a la izquierda y avanzar 13 cm
01:55:20    3.2 s  Árbol 2: midiendo el limón 2 de 2 con estéreo.
01:55:23    5.1 s  Sacando J1 de la canasta
01:55:29   20.2 s  Ir frente al limón
01:55:49    9.4 s  Entrar de frente
01:55:58    5.4 s  Marca de la pinza a 3 mm de lo calculado
01:56:05    3.1 s  Tirar
01:56:10    5.8 s  Salir de frente
01:56:17    6.3 s  A la canasta
01:56:24    6.7 s  Plegar
01:56:30   14.1 s  A la canasta
01:56:45    4.0 s  Árbol 2: ¿quedó el limón 2 en el árbol? Midiendo con estéreo.
01:56:49   24.9 s  Sacando J1 de la canasta
01:57:14    9.5 s  Avanzando al árbol 3: 18 cm en recto.
01:57:24   19.1 s  Árbol 3: buscando la maceta con el lidar (de a 5 cm).
01:57:43    3.7 s  Árbol 3: encontré la maceta: avanzo 8 cm hasta su medio.
01:57:46   14.9 s  Árbol 3: maceta a 42 cm: me corro 11 cm hacia afuera.
01:58:01    8.4 s  Árbol 3: escaneo 1 de 2 de 8 s con el Móvil quieto.
01:58:10    4.4 s  Árbol 3: me corro 20 cm para mirar el árbol desde otro lado.
01:58:14    9.3 s  Árbol 3: escaneo 2 de 2 de 8 s con el Móvil quieto.
01:58:23    0.0 s  Árbol 3: lista guardada: 1 limón(es); se cosechan todos, de a uno.
01:58:23    3.1 s  Árbol 3: midiendo el limón 1 de 1 con estéreo.
01:58:27   15.0 s  Ir frente al limón
01:58:42   14.1 s  Entrar de frente
01:58:56    5.9 s  Marca de la pinza a 1 mm de lo calculado
01:59:04    3.2 s  Tirar
01:59:09    6.0 s  Salir de frente
01:59:17    7.1 s  A la canasta
01:59:24    7.0 s  Plegar
01:59:31   10.2 s  A la canasta
01:59:42    4.1 s  A la canasta
01:59:46    8.4 s  Árbol 3: ¿quedó el limón 1 en el árbol? Midiendo con estéreo.
01:59:54   24.7 s  Sacando J1 de la canasta
02:00:19   10.7 s  Volviendo al inicio (hacia afuera): 30 cm en recto.
02:00:30   27.6 s  Volviendo al inicio (por el costado): 200 cm en recto.
02:00:57   10.4 s  Volviendo al inicio (hacia la hilera): 27 cm en recto.
02:01:08    0.0 s  Hilera: 4 limón(es) en la canasta de 5 visto(s) en 3 árbol(es). Árbol 1 (lado A): vistos 2, cosechados 1, salteados 1 (fuera de la zona segura: muy ba…
```

### Corrida 12: freno y bumper de adelante
```text
02:11:49    2.0 s  Hilera de 3 limonero(s): empieza por el árbol 1.
02:11:51   15.3 s  Árbol 1: maceta a 35 cm: me corro 15 cm hacia afuera.
02:12:07   10.4 s  Árbol 1: escaneo 1 de 2 de 8 s con el Móvil quieto.
02:12:17    2.5 s  Árbol 1: me corro 20 cm para mirar el árbol desde otro lado.
02:12:20    1.9 s  Obstáculo adelante a 34 cm: esperando que se despeje.
02:12:22    1.9 s  Frente despejado, sigue. Árbol 1: me corro 20 cm para mirar el árbol desde otro lado.
02:12:23    8.4 s  Árbol 1: escaneo 2 de 2 de 8 s con el Móvil quieto.
02:12:32    0.3 s  Árbol 1: lista guardada: 1 limón(es); se cosechan todos, de a uno.
02:12:32    9.1 s  Árbol 1: reubicando el Móvil para el limón 1 de 1: girar 35° a la izquierda y avanzar 22 cm
02:12:41    3.7 s  Árbol 1: midiendo el limón 1 de 1 con estéreo.
02:12:45    0.5 s  Ajustando la pinza
02:12:45    4.4 s  Ir frente al limón
02:12:50    0.0 s  Árbol 1: BUMPER_ACTIVE_OR_UNKNOWN Sigue con el siguiente.
02:12:50    0.0 s  La Hilera se detuvo durante regreso del brazo al reposo. BUMPER_ACTIVE_OR_UNKNOWN Árbol 1 (lado A): vistos 1, cosechados 0, salteados 0. Árbol 1: lida…
```
