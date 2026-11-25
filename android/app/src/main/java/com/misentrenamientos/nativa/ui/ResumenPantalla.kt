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
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.misentrenamientos.nativa.datos.Datos
import com.misentrenamientos.nativa.datos.Punto
import com.misentrenamientos.nativa.datos.colorDe

/** Resumen: las mismas tarjetas y en el mismo orden que renderRs() del dashboard (spec 0034). */
@Composable
fun ResumenPantalla(d: Datos, modifier: Modifier) {
    val c = d.resumen
    LazyColumn(
        modifier.fillMaxSize(),
        contentPadding = PaddingValues(16.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        item { Text("Resumen", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold) }
        if (c == null) {
            item { Tarjeta { Secundario("No hay resumen disponible.") } }
            return@LazyColumn
        }
        item {
            var todo by rememberSaveable { mutableStateOf(false) }
            Tarjeta(borde = colorDe(c.color)) {
                Etiqueta("Tu entrenador · análisis del ${fechaCorta(c.fecha.ifEmpty { d.hoy })}")
                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    Punto(colorDe(c.color), 12)
                    Text(c.titulo, style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.Bold)
                }
                // Frases del entrenador en lista: las tres primeras y el resto al desplegar (spec 0030)
                c.frases.take(3).forEach { Text("• $it", style = MaterialTheme.typography.bodyMedium) }
                if (c.frases.size > 3) {
                    if (todo) c.frases.drop(3).forEach { Text("• $it", style = MaterialTheme.typography.bodyMedium) }
                    Text(if (todo) "Ver menos" else "Ver análisis completo", color = MaterialTheme.colorScheme.primary,
                        fontWeight = FontWeight.SemiBold, modifier = Modifier.clickable { todo = !todo })
                }
            }
        }
        item {
            Tarjeta {
                Etiqueta("Números clave")
                c.kpi.chunked(2).forEach { fila ->
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        fila.forEach { k -> Kpi(k.valor, k.texto, Modifier.weight(1f)) }
                        if (fila.size == 1) Column(Modifier.weight(1f)) {}
                    }
                }
            }
        }
        item { Lista("Prioridades de esta semana", c.prioridades, "Sin plan para esta semana.") }
        item {
            Tarjeta {
                Etiqueta("Volumen semanal · real vs plan")
                val real = MaterialTheme.colorScheme.primary
                Barras(
                    c.volumen.map { v ->
                        Barra(
                            v.lunes.substring(8) + "/" + v.lunes.substring(5, 7), v.valor,
                            when (v.tipo) { "real" -> real; "curso" -> Color(0xFFCBD5E1); else -> Color(0xFF94A3B8) },
                            "Semana del ${fechaCorta(v.lunes)}" + (v.real?.let { " · hecho ${fR(it)} km" } ?: "") + (v.plan?.let { " · plan ${fR(it)} km" } ?: ""),
                        )
                    },
                    fmt = { "${Math.round(it)}" }, paso = 2,
                )
                Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                    Leyenda(real, "real"); Leyenda(Color(0xFF94A3B8), "plan"); Leyenda(Color(0xFFCBD5E1), "semana en curso (plan)")
                }
            }
        }
        item { Lista("✓ Lo que va bien", c.bien, "Aún no hay suficientes datos.", colorEstado("ok")) }
        item { Lista("! A vigilar", c.vigilar, "Nada importante que corregir. ¡Sigue así!", colorEstado("warn")) }
        if (c.notas.isNotEmpty()) item { Lista("Notas", c.notas, "") }
        item { Secundario("Orientación automática a partir de tus datos de Garmin y del plan. No sustituye a un entrenador ni a un médico.") }
    }
}

/** Lista del entrenador (li() del dashboard): emoji, título en negrita y explicación. */
@Composable
private fun Lista(titulo: String, puntos: List<Punto>, vacio: String, color: Color? = null) {
    Tarjeta(borde = color) {
        Etiqueta(titulo, color ?: MaterialTheme.colorScheme.onSurfaceVariant)
        if (puntos.isEmpty()) Secundario(vacio)
        puntos.forEach { p ->
            Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                Text(p.icono, fontSize = 20.sp, modifier = Modifier.width(28.dp))
                Column {
                    Text(p.titulo, fontWeight = FontWeight.Bold, style = MaterialTheme.typography.bodyLarge)
                    Secundario(p.texto)
                }
            }
        }
    }
}

@Composable
private fun Leyenda(color: Color, texto: String) {
    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(4.dp)) {
        androidx.compose.foundation.layout.Box(Modifier.padding(top = 1.dp).width(10.dp).clip(RoundedCornerShape(2.dp)).background(color)) {
            Text(" ", fontSize = 10.sp)
        }
        Text(texto, fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
    }
}
