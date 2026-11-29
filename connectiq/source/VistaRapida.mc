// Vista rápida (glance) de la app del reloj (spec 0059): la sesión de hoy en dos líneas.
// Solo carga hoy.json, que es pequeño: la memoria de las vistas rápidas es muy limitada.
import Toybox.Graphics;
import Toybox.Lang;
import Toybox.WatchUi;

(:glance)
class VistaRapida extends WatchUi.GlanceView {

    function initialize() {
        GlanceView.initialize();
    }

    function onUpdate(dc as Graphics.Dc) as Void {
        var datos = WatchUi.loadResource(Rez.JsonData.Hoy) as Dictionary;
        var dias = datos["d"] as Array;
        var hoy = Fechas.hoy();
        var linea = "Sin plan para hoy";
        var color = Graphics.COLOR_LT_GRAY;
        for (var i = 0; i < dias.size(); i++) {
            var d = dias[i] as Array;
            if ((d[0] as String).equals(hoy)) {
                linea = d[1] as String;
                var km = d[2] as String;
                if (!km.equals("0")) {
                    linea += " - " + km + " km";
                }
                if (d[4] as Boolean) {
                    linea += " - hecha";
                }
                color = d[3] as Number;
                break;
            }
        }
        var h = dc.getHeight();
        dc.setColor(color, Graphics.COLOR_TRANSPARENT);
        dc.fillRectangle(0, h / 4, 4, h / 2);
        dc.setColor(Graphics.COLOR_WHITE, Graphics.COLOR_TRANSPARENT);
        var arriba = h / 2 - dc.getFontHeight(Graphics.FONT_TINY) / 2;
        var abajo = h / 2 + dc.getFontHeight(Graphics.FONT_XTINY) / 2;
        dc.drawText(10, arriba, Graphics.FONT_TINY, "PLAN DE HOY", Graphics.TEXT_JUSTIFY_LEFT | Graphics.TEXT_JUSTIFY_VCENTER);
        dc.drawText(10, abajo, Graphics.FONT_XTINY, linea, Graphics.TEXT_JUSTIFY_LEFT | Graphics.TEXT_JUSTIFY_VCENTER);
    }
}
