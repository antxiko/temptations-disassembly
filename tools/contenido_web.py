#!/usr/bin/env python3
"""EL CONTENIDO de la web de este juego: lo unico que es de este juego.

jekyll.py y make_web.py son la maquinaria y no llevan dentro el nombre de
ningun juego: lo leen de aqui.

Las cifras de la portada (CIFRAS, dentro de PORTADA) estan medidas sobre este
juego con las herramientas de tools/ (make sanity y tools/coverage.py).
"""

NOMBRE = "Temptations"
EDITOR = "Topo Soft"
ANIO = 1988
REPOSITORIO = "https://github.com/antxiko/temptations-disassembly"

CODIGO = 5214
DATOS = 35235
RUTINAS = 137

PIE_LEGAL = {
    "es": ('<em>Temptations</em> es obra de Luis López Navarro y César '
            'Astudillo «Gominolas», publicada por Topo Soft en 1988. Todos '
            'los derechos sobre el juego siguen siendo de sus titulares. Este'
            ' trabajo es de preservación, estudio y documentación, y no está '
            'asociado ni respaldado por Topo Soft ni por Erbe Software.</p> '
            '<p>Si eres uno de los autores y prefieres que este material no '
            'esté publicado, dilo y se retira sin discusión.'),
    "en": ('<em>Temptations</em> is the work of Luis López Navarro and César'
            ' Astudillo «Gominolas», published by Topo Soft in 1988. All '
            'rights in the game remain with their holders. This is a '
            'preservation, study and documentation effort, not affiliated '
            'with or endorsed by Topo Soft or Erbe Software.</p> <p>If you '
            "are one of the authors and would rather this material weren't "
            'published, say so and it comes down, no argument.'),
}

PORTADA = {
    'es': dict(
        titulo='Temptations (1988) — desensamblado comentado',
        claim=('Una cinta de casete de 1988, desmontada instrucción a '
              'instrucción. <b>Los 40.449 bytes del juego están explicados al '
              '100%</b>.'),
        ficha=['Topo Soft · <b>1988</b>',
               'Programa <b>Luis López Navarro</b>',
               'Música <b>Gominolas</b>',
               'Exclusivo de MSX'],
        h_num='El juego en cifras',
        cifras=[('100%', 'del binario explicado'),
                ('137', 'rutinas identificadas'),
                ('29', 'mapas de pantalla'),
                ('5.214', 'bytes de código'),
                ('35.235', 'bytes de datos'),
                ('0', 'bytes sin identificar')],
        nota_num=('Que solo el 13% sea código no significa que falte nada: este '
                 "juego es <b style='color:var(--tinta);font-weight:400'>87% "
                 'datos</b>. Los gráficos, las tablas de animación y veintinueve '
                 'mapas de pantalla de 512 bytes cada uno.'),
    ),
    'en': dict(
        titulo='Temptations (1988) — a commented disassembly',
        claim=('A 1988 cassette tape, taken apart one instruction at a time. '
              '<b>All 40,449 bytes of the game are accounted for</b>.'),
        ficha=['Topo Soft · <b>1988</b>',
               'Code <b>Luis López Navarro</b>',
               'Music <b>Gominolas</b>',
               'MSX only'],
        h_num='The game in numbers',
        cifras=[('100%', 'of the binary accounted for'),
                ('137', 'routines identified'),
                ('29', 'screen maps'),
                ('5,214', 'bytes of code'),
                ('35,235', 'bytes of data'),
                ('0', 'bytes unidentified')],
        nota_num=("Only 13% being code doesn't mean anything is missing: this game "
                 "is <b style='color:var(--tinta);font-weight:400'>87% data</b>. "
                 'The graphics, the animation tables and twenty-nine screen maps '
                 'of 512 bytes each.'),
    ),
}

# el pie de la portada es el mismo de las paginas
for _i in PORTADA:
    PORTADA[_i]["pie_leg"] = PIE_LEGAL[_i]

# Las paginas, en tres bloques: lo del juego, las curiosidades y lo tecnico.
# Cada una: (ingles, castellano, rotulo en, rotulo es, de que va en, de que va es).
PAGINAS = [
    [("THE-GAME.html", "EL-JUEGO.html", "The game", "El juego",
      "what it is, who made it, how it plays, the items and how it ends",
      "qu&eacute; es, qui&eacute;n lo hizo, c&oacute;mo se juega, los objetos y c&oacute;mo acaba"),
     ("THE-SCREENS.html", "LAS-PANTALLAS.html", "The 29 screens", "Las 29 pantallas",
      "every screen map, drawn from the tape, with its address",
      "todos los mapas de pantalla, dibujados desde la cinta, con su direcci&oacute;n")],
    [("CURIOSITIES.html", "CURIOSIDADES.html", "Curiosities", "Curiosidades",
      "what turned up when taking it apart, and what is still open",
      "lo que apareci&oacute; al desmontarlo y lo que queda abierto"),
     ("BUGS.html", "BUGS.html", "Bugs", "Bugs",
      "the faults the game has carried since 1988, with the code",
      "los fallos que el juego arrastra desde 1988, con su c&oacute;digo")],
    [("UNDER-THE-HOOD.html", "POR-DENTRO.html", "Under the hood", "Por dentro",
      "getting started, the tape, the code and how it was done",
      "empezar, la cinta, el c&oacute;digo y c&oacute;mo se hizo"),
     ("TOOLS.html", "HERRAMIENTAS.html", "Tools", "Herramientas",
      "what each program of the project does",
      "qu&eacute; hace cada programa del proyecto")],
]

# Las paginas de antes y a donde llevan ahora (los feeds y otras webs las enlazan).
VIEJAS = {
    "GETTING-STARTED.html": "UNDER-THE-HOOD.html", "THE-TAPE.html": "UNDER-THE-HOOD.html",
    "THE-CODE.html": "UNDER-THE-HOOD.html",
    "FINDINGS.html": "CURIOSITIES.html", "OPEN-QUESTIONS.html": "CURIOSITIES.html",
    "COMO-EMPEZAR.html": "POR-DENTRO.html", "LA-CINTA.html": "POR-DENTRO.html",
    "EL-CODIGO.html": "POR-DENTRO.html",
    "HALLAZGOS.html": "CURIOSIDADES.html", "PREGUNTAS-ABIERTAS.html": "CURIOSIDADES.html",
    "pantallas.html": "es/LAS-PANTALLAS.html",
}

LOGOTIPO = "logo.png"
