// Pantalla de texto con desplazamiento (spec 0059): la usan Hoy, Resumen, Carreras y Forma.
// Recibe bloques [texto, estilo, color]; estilo 0 = título, 1 = destacado, 2 = normal.
// El texto se parte en líneas que caben en la franja central de la pantalla redonda.
import Toybox.Graphics;
import Toybox.Lang;
import Toybox.WatchUi;

class VistaTexto extends WatchUi.View {

    private var _titulo as String;
    private var _bloques as Array;
    private var _lineas as Array or Null = null;
    private var _y as Number = 0;
    private var _alto as Number = 0;
    private var _visible as Number = 0;

    function initialize(titulo as String, bloques as Array) {
        View.initialize();
        _titulo = titulo;
        _bloques = bloques;
    }

    // Arriba (-1) o abajo (1), media pantalla cada vez
    function mover(sentido as Number) as Void {
        var y = _y + sentido * _visible / 2;
        var max = _alto - _visible;
        if (y > max) {
            y = max;
        }
        if (y < 0) {
            y = 0;
        }
        if (y != _y) {
            _y = y;
            WatchUi.requestUpdate();
        }
    }

    private function fuente(estilo as Number) as Graphics.FontDefinition {
        if (estilo == 0) {
            return Graphics.FONT_SMALL;
        }
        return estilo == 1 ? Graphics.FONT_TINY : Graphics.FONT_XTINY;
    }

    private function partir(dc as Graphics.Dc, texto as String, f as Graphics.FontDefinition, ancho as Number) as Array {
        var out = [];
        var linea = "";
        var resto = texto;
        while (resto.length() > 0) {
            var i = resto.find(" ");
            var palabra = resto;
            if (i == null) {
                resto = "";
            } else {
                palabra = resto.substring(0, i) as String;
                resto = resto.substring((i as Number) + 1, resto.length()) as String;
            }
            var prueba = linea.length() == 0 ? palabra : linea + " " + palabra;
            if (linea.length() == 0 || dc.getTextWidthInPixels(prueba, f) <= ancho) {
                linea = prueba;
            } else {
                out.add(linea);
                linea = palabra;
            }
        }
        if (linea.length() > 0) {
            out.add(linea);
        }
        return out;
    }

    private function maquetar(dc as Graphics.Dc) as Void {
        var ancho = dc.getWidth() * 70 / 100;
        var lineas = [];
        var y = 0;
        for (var b = 0; b < _bloques.size(); b++) {
            var bloque = _bloques[b] as Array;
            var estilo = bloque[1] as Number;
            var f = fuente(estilo);
            var alto = dc.getFontHeight(f);
            var partes = partir(dc, bloque[0] as String, f, ancho);
            for (var i = 0; i < partes.size(); i++) {
                lineas.add([partes[i], f, bloque[2], y]);
                y += alto;
            }
            y += estilo == 2 ? 2 : 6;
        }
        _lineas = lineas;
        _alto = y;
    }

    function onUpdate(dc as Graphics.Dc) as Void {
        var w = dc.getWidth();
        var h = dc.getHeight();
        var arriba = h * 17 / 100;
        var abajo = h * 85 / 100;
        _visible = abajo - arriba;
        if (_lineas == null) {
            maquetar(dc);
        }
        dc.setColor(Graphics.COLOR_WHITE, Graphics.COLOR_BLACK);
        dc.clear();
        var lineas = _lineas as Array;
        for (var i = 0; i < lineas.size(); i++) {
            var l = lineas[i] as Array;
            var y = arriba + (l[3] as Number) - _y;
            var f = l[1] as Graphics.FontDefinition;
            if (y + dc.getFontHeight(f) < arriba || y > abajo) {
                continue;
            }
            dc.setColor(l[2] as Number, Graphics.COLOR_TRANSPARENT);
            dc.drawText(w / 2, y, f, l[0] as String, Graphics.TEXT_JUSTIFY_CENTER);
        }
        // Cabecera fija y franja inferior, por encima del texto que se desplaza
        dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_BLACK);
        dc.fillRectangle(0, 0, w, arriba);
        dc.fillRectangle(0, abajo, w, h - abajo);
        dc.setColor(Graphics.COLOR_BLUE, Graphics.COLOR_TRANSPARENT);
        dc.drawText(w / 2, arriba / 2 + 4, Graphics.FONT_XTINY, _titulo, Graphics.TEXT_JUSTIFY_CENTER | Graphics.TEXT_JUSTIFY_VCENTER);
        dc.setColor(Graphics.COLOR_DK_GRAY, Graphics.COLOR_TRANSPARENT);
        dc.drawLine(w / 4, arriba - 2, w * 3 / 4, arriba - 2);
        // Flecha si queda texto debajo
        if (_y + _visible < _alto) {
            dc.setColor(Graphics.COLOR_LT_GRAY, Graphics.COLOR_TRANSPARENT);
            var x = w / 2;
            var y0 = abajo + 6;
            dc.fillPolygon([[x - 8, y0], [x + 8, y0], [x, y0 + 8]]);
        }
    }
}

class VistaTextoDelegate extends WatchUi.BehaviorDelegate {

    private var _vista as VistaTexto;

    function initialize(vista as VistaTexto) {
        BehaviorDelegate.initialize();
        _vista = vista;
    }

    function onNextPage() as Boolean {
        _vista.mover(1);
        return true;
    }

    function onPreviousPage() as Boolean {
        _vista.mover(-1);
        return true;
    }
}
