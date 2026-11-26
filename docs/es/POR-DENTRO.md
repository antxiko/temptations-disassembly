# Por dentro

## Cómo empezar

Guía para tenerlo funcionando en cinco minutos. No hace falta saber ensamblador
ni haber tocado un MSX en tu vida.

### 1. Lo que necesitas instalar

Cuatro cosas. En macOS con [Homebrew](https://brew.sh):

```sh
brew install z80dasm openmsx
```

`pasmo` no está en Homebrew; se compila en dos minutos:

```sh
git clone https://github.com/nataliapc/pasmo.git /tmp/pasmo
cd /tmp/pasmo && ./configure && make && sudo make install
```

Python 3 ya viene con el sistema. En Linux, los tres están en los repositorios
habituales (`apt install z80dasm pasmo openmsx` o equivalente).

| Programa | Para qué |
|---|---|
| `z80dasm` | Traduce los bytes del juego a instrucciones |
| `pasmo` | Hace el camino inverso, para comprobar que no nos hemos equivocado |
| `openmsx` | Emulador de MSX. Sirve para *verificar* cosas, no solo para jugar |
| Python 3 | Todas las herramientas del proyecto |

`openmsx` es opcional si solo quieres leer el código, pero es lo que permite
comprobar de verdad las afirmaciones en vez de creérselas.

### 2. Consigue la cinta

Necesitas una imagen de la cinta original en formato **TSX**. Aquí no se
distribuye. Puedes buscarla en los archivos habituales de preservación de MSX;
el nombre canónico es:

```
Temptations (1988)(Topo Soft)(ES)[!][RUN'CAS-'][v0.8b].tsx
```

Déjala en la carpeta del proyecto, al lado del `Makefile`. No hace falta
renombrarla.

### 3. Ejecuta

```sh
make
```

Y ya está. Eso hace cuatro cosas seguidas:

1. Abre la cinta y saca los cinco bloques que contiene
2. Analiza cuáles de sus bytes son instrucciones y cuáles son datos
3. Genera los listados comentados en `src/`
4. Comprueba que todo cuadra

Si termina con `TODO VERDE`, funcionó.

### 4. Léelo

Abre [src/temptations_game.asm](https://github.com/antxiko/temptations-disassembly/blob/main/src/temptations_game.asm). Es el juego
principal, unas 6.578 líneas. Empieza por el principio: la primera rutina es el
arranque, y de ahí se sigue el hilo.

Un fragmento, para que veas la pinta que tiene:

```asm
PINTA_MARCADOR:         ; Redibuja el marcador (vidas / pantalla / nivel)
    ld hl,05fc0h        ; Plantilla del marcador -> VRAM 0x1A00, las filas 16..23
    ld de,01a00h
    ld bc,00100h
    call 0005ch         ; BIOS LDIRVM - copia un bloque de memoria a la VRAM
    ld a,(08f12h)       ; A = numero de vidas
    cp 009h             ; El marcador solo tiene un digito: mas de 9 se ven como 9
    jp m,L_86AE
    ld a,009h
L_86AE:
    ld b,05ch           ; 0x5C es el codigo del digito '0' en la fuente del juego...
    add a,b             ; ...asi que 0x5C+vidas da directamente el caracter
    ld hl,01a68h        ; Casilla del digito de VIDAS en la VRAM
```

Si te pierdes, [EL-CODIGO.md](POR-DENTRO.html) tiene el mapa de dónde está cada cosa.

#### Como salen los bloques de datos

Cada rango de datos declarado en las notas sale como un bloque aparte: su
cabecera diciendo para que sirve, su etiqueta y el volcado alineado a su primer
byte, de modo que se ve de un golpe donde acaba una tabla y empieza la
siguiente. Una linea opcional le da al bloque la anchura de fila de su
estructura real, y eso es lo que hace legibles los veintinueve mapas de
pantalla: 32 bytes por fila es una fila del mapa, asi que los muros y las
plataformas se ven en el propio listado. La fuente, la tabla de colores y los
sprites salen de ocho en ocho -un patron por fila- y las tablas de saltos salen
en `defw` con el destino nombrado al lado.

### 5. Añadir tus propios comentarios

**No edites los `.asm`**: se regeneran cada vez y perderías el trabajo. Los
comentarios van en [../src/game.notes](https://github.com/antxiko/temptations-disassembly/blob/main/src/game.notes), anclados a la
dirección de memoria:

```
L 0x8698 PINTA_MARCADOR   Redibuja el marcador completo
C 0x86A4 A = numero de vidas
B 0x8698 Este texto sale como cabecera antes de la rutina
D 0x9000 0xCA00 mapas   Los 29 mapas de pantalla, 512 bytes cada uno
```

Cuatro tipos de línea: `L` pone nombre a una rutina, `C` añade un comentario al
final de una instrucción, `B` mete un bloque de texto antes, y `D` describe un
rango de datos.

Luego `make` y ya está en el listado.

### Otros comandos

```sh
make verify   # lo mismo que `make`: regenera si hace falta y comprueba
make sanity   # solo el control de cobertura falsa
make clean    # borra lo generado
```

Para ver las pantallas del juego dibujadas desde el binario:

```sh
python3 tools/render_maps.py dump/turbo2_ram.bin docs/mapas
```

Para jugar desde el emulador, con la cinta original:

```sh
TEMPT_TSX="$PWD/tu-cinta.tsx" openmsx -machine Philips_VG_8020-20 \
  -script tools/omsx_demo.tcl
```

(La carga tarda siete minutos de verdad, como en 1988. Ese script la acelera
×10 y vuelve a velocidad normal cuando arranca el juego.)

### Si algo falla

**`make: z80dasm: command not found`** — falta instalar las herramientas del
paso 1.

**`no es TZX/TSX`** — el fichero de cinta no es un TSX válido, o está
comprimido. Descomprímelo.

**openMSX no arranca o se queja de ROMs** — el emulador necesita la ROM de una
máquina MSX real. El proyecto usa una Philips VG-8020 (un MSX1 con 64 KB, que es
lo que el juego pide). Sin ROMs de sistema, openMSX solo trae C-BIOS, que no
tiene BASIC y por tanto no puede cargar cintas.

**`DIFIERE`** al verificar — algo se ha roto en las anotaciones. El mensaje dice
qué bytes no cuadran. Si acabas de editar el `.notes`, deshaz el último cambio.

## La cinta

Cómo se carga *Temptations* desde un casete, y por qué tarda siete minutos.

### Qué hay dentro del fichero

El formato **TSX** es la versión para MSX del TZX, un formato de preservación que
no guarda audio sino la *descripción* de los pulsos que había en la cinta, más
metadatos. Eso lo hace mucho más pequeño y exacto que un WAV.

Nuestro fichero tiene 12 bloques:

| | Contenido |
|---|---|
| 3 bloques | Metadatos: quién la volcó, el comando de carga, el nombre TOSEC |
| 1 bloque | Ficha del juego: título, editor, año, idioma |
| 6 bloques | Los tres primeros programas, en pares de cabecera + datos |
| 2 bloques | Los dos bloques grandes, en formato turbo |

Los bloques de tipo **KCS** (`0x4B`, la extensión propia del MSX) traen los bytes
**ya desmodulados**. O sea que no hace falta decodificar audio: la extracción es
exacta, sin margen de error.

### Los cinco bloques

| Nombre | Carga en | Ejecuta en | Tamaño | Qué es |
|---|---|---|---|---|
| `TEMPT` | — | — | 256 B | Cargador BASIC |
| `TOPO` | 0x9470 | 0x9470 | 4.254 B | El logo de Topo Soft |
| `SLOTS` | 0xC350 | 0xC58F | 700 B | Buscador de RAM + cargador turbo |
| *(turbo 1)* | 0x88B8 | 0x88B8 | 12.388 B | La pantalla de portada |
| *(turbo 2)* | 0x4000 | **0x8000** | 40.449 B | El juego |

El cargador BASIC es de una simplicidad desarmante:

```basic
10 COLOR 1,1,1:SCREEN 2
20 BLOAD"cas:",R
30 BLOAD"cas:",R
```

Pone la pantalla en negro sobre negro (para que no se vea el desorden mientras
carga), pasa a modo gráfico, y carga los dos programas siguientes ejecutándolos.

### SLOTS: la pieza interesante

`SLOTS` hace dos trabajos, y los dos tienen su gracia.

#### Buscar la RAM

El juego necesita los 64 KB del MSX. Pero en un MSX la memoria está repartida en
"slots", y cada máquina los organiza a su manera. Así que `SLOTS` los recorre
todos, probando a escribir y releer para averiguar dónde hay RAM de verdad:

```asm
SONDEA_PAGINA:
    ld a,080h       ; marca de slot expandido
    ld c,004h       ; 4 slots primarios
    ...
    ld (hl),020h    ; escribe 0x20 y lo relee
    ld a,(hl)
    cp 020h
    jr nz,siguiente
    ld (hl),0fah    ; y luego 0xFA, para descartar ROM
```

Y aquí viene el detalle bonito: para sondear la primera página de memoria hay un
problema de la pescadilla. Esa página es donde vive la BIOS, y la rutina que
necesitas para cambiar de slot **está en la BIOS**. Si la desconectas para
probar la RAM, te quedas sin rutina.

La solución de Topo: **copiarse la rutina a sí mismo**. `SLOTS` copia una versión
propia de esa función a memoria alta, reescribe sobre la marcha el destino de su
propia instrucción `CALL` para que apunte a la copia, y entonces sí puede sondear
la página 0 sin depender de la BIOS.

```asm
    ld hl,00024h        ; primero, la de la BIOS
    ld (0c3b3h),hl      ; escrita como operando del CALL de 0xC3B2
    ...
    ld hl,lc418h        ; ahora copia la nuestra a RAM
    ld de,09c40h
    ld bc,000c8h
    ldir
    ld hl,09c40h
    ld (0c3b3h),hl      ; y reescribe el CALL para usarla
```

#### Leer la cinta a lo bruto

La segunda mitad es un **cargador turbo**: lee la cinta mucho más rápido que las
rutinas del sistema, midiendo a mano la anchura de los pulsos.

Lee el bit 7 del registro 14 del chip de sonido, que es donde el MSX conecta la
entrada del casete, y cuenta cuánto tarda en cambiar de nivel. Pulso corto, un
bit; pulso largo, el otro.

Y mientras lo hace, este detalle:

```asm
    ld a,r          ; el registro R del Z80: un valor practicamente aleatorio
    and 00fh
    out (099h),a    ; ...escrito en el registro de color del video
```

El registro `R` del Z80 se incrementa solo con cada instrucción. Cogerlo y
volcarlo al color de fondo produce **las rayas de colores que se ven mientras
carga**. No es decoración añadida: es un subproducto del propio bucle de lectura,
gratis.

### Formato de los bloques turbo

Cada bloque turbo es:

```
[ 0x00 ] [ ......datos...... ] [ checksum ]
```

Un byte de sincronismo, los datos, y un byte de comprobación calculado de forma
que el XOR de todo el bloque dé cero.

Esto se verificó comparando la memoria que el emulador tenía cargada tras leer la
cinta con los bytes del fichero TSX: **idénticos**, con el desplazamiento de un
byte que corresponde al sincronismo.

### La secuencia completa

Cronometrado en el emulador, en tiempo de máquina real:

| Momento | Qué pasa |
|---|---|
| 0 s | Empieza la cinta |
| 65 s | Aparece el logo de Topo Soft |
| 96 s | Arranca `SLOTS`: busca la RAM y toma el control de la carga |
| 181 s | Ya está la portada; se dibuja en pantalla |
| **406 s** | El juego arranca |

Casi siete minutos. Así era esto.

### Reconstruir la cinta

El proyecto puede hacer el camino inverso: coger los listados comentados,
ensamblarlos, y volver a montar la cinta entera con sus cabeceras, sincronismos y
checksums.

```sh
python3 tools/build_tape.py build build/Temptations_rebuild.tsx
```

El resultado es **idéntico byte a byte** al TSX original, y carga en el emulador
con los mismos tiempos. Ésa es la prueba de que el formato está entendido del
todo: no queda nada sin interpretar.

## El código

Mapa de dónde está cada cosa. Para el listado completo de rutinas y datos,
[INVENTARIO.txt](../INVENTARIO.txt).

### Mapa de memoria

Con el juego corriendo, el MSX queda así:

```
0x0000 ┌──────────────────────────┐
       │  ROM del BASIC           │  NO se toca: el juego sigue llamando
       │                          │  a la BIOS (dibujar en pantalla, leer
0x4000 ├──────────────────────────┤  el mando, mover bloques de memoria)
       │  Gráficos                │  fuente, colores, sprites
0x5C00 │  Pantalla de menú        │
0x5FC0 │  Marcador                │
0x60C0 │  Animaciones y física    │  50 ranuras de 128 bytes
0x79C0 │  Puntos ocultos          │  por pantalla
0x7BA0 │  Enemigos                │  por pantalla
0x7D80 │  Buffer del mapa actual  │  512 bytes
0x8000 ├──────────────────────────┤
       │  CÓDIGO DEL JUEGO        │  ~5 KB
0x8F00 │  Variables               │
0x8FA0 │  Los cuatro puntos       │  16 bytes, pantalla en curso
0x8FB0 │  Pila                    │  crece hacia abajo desde 0x8FFF
0x9000 ├──────────────────────────┤
       │  29 mapas de pantalla    │  512 bytes cada uno
0xCA00 ├──────────────────────────┤
       │  (código muerto)         │  restos de otra compilación
0xD000 ├──────────────────────────┤
       │  Reproductor de sonido   │
0xD760 │  Música del menú         │
0xDB00 │  Rutina de cada frame    │
0xDE01 └──────────────────────────┘
```

Que la ROM del BASIC siga puesta es una decisión de diseño: el juego se apoya en
las rutinas del sistema para las tareas comunes en vez de reimplementarlas, y a
cambio renuncia a 16 KB de memoria.

### El bucle principal

Todo el juego cabe en esto:

```asm
BUCLE_PARTIDA:
    call CHK_ABANDONAR         ; ¿han pulsado CTRL+STOP?
    halt                ; espera al barrido de pantalla
    call SFX_FRAME         ; efectos de sonido (motor PSG)
    halt
    call SFX_FRAME
    call DISPARA
    call MUEVE_DISPAROS
    call MUEVE_ENEMIGOS
    call COMPRUEBA_COLISION_SPRITES
    ...
    call MUEVE_JUGADOR
    call COLISIONES_MAPA
    jp BUCLE_PARTIDA
```

Dos `halt` por vuelta significa que el juego va a **25 o 30 fotogramas por
segundo**, la mitad del refresco de pantalla. Es una decisión deliberada: da
tiempo a mover todo sin que se note tirones.

### Cómo se mueve el monje

El mando se traduce a un **código de acción** con una tabla, y ese código es a la
vez el índice de la animación y el estado del personaje:

| Dirección del mando | Código | Qué hace |
|---|---|---|
| centro, abajo, abajo±diagonal | `0x00` | quieto (agacharse no existe) |
| derecha | `0x01` | andar derecha |
| izquierda | `0x02` | andar izquierda |
| arriba | `0x08` | salto vertical |
| arriba + derecha | `0x09` | salto a la derecha |
| arriba + izquierda | `0x0A` | salto a la izquierda |

Fíjate en los números: **el bit 3 es "estoy saltando"** y los bits 0 y 1 son la
dirección. `0x09` es `0x08 | 0x01`. Está pensado para poder consultar cada cosa
por separado con una máscara.

### La tabla de animación y física

Aquí está lo más elegante del juego. En `0x60C0` hay 50 ranuras de 128 bytes.
Cada ranura es una secuencia de fotogramas, y cada fotograma ocupa 4 bytes:

```
byte 0:  desplazamiento en X (con signo)
byte 1:  desplazamiento en Y (con signo)
byte 2:  número de dibujo
byte 3:  los dos colores del sprite, uno en cada mitad del byte
```

Un `0x80` en el primer byte marca el final de la secuencia.

Lo interesante es que **el movimiento y el dibujo son la misma tabla**. La
gravedad no es una fórmula: es una secuencia de fotogramas cuyos desplazamientos
en Y van creciendo. El salto tampoco: es otra secuencia. Cambiar cómo se mueve el
personaje es cambiar unos bytes de datos, no tocar código.

Las ranuras 0 a 13 son el monje, y de la 16 a la 48 los enemigos, emparejadas: la
ranura N y la N+17 son el mismo bicho mirando al otro lado. Para que un enemigo se
dé la vuelta, el juego suma o resta 17 al número de ranura.

Hay incluso una ranura (la 14) cuyos desplazamientos describen **una
circunferencia completa**: es el enemigo que orbita.

### Las pantallas

Cada pantalla es un bloque de 512 bytes desde `0x9000`: 32 columnas × 16 filas,
un byte de tile por casilla, sin comprimir. La cuenta es directa:

```asm
CARGA_MAPA:
    ld a,(08f0dh)   ; número de pantalla
    ld d,a
    sla d           ; DE = pantalla * 512
    ld e,000h
    ld hl,09000h
    add hl,de
    ld de,07d80h    ; al buffer de trabajo
    ld bc,00200h
    ldir
```

Son 29: las 28 jugables y la de victoria.

El **tipo** de cada casilla no está en el mapa: se deduce del número de tile.
`CLASIFICA_TILE` los reparte en nueve clases (aire, pared, vida extra, munición,
arma, terreno mortal…) comparando rangos.

Un caso curioso es la clase 1: un tile con dibujo vacío que el jugador atraviesa
sin enterarse, pero que **hace girar a los enemigos**. Son paredes invisibles
para acotar por dónde patrulla cada bicho. Hay 406 repartidas por los 28 mapas.

### Los objetos ocultos

Cada pantalla tiene además una lista de hasta cuatro **puntos ocultos**, en
`0x79C0 + pantalla*16`, con cuatro bytes por punto:

```
columna, fila, disparos que aguanta, premio que suelta
```

El contador de disparos está guardado en negativo: el juego lo incrementa hasta
que desborda a cero. Igual que la resistencia de los enemigos.

Lo llamativo, ya contado en [EL-JUEGO.md](EL-JUEGO.html), es que el sistema
funciona **por coordenadas**: no mira qué hay dibujado. De ahí que 13 de los 30
puntos del juego sean invisibles.

### El reproductor de sonido

Un motor de tres canales con formato propio, tipo tracker. Los datos son una
secuencia de bytes donde los valores por debajo de `0x80` son notas y los de
`0x80` en adelante son comandos:

| Comando | Qué hace |
|---|---|
| `0x80` | volumen del canal |
| `0x81` | mezclador (tono, ruido o ambos) |
| `0x82` | volver al principio (bucle) |
| `0x83` | duración de nota |
| `0x84` | silencio |
| `0x85` | tempo |
| `0x86` | duración compuesta |
| `0x87` | cargar instrumento |
| `0x88` | periodo de ruido |
| `0x89` | envolvente de ruido |
| `0x8A` | repetir envolventes |
| `0x8B` | fin del canal |
| `0x8C` | llamar a una frase |
| `0x8D` | volver de la frase (cierra el `0x8C`) |
| `0x8E` | transposición del canal en semitonos |

Con instrumentos reutilizables y llamadas a frases, para no repetir datos. Todo
en algo más de un kilobyte, y funcionando dentro de la interrupción de pantalla
sin robarle tiempo al juego.

### Las variables

Están todas juntas, de `0x8F00` a `0x8F9F`. Las principales:

| Dirección | Qué es |
|---|---|
| `0x8F09` / `0x8F0A` | X e Y del jugador, en píxeles |
| `0x8F0B` | estado / animación actual |
| `0x8F0C` | fotograma dentro de la animación |
| `0x8F0D` | pantalla (0–28) |
| `0x8F0E` | nivel (0–3) |
| `0x8F11` | modo flotar: alitas o nivel 4 |
| `0x8F12` | **vidas** |
| `0x8F13` / `0x8F14` | dónde reaparecer al morir |
| `0x8F17` | munición |
| `0x8F18` | arma |
| `0x8F1E` | la bandera de tramposo que nadie enciende |
| `0x8F20` | los 4 enemigos activos, 5 bytes cada uno |
| `0x8F80` | los 7 disparos en vuelo, 4 bytes cada uno |

### La fuente

El juego no usa ASCII. Tiene su propia tabla:

```
espacio  0x00        (no 0x20)
A..Z     0x41..0x5A  (como en ASCII)
0..9     0x5C..0x65  (desplazados)
"        0x68
.        0x6A
,        0x6B
:        0x6C
-        0x6D
```

Por eso la rutina del marcador hace `add 0x5C` para convertir un número en su
dígito.

Y una curiosidad: **los códigos de la U y la V dibujan el mismo glifo**, así que
los textos guardados dicen cosas como "PVES" o "NUEUO" y en pantalla se leen
perfectamente.

## Cómo se hizo, y por qué te puedes fiar

Un desensamblado es fácil de hacer mal. Basta con leer unos gráficos como si fueran instrucciones y ya tienes páginas de código inventado que parece perfectamente real. De hecho nos pasó: un detector automático marcó como código del juego unos restos de otra compilación, se comprobó a ojo que <em>parecían</em> correctos, y hubo que dar marcha atrás al descubrir que nadie los llama.

Por eso el proyecto se apoya en cuatro comprobaciones automáticas:

| Comprobación | Qué caza |
|---|---|
| Tests | 36, incluidos unos que verifican que la documentación no miente |
| Reproducibilidad | Que el fuente vuelva a dar el binario original byte a byte |
| Sanidad del trazado | Que los gráficos no se hayan marcado como código; lo anterior no lo detecta |
| Presupuesto de bytes | Que no quede ni un byte sin explicar |

Y en algo más importante: buena parte de lo que se afirma aquí no se dedujo leyendo, sino <b>observando el juego correr</b>. Con el emulador openMSX se pusieron vigilantes sobre posiciones de memoria para ver qué código las tocaba, se muestreó el procesador durante la partida para saber qué se ejecuta de verdad, y se capturó la pantalla real para contrastarla con lo que dice el código.

Así se identificó el contador de vidas, por ejemplo: no por deducción, sino comprobando que una sola rutina lo lee y que esa rutina escribe el resultado en la casilla exacta del marcador donde se ve el número.
