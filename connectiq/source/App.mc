// App del reloj «Plan» (spec 0059): vista rápida con la sesión de hoy y, al abrirla, el menú con
// Hoy, Resumen, Semana, Carreras y Forma. Todo sale de los JSON que escribe generar_dashboard.py.
import Toybox.Application;
import Toybox.Lang;
import Toybox.WatchUi;

(:glance)
class PlanApp extends Application.AppBase {

    function initialize() {
        AppBase.initialize();
    }

    function getInitialView() {
        return [Pantallas.menuPrincipal(), new MenuDelegate()];
    }

    function getGlanceView() {
        return [new VistaRapida()];
    }
}
