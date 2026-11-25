package com.misentrenamientos.nativa.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.misentrenamientos.nativa.datos.Datos
import com.misentrenamientos.nativa.datos.colorDe

/** Nutrición: las mismas tarjetas, textos y orden que renderNu() del dashboard (spec 0034). Todo viene de nutricionVista(). */
@Composable
fun NutricionPantalla(d: Datos, modifier: Modifier) {
    val v = d.nutricion
    if (v == null) { Column(modifier.padding(16.dp)) { Secundario("No hay datos de nutrición.") }; return }
    LazyColumn(
        modifier.fillMaxSize(),
        contentPadding = PaddingValues(16.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        item { Text("Nutrición", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold) }
        item {
            Tarjeta(borde = colorEstado("ok")) {
                Etiqueta("Gasto y pérdida prevista")
                v.gasto.chunked(2).forEach { fila ->
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        fila.forEach { (b, t) -> Kpi(b, t, Modifier.weight(1f)) }
                        if (fila.size == 1) Column(Modifier.weight(1f)) {}
                    }
                }
                val pesos = listOf(1.4f, 1f, 1f, 1f, 1f)
                Fila(listOf("Escenario", "Gasto diario", "Perdido a 31/01", "Peso a 31/01", "Llegas a 69,5 kg"), cabecera = true, pesos = pesos)
                v.escenarios.forEach { e -> HorizontalDivider(color = MaterialTheme.colorScheme.outline); Fila(e, pesos = pesos) }
                Secundario(v.notaGasto)
            }
        }
        item {
            Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                v.kpis.chunked(2).forEach { fila ->
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        fila.forEach { (b, t, sm) -> Kpi(b, "$t · $sm", Modifier.weight(1f)) }
                        if (fila.size == 1) Column(Modifier.weight(1f)) {}
                    }
                }
            }
        }
        v.hoy?.let { h ->
            item {
                Tarjeta(borde = colorDe(h.col)) {
                    Etiqueta(h.titulo)
                    h.kp.chunked(2).forEach { fila ->
                        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                            fila.forEach { (b, t) -> Kpi(b, t, Modifier.weight(1f)) }
                            if (fila.size == 1) Column(Modifier.weight(1f)) {}
                        }
                    }
                }
            }
        }
        item {
            Tarjeta {
                Etiqueta("Esta semana")
                Row(horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                    v.semana.forEach { x ->
                        val c = x.col?.let { colorDe(it) } ?: MaterialTheme.colorScheme.outline
                        Column(
                            Modifier.weight(1f).clip(RoundedCornerShape(8.dp))
                                .border(if (x.hoy) 2.dp else 1.dp, if (x.hoy) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.outline, RoundedCornerShape(8.dp)),
                        ) {
                            Box(Modifier.fillMaxWidth().height(4.dp).background(c))
                            Column(Modifier.padding(4.dp)) {
                                Text(x.d, fontSize = 10.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                                if (x.nombre != null) {
                                    Text(x.nombre, fontSize = 12.sp, fontWeight = FontWeight.Bold)
                                    Text(x.kcal.orEmpty(), fontSize = 10.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                                    Text(x.hc.orEmpty(), fontSize = 10.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                                } else Text("–", fontSize = 10.sp)
                            }
                        }
                    }
                }
            }
        }
        item {
            Tarjeta {
                Etiqueta("Calorías por tipo de día")
                val pesos = listOf(.9f, 1.6f, 1f, 1f, 1f)
                Fila(listOf("Tipo", "Cuándo", "Con déficit", "Sin déficit", "Carbohidratos"), cabecera = true, pesos = pesos)
                v.tipos.forEach { t ->
                    HorizontalDivider(color = MaterialTheme.colorScheme.outline)
                    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                        Text("● ", color = colorDe(t.col), fontSize = 13.sp)
                        Text(t.nombre, Modifier.weight(pesos[0] - .1f), fontSize = 13.sp, fontWeight = FontWeight.SemiBold)
                        Text(t.cuando, Modifier.weight(pesos[1]), fontSize = 12.sp)
                        Text(t.con, Modifier.weight(pesos[2]), fontSize = 13.sp)
                        Text(t.sin, Modifier.weight(pesos[3]), fontSize = 13.sp)
                        Text(t.hc, Modifier.weight(pesos[4]), fontSize = 13.sp)
                    }
                }
                Secundario(v.notaTipos)
            }
        }
        item {
            Tarjeta {
                Etiqueta("Peso")
                if (v.peso.size >= 2) Lineas(v.peso.map { diaX(it.fecha) },
                    listOf(Serie(v.peso.map { it.kg }, Color(0xFF0EA5E9), "Peso") { fN(it, 1) + " kg" },
                        Serie(v.peso.map { 70.0 }, Color(0xFF22C55E), "Objetivo") { fN(it, 1) + " kg" }),
                    { ejeFecha(it) }, alto = 150)
                else Secundario(v.sinPeso.replace("<br>", "\n"))
            }
        }
        v.menus.forEach { m ->
            item {
                Tarjeta {
                    Etiqueta(m.titulo)
                    m.items.forEachIndexed { i, (a, b) ->
                        if (i > 0) HorizontalDivider(color = MaterialTheme.colorScheme.outline)
                        Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                            Text(a, Modifier.width(96.dp), fontWeight = FontWeight.Bold)
                            Text(b, Modifier.weight(1f))
                        }
                    }
                }
            }
        }
        item {
            Tarjeta {
                Etiqueta("Reglas")
                v.reglas.forEachIndexed { i, (a, b) ->
                    if (i > 0) HorizontalDivider(color = MaterialTheme.colorScheme.outline)
                    Column { Text(a, fontWeight = FontWeight.Bold); Text(b, style = MaterialTheme.typography.bodyMedium) }
                }
            }
        }
    }
}
