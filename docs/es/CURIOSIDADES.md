# Curiosidades

## Hallazgos

Cosas que aparecieron al desmontar el juego y que, hasta donde hemos podido
comprobar, no estaban documentadas en ninguna parte. Cada una con la evidencia
que la sostiene, para que cualquiera pueda comprobarla.

---

### El castigo del tramposo

En el binario, en la posición `0x7F94`, hay esta frase:

> POR QUE NO PRUEBAS SIN POKES

No es un mensaje suelto ni un texto de depuración. La rutina que lo usa está en
`0x8B80`, y forma parte de la secuencia del **final del juego**:

```asm
FINAL_JUEGO:
    ld a,(08f0dh)       ; avanza a la pantalla 28, la de victoria
    inc a
    ld (08f0dh),a
    call CARGA_MAPA     ; la carga como cualquier otra pantalla
    call VUELCA_BUFFER
    call INIT_PANTALLA  ; y la enciende

CASTIGO_TRAMPAS:
    ld a,(08f1eh)       ; bandera de tramposo
    cp 000h
    jp z,BUCLE_FINAL    ; si esta limpia, final normal
    ld hl,07f94h        ; si no: el reproche...
    ld de,019e0h        ; ...encima de la ultima linea del area de juego
    ld bc,00020h
    call 0005ch
```

Es decir: te has pasado las 28 pantallas, llegas a la pantalla de victoria con su
*«Aleluya, oh fray Arnulfo»*, y en lugar de dejarte disfrutarla, el juego te
escribe el reproche encima. Un castigo reservado para el final.

#### Qué línea borra exactamente

Forzamos el final del juego en el emulador, una vez con la bandera limpia y otra
encendiéndola a mano, y comparamos la última línea del área de juego:

```
final legítimo:  ¿TE ATREUERAS CON "ALEHOP"?
con la trampa:   POR QUE NO PRUEBAS SIN POKES
```

El reproche no cae en un hueco libre: **sustituye justo a la línea donde el juego
te invita a jugar a *Alehop***, el siguiente título de la casa. Al tramposo le
quitan la invitación.

![Final legítimo](../mapas/FINAL_limpio.png)

![Final con la trampa activada](../mapas/FINAL_con_trampa.png)

#### Y nunca llega a saltar

Buscamos en los cuatro binarios del juego cualquier instrucción que escriba en
`0x8F1E`, en todas sus formas: `ld (0x8F1E),a`, `ld hl,0x8F1E`, `ld de,…`,
`ld bc,…`. **La única referencia en todo el juego es la lectura de 0x8B80.**
Ninguna escritura, en ninguna parte.

La bandera vale cero en la cinta limpia y sigue valiendo cero con el juego
corriendo, así que el castigo no se dispara nunca.

#### Y ahora la parte buena: se les olvidó inicializarla

El arranque del juego inicializa quince variables, una detrás de otra:

```
8F09 8F0A 8F0B 8F0C 8F0D 8F0E 8F11 8F12 8F13 8F14 8F17 8F18 8F19 8F1C 8F1D
```

Falta una. **0x8F1E es la única variable que el juego lee y nunca inicializa**, y
está pegada a 0x8F1C y 0x8F1D, que sí se inicializan. Se saltaron precisamente
ésa.

¿Y por qué vale cero entonces? Porque la cinta carga algo ahí, y ese algo resulta
ser un cero. Pero no es una inicialización: es **relleno**. La zona 0x8F00-0x8FA0
viene llena de bytes sobrantes de las tablas de animación —se reconocen porque
alternan valores de patrón con bytes de color del tipo `0x04`, `0x14`, `0x34`— y
de esos 160 bytes **solo tres valen cero**. Uno de ellos, por pura casualidad,
cae justo en 0x8F1E.

Es decir: **el castigo no salta por chiripa**. Si el relleno hubiera dejado ahí
cualquier otro valor —y había un 98% de probabilidades— la comprobación daría
distinto de cero y *todo el mundo* que se pasara el juego vería el reproche, sin
haber hecho trampa ninguna.

Así que lo que hay aquí no es una trampa astuta, sino un **bug con suerte**:
escribieron la comprobación, se olvidaron de poner la variable a cero, y el azar
del relleno les salvó de que su propio juego insultara a todos los jugadores
honrados.

---

### Una errata de imprenta de 1988

El único truco publicado para *Temptations* apareció en **MSX Book II**
(Paulisoft, Brasil, 1988), página 62, en un cargador firmado `BY MBCF/88`. Dice:

```basic
POKE &HB4CC,0
```

**No hace nada.** En el binario del juego, la posición `0xB4CC` ya contiene un
cero: el poke escribe un cero encima de otro cero.

La dirección correcta es `0x84CC`, que contiene `0x3D` — la instrucción `DEC A`
dentro de la rutina que quita una vida:

```asm
QUITA_VIDA:
    ld a,(08f12h)   ; A = vidas actuales
    dec a           ; <-- 0x84CC. Poniendo 0x00 aqui (NOP), A no cambia
    cp 0ffh
    jp z,GAME_OVER
    ld (08f12h),a
```

En la tipografía de matriz de puntos de aquellos libros, el `8` y la `B` son casi
el mismo glifo. Se comparó el carácter impreso con el `8` de "88" y la `B` de
"BLOAD" de la misma página: es una `8` mal escaneada o mal compuesta.

**Comprobado en el emulador.** Se forzó la ejecución de la rutina con y sin el
parche:

| | Vidas antes | Vidas después |
|---|---|---|
| Sin parche | 9 | 8 |
| Con `0x84CC = 0x00` | 9 | **9** |

Así que el truco que se publicó en 1988 llevaba mal un dígito, y el bueno es
`POKE &H84CC,0`.

---

### Por qué el agua del nivel 4 es verde

El nivel 4 es submarino: Fray Arnulfo se convierte en pez, desaparece la gravedad
y se puede nadar libremente. Lo curioso es cómo está hecho el fondo.

En el chip de vídeo del MSX, el TMS9918, **el color 0 no es negro: es
transparente**. Donde un tile usa el color 0, se ve el color de fondo de la
pantalla, que es un solo registro del VDP.

El juego aprovecha eso. Al entrar en el nivel 4:

```asm
ENTRA_NIVEL4:
    call EMPIEZA_NIVEL
    ld a,00ch           ; color 12 = verde
    ld (0f3ebh),a       ; en el registro de color de fondo
    call 00062h         ; BIOS CHGCLR: aplicalo
    ld a,001h
    ld (08f11h),a       ; y enciende el modo flotar
```

Un byte. Con eso, todas las zonas transparentes de todos los tiles pasan de
negras a verdes de golpe, y el nivel entero se convierte en el fondo del mar sin
haber cambiado ni un gráfico.

---

### Cuatro niveles de siete pantallas, dicho por el código

La estructura del juego no hay que suponerla. La rutina que decide qué pasa al
terminar una pantalla lo dice:

```asm
FIN_DE_PANTALLA:
    ld a,(08f0dh)       ; pantalla que se acaba de terminar
    cp 00dh             ; 13 -> entra al nivel 3
    jp z,ENTRA_NIVEL3
    cp 014h             ; 20 -> entra al nivel 4
    jp z,ENTRA_NIVEL4
    cp 01bh             ; 27 -> se acabo el juego
    jp z,FINAL_JUEGO
    cp 006h             ; 6  -> entra al nivel 2
    jp z,CEREMONIA_NIVEL
    jp CAMBIO_PANT_NORMAL
```

6, 13, 20 y 27. Los cortes están cada siete pantallas: 0-6, 7-13, 14-20, 21-27.

---

### Restos de otra compilación

Entre `0xCA00` y `0xD000` hay 1.536 bytes que el análisis no reclama. Unos 729
—los tramos `0xCA00-0xCC10` y `0xCE00-0xCEC7`— son código de verdad: se
desensamblan sin problemas y las rutinas tienen sentido. Pero no los llama nadie.
El resto son tablas y relleno.

Es una versión anterior de algunas rutinas que se quedó en el binario. Y conviene
avisarlo: que un trozo desensamble de forma coherente no prueba que se ejecute.

---

### Y lo que no toca nadie

Al final del análisis quedaban 642 bytes sin explicar. Se resolvieron poniendo
vigilantes de memoria sobre cada uno y jugando una partida completa en el
emulador —con vidas infinitas y empujando al monje contra el borde derecho, para
recorrer los cuatro niveles hasta la pantalla 27.

- **80 bytes** (`0x8FB0-0x8FFF`) eran la **pila**: recibieron escrituras desde
  342 direcciones distintas, incluida la propia ROM del BASIC. Ese patrón sólo
  lo produce el vaivén de `PUSH` y `POP`.
- **16 bytes** (`0x8FA0-0x8FAF`) no son pila: son la tabla de los cuatro puntos
  ocultos de la pantalla en curso.
- **1 byte** era una ranura de efectos de sonido que no habíamos contado.
- **545 bytes** no los tocó nadie en toda la partida. Entre ellos, dos `RET`
  huérfanos: instrucciones de retorno a las que no llega ningún camino, porque la
  rutina anterior ya cierra con otro.

## Preguntas abiertas

Los 40.449 bytes están asignados a un rango con nombre y el listado vuelve a dar
la cinta byte a byte. Eso no quiere decir que se sepa todo. Lo que el propio
listado da como suposición lo marca con `(?)`, y esto es lo que queda así.

### Dos rangos que el listado aún llama «sin identificar»

`grafdesc`, en 0x5800–0x5CC0 (1.216 bytes), lleva por descripción *«datos
gráficos sin identificar todavía»*, y los tramos de `datos_juego` que quedan en
0x5FC0–0x79C0 y 0x7F80–0x8000 dicen *«mapas de pantallas, tablas»* con la misma
duda. Parte de lo que hay dentro sí se conoce —`make sanity` sabe que en 0x5FC0
empieza la plantilla del marcador que se vuelca a la VRAM—, pero el listado no
lo ha partido todavía en bloques con nombre. Mientras no se haga, esos bytes
tienen sitio pero no explicación.

### ¿Mata también el choque entre dos enemigos?

La colisión no se calcula: el juego mira el bit 5 de STATFL (0xF3E7), el flag de
colisión de sprites que deja el VDP. El jugador ocupa los planos 0 y 1 y los
enemigos del 6 al 13, y por eso muere de un solo impacto. Lo que no está
comprobado es que dos enemigos que se solapan entre sí no enciendan también ese
bit y maten al jugador sin tocarlo.

### ¿Es un modo de vuelo?

0x8469 pone a 1 la variable 0x8F11, y mientras valga 1, 0x812E llama a 0x857A,
que lee el joystick para mover al jugador arriba y abajo a voluntad. Se ha
bautizado «modo VUELO» por lo que hace el código; no se ha visto en pantalla.

### ¿Escribe en el hueco equivocado?

En 0x885A, con IX ya apuntando a 0x8F34, `ld (ix+005h),000h` escribe en 0x8F39,
que es la X del hueco 5 y no la del 4. Si es una errata del original o hay algo
que se escapa, está sin decidir.

### El efecto de sonido 6

Se le llama *OBJETO DESTRUIDO* porque lo dispara 0x89DD cuando el objetivo agota
sus impactos, y dura 28 cuadros. El nombre sale de quién lo llama, no de oírlo.
Tampoco está cerrado cuánto dura la nota del canal C que usa: con el contador a 2
dura uno o dos cuadros, según el acarreo que deje WRTPSG antes del `sbc` de
0xDC86.

### La casilla (2,21) del proyectil

Al devolver un proyectil al depósito se aparca en la casilla (2,21), que 0x8AA9
traduce a la VRAM 0x1AA2: justo la primera casilla de la tira de munición del
marcador. Como después se salta a 0x89FC, cada proyectil disponible repinta ahí
su icono. Que ese sea el propósito, y no un aparcadero cualquiera, es
interpretación.

### ¿Cuánta pila se pierde al quedarse sin vidas?

Abandonar la partida con CTRL+STOP pierde **6 bytes de pila** cada vez, contados
instrucción a instrucción desde 0x832A. Por el camino de quedarse sin vidas pasa
lo mismo —el `jp z` de 0x84CF sale de una cadena de CALL sin desapilar—, pero
esos bytes no están contados. Y el colchón de 33 bytes que queda por encima de
la pila es el que se ha **observado** en volcados, no un límite demostrado: no
se sabe tras cuántas partidas se acabaría.

### De dónde salen los huecos con patrón 00/FF

Varios huecos alternan 00 en dirección par y FF —o EF— en impar, y ningún formato de
datos se comporta así. La hipótesis es que sean RAM dinámica sin inicializar de
la máquina donde se montó la cinta —a favor: todos mueren justo en frontera de
página—, pero con los bytes solos no se puede demostrar.

### Restos de una versión anterior

El bloque muerto de 0xCA00 lleva dos copias seguidas de la rutina `HL+=A` y ya
no tiene la plantilla de disparos de 0x8CB8; los siete bytes de
`resto_epilogo_irq` repiten el final de la rutina de interrupción, como si el
motor de efectos hubiera colgado antes de H.TIMI. Las dos cosas encajan con una
versión anterior del programa, y ninguna se puede probar con los bytes.

### El reproductor de sonido

El tempo se guarda como `3000/(tempo*16)`, y 3000 es 50×60: encaja con un tempo
en negras por minuto a 50 Hz y dieciséis unidades por negra, pero es lectura.
Las tablas de `datos_psg` (0xD5C8–0xD760) se dan como periodos de nota y
envolventes sin haberlas despiezado. Y la entrada muerta de 0xD015 descarta el
bit 7 del número de canal: para qué servía no se puede saber, porque nadie llama
a esa rutina.
