package com.misentrenamientos.nativa.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.TopAppBarDefaults
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.misentrenamientos.nativa.datos.Actividad
import com.misentrenamientos.nativa.datos.ActLista
import com.misentrenamientos.nativa.datos.KpiAct
import com.misentrenamientos.nativa.datos.colorDe
import kotlinx.serialization.json.contentOrNull
import kotlinx.serialization.json.doubleOrNull
import kotlinx.serialization.json.jsonPrimitive

// Colores de las zonas de FC (los mismos que openAct() del dashboard)
private val ZONAS = listOf(0xFF94A3B8, 0xFF3B82F6, 0xFF22C55E, 0xFFF59E0B, 0xFFEF4444).map { Color(it) }

/** Detalle de una actividad: lo mismo que openAct() del dashboard (spec 0034). */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun FichaActividad(a: Actividad, r: ActLista, onVolver: () -> Unit) {
    val t = a.tipo(r.tipo)
    val d = a.detalle[r.id.toString()]
    Scaffold(
        containerColor = MaterialTheme.colorScheme.background,
        topBar = {
            TopAppBar(title = { Text(r.nombre.ifEmpty { t.nombre }, maxLines = 1) },
                navigationIcon = { IconButton(onClick = onVolver) { Icon(Icons.AutoMirrored.Filled.ArrowBack, "Volver") } },
                colors = TopAppBarDefaults.topAppBarColors(containerColor = MaterialTheme.colorScheme.background))
        },
    ) { relleno ->
        LazyColumn(Modifier.fillMaxSize().padding(relleno), contentPadding = PaddingValues(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
            item {
                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                    Box(Modifier.size(48.dp).clip(RoundedCornerShape(12.dp)).background(colorDe(t.color).copy(alpha = 0.16f)), contentAlignment = Alignment.Center) {
                        Text(t.icono, fontSize = 22.sp)
                    }
                    Column {
                        Text(r.nombre.ifEmpty { t.nombre }, style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold)
                        Secundario("${fechaCorta(r.inicio.take(10))} · ${r.inicio.substring(11, 16)} · ${t.nombre}" +
                            (if (r.lugar.isNotEmpty()) " · ${r.lugar}" else "") +
                            (d?.wx?.let { w -> " · ${fR(w[0])}°C, ${fR(w[1])}% hum., viento ${fR(w[2])}" } ?: ""))
                    }
                }
            }
            if (d == null) return@LazyColumn
            item {
                Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    d.kpis.chunked(2).forEach { fila ->
                        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                            fila.forEach { k -> val (v, e) = textoKpi(k); Kpi(v, e, Modifier.weight(1f)) }
                            if (fila.size == 1) Column(Modifier.weight(1f)) {}
                        }
                    }
                }
            }
            if (d.zonas.isNotEmpty()) item {
                val tot = d.zonas.sumOf { it[1] }.takeIf { it > 0 } ?: 1.0
                Tarjeta {
                    Etiqueta("Zonas de frecuencia cardíaca")
                    Row(Modifier.fillMaxWidth().height(14.dp).clip(RoundedCornerShape(7.dp))) {
                        d.zonas.forEach { z -> if (z[1] > 0) Box(Modifier.weight((z[1] / tot).toFloat()).fillMaxHeight().background(ZONAS[z[0].toInt() - 1])) }
                    }
                    d.zonas.forEach { z ->
                        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                            Text("●", color = ZONAS[z[0].toInt() - 1])
                            Text("Z${z[0].toInt()} · ${fT(z[1])} (${Math.round(z[1] / tot * 100)}%)", fontSize = 13.sp)
                        }
                    }
                }
            }
            d.s?.let { s ->
                if (s.t.isEmpty()) return@let
                // Las mismas gráficas que el dashboard: ritmo, cadencia y potencia solo en carreras; ritmo sin los tramos parados (ritmoDetalle())
                val graf = listOfNotNull(
                    s.hr?.let { Triple("Frecuencia cardíaca", it, Serie(it, Color(0xFFEF4444), "FC") { v -> "${Math.round(v)} bpm" }) },
                    s.sp?.takeIf { r.carrera }?.let { Triple("Ritmo (min/km)", it, Serie(it, Color(0xFFF97316), "Ritmo") { v -> fP(v) }) },
                    s.el?.let { Triple("Altitud (m)", it, Serie(it, Color(0xFF16A34A), "Altitud") { v -> "${Math.round(v)} m" }) },
                    s.cad?.takeIf { r.carrera }?.let { Triple("Cadencia", it, Serie(it, Color(0xFF8B5CF6), "Cadencia") { v -> "${Math.round(v)} ppm" }) },
                    s.pw?.takeIf { r.carrera }?.let { Triple("Potencia (W)", it, Serie(it, Color(0xFF0891B2), "Potencia") { v -> "${Math.round(v)} W" }) },
                )
                if (graf.isNotEmpty()) item {
                    Tarjeta {
                        Etiqueta("Evolución")
                        graf.forEach { (titulo, _, serie) ->
                            Secundario(titulo)
                            Lineas(s.t, listOf(serie), { fT(it) }, alto = 120)
                        }
                    }
                }
            }
            if (d.vueltas.size > 1 && r.distancia > 0) item {
                val vel = d.vueltas.map { it.getOrNull(4) ?: 0.0 }
                val mx = vel.max(); val mn = vel.filter { it > 0.5 }.minOrNull() ?: mx
                val anchos = listOf(28, 52, 60, 76, 40, 40, 48, 40, 44).map { it.dp }
                Tarjeta {
                    Etiqueta("Vueltas")
                    Column(Modifier.horizontalScroll(rememberScrollState())) {
                        FilaFija(listOf("#", "Km", "Tiempo", "Ritmo", "FC", "Máx", "Desn+", "Cad", "W"), anchos, cabecera = true)
                        d.vueltas.forEachIndexed { i, l ->
                            HorizontalDivider(Modifier.width(anchos.fold(0.dp) { x, y -> x + y } + 32.dp), color = MaterialTheme.colorScheme.outline)
                            Row(verticalAlignment = Alignment.CenterVertically) {
                                FilaFija(listOf("${i + 1}", fN((l[0] ?: 0.0) / 1000, 2), fT(l[1] ?: 0.0), fP(l.getOrNull(4)),
                                    l.getOrNull(2)?.let { fR(it) } ?: "–", l.getOrNull(3)?.let { fR(it) } ?: "–", l.getOrNull(5)?.let { fR(it) } ?: "–",
                                    l.getOrNull(6)?.takeIf { it != 0.0 }?.let { fR(it) } ?: "–", l.getOrNull(7)?.takeIf { it != 0.0 }?.let { fR(it) } ?: "–"), anchos)
                            }
                            // Barra del ritmo (como .pb del dashboard): más larga cuanto más rápida
                            val v = vel[i]
                            if (v > 0.5) Box(Modifier.padding(start = 28.dp).width((20 + 60 * (v - mn) / ((mx - mn).takeIf { it > 0 } ?: 1.0)).dp).height(3.dp)
                                .clip(RoundedCornerShape(2.dp)).background(Color(0xFFF97316)))
                        }
                    }
                }
            }
            if (d.series.isNotEmpty()) item {
                val anchos = listOf(28, 150, 44, 64, 56).map { it.dp }
                Tarjeta {
                    Etiqueta("Series")
                    Column(Modifier.horizontalScroll(rememberScrollState())) {
                        FilaFija(listOf("#", "Ejercicio", "Reps", "Peso", "Tiempo"), anchos, cabecera = true)
                        d.series.forEachIndexed { i, x ->
                            val nombre = x.getOrNull(0)?.jsonPrimitive?.contentOrNull
                            val reps = x.getOrNull(1)?.jsonPrimitive?.doubleOrNull
                            val peso = x.getOrNull(2)?.jsonPrimitive?.doubleOrNull
                            val tiempo = x.getOrNull(3)?.jsonPrimitive?.doubleOrNull ?: 0.0
                            HorizontalDivider(Modifier.width(anchos.fold(0.dp) { a2, b -> a2 + b } + 16.dp), color = MaterialTheme.colorScheme.outline)
                            FilaFija(listOf("${i + 1}", (nombre ?: "–").replace('_', ' ').lowercase(ES), reps?.let { fR(it) } ?: "–",
                                peso?.takeIf { it != 0.0 }?.let { fR(Math.round(it / 10) / 100.0) + " kg" } ?: "–", fT(tiempo)), anchos)
                        }
                    }
                }
            }
        }
    }
}

/** Texto de un dato de la cabecera (los mismos formatos que openAct()). */
private fun textoKpi(k: KpiAct): Pair<String, String> {
    val v = k.v ?: 0.0
    return when (k.clave) {
        "dist" -> fN(v / 1000, 2) + " km" to "Distancia"
        "tiempo" -> fT(v) to "Tiempo"
        "ritmo" -> fP(v) + " /km" to "Ritmo medio"
        "fc" -> "${Math.round(v)} / ${Math.round(k.v2 ?: 0.0)}" to "FC media / máx"
        "kcal" -> "${Math.round(v)}" to "Kcal"
        "desnivel" -> "${Math.round(v)} m" to "Desnivel +"
        "efecto" -> fN(v, 1) to "Efecto aeróbico"
        "carga" -> "${Math.round(v)}" to "Carga"
        "zancada" -> fN(v / 100, 2) + " m" to "Longitud de zancada"
        "contacto" -> "${Math.round(v)} ms" to "Contacto con el suelo"
        "oscilacion" -> fN(v, 1) + " cm" to "Oscilación vertical"
        "relacion" -> fN(v, 1) + " %" to "Relación vertical"
        else -> fR(v) to "VO2 max"
    }
}

/** Fila de tabla con columnas de ancho fijo (para tablas anchas que se desplazan en horizontal). */
@Composable
private fun FilaFija(celdas: List<String>, anchos: List<Dp>, cabecera: Boolean = false) {
    Row(Modifier.padding(vertical = 6.dp)) {
        celdas.forEachIndexed { i, c ->
            Text(c, modifier = Modifier.width(anchos[i]), fontSize = if (cabecera) 11.sp else 13.sp, maxLines = 1,
                fontWeight = if (cabecera) FontWeight.SemiBold else FontWeight.Normal,
                color = if (cabecera) MaterialTheme.colorScheme.onSurfaceVariant else MaterialTheme.colorScheme.onSurface)
        }
    }
}
