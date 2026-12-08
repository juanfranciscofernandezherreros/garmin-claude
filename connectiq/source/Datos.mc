// Lectura de los datos del reloj (spec 0059). Los JSON los escribe datos_reloj() de generar_dashboard.py:
// reloj.json (Resumen, semana, carreras y forma) y sem0…sem4.json (días con sus pasos), uno por semana
// para cargar solo el que hace falta. El reloj no calcula nada del plan: solo busca y pinta.
import Toybox.Lang;
import Toybox.WatchUi;

module Datos {

    var _reloj as Dictionary or Null = null;

    function reloj() as Dictionary {
        if (_reloj == null) {
            _reloj = WatchUi.loadResource(Rez.JsonData.Reloj) as Dictionary;
        }
        return _reloj as Dictionary;
    }

    function txt(d as Dictionary or Null, k as String) as String {
        if (d == null) {
            return "";
        }
        var v = (d as Dictionary)[k];
        return v == null ? "" : v.toString();
    }

    function lista(d as Dictionary or Null, k as String) as Array {
        if (d == null) {
            return [];
        }
        var v = (d as Dictionary)[k];
        return v == null ? [] : v as Array;
    }

    function dic(d as Dictionary or Null, k as String) as Dictionary or Null {
        if (d == null) {
            return null;
        }
        return (d as Dictionary)[k] as Dictionary or Null;
    }

    function entero(d as Dictionary or Null, k as String) as Number {
        if (d == null) {
            return 0;
        }
        var v = (d as Dictionary)[k];
        return v == null ? 0 : v as Number;
    }

    // Semana s (0 = la de la fecha en que se generaron los datos), o null si no está
    function semana(s as Number) as Dictionary or Null {
        var ids = [Rez.JsonData.Sem0, Rez.JsonData.Sem1, Rez.JsonData.Sem2, Rez.JsonData.Sem3, Rez.JsonData.Sem4];
        if (s < 0 || s >= ids.size()) {
            return null;
        }
        return WatchUi.loadResource(ids[s]) as Dictionary;
    }

    function numSemanas() as Number {
        return 5;
    }

    // Índice de la semana que contiene la fecha
    function semanaDe(iso as String) as Number {
        var d = Fechas.entre(txt(reloj(), "l"), iso);
        return d < 0 ? -1 : d / 7;
    }

    function dia(iso as String) as Dictionary or Null {
        var dias = lista(semana(semanaDe(iso)), "dias");
        for (var i = 0; i < dias.size(); i++) {
            var d = dias[i] as Dictionary;
            if (txt(d, "f").equals(iso)) {
                return d;
            }
        }
        return null;
    }
}
