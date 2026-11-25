package com.misentrenamientos.nativa.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.KeyboardArrowDown
import androidx.compose.material.icons.filled.KeyboardArrowUp
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.mutableStateMapOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.misentrenamientos.nativa.datos.Datos
import com.misentrenamientos.nativa.datos.Semana

@Composable
fun AgendaPantalla(d: Datos, modifier: Modifier, abrir: (String) -> Unit) {
    val hoy = d.hoyLocal
    // Desde la semana actual (o la primera del plan) hacia delante, como la Agenda del dashboard
    val actual = d.semanaDe(hoy)
    val semanas = d.semanas.filter { actual == null || it.n >= actual.n }.ifEmpty { d.semanas }
    // Las dos primeras semanas abiertas (spec 0029)
    val abiertas = remember { mutableStateMapOf<Int, Boolean>().apply { semanas.take(2).forEach { put(it.n, true) } } }
    LazyColumn(
        modifier.fillMaxSize(),
        contentPadding = PaddingValues(16.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        item { Text("Agenda", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold) }
        items(semanas, key = { it.n }) { s ->
            BloqueSemana(d, s, hoy, abiertas[s.n] == true, { abiertas[s.n] = !(abiertas[s.n] ?: false) }, abrir)
        }
    }
}

@Composable
private fun BloqueSemana(d: Datos, s: Semana, hoy: String, abierta: Boolean, alternar: () -> Unit, abrir: (String) -> Unit) {
    val fechas = d.diasDeSemana(s)
    Tarjeta {
        Row(
            Modifier.fillMaxWidth().clickable(onClick = alternar),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Column(Modifier.weight(1f)) {
                Text("Semana ${s.n} · ${s.fase}", style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.Bold)
                Secundario("${fechaCorta(fechas.first())} – ${fechaCorta(fechas.last())} · ${num(s.km)} km" +
                    if (s.carrera.isNotBlank()) " · ${s.carrera}" else "")
            }
            Icon(if (abierta) Icons.Filled.KeyboardArrowUp else Icons.Filled.KeyboardArrowDown,
                contentDescription = if (abierta) "Cerrar la semana" else "Abrir la semana")
        }
        if (abierta) fechas.forEachIndexed { i, f ->
            val dia = d.dia(f) ?: return@forEachIndexed
            if (i > 0) HorizontalDivider(color = MaterialTheme.colorScheme.outline)
            val hechas = d.hechasDe(f)
            Row(
                Modifier.fillMaxWidth().clip(RoundedCornerShape(8.dp))
                    .background(if (f == hoy) MaterialTheme.colorScheme.primaryContainer else MaterialTheme.colorScheme.surface)
                    .clickable { abrir(f) }.padding(vertical = 8.dp, horizontal = 4.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(10.dp),
            ) {
                Text(diaSemana(f), modifier = Modifier.width(58.dp), style = MaterialTheme.typography.labelLarge,
                    fontWeight = if (f == hoy) FontWeight.Bold else FontWeight.Normal)
                IconoDia(dia, 32)
                Column(Modifier.weight(1f)) {
                    Text(dia.titulo, style = MaterialTheme.typography.bodyLarge, maxLines = 2)
                    if (dia.km > 0) Secundario("${num(dia.km)} km")
                }
                if (hechas.isNotEmpty()) Chip("✓", MaterialTheme.colorScheme.primary)
            }
        }
    }
}
