package com.misentrenamientos.nativa.ui

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.material3.Button
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.misentrenamientos.nativa.datos.Datos
import com.misentrenamientos.nativa.datos.Dia
import com.misentrenamientos.nativa.datos.colorDe
import java.time.LocalDate

@Composable
fun HoyPantalla(d: Datos, modifier: Modifier, abrir: (String) -> Unit) {
    val hoy = d.hoyLocal
    val dia = d.dia(hoy)
    val manana = d.dia(LocalDate.parse(hoy).plusDays(1).toString())
    LazyColumn(
        modifier.fillMaxSize(),
        contentPadding = PaddingValues(16.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        item {
            Column {
                Text("Mis entrenamientos", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
                Secundario(fechaLarga(hoy))
            }
        }
        item { SesionHoy(d, hoy, dia, abrir) }
        d.resumen?.let { r ->
            item {
                Tarjeta(borde = colorDe(r.color)) {
                    Etiqueta("Resumen del entrenador")
                    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        Punto(colorDe(r.color), 12)
                        Text(r.titulo, style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.Bold)
                    }
                    r.frases.take(3).forEach { Text("• $it", style = MaterialTheme.typography.bodyMedium) }
                }
            }
        }
        item {
            Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                ProximaCarrera(d, hoy, Modifier.weight(1f))
                EstaSemana(d, hoy, Modifier.weight(1f))
            }
        }
        if (manana != null) item {
            Tarjeta(Modifier.clickable { abrir(manana.fecha) }) {
                Etiqueta("Mañana")
                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                    IconoDia(manana, 36)
                    Column {
                        Text(manana.titulo, style = MaterialTheme.typography.titleSmall, fontWeight = FontWeight.SemiBold)
                        if (manana.km > 0) Secundario("${num(manana.km)} km")
                    }
                }
            }
        }
        item { Secundario("Datos del ${generadoTexto(d.generado)}. Se actualizan al compilar la app.") }
    }
}

@Composable
private fun SesionHoy(d: Datos, hoy: String, dia: Dia?, abrir: (String) -> Unit) {
    if (dia == null) {
        Tarjeta { Etiqueta("Hoy"); Text("No hay plan para hoy.", style = MaterialTheme.typography.titleMedium) }
        return
    }
    val hechas = d.hechasDe(hoy)
    Tarjeta(borde = dia.colorUi) {
        Etiqueta("Hoy · semana ${dia.semana} · ${dia.fase}")
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
            IconoDia(dia)
            Column {
                Text(dia.titulo, style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold)
                val detalle = listOfNotNull(if (dia.km > 0) "${num(dia.km)} km" else null, dia.comida?.let { "${it.kcal} kcal" })
                if (detalle.isNotEmpty()) Secundario(detalle.joinToString(" · "))
            }
        }
        dia.pasos.take(3).forEach { p ->
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Text(p.titulo, color = dia.colorUi, fontWeight = FontWeight.SemiBold, style = MaterialTheme.typography.bodyMedium,
                    modifier = Modifier.width(108.dp))
                Text(p.texto, style = MaterialTheme.typography.bodyMedium, maxLines = 3, modifier = Modifier.weight(1f))
            }
        }
        if (hechas.isNotEmpty()) {
            Etiqueta("Hecho ✓", MaterialTheme.colorScheme.primary)
            hechas.forEach { FilaHecha(it) }
        }
        Button(onClick = { abrir(hoy) }) { Text("Ver sesión") }
    }
}

@Composable
private fun ProximaCarrera(d: Datos, hoy: String, modifier: Modifier) {
    val c = d.proximaCarrera(hoy)
    Tarjeta(modifier) {
        Etiqueta("Próxima carrera")
        if (c == null) Secundario("Sin carreras en el plan")
        else {
            Text(c.nombre, style = MaterialTheme.typography.titleSmall, fontWeight = FontWeight.Bold, maxLines = 2)
            Secundario("${c.distancia} · ${fechaCorta(c.fecha)}")
            val n = diasHasta(hoy, c.fecha)
            Text(if (n == 0L) "¡Hoy!" else if (n == 1L) "Mañana" else "$n días",
                style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
        }
    }
}

@Composable
private fun EstaSemana(d: Datos, hoy: String, modifier: Modifier) {
    val s = d.semanaDe(hoy)
    Tarjeta(modifier) {
        Etiqueta("Esta semana")
        if (s == null) Secundario("Fuera del plan")
        else {
            // Igual que hero() del dashboard: km de carrera hechos frente a la suma de los km de los días de la semana
            val fechas = d.diasDeSemana(s)
            val hecho = fechas.flatMap { d.hechasDe(it) }.filter { esCarrera(it.tipo) }.sumOf { it.km }
            val plan = fechas.sumOf { d.dia(it)?.km ?: 0.0 }
            Text("${String.format(ES, "%.1f", hecho)} de ${Math.round(plan)} km", style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.Bold)
            LinearProgressIndicator(
                progress = { if (plan > 0) (hecho / plan).toFloat().coerceIn(0f, 1f) else 0f },
                modifier = Modifier.fillMaxWidth().height(6.dp).clip(RoundedCornerShape(3.dp)),
            )
            Secundario("Semana ${s.n} · ${s.fase}")
        }
    }
}
