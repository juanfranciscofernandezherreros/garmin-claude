package com.misentrenamientos.nativa.ui

import androidx.activity.compose.BackHandler
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.List
import androidx.compose.material.icons.filled.DateRange
import androidx.compose.material.icons.filled.Home
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.NavigationBar
import androidx.compose.material3.NavigationBarItem
import androidx.compose.material3.NavigationBarItemDefaults
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import com.misentrenamientos.nativa.datos.Carga
import com.misentrenamientos.nativa.datos.Datos

private enum class Seccion(val titulo: String, val icono: ImageVector) {
    HOY("Hoy", Icons.Filled.Home), AGENDA("Agenda", Icons.Filled.DateRange), PLAN("Plan", Icons.AutoMirrored.Filled.List)
}

@Composable
fun App(carga: Carga) {
    when (carga) {
        is Carga.Mal -> Box(Modifier.fillMaxSize().padding(32.dp), contentAlignment = Alignment.Center) {
            Text(carga.motivo, textAlign = TextAlign.Center, style = MaterialTheme.typography.bodyLarge)
        }
        is Carga.Bien -> Principal(carga.datos)
    }
}

@Composable
private fun Principal(d: Datos) {
    var seccion by rememberSaveable { mutableStateOf(Seccion.HOY) }
    // Ficha de un día abierta (fecha) o null. El botón «atrás» de Android la cierra.
    var ficha by rememberSaveable { mutableStateOf<String?>(null) }
    BackHandler(enabled = ficha != null) { ficha = null }
    BackHandler(enabled = ficha == null && seccion != Seccion.HOY) { seccion = Seccion.HOY }

    val abierta = ficha?.let { d.dia(it) }
    if (abierta != null) {
        FichaDia(d, abierta, onVolver = { ficha = null })
        return
    }
    Scaffold(
        containerColor = MaterialTheme.colorScheme.background,
        bottomBar = {
            NavigationBar(containerColor = MaterialTheme.colorScheme.surface) {
                Seccion.entries.forEach { s ->
                    NavigationBarItem(
                        selected = s == seccion, onClick = { seccion = s },
                        icon = { Icon(s.icono, contentDescription = null) }, label = { Text(s.titulo) },
                        colors = NavigationBarItemDefaults.colors(indicatorColor = MaterialTheme.colorScheme.primaryContainer),
                    )
                }
            }
        },
    ) { relleno ->
        val mod = Modifier.padding(relleno)
        when (seccion) {
            Seccion.HOY -> HoyPantalla(d, mod) { ficha = it }
            Seccion.AGENDA -> AgendaPantalla(d, mod) { ficha = it }
            Seccion.PLAN -> PlanPantalla(d, mod)
        }
    }
}
