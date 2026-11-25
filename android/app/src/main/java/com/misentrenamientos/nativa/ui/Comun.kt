package com.misentrenamientos.nativa.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.IntrinsicSize
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.misentrenamientos.nativa.datos.Dia
import com.misentrenamientos.nativa.datos.Hecha
import java.time.LocalDate
import java.time.LocalDateTime
import java.time.format.DateTimeFormatter
import java.time.temporal.ChronoUnit
import java.util.Locale

val ES: Locale = Locale.forLanguageTag("es-ES")

/** Número con coma decimal, como el dashboard (fN). Sin decimales si es entero. */
fun num(v: Double, dec: Int = 1): String =
    if (v == Math.floor(v)) v.toLong().toString() else String.format(ES, "%.${dec}f", v)

fun fechaLarga(f: String): String =
    LocalDate.parse(f).format(DateTimeFormatter.ofPattern("EEEE d 'de' MMMM", ES)).replaceFirstChar { it.uppercase(ES) }

fun fechaCorta(f: String): String = LocalDate.parse(f).format(DateTimeFormatter.ofPattern("d MMM yy", ES))

fun diaSemana(f: String): String = LocalDate.parse(f).format(DateTimeFormatter.ofPattern("EEE d", ES))

fun diasHasta(desde: String, hasta: String): Long = ChronoUnit.DAYS.between(LocalDate.parse(desde), LocalDate.parse(hasta))

fun generadoTexto(g: String): String = try {
    LocalDateTime.parse(g).format(DateTimeFormatter.ofPattern("d/MM/yyyy HH:mm", ES))
} catch (e: Exception) { g }

fun duracion(s: Int): String {
    val h = s / 3600; val m = (s % 3600) / 60; val ss = s % 60
    return if (h > 0) "%d:%02d:%02d".format(h, m, ss) else "%d:%02d".format(m, ss)
}

private val TIPOS = mapOf(
    "running" to ("Carrera" to "🏃"), "treadmill_running" to ("Cinta" to "🏃"),
    "strength_training" to ("Fuerza" to "🏋️"), "pilates" to ("Pilates" to "🧘"), "yoga" to ("Yoga" to "🧘"),
    "cycling" to ("Ciclismo" to "🚴"), "indoor_cycling" to ("Spinning" to "🚴"), "paddelball" to ("Pádel" to "🎾"),
    "walking" to ("Caminata" to "🚶"), "hiking" to ("Senderismo" to "🥾"),
)
/** Nombre e icono de un tipo de actividad de Garmin (mismo mapa T del dashboard). */
fun tipoActividad(t: String): Pair<String, String> = TIPOS[t] ?: (t.replace('_', ' ').replaceFirstChar { it.uppercase(ES) } to "🏅")
fun esCarrera(t: String) = t == "running" || t == "treadmill_running"

@Composable
fun Tarjeta(modifier: Modifier = Modifier, borde: Color? = null, contenido: @Composable ColumnScope.() -> Unit) {
    Surface(
        modifier = modifier.fillMaxWidth(),
        shape = RoundedCornerShape(14.dp),
        color = MaterialTheme.colorScheme.surface,
        border = androidx.compose.foundation.BorderStroke(1.dp, MaterialTheme.colorScheme.outline),
    ) {
        // Franja de color a la izquierda, como border-left en el dashboard. Se dibuja detrás de la columna:
        // medir la fila con IntrinsicSize deja huecos con textos de varias líneas.
        Column(
            Modifier
                .drawBehind { if (borde != null) drawRect(borde, size = Size(4.dp.toPx(), size.height)) }
                .padding(start = if (borde != null) 20.dp else 16.dp, top = 16.dp, end = 16.dp, bottom = 16.dp),
            verticalArrangement = Arrangement.spacedBy(8.dp), content = contenido,
        )
    }
}

@Composable
fun Etiqueta(texto: String, color: Color = MaterialTheme.colorScheme.onSurfaceVariant) {
    Text(texto.uppercase(ES), color = color, fontSize = 11.sp, fontWeight = FontWeight.SemiBold, letterSpacing = 0.6.sp)
}

@Composable
fun Secundario(texto: String, modifier: Modifier = Modifier) {
    Text(texto, modifier = modifier, color = MaterialTheme.colorScheme.onSurfaceVariant, style = MaterialTheme.typography.bodyMedium)
}

@Composable
fun IconoDia(d: Dia, tam: Int = 44) {
    Box(
        Modifier.size(tam.dp).clip(RoundedCornerShape(12.dp)).background(d.colorUi.copy(alpha = 0.16f)),
        contentAlignment = Alignment.Center,
    ) { Text(d.icono.ifEmpty { "😴" }, fontSize = (tam * 0.45).sp) }
}

@Composable
fun Punto(color: Color, tam: Int = 10) {
    Box(Modifier.size(tam.dp).clip(CircleShape).background(color))
}

@Composable
fun FilaHecha(h: Hecha) {
    val (nombre, ic) = tipoActividad(h.tipo)
    val partes = buildList {
        if (h.km > 0) add("${num(h.km, 2)} km")
        add(duracion(h.duracion_s))
        h.fc?.let { add("${it.toInt()} ppm") }
    }
    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
        Text(ic, fontSize = 18.sp)
        Column {
            Text(h.nombre.ifEmpty { nombre }, style = MaterialTheme.typography.bodyLarge, fontWeight = FontWeight.Medium)
            Secundario((listOf(h.hora).filter { it.isNotEmpty() } + partes).joinToString(" · "))
        }
    }
}

@Composable
fun Chip(texto: String, color: Color) {
    Text(
        texto, color = color, fontSize = 12.sp, fontWeight = FontWeight.SemiBold,
        modifier = Modifier.clip(RoundedCornerShape(50)).background(color.copy(alpha = 0.14f))
            .border(1.dp, color.copy(alpha = 0.3f), RoundedCornerShape(50)).padding(horizontal = 10.dp, vertical = 3.dp),
    )
}
