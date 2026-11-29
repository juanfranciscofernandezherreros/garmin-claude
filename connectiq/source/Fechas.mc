// Fechas AAAA-MM-DD (spec 0059). Se usa también en la vista rápida, así que va marcado (:glance).
import Toybox.Lang;
import Toybox.Time;
import Toybox.Time.Gregorian;

(:glance)
module Fechas {

    const DIAS = ["Do", "Lu", "Ma", "Mi", "Ju", "Vi", "Sá"];

    function num(s as String or Null) as Number {
        if (s == null) {
            return 0;
        }
        var n = (s as String).toNumber();
        return n == null ? 0 : n as Number;
    }

    // Hoy, con la fecha local del reloj
    function hoy() as String {
        var i = Gregorian.info(Time.now(), Time.FORMAT_SHORT);
        return (i.year as Number).format("%04d") + "-" + (i.month as Number).format("%02d") + "-" + (i.day as Number).format("%02d");
    }

    function momento(iso as String) as Time.Moment {
        return Gregorian.moment({
            :year => num(iso.substring(0, 4)),
            :month => num(iso.substring(5, 7)),
            :day => num(iso.substring(8, 10)),
            :hour => 0,
            :minute => 0,
            :second => 0
        });
    }

    // Días de a a b (negativo si b es anterior)
    function entre(a as String, b as String) as Number {
        return ((momento(b).value() - momento(a).value()) / 86400).toNumber();
    }

    // «Lu 01/12»
    function corta(iso as String) as String {
        var i = Gregorian.utcInfo(momento(iso), Time.FORMAT_SHORT);
        return (DIAS[(i.day_of_week as Number) - 1] as String) + " " + iso.substring(8, 10) + "/" + iso.substring(5, 7);
    }
}
