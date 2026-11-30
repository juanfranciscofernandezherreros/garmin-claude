package com.misentrenamientos.nativa.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.material3.TextButton
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextDecoration
import com.misentrenamientos.nativa.datos.CalendarioComidas
import com.misentrenamientos.nativa.datos.CeldaComida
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
                Fila(listOf("Escenario", "Gasto diario", "Perdido a 31/01", "Peso a 31/01", "Llegas a ${v.meta} kg"), cabecera = true, pesos = pesos)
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
        d.calendarioComidas?.let { c -> item { CalendarioDeComidas(c, d.hoyLocal) } }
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

/** «Calendario de comidas»: se pulsa un día y debajo sale qué comer (pintarCalNu() del dashboard, spec 0054). */
@Composable
private fun CalendarioDeComidas(c: CalendarioComidas, hoy: String) {
    // Como calendarioNutricion(): hoy; si no está en el plan, el primer día que venga o el último
    val inicial = if (hoy in c.dias) hoy else c.dias.keys.sorted().firstOrNull { it > hoy } ?: c.inicial
    var elegido by rememberSaveable { mutableStateOf(inicial) }
    var mes by rememberSaveable { mutableStateOf(inicial.take(7)) }
    val i = c.meses.indexOfFirst { it.mes == mes }.coerceAtLeast(0)
    val m = c.meses.getOrNull(i) ?: return
    val dia = c.dias[elegido] ?: c.dias[inicial] ?: return
    Tarjeta {
        Etiqueta("Calendario de comidas")
        Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
            TextButton(onClick = { mes = c.meses[i - 1].mes }, enabled = i > 0,
                modifier = Modifier.semantics { contentDescription = "Mes anterior" }) { Text("‹", fontSize = 22.sp) }
            Text(m.titulo, Modifier.weight(1f), textAlign = TextAlign.Center, fontWeight = FontWeight.Bold)
            TextButton(onClick = { mes = c.meses[i + 1].mes }, enabled = i < c.meses.lastIndex,
                modifier = Modifier.semantics { contentDescription = "Mes siguiente" }) { Text("›", fontSize = 22.sp) }
            TextButton(onClick = { elegido = inicial; mes = inicial.take(7) }) { Text("Hoy") }
        }
        Row(horizontalArrangement = Arrangement.spacedBy(3.dp)) {
            listOf("Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom").forEach {
                Text(it, Modifier.weight(1f), textAlign = TextAlign.Center, fontSize = 11.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
        }
        m.semanas.forEach { semana ->
            Row(horizontalArrangement = Arrangement.spacedBy(3.dp)) {
                semana.forEach { x ->
                    if (x == null) Box(Modifier.weight(1f)) {} else CeldaDelDia(x, x.fecha == elegido, x.fecha == hoy, Modifier.weight(1f)) { elegido = x.fecha }
                }
            }
        }
        Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
            c.leyenda.forEach { (col, nombre) -> Text("● $nombre", color = colorDe(col), fontSize = 12.sp) }
        }
        HorizontalDivider(color = MaterialTheme.colorScheme.outline)
        val comida = dia.comida
        val col = colorDe(comida.col)
        Text(dia.titulo, fontSize = 18.sp, fontWeight = FontWeight.Bold)
        Secundario("${comida.tipo} · ${dia.sesion}")
        comida.kp.chunked(2).forEach { fila ->
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                fila.forEach { Kpi(it[0], it[1], Modifier.weight(1f)) }
            }
        }
        comida.sinDeficit?.let { Secundario("➕ $it") }
        comida.menu.forEach { fila ->
            Column(Modifier.fillMaxWidth()) {
                Text(fila[0], color = col, fontWeight = FontWeight.SemiBold)
                Text(fila[1], style = MaterialTheme.typography.bodyMedium)
            }
        }
        Secundario(comida.aviso)
    }
}

@Composable
private fun CeldaDelDia(x: CeldaComida, elegido: Boolean, esHoy: Boolean, modifier: Modifier, pulsar: () -> Unit) {
    val forma = RoundedCornerShape(8.dp)
    val borde = if (elegido) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.outline
    Column(
        modifier.clip(forma).border(if (elegido) 2.dp else 1.dp, borde, forma)
            .clickable(enabled = x.col != null, onClick = pulsar)
            .semantics { contentDescription = x.etiqueta + if (elegido) ", elegido" else "" },
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        Box(Modifier.fillMaxWidth().height(4.dp).background(x.col?.let { colorDe(it) } ?: MaterialTheme.colorScheme.outline))
        Text("${x.dia}", Modifier.padding(top = 4.dp), fontWeight = FontWeight.Bold,
            color = if (esHoy) MaterialTheme.colorScheme.primary else if (x.col == null) MaterialTheme.colorScheme.outline else MaterialTheme.colorScheme.onSurface,
            textDecoration = if (esHoy) TextDecoration.Underline else null)
        Text(x.tipo ?: "–", Modifier.padding(bottom = 4.dp), fontSize = 9.sp, maxLines = 1, color = MaterialTheme.colorScheme.onSurfaceVariant)
    }
}
