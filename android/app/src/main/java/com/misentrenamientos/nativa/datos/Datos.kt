package com.misentrenamientos.nativa.datos

import android.content.Context
import androidx.compose.ui.graphics.Color
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json
import java.time.LocalDate

/** Versión del formato de assets/datos.json que entiende esta app. Debe coincidir con VERSION de ui/exportar_app.js. */
const val VERSION_DATOS = 16

@Serializable
data class Datos(
    val version: Int,
    val generado: String = "",
    val hoy: String = "",
    val agenda: List<Dia> = emptyList(),
    val hechas: Map<String, List<Hecha>> = emptyMap(),
    val salud: Salud? = null,
    val forma: Forma? = null,
    val actividad: Actividad? = null,
    val agendaDias: AgendaDias? = null,
    val planPestana: PlanPestana? = null,
    val nutricion: Nutricion? = null,
    val comidaHoy: ComidaHoy? = null,
    val calendarioComidas: CalendarioComidas? = null,
    val semanas: List<Semana> = emptyList(),
    val carreras: List<Carrera> = emptyList(),
    val resumen: Resumen? = null,
    /** Km de carrera previstos y hechos de cada semana, por su lunes: los calcula el backend (spec 0089). */
    val kmSemanas: Map<String, KmSemana> = emptyMap(),
) {
    private val porFecha by lazy { agenda.associateBy { it.fecha } }
    fun dia(fecha: String): Dia? = porFecha[fecha]
    fun hechasDe(fecha: String): List<Hecha> = hechas[fecha].orEmpty()
    fun semana(n: Int): Semana? = semanas.firstOrNull { it.n == n }

    /** Fecha de referencia: el día de hoy del móvil (la app se abre días después de generarla). */
    val hoyLocal: String get() = LocalDate.now().toString()

    fun proximaCarrera(desde: String = hoyLocal): Carrera? =
        carreras.filter { it.fecha >= desde }.minByOrNull { it.fecha }

    fun semanaDe(fecha: String): Semana? =
        semanas.filter { it.lunes <= fecha }.maxByOrNull { it.lunes }
            ?.takeIf { LocalDate.parse(it.lunes).plusDays(6).toString() >= fecha }
}

@Serializable
data class KmSemana(val plan: Double = 0.0, val hecho: Double = 0.0)

@Serializable
data class Dia(
    val fecha: String,
    val tipo: String,
    val titulo: String,
    val km: Double = 0.0,
    val semana: Int = 0,
    val fase: String = "",
    /** Qué día enseña la tarjeta Hoy cuando hoy es este: él mismo o el siguiente. */
    val tarjeta: String = "",
    val color: String = "#94a3b8",
    val icono: String = "",
    val pendiente: Boolean = false,
    val macro: String = "",
    val etiqueta: String = "",
    val kmAKm: Boolean = false,
    val pasos: List<Paso> = emptyList(),
    val comida: Comida? = null,
    /** El entrenamiento de ese día ya está registrado (sesionHecha() de ui/plan.js, spec 0043). */
    val hecho: Boolean = false,
    /** Entrenamiento con el club: lila en el calendario (esClub() de ui/plan.js, spec 0062). */
    val club: Boolean = false,
) {
    val colorUi: Color get() = colorDe(color)
    val descanso: Boolean get() = tipo == "rest"
}

@Serializable
data class Paso(val titulo: String, val texto: String)

@Serializable
data class Comida(val nombre: String, val color: String, val kcal: String, val hc: String, val motivo: String = "")

@Serializable
data class Hecha(
    val id: Long = 0,
    val texto: String = "",
    val tipo: String,
    val nombre: String = "",
    val km: Double = 0.0,
    val duracion_s: Int = 0,
    val fc: Double? = null,
    val hora: String = "",
)

@Serializable
data class Semana(
    val n: Int,
    val lunes: String,
    val fase: String,
    val km: Double = 0.0,
    val larga: Double = 0.0,
    val clave: String = "",
    val cuestas: String = "",
    val carrera: String = "",
)

@Serializable
data class Carrera(val fecha: String, val nombre: String, val distancia: String, val provisional: Boolean = false)

@Serializable
data class Kpi(val valor: String, val texto: String)

@Serializable
data class Resumen(
    val fecha: String = "", val titulo: String, val color: String,
    val frases: List<String> = emptyList(), val kpi: List<Kpi> = emptyList(),
    val prioridades: List<Punto> = emptyList(), val bien: List<Punto> = emptyList(),
    val vigilar: List<Punto> = emptyList(), val notas: List<Punto> = emptyList(),
    val volumen: List<BarraVol> = emptyList(),
)

/** Un punto de la lista del entrenador: [emoji, título, texto] de resumen.py. */
@Serializable
data class Punto(val icono: String, val titulo: String, val texto: String)

/** Barra del volumen semanal (volBarras() de ui/resumen.js). tipo: real, plan o curso. */
@Serializable
data class BarraVol(val lunes: String, val real: Double? = null, val plan: Double? = null, val valor: Double = 0.0, val tipo: String)

// ---- Salud de Hoy (spec 0034): lo calcula ui/salud.js, igual que en el dashboard; aquí solo se pinta

@Serializable
data class Salud(val recuperacion: Recuperacion? = null, val pasos: Pasos? = null, val sincronizacion: Sincronizacion? = null)

@Serializable
data class Sincronizacion(val texto: String, val aviso: String? = null)

@Serializable
data class Dif(val d: Double, val bueno: Boolean)

@Serializable
data class Recuperacion(
    val nivel: Int, val estado: String, val titulo: String, val texto: String,
    val motivos: List<String> = emptyList(), val faltan: String? = null,
    val sueno: Sueno? = null, val vfc: Vfc? = null, val pulso: Pulso? = null, val bb: Bb,
)

@Serializable
data class Sueno(val fecha: String, val fresca: Boolean, val h: Double, val pts: Double? = null,
                 val profundo_h: Double? = null, val rem_h: Double? = null, val dif: Dif? = null)

@Serializable
data class Vfc(val fecha: String, val fresca: Boolean, val ms: Double, val estado: String,
               val baja: Double? = null, val alta: Double? = null, val media7: Double? = null)

@Serializable
data class Pulso(val fresca: Boolean = false, val fecha: String = "", val ppm: Double, val media7: Double? = null, val dif: Dif? = null)

@Serializable
data class Bb(val fresca: Boolean = false, val fecha: String? = null, val valor: Double? = null, val despertar: Boolean = false, val min: Double? = null, val estresAyer: Double? = null)

@Serializable
data class Pasos(val fecha: String, val textoKcal: String, val enCurso: String? = null, val pasos: Double, val objetivo: Double, val kcal: Double, val kcal_activas: Double,
                 val pct: Double, val pasos7: Double, val kcal7: Double, val diasObjetivo: Int, val dias: Int)

// ---- Forma (spec 0034): lo calcula ui/forma.js, igual que en el dashboard

// ---- Zapatillas, estado y equilibrio de Garmin (spec 0055): ui/forma.js

@Serializable
data class Zapatillas(val fecha: String, val pares: List<ParZapatillas> = emptyList())

@Serializable
data class ParZapatillas(val nombre: String, val km: Double, val actividades: Int? = null, val limite_km: Double? = null,
                         val pct: Double? = null, val estado: String = "neutral", val aviso: String? = null)

@Serializable
data class EstadoEntreno(val fecha: String, val titulo: String, val filas: List<List<String>> = emptyList())

@Serializable
data class EquilibrioCarga(val fecha: String, val titulo: String? = null, val filas: List<FilaCarga> = emptyList())

@Serializable
data class FilaCarga(val nombre: String, val valor: Double? = null, val min: Double? = null, val max: Double? = null,
                     val pct: Double = 0.0, val desde: Double = 0.0, val ancho: Double = 0.0,
                     val situacion: String? = null, val estado: String = "neutral")

@Serializable
data class Forma(
    val zapatillas: Zapatillas? = null, val estado: EstadoEntreno? = null, val equilibrio: EquilibrioCarga? = null,
    val umbral: Umbral? = null, val vo2: Vo2? = null, val pred: Pred? = null, val series: SeriesCarrera? = null,
    val marcas: List<Marca> = emptyList(), val records: Records = Records(),
    val salud30: List<Salud30> = emptyList(), val pasos30: List<Pasos30> = emptyList(),
)

@Serializable
data class Umbral(val fecha: String, val mediciones: Int, val peso: Double? = null, val kpis: List<KpiUmbral> = emptyList())

@Serializable
data class KpiUmbral(
    val nombre: String, val clave: String, val color: String, val i: Int, val ultimo: LtPunto,
    val anterior: Cambio? = null, val inicio: Cambio? = null, val mejor: String? = null, val serie: List<PuntoY> = emptyList(),
)

@Serializable
data class LtPunto(val fecha: String, val velocidad: Double? = null, val fc: Double? = null, val potencia: Double? = null)

@Serializable
data class Cambio(val v: Double, val fecha: String)

@Serializable
data class PuntoY(val fecha: String, val y: Double)

@Serializable
data class Vo2(val valor: Double, val fecha: String, val tresMeses: CambioD, val unAnyo: CambioD, val serie: List<Vo2Punto> = emptyList())

@Serializable
data class CambioD(val d: Double, val fecha: String)

@Serializable
data class Vo2Punto(val fecha: String, val valor: Double)

@Serializable
data class Pred(val fecha: String, val nota: String = "", val filas: List<FilaPred> = emptyList(), val serie: List<PredPunto> = emptyList())

@Serializable
data class FilaPred(val nombre: String, val clave: String, val metros: Double, val t: Double? = null,
                    val tresMeses: Double? = null, val unAnyo: Double? = null)

@Serializable
data class PredPunto(val fecha: String, val media: Double? = null)

@Serializable
data class SeriesCarrera(
    val inicio: List<String> = emptyList(), val ritmo: List<Double?> = emptyList(), val ritmoMedia: List<Double?> = emptyList(),
    val fc: List<Double?> = emptyList(), val ef: List<Double?> = emptyList(), val efMedia: List<Double?> = emptyList(),
)

@Serializable
data class Marca(val nombre: String, val metros: Double, val top: List<MarcaTop> = emptyList())

@Serializable
data class MarcaTop(val t: Double, val aprox: Boolean = false, val id: Long, val fecha: String, val nombre: String = "", val km: Double = 0.0)

@Serializable
data class Records(val larga: Record? = null, val ritmo: Record? = null, val desnivel: Record? = null,
                   val calorias: Record? = null, val vo2: Record? = null)

@Serializable
data class Record(val id: Long, val fecha: String, val nombre: String = "", val km: Double = 0.0, val valor: Double)

@Serializable
data class Salud30(val fecha: String, val sueno_h: Double? = null, val sueno_pts: Double? = null, val nivel: String = "neutral",
                   val vfc: Double? = null, val fc_reposo: Double? = null)

@Serializable
data class Pasos30(val fecha: String, val pasos: Double, val objetivo: Double, val kcal: Double, val kcal_activas: Double, val pct: Double? = null)

// ---- Actividad (spec 0034): cada periodo y tipo lo calcula ui/actividad.js, igual que en el dashboard

@Serializable
data class Actividad(
    val tipos: Map<String, TipoInfo> = emptyMap(), val periodos: List<Periodo> = emptyList(),
    val lista: List<ActLista> = emptyList(), val detalle: Map<String, Detalle> = emptyMap(),
) {
    private val porId by lazy { lista.associateBy { it.id } }
    fun act(id: Long): ActLista? = porId[id]
    /** Nombre, icono y color de un tipo (ti() del dashboard, con su mismo valor por defecto). */
    fun tipo(t: String): TipoInfo = tipos[t] ?: TipoInfo(t.replace('_', ' '), "⏱️", "#64748b")
}

@Serializable
data class TipoInfo(val nombre: String, val icono: String, val color: String)

@Serializable
data class Periodo(val dias: Int, val total: Int, val tipos: List<TipoN> = emptyList(), val combos: Map<String, Combo> = emptyMap())

@Serializable
data class TipoN(val tipo: String, val n: Int)

@Serializable
data class Combo(
    val totales: Totales, val orden: Map<String, List<Long>> = emptyMap(), val semanas: Map<String, List<SemVal>> = emptyMap(),
    val porTipo: List<PorTipo> = emptyList(), val calendario: Calendario,
)

@Serializable
data class Totales(val n: Int, val dias: Int, val km: Double, val horas: Double, val kcal: Double,
                   val rk: Double, val rt: Double, val carreras: Int)

@Serializable
data class SemVal(val lunes: String, val valor: Double)

@Serializable
data class PorTipo(val tipo: String, val seg: Double, val pct: Double)

@Serializable
data class Calendario(val desde: String, val hasta: String, val dias: List<CalDia> = emptyList())

@Serializable
data class CalDia(val fecha: String, val min: Double, val opacidad: Double)

@Serializable
data class ActLista(
    val id: Long, val tipo: String, val nombre: String = "", val inicio: String, val lugar: String = "",
    val distancia: Double = 0.0, val duracion: Double = 0.0, val kcal: Double = 0.0, val velocidad: Double = 0.0,
    val fc: Double? = null, val carrera: Boolean = false,
)

/** Detalle de una actividad: datos de cabecera (kpisActividad()), tiempo, zonas [z, s, ppm], series, vueltas y series de gimnasio. */
@Serializable
data class Detalle(
    val kpis: List<KpiAct> = emptyList(), val wx: List<Double>? = null, val zonas: List<List<Double>> = emptyList(),
    val zonasPct: List<Double?> = emptyList(),
    val s: SerieDet? = null, val vueltas: List<List<Double?>> = emptyList(), val series: List<List<kotlinx.serialization.json.JsonElement?>> = emptyList(),
)

@Serializable
data class KpiAct(val clave: String, val v: Double? = null, val v2: Double? = null)

@Serializable
data class SerieDet(
    val t: List<Double> = emptyList(), val hr: List<Double?>? = null, val sp: List<Double?>? = null,
    val el: List<Double?>? = null, val cad: List<Double?>? = null, val pw: List<Double?>? = null,
)

// ---- Agenda (spec 0034): cada día con su valoración y sus textos, calculados con ui/agenda.js

@Serializable
data class AgendaDias(
    val hoy: String = "", val dias: List<DiaAgenda> = emptyList(),
    val semanas: Map<String, SemanaAgenda> = emptyMap(), val futuros: List<Futuro> = emptyList(),
)

@Serializable
data class DiaAgenda(
    val fecha: String, val semana: String, val dl: String, val esHoy: Boolean = false,
    val plan: PlanDia? = null, val v: String, val c: String, val txt: String = "",
    val acts: List<ActAgenda> = emptyList(), val salud: List<List<String>> = emptyList(),
)

@Serializable
data class PlanDia(val icono: String, val label: String, val km: Double = 0.0)

@Serializable
data class ActAgenda(val id: Long, val texto: String)

@Serializable
data class SemanaAgenda(val titulo: String, val km: String)

@Serializable
data class Futuro(val fecha: String, val dl: String, val icono: String, val label: String, val km: Double = 0.0)

// ---- Plan (spec 0034): lo calcula ui/plan.js

@Serializable
data class PlanPestana(
    val objetivo: String = "", val semanaTipo: String = "", val mesDesde: String = "", val mesHasta: String = "", val fases: List<FasePlan> = emptyList(), val coloresFase: Map<String, String> = emptyMap(),
    val semanaActual: SemanaActual? = null, val media: MediaPlan? = null, val proximas: List<Proxima> = emptyList(),
    val cumplimiento: List<FilaCumplimiento> = emptyList(), val ritmos: List<Ritmo> = emptyList(), val ritmosNota: String = "",
    val claves: List<Clave> = emptyList(), val kmDia: Map<String, Double> = emptyMap(), val zaraKm: List<ZaraKm> = emptyList(),
)

@Serializable
data class FasePlan(val fechas: String, val nombre: String, val texto: String)

@Serializable
data class SemanaActual(val n: Int, val fase: String, val km: Double, val bloque: String = "", val dias: List<DiaSemanaActual> = emptyList())

@Serializable
data class DiaSemanaActual(val d: String, val label: String, val km: Double = 0.0)

@Serializable
data class MediaPlan(val fecha: String, val dias: Int)

@Serializable
data class Proxima(val nombre: String, val distancia: String, val provisional: Boolean = false, val fecha: String, val dias: Int)

/** Fila de «Cumplimiento del plan» (cumplimientoDatos()). q: sesión clave corrida; l: larga; rc: carrera. */
@Serializable
data class FilaCumplimiento(
    val n: Int, val lunes: String, val fase: String, val live: Boolean = false, val ak: Double, val pk: Double, val pct: Int,
    val col: String, val q: Boolean? = null, val l: Larga? = null, val rc: CarreraHecha? = null, val plan: Int = 0, val done: Int = 0,
)

@Serializable
data class Larga(val estado: String, val mx: Double, val km: Double)

@Serializable
data class CarreraHecha(val ok: Boolean, val dur: Double = 0.0)

@Serializable
data class Ritmo(val nombre: String, val ritmo: String)

@Serializable
data class Clave(val titulo: String, val texto: String)

@Serializable
data class ZaraKm(val ritmo: String, val acumulado: String, val tramo: String)

// ---- Nutrición (spec 0034): nutricionVista() de ui/nutricion.js, con los textos ya formateados

@Serializable
data class Nutricion(
    val gasto: List<List<String>> = emptyList(), val escenarios: List<List<String>> = emptyList(), val notaGasto: String = "", val meta: String = "",
    val kpis: List<List<String>> = emptyList(),
    val tipos: List<NutTipo> = emptyList(), val notaTipos: String = "", val peso: List<PesoPunto> = emptyList(), val sinPeso: String = "",
    val menus: List<Menu> = emptyList(), val reglas: List<List<String>> = emptyList(),
)

/** Calendario de comidas (calendarioNutricion() de ui/nutricion.js, spec 0054). Una celda nula es de otro mes. */
@Serializable
data class CalendarioComidas(
    val meses: List<MesComidas> = emptyList(), val dias: Map<String, DiaComida> = emptyMap(), val inicial: String = "",
    val leyenda: List<List<String>> = emptyList(),
)

@Serializable
data class MesComidas(val mes: String, val titulo: String, val semanas: List<List<CeldaComida?>> = emptyList())

@Serializable
data class CeldaComida(val fecha: String, val dia: Int, val col: String? = null, val tipo: String? = null, val etiqueta: String = "")

@Serializable
data class DiaComida(val titulo: String, val sesion: String = "", val comida: ComidaHoy)

@Serializable
data class NutTipo(val col: String, val nombre: String, val cuando: String, val con: String, val sin: String, val hc: String)

@Serializable
data class PesoPunto(val fecha: String, val kg: Double)

/** Tarjeta «Qué comer hoy» de Hoy (comidaDeHoy() de ui/nutricion.js, spec 0053). */
@Serializable
data class ComidaHoy(
    val tipo: String, val col: String, val kp: List<List<String>> = emptyList(), val menu: List<List<String>> = emptyList(),
    val sinDeficit: String? = null, val aviso: String = "",
)

@Serializable
data class Menu(val titulo: String, val items: List<List<String>> = emptyList())

/** Resultado de leer assets/datos.json: los datos, o el motivo por el que no se pueden usar. */
sealed interface Carga {
    data class Bien(val datos: Datos) : Carga
    data class Mal(val motivo: String) : Carga
}

private val json = Json { ignoreUnknownKeys = true }

fun cargarDatos(context: Context): Carga = try {
    val texto = context.assets.open("datos.json").bufferedReader(Charsets.UTF_8).use { it.readText() }
    val d = json.decodeFromString(Datos.serializer(), texto)
    if (d.version != VERSION_DATOS)
        Carga.Mal("Los datos son de otra versión (${d.version}; la app espera $VERSION_DATOS). Vuelve a compilar la app.")
    else Carga.Bien(d)
} catch (e: java.io.FileNotFoundException) {
    Carga.Mal("Esta app se ha compilado sin datos. Genera el dashboard y vuelve a compilarla.")
} catch (e: Exception) {
    Carga.Mal("No se pueden leer los datos: ${e.message}")
}

fun colorDe(hex: String): Color = try {
    Color(android.graphics.Color.parseColor(hex))
} catch (e: IllegalArgumentException) {
    Color(0xFF94A3B8)
}
