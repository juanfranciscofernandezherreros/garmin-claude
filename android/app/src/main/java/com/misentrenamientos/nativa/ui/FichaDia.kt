package com.misentrenamientos.nativa.ui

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
fun FichaDia(d: Datos, dia: Dia, onVolver: () -> Unit) {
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
                        Secundario(listOfNotNull(
                            if (dia.km > 0) "${num(dia.km)} km" else null, "Semana ${dia.semana}", dia.fase.ifEmpty { null },
                        ).joinToString(" · "))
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
            dia.comida?.let { c ->
                item {
                    Tarjeta(borde = colorDe(c.color)) {
                        Etiqueta("Alimentación")
                        Text("Día ${c.nombre.lowercase(ES)} · ${c.kcal} kcal", style = MaterialTheme.typography.titleSmall, fontWeight = FontWeight.SemiBold)
                        Secundario("Carbohidratos ${c.hc} · proteína ~140 g" + if (c.motivo.isNotEmpty()) " (sin déficit: ${c.motivo})" else "")
                    }
                }
            }
            val hechas = d.hechasDe(dia.fecha)
            if (hechas.isNotEmpty()) item {
                Tarjeta {
                    Etiqueta("Hecho ✓", MaterialTheme.colorScheme.primary)
                    hechas.forEach { FilaHecha(it) }
                }
            }
        }
    }
}
