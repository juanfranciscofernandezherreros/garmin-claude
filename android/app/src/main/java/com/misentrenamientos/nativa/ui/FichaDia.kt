package com.misentrenamientos.nativa.ui

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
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
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.misentrenamientos.nativa.datos.Datos
import com.misentrenamientos.nativa.datos.Dia
import com.misentrenamientos.nativa.datos.colorDe

/** Ficha de un día: lo mismo que openSession() del dashboard (Qué hacer, Alimentación y Hecho). */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun FichaDia(d: Datos, dia: Dia, onVolver: () -> Unit, abrirActividad: (Long) -> Unit = {}) {
    Scaffold(
        containerColor = MaterialTheme.colorScheme.background,
        topBar = {
            TopAppBar(
                title = { Text(fechaLarga(dia.fecha)) },
                navigationIcon = { IconButton(onClick = onVolver) { Icon(Icons.AutoMirrored.Filled.ArrowBack, "Volver") } },
                colors = TopAppBarDefaults.topAppBarColors(containerColor = MaterialTheme.colorScheme.background),
            )
        },
    ) { relleno ->
        LazyColumn(
            Modifier.fillMaxSize().padding(relleno),
            contentPadding = PaddingValues(16.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp),
        ) {
            item {
                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                    IconoDia(dia, 52)
                    Column {
                        Text(dia.titulo, style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold)
                        // Como openSession(): fecha · km · Semana n · macrociclo y etiqueta de la semana
                        Secundario(fechaCorta(dia.fecha) + (if (dia.km > 0) " · ${num(dia.km)} km" else "") + " · Semana ${dia.semana} · ${dia.macro}${dia.etiqueta}")
                    }
                }
            }
            if (dia.pasos.isNotEmpty()) item {
                Tarjeta(borde = dia.colorUi) {
                    Etiqueta("Qué hacer")
                    dia.pasos.forEachIndexed { i, p ->
                        if (i > 0) HorizontalDivider(color = MaterialTheme.colorScheme.outline)
                        Column(Modifier.fillMaxWidth()) {
                            Text(p.titulo, color = dia.colorUi, fontWeight = FontWeight.SemiBold, style = MaterialTheme.typography.bodyLarge)
                            Text(p.texto, style = MaterialTheme.typography.bodyMedium)
                        }
                    }
                }
            }
            // Km a km (solo la carrera de Zara: kmAKm() de ui/plan.js)
            val zara = d.planPestana?.zaraKm.orEmpty()
            if (dia.kmAKm && zara.isNotEmpty()) item {
                Tarjeta {
                    Etiqueta("Km a km (objetivo 55:53 · cotas oficiales: salida 718 m, meta 574 m)")
                    Fila(listOf("Km", "Ritmo", "Acumulado", "Tramo"), cabecera = true, pesos = listOf(.4f, .8f, 1f, 2.2f))
                    zara.forEachIndexed { i, z ->
                        HorizontalDivider(color = MaterialTheme.colorScheme.outline)
                        Fila(listOf("${i + 1}", z.ritmo, z.acumulado, z.tramo), pesos = listOf(.4f, .8f, 1f, 2.2f))
                    }
                }
            }
            dia.comida?.let { c ->
                item {
                    Tarjeta(borde = colorDe(c.color)) {
                        Etiqueta("Alimentación")
                        Text("Día ${c.nombre.lowercase(ES)} · ${c.kcal} kcal", style = MaterialTheme.typography.titleSmall, fontWeight = FontWeight.SemiBold)
                        Secundario("Carbohidratos ${c.hc} · proteína ~140 g" + if (c.motivo.isNotEmpty()) " (sin déficit: ${c.motivo})" else "")
                    }
                }
            }
            // Hecho ✓: las actividades del día; al tocar una se abre su detalle, como en el dashboard
            val a = d.actividad
            val del = a?.lista?.filter { it.inicio.startsWith(dia.fecha) }.orEmpty()
            if (a != null && del.isNotEmpty()) item {
                Tarjeta {
                    Etiqueta("Hecho ✓", MaterialTheme.colorScheme.primary)
                    del.forEach { r ->
                        val t = a.tipo(r.tipo)
                        Text("${t.icono} ${r.nombre.ifEmpty { t.nombre }} · " + (if (r.distancia > 0) "${fN(r.distancia / 1000, 2)} km · " else "") + "${fT(r.duracion)} →",
                            color = MaterialTheme.colorScheme.primary, modifier = Modifier.clickable { abrirActividad(r.id) }.padding(vertical = 4.dp))
                    }
                }
            }
        }
    }
}
