// Menús y contenido de cada pantalla de la app del reloj (spec 0059).
// Los textos (Resumen, pasos, forma) llegan ya hechos y formateados desde el dashboard: aquí solo se colocan.
import Toybox.Graphics;
import Toybox.Lang;
import Toybox.WatchUi;

module Pantallas {

    const GRIS = 0xAAAAAA;
    const AZUL = 0x55AAFF;
    const VERDE = 0x55FF55;

    function pie() as Array {
        return ["Datos del " + Datos.txt(Datos.reloj(), "gen"), 2, GRIS];
    }

    function abrir(titulo as String, bloques as Array) as Void {
        bloques.add(pie());
        var v = new VistaTexto(titulo, bloques);
        WatchUi.pushView(v, new VistaTextoDelegate(v), WatchUi.SLIDE_LEFT);
    }

    // ------------------------------------------------------------------ menú principal

    function menuPrincipal() as WatchUi.Menu2 {
        var r = Datos.reloj();
        var hoy = Datos.dia(Fechas.hoy());
        var res = Datos.dic(r, "res");
        var car = Datos.lista(r, "car");
        var m = new WatchUi.Menu2({:title => "Plan"});
        m.addItem(new WatchUi.MenuItem("Hoy", hoy == null ? "Sin plan" : Datos.txt(hoy, "ti"), :hoy, null));
        m.addItem(new WatchUi.MenuItem("Resumen", res == null ? "Sin Resumen" : Datos.txt(res, "ti"), :resumen, null));
        m.addItem(new WatchUi.MenuItem("Semana", textoSemana(), :semana, null));
        m.addItem(new WatchUi.MenuItem("Carreras", car.size() == 0 ? "Sin carreras" : Datos.txt(car[0] as Dictionary, "n"), :carreras, null));
        m.addItem(new WatchUi.MenuItem("Forma", "Recuperación, sueño, VO2máx", :forma, null));
        return m;
    }

    function textoSemana() as String {
        var s = Datos.dic(Datos.reloj(), "sem");
        if (s == null) {
            return "";
        }
        return Datos.txt(s, "ak") + " de " + Datos.txt(s, "pk") + " km";
    }

    // ------------------------------------------------------------------ un día (Hoy o un día de la semana)

    function abrirDia(iso as String) as Void {
        var d = Datos.dia(iso);
        var titulo = iso.equals(Fechas.hoy()) ? "HOY" : Fechas.corta(iso).toUpper();
        if (d == null) {
            abrir(titulo, [["Sin plan para este día", 1, Graphics.COLOR_WHITE]]);
            return;
        }
        var b = [[Datos.txt(d, "ti"), 0, Datos.entero(d, "c")]];
        var km = Datos.txt(d, "km");
        var info = "Semana " + Datos.txt(d, "w") + " - " + Datos.txt(d, "fa");
        b.add([km.equals("0") ? info : km + " km - " + info, 2, GRIS]);
        if (d["h"] == true) {
            b.add(["Hecha", 1, VERDE]);
        }
        var pasos = Datos.lista(d, "p");
        for (var i = 0; i < pasos.size(); i++) {
            var p = pasos[i] as Array;
            b.add([p[0], 1, AZUL]);
            b.add([p[1], 2, Graphics.COLOR_WHITE]);
        }
        abrir(titulo, b);
    }

    // ------------------------------------------------------------------ Resumen del entrenador

    function abrirResumen() as Void {
        var r = Datos.dic(Datos.reloj(), "res");
        if (r == null) {
            abrir("RESUMEN", [["Sin Resumen", 1, Graphics.COLOR_WHITE]]);
            return;
        }
        var b = [[Datos.txt(r, "ti"), 0, Datos.entero(r, "c")]];
        var fr = Datos.lista(r, "fr");
        for (var i = 0; i < fr.size(); i++) {
            b.add([fr[i], 2, Graphics.COLOR_WHITE]);
        }
        var kpi = Datos.lista(r, "kpi");
        for (var j = 0; j < kpi.size(); j++) {
            var k = kpi[j] as Array;
            b.add([(k[0] as String) + " " + (k[1] as String), 2, GRIS]);
        }
        puntos(b, "Prioridades", Datos.lista(r, "pr"));
        puntos(b, "A vigilar", Datos.lista(r, "vi"));
        abrir("RESUMEN", b);
    }

    function puntos(b as Array, titulo as String, lista as Array) as Void {
        if (lista.size() == 0) {
            return;
        }
        b.add([titulo, 0, AZUL]);
        for (var i = 0; i < lista.size(); i++) {
            var p = lista[i] as Array;
            b.add([p[0], 1, Graphics.COLOR_WHITE]);
            b.add([p[1], 2, Graphics.COLOR_WHITE]);
        }
    }

    // ------------------------------------------------------------------ Semana

    function menuSemana(s as Number) as WatchUi.Menu2 {
        var sem = Datos.semana(s);
        var dias = Datos.lista(sem, "dias");
        var titulo = "Semana";
        if (dias.size() > 0) {
            titulo = "Semana " + Datos.txt(dias[0] as Dictionary, "w");
        }
        var m = new WatchUi.Menu2({:title => titulo});
        if (s == Datos.semanaDe(Fechas.hoy())) {
            m.addItem(new WatchUi.MenuItem("Esta semana", textoSemana(), :nada, null));
        }
        var hoy = Fechas.hoy();
        for (var i = 0; i < dias.size(); i++) {
            var d = dias[i] as Dictionary;
            var f = Datos.txt(d, "f");
            var km = Datos.txt(d, "km");
            var sub = km.equals("0") ? "" : km + " km";
            if (d["h"] == true) {
                sub += sub.length() > 0 ? " - hecha" : "hecha";
            }
            if (f.equals(hoy)) {
                sub = "HOY " + sub;
            }
            m.addItem(new WatchUi.MenuItem(Fechas.corta(f) + " " + Datos.txt(d, "ti"), sub, f, null));
        }
        if (dias.size() == 0) {
            m.addItem(new WatchUi.MenuItem("Sin plan", "Vuelve a compilar la app", :nada, null));
        }
        if (s + 1 < Datos.numSemanas()) {
            m.addItem(new WatchUi.MenuItem("Semana siguiente", "", s + 1, null));
        }
        return m;
    }

    // ------------------------------------------------------------------ Carreras

    function abrirCarreras() as Void {
        var r = Datos.reloj();
        var b = [];
        var s = Datos.dic(r, "sem");
        if (s != null) {
            b.add(["Semana " + Datos.txt(s, "n") + " - " + Datos.txt(s, "fa"), 1, AZUL]);
            b.add([textoSemana() + " (" + Datos.txt(s, "pct") + " %)", 2, Graphics.COLOR_WHITE]);
        }
        var hoy = Fechas.hoy();
        var car = Datos.lista(r, "car");
        var n = 0;
        for (var i = 0; i < car.size(); i++) {
            var c = car[i] as Dictionary;
            var f = Datos.txt(c, "f");
            var faltan = Fechas.entre(hoy, f);
            if (faltan < 0) {
                continue;
            }
            var cuando = faltan == 0 ? "hoy" : (faltan == 1 ? "mañana" : "faltan " + faltan + " días");
            b.add([Datos.txt(c, "n"), n == 0 ? 0 : 1, n == 0 ? VERDE : Graphics.COLOR_WHITE]);
            var linea = Datos.txt(c, "d") + " - " + Fechas.corta(f) + " - " + cuando;
            if (c["pv"] == true) {
                linea += " (provisional)";
            }
            b.add([linea, 2, GRIS]);
            n++;
        }
        if (n == 0) {
            b.add(["Sin carreras próximas", 1, Graphics.COLOR_WHITE]);
        }
        abrir("CARRERAS", b);
    }

    // ------------------------------------------------------------------ Forma

    function abrirForma() as Void {
        var fo = Datos.dic(Datos.reloj(), "forma");
        var b = [];
        var rec = Datos.dic(fo, "rec");
        if (rec != null) {
            b.add([Datos.txt(rec, "ti"), 0, Datos.entero(rec, "c")]);
            b.add([Datos.txt(rec, "tx"), 2, Graphics.COLOR_WHITE]);
        }
        var p = Datos.dic(fo, "pasos");
        if (p != null) {
            var linea = "Pasos: " + Datos.txt(p, "p") + " de " + Datos.txt(p, "o") + " (" + Datos.txt(p, "pct") + " %)";
            var f = Datos.txt(p, "f");
            if (f.length() == 10 && !f.equals(Fechas.hoy())) {
                linea += " del " + Fechas.corta(f);
            }
            b.add([linea, 1, Graphics.COLOR_WHITE]);
        }
        var sueno = Datos.lista(fo, "sueno");
        if (sueno.size() > 0) {
            b.add(["Sueño", 0, AZUL]);
            for (var i = sueno.size() - 1; i >= 0; i--) {
                var s = sueno[i] as Array;
                b.add([Fechas.corta(s[0] as String) + ": " + (s[1] as String) + " h - " + (s[2] as Number) + " pts", 2, Graphics.COLOR_WHITE]);
            }
        }
        var vo2 = Datos.txt(fo, "vo2");
        if (vo2.length() > 0) {
            b.add(["VO2máx: " + vo2, 1, Graphics.COLOR_WHITE]);
        }
        var pred = Datos.lista(fo, "pred");
        if (pred.size() > 0) {
            b.add(["Predicciones", 0, AZUL]);
            for (var j = 0; j < pred.size(); j++) {
                var x = pred[j] as Array;
                b.add([(x[0] as String) + ": " + (x[1] as String), 2, Graphics.COLOR_WHITE]);
            }
        }
        if (b.size() == 0) {
            b.add(["Sin datos de forma", 1, Graphics.COLOR_WHITE]);
        }
        abrir("FORMA", b);
    }
}

// Menú principal: abre cada pantalla
class MenuDelegate extends WatchUi.Menu2InputDelegate {

    function initialize() {
        Menu2InputDelegate.initialize();
    }

    function onSelect(item as WatchUi.MenuItem) as Void {
        var id = item.getId();
        if (id == :hoy) {
            Pantallas.abrirDia(Fechas.hoy());
        } else if (id == :resumen) {
            Pantallas.abrirResumen();
        } else if (id == :semana) {
            var s = Datos.semanaDe(Fechas.hoy());
            WatchUi.pushView(Pantallas.menuSemana(s < 0 ? 0 : s), new SemanaDelegate(), WatchUi.SLIDE_LEFT);
        } else if (id == :carreras) {
            Pantallas.abrirCarreras();
        } else if (id == :forma) {
            Pantallas.abrirForma();
        }
    }
}

// Menú de una semana: un día abre sus pasos; «Semana siguiente», la siguiente
class SemanaDelegate extends WatchUi.Menu2InputDelegate {

    function initialize() {
        Menu2InputDelegate.initialize();
    }

    function onSelect(item as WatchUi.MenuItem) as Void {
        var id = item.getId();
        if (id instanceof String) {
            Pantallas.abrirDia(id as String);
        } else if (id instanceof Number) {
            WatchUi.pushView(Pantallas.menuSemana(id as Number), new SemanaDelegate(), WatchUi.SLIDE_LEFT);
        }
    }
}
