package com.misentrenamientos.nativa.ui

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.KeyboardArrowDown
import androidx.compose.material.icons.filled.KeyboardArrowUp
import androidx.compose.material3.Button
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateMapOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.text.SpanStyle
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.withStyle
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.misentrenamientos.nativa.datos.AgendaDias
import com.misentrenamientos.nativa.datos.Datos
import com.misentrenamientos.nativa.datos.DiaAgenda

/**
 * Agenda: los días desde hoy hacia atrás, por semanas plegables (la actual y la anterior abiertas), cada uno con su
 * plan, su valoración, lo que hiciste, cómo dormiste y el comentario. Lo mismo que renderAg() del dashboard (spec 0034).
 */
@Composable
fun AgendaPantalla(d: Datos, modifier: Modifier, abrir: (String) -> Unit, abrirActividad: (Long) -> Unit = {}) {
    val g = d.agendaDias
    if (g == null) { Column(modifier.padding(16.dp)) { Secundario("No hay agenda.") }; return }
    var n by rememberSaveable { mutableIntStateOf(30) }
    val dias = g.dias.take(n)
    val semanas = dias.groupBy { it.semana }.toList()
    val abiertas = remember { mutableStateMapOf<String, Boolean>().apply { semanas.take(2).forEach { put(it.first, true) } } }
    LazyColumn(
        modifier.fillMaxSize(),
        contentPadding = PaddingValues(16.dp),
        verticalArrangement = Arrangement.spacedBy(10.dp),
    ) {
        item { Text("Agenda", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold) }
        semanas.forEach { (w, ds) ->
            val sem = g.semanas[w]
            val abierta = abiertas[w] == true
            item(key = "s$w") {
                Row(
                    Modifier.fillMaxWidth().clickable { abiertas[w] = !abierta }.padding(vertical = 6.dp),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Text(sem?.titulo ?: w, fontWeight = FontWeight.Bold, modifier = Modifier.weight(1f))
                    Secundario(sem?.km ?: "")
                    Icon(if (abierta) Icons.Filled.KeyboardArrowUp else Icons.Filled.KeyboardArrowDown,
                        if (abierta) "Plegar la semana" else "Desplegar la semana")
                }
            }
            if (abierta) items(ds, key = { it.fecha }) { dia ->
                Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                    TarjetaDia(dia, abrir, abrirActividad)
                    if (dia.esHoy && g.futuros.isNotEmpty()) ProximosDias(g, abrir)
                }
            }
        }
        if (g.dias.size > n) item {
            Box(Modifier.fillMaxWidth(), contentAlignment = Alignment.Center) { Button(onClick = { n += 30 }) { Text("Ver 30 días más") } }
        }
    }
}

@Composable
private fun TarjetaDia(dia: DiaAgenda, abrir: (String) -> Unit, abrirActividad: (Long) -> Unit) {
    val col = colorCss(dia.c)
    Tarjeta(borde = col) {
        Row(verticalAlignment = Alignment.Top) {
            Column(Modifier.weight(1f)) {
                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                    Text(dia.dl, fontWeight = FontWeight.Bold)
                    if (dia.esHoy) Chip("Hoy", MaterialTheme.colorScheme.primary)
                }
                val p = dia.plan
                if (p != null) Text("${p.icono} Plan: ${p.label}" + (if (p.km > 0) " · ${num(p.km)} km" else ""),
                    fontSize = 13.sp, color = MaterialTheme.colorScheme.primary, modifier = Modifier.clickable { abrir(dia.fecha) })
                else Secundario("Fuera del plan")
            }
            Chip(dia.v, col)
        }
        dia.acts.forEach { a ->
            Text("${a.texto} →", fontSize = 14.sp, modifier = Modifier.clickable { abrirActividad(a.id) }.padding(vertical = 2.dp))
        }
        if (dia.salud.isNotEmpty()) Text(
            buildAnnotatedString {
                dia.salud.forEachIndexed { i, (antes, negrita, despues) ->
                    if (i > 0) append("   ")
                    append(antes); withStyle(SpanStyle(fontWeight = FontWeight.Bold)) { append(negrita) }; append(despues)
                }
            },
            fontSize = 13.sp, color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
        if (dia.txt.isNotEmpty()) Text(dia.txt, style = MaterialTheme.typography.bodyMedium)
    }
}

/** Franja «Próximos días» bajo la tarjeta de hoy (spec 0008). */
@Composable
private fun ProximosDias(g: AgendaDias, abrir: (String) -> Unit) {
    Tarjeta {
        Etiqueta("Próximos días")
        g.futuros.forEach { f ->
            Row(Modifier.fillMaxWidth().clickable { abrir(f.fecha) }.padding(vertical = 3.dp), horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                Text(f.dl, fontWeight = FontWeight.Bold)
                Text("${f.icono} ${f.label}" + (if (f.km > 0) " · ${num(f.km)} km" else ""))
            }
        }
    }
}
