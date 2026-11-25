package com.misentrenamientos.nativa.datos

import android.content.Context
import androidx.compose.ui.graphics.Color
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json
import java.time.LocalDate

/** Versión del formato de assets/datos.json que entiende esta app. Debe coincidir con VERSION de ui/exportar_app.js. */
const val VERSION_DATOS = 1

@Serializable
data class Datos(
    val version: Int,
    val generado: String = "",
    val hoy: String = "",
    val agenda: List<Dia> = emptyList(),
    val hechas: Map<String, List<Hecha>> = emptyMap(),
    val semanas: List<Semana> = emptyList(),
    val carreras: List<Carrera> = emptyList(),
    val resumen: Resumen? = null,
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

    fun diasDeSemana(s: Semana): List<String> =
        (0L..6L).map { LocalDate.parse(s.lunes).plusDays(it).toString() }
}

@Serializable
data class Dia(
    val fecha: String,
    val tipo: String,
    val titulo: String,
    val km: Double = 0.0,
    val semana: Int = 0,
    val fase: String = "",
    val color: String = "#94a3b8",
    val icono: String = "",
    val pendiente: Boolean = false,
    val pasos: List<Paso> = emptyList(),
    val comida: Comida? = null,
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
data class Resumen(val titulo: String, val color: String, val frases: List<String> = emptyList(), val kpi: List<Kpi> = emptyList())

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
