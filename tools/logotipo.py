#!/usr/bin/env python3
"""El logotipo de la cabecera de la web: la pantalla de presentacion del propio
juego, recortada (filas 5 a 13, columnas 6 a 26 de la tabla de nombres de
0x5CC0) y dibujada con sus patrones y colores.

Uso: logotipo.py <binario del juego> <salida.png>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render_maps import render, png  # noqa: E402

ORG = 0x4000


def main(binpath, salida):
    d = open(binpath, "rb").read()
    pat = d[0x4000 - ORG:0x4800 - ORG]
    col = d[0x4800 - ORG:0x5000 - ORG]
    nt = d[0x5CC0 - ORG:0x5CC0 - ORG + 0x300]
    col0, fila0, ncols, nfilas = 6, 5, 21, 9
    sub = bytes(nt[(fila0 + y) * 32 + col0 + x]
                for y in range(nfilas) for x in range(ncols))
    w, h, im = render(pat, col, sub, ncols, nfilas, 3, backdrop=1)
    png(salida, w, h, im)
    print("  %s: %dx%d" % (salida, w, h))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
