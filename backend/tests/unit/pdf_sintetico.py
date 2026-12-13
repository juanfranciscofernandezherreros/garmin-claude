"""PDF inventados para las pruebas de la spec 0098: texto Helvetica colocado en coordenadas, sin dependencias."""
import io

ANCHO, ALTO = 842, 595  # A4 apaisado
COLUMNAS = [30 + 115 * i for i in range(7)]


def pdf(paginas):
    """paginas: lista de listas de (x, y, texto). Devuelve los bytes de un PDF válido."""
    objetos = [b"<< /Type /Catalog /Pages 2 0 R >>", None,
               b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>"]
    hijos = []
    for textos in paginas:
        orden = b"".join(
            b"BT /F1 8 Tf %d %d Td (%s) Tj ET\n" % (x, y, t.encode("cp1252").replace(b"\\", b"\\\\")
                                                     .replace(b"(", b"\\(").replace(b")", b"\\)"))
            for x, y, t in textos)
        objetos.append(b"<< /Length %d >>\nstream\n%s\nendstream" % (len(orden), orden))
        contenido = len(objetos)
        objetos.append(b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 %d %d] /Contents %d 0 R "
                       b"/Resources << /Font << /F1 3 0 R >> >> >>" % (ANCHO, ALTO, contenido))
        hijos.append(len(objetos))
    objetos[1] = b"<< /Type /Pages /Count %d /Kids [%s] >>" % (len(hijos), b" ".join(b"%d 0 R" % h for h in hijos))
    salida, posiciones = io.BytesIO(), []
    salida.write(b"%PDF-1.4\n")
    for n, objeto in enumerate(objetos, 1):
        posiciones.append(salida.tell())
        salida.write(b"%d 0 obj\n%s\nendobj\n" % (n, objeto))
    xref = salida.tell()
    salida.write(b"xref\n0 %d\n0000000000 65535 f \n" % (len(objetos) + 1))
    salida.write(b"".join(b"%010d 00000 n \n" % p for p in posiciones))
    salida.write(b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objetos) + 1, xref))
    return salida.getvalue()


def calendario(titulo, semanas, sesiones, pie=(), cabecera=("L", "M", "X", "J", "V", "S", "D"), desordenar=False):
    """Una hoja mensual. semanas: listas de siete números; sesiones: {(semana, columna): [líneas]}."""
    textos = [(360, 560, titulo)] if titulo else []
    textos += [(x + 45, 535, d) for x, d in zip(COLUMNAS, cabecera)]
    y = 510
    for s, dias in enumerate(semanas):
        textos += [(x + 45, y, str(d)) for x, d in zip(COLUMNAS, dias)]
        for (semana, columna), lineas in sesiones.items():
            if semana == s:
                textos += [(COLUMNAS[columna] + 8, y - 14 - 11 * i, t) for i, t in enumerate(lineas)]
        y -= 80
    textos += [(30, 40 - 12 * i, t) for i, t in enumerate(pie)]
    return list(reversed(textos)) if desordenar else textos


# Enero de 2099 empieza en jueves: la primera semana trae tres días de diciembre
SEMANAS = [[29, 30, 31, 1, 2, 3, 4], [5, 6, 7, 8, 9, 10, 11], [12, 13, 14, 15, 16, 17, 18],
           [19, 20, 21, 22, 23, 24, 25], [26, 27, 28, 29, 30, 31, 1]]
SERIES = ["Series", "6 x 400 m", "rec 90 seg"]
RODAJE = ["Rodaje", "40 min"]
