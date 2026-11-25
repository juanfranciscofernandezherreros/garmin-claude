package com.misentrenamientos.nativa.ui

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.misentrenamientos.nativa.datos.Datos
import com.misentrenamientos.nativa.datos.Semana
import java.time.LocalDate

// Colores de fase del dashboard (PH en build_dashboard.py)
private val FASES = mapOf(
    "Puesta a punto" to 0xFF0EA5E9, "Recuperación" to 0xFF14B8A6, "Afinado" to 0xFF8B5CF6, "Base" to 0xFF22C55E,
    "Descarga" to 0xFF94A3B8, "Específica" to 0xFFF97316, "Carrera" to 0xFFEF4444,
)
private fun colorFase(f: String) = Color(FASES[f] ?: 0xFF2563EB)

@Composable
fun PlanPantalla(d: Datos, modifier: Modifier) {
    val hoy = d.hoyLocal
    val actual = d.semanaDe(hoy)?.n
    // Fases: semanas seguidas con la misma fase
    val fases = d.semanas.fold(mutableListOf<MutableList<Semana>>()) { acc, s ->
        if (acc.isNotEmpty() && acc.last().last().fase == s.fase) acc.last().add(s) else acc.add(mutableListOf(s)); acc
    }
    LazyColumn(
        modifier.fillMaxSize(),
        contentPadding = PaddingValues(16.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        item { Text("Plan", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold) }
        item {
            Tarjeta {
                Etiqueta("Carreras")
                d.carreras.sortedBy { it.fecha }.forEachIndexed { i, c ->
                    if (i > 0) HorizontalDivider(color = MaterialTheme.colorScheme.outline)
                    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                        Text("🏁")
                        Column(Modifier.weight(1f)) {
                            Text(c.nombre, style = MaterialTheme.typography.bodyLarge, fontWeight = FontWeight.SemiBold)
                            Secundario("${fechaCorta(c.fecha)} · ${c.distancia}" + if (c.provisional) " · provisional" else "")
                        }
                        if (c.fecha >= hoy) Chip("${diasHasta(hoy, c.fecha)} d", MaterialTheme.colorScheme.primary)
                    }
                }
            }
        }
        fases.forEach { grupo ->
            val fase = grupo.first().fase
            val fin = LocalDate.parse(grupo.last().lunes).plusDays(6).toString()
            item {
                Tarjeta(borde = colorFase(fase)) {
                    Etiqueta(fase, colorFase(fase))
                    Secundario("${fechaCorta(grupo.first().lunes)} – ${fechaCorta(fin)} · ${grupo.size} semana${if (grupo.size > 1) "s" else ""}")
                    grupo.forEachIndexed { i, s ->
                        if (i > 0) HorizontalDivider(color = MaterialTheme.colorScheme.outline)
                        Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                            Text("S${s.n}", modifier = Modifier.width(36.dp),
                                fontWeight = if (s.n == actual) FontWeight.Bold else FontWeight.Normal,
                                color = if (s.n == actual) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.onSurface)
                            Column(Modifier.weight(1f)) {
                                Text("${num(s.km)} km" + (if (s.larga > 0) " · larga ${num(s.larga)} km" else "") +
                                    (if (s.n == actual) " · esta semana" else ""), style = MaterialTheme.typography.bodyLarge)
                                if (s.clave.isNotBlank()) Secundario(s.clave)
                                if (s.carrera.isNotBlank()) Secundario("🏁 ${s.carrera}")
                            }
                        }
                    }
                }
            }
        }
    }
}
