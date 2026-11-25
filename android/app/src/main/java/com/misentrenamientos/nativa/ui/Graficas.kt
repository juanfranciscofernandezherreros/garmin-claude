package com.misentrenamientos.nativa.ui

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.drawText
import androidx.compose.ui.text.rememberTextMeasurer
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

/** Una serie de la gráfica de líneas: valores (null = sin dato), color, nombre y formato del valor. */
data class Serie(val valores: List<Double?>, val color: Color, val nombre: String, val fmt: (Double) -> String)

/**
 * Gráfica de líneas nativa, equivalente a line() del dashboard: varias series sobre el mismo eje x,
 * opción de invertir el eje y (ritmo: más arriba = más rápido) y de marcar los puntos.
 * Al tocar, enseña debajo los valores del punto más cercano.
 */
@Composable
fun Lineas(x: List<Double>, series: List<Serie>, xfmt: (Double) -> String, alto: Int = 150, invertir: Boolean = false, puntos: Boolean = false) {
    if (x.isEmpty()) return
    var tocado by remember { mutableStateOf<Int?>(null) }
    val medidor = rememberTextMeasurer()
    val texto = MaterialTheme.colorScheme.onSurfaceVariant
    val linea = MaterialTheme.colorScheme.outline
    val todos = series.flatMap { it.valores }.filterNotNull()
    if (todos.isEmpty()) return
    val (lo, hi) = todos.min() to todos.max()
    val margen = ((hi - lo).takeIf { it > 0 } ?: 1.0) * 0.08
    val ymin = lo - margen; val ymax = hi + margen
    val xmin = x.min(); val xmax = x.max().let { if (it == xmin) xmin + 1 else it }
    Column {
        Canvas(
            Modifier.fillMaxWidth().height(alto.dp).pointerInput(x) {
                detectTapGestures { p ->
                    val v = xmin + (p.x / size.width) * (xmax - xmin)
                    tocado = x.indices.minByOrNull { Math.abs(x[it] - v) }
                }
            },
        ) {
            val estilo = TextStyle(fontSize = 10.sp, color = texto)
            val eje = 16.dp.toPx()
            val zona = size.height - eje
            fun px(i: Int) = ((x[i] - xmin) / (xmax - xmin) * size.width).toFloat()
            fun py(v: Double): Float {
                val r = ((v - ymin) / (ymax - ymin)).toFloat()
                return if (invertir) r * zona else zona - r * zona
            }
            drawLine(linea, Offset(0f, zona), Offset(size.width, zona), strokeWidth = 1f)
            series.forEach { s ->
                var prev: Offset? = null
                s.valores.forEachIndexed { i, v ->
                    if (v == null) { prev = null; return@forEachIndexed }
                    val o = Offset(px(i), py(v))
                    prev?.let { drawLine(s.color, it, o, strokeWidth = 2.dp.toPx()) }
                    if (puntos || x.size == 1) drawCircle(s.color, 3.dp.toPx(), o)
                    prev = o
                }
            }
            tocado?.let { i -> drawLine(linea, Offset(px(i), 0f), Offset(px(i), zona), strokeWidth = 1.5f) }
            // Extremos del eje y: valor máximo y mínimo con el formato de la primera serie
            val f = series.first().fmt
            val arriba = medidor.measure(f(if (invertir) lo else hi), estilo)
            drawText(arriba, topLeft = Offset(0f, 0f))
            val abajo = medidor.measure(f(if (invertir) hi else lo), estilo)
            drawText(abajo, topLeft = Offset(0f, zona - abajo.size.height))
            // Eje x: primera, central y última fecha
            listOf(0, x.lastIndex / 2, x.lastIndex).distinct().forEach { i ->
                val t = medidor.measure(xfmt(x[i]), estilo)
                val xx = (px(i) - t.size.width / 2).coerceIn(0f, size.width - t.size.width)
                drawText(t, topLeft = Offset(xx, size.height - t.size.height))
            }
        }
        val i = tocado
        Text(
            if (i == null) "Toca la gráfica para ver el valor"
            else xfmt(x[i]) + " · " + series.joinToString(" · ") { s -> s.nombre + " " + (s.valores.getOrNull(i)?.let(s.fmt) ?: "–") },
            style = MaterialTheme.typography.bodySmall, color = texto,
        )
    }
}

/** Una barra: etiqueta del eje, valor, color y texto al tocarla (como el tooltip de bars() del dashboard). */
data class Barra(val eje: String, val valor: Double, val color: Color, val detalle: String)

/**
 * Gráfica de barras nativa, equivalente a bars() del dashboard: barras con el valor encima,
 * etiquetas del eje cada `paso` barras y el detalle de la barra tocada debajo.
 */
@Composable
fun Barras(barras: List<Barra>, fmt: (Double) -> String, alto: Int = 170, paso: Int = 1) {
    if (barras.isEmpty()) return
    var tocada by remember { mutableStateOf<Int?>(null) }
    val medidor = rememberTextMeasurer()
    val texto = MaterialTheme.colorScheme.onSurfaceVariant
    val linea = MaterialTheme.colorScheme.outline
    val max = (barras.maxOf { it.valor }).takeIf { it > 0 } ?: 1.0
    Column {
        Canvas(
            Modifier.fillMaxWidth().height(alto.dp).pointerInput(barras) {
                detectTapGestures { p -> tocada = (p.x / (size.width / barras.size)).toInt().coerceIn(0, barras.lastIndex) }
            },
        ) {
            val estilo = TextStyle(fontSize = 10.sp, color = texto)
            val ejeAlto = 16.dp.toPx()
            val valorAlto = 14.dp.toPx()
            val zona = size.height - ejeAlto - valorAlto
            val ancho = size.width / barras.size
            val hueco = ancho * 0.22f
            drawLine(linea, Offset(0f, valorAlto + zona), Offset(size.width, valorAlto + zona), strokeWidth = 1f)
            barras.forEachIndexed { i, b ->
                val h = (b.valor / max * zona).toFloat()
                val x = i * ancho + hueco / 2
                val y = valorAlto + zona - h
                drawRoundRect(
                    if (tocada == null || tocada == i) b.color else b.color.copy(alpha = 0.45f),
                    topLeft = Offset(x, y), size = Size(ancho - hueco, h), cornerRadius = CornerRadius(4f, 4f),
                )
                if (b.valor > 0) {
                    val t = medidor.measure(fmt(b.valor), estilo)
                    drawText(t, topLeft = Offset(i * ancho + (ancho - t.size.width) / 2, (y - t.size.height).coerceAtLeast(0f)))
                }
                if (i % paso == 0) {
                    val t = medidor.measure(b.eje, estilo)
                    drawText(t, topLeft = Offset(i * ancho + (ancho - t.size.width) / 2, size.height - t.size.height))
                }
            }
        }
        val i = tocada
        Text(if (i != null) barras[i].detalle else "Toca una barra para ver el detalle",
            style = MaterialTheme.typography.bodySmall, color = texto)
    }
}
