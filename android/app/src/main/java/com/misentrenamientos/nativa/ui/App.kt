package com.misentrenamientos.nativa.ui

import androidx.activity.compose.BackHandler
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Close
import androidx.compose.material.icons.filled.Menu
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.TopAppBarDefaults
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import com.misentrenamientos.nativa.datos.Carga
import com.misentrenamientos.nativa.datos.Datos

// Las secciones del menú del dashboard, en su orden (spec 0034)
private enum class Seccion(val titulo: String) {
    HOY("Hoy"), RESUMEN("Resumen"), AGENDA("Agenda"), FORMA("Forma"), ACTIVIDAD("Actividad"), PLAN("Plan"), NUTRICION("Nutrición")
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

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun Principal(d: Datos) {
    var seccion by rememberSaveable { mutableStateOf(Seccion.HOY) }
    var menu by rememberSaveable { mutableStateOf(false) }
    // Ficha de un día (fecha) o de una actividad (id) abiertas. El botón «atrás» de Android las cierra.
    var ficha by rememberSaveable { mutableStateOf<String?>(null) }
    var act by rememberSaveable { mutableStateOf<Long?>(null) }
    BackHandler(enabled = act != null) { act = null }
    BackHandler(enabled = act == null && ficha != null) { ficha = null }
    BackHandler(enabled = act == null && ficha == null && seccion != Seccion.HOY) { seccion = Seccion.HOY }

    val a = d.actividad
    val actividad = act?.let { id -> a?.act(id) }
    val abierta = ficha?.let { d.dia(it) }
    // Las fichas se pintan encima de la sección, sin quitarla: al volver, la lista sigue con su filtro y su posición (como en el dashboard)
    Box(Modifier.fillMaxSize()) {
    Scaffold(
        containerColor = MaterialTheme.colorScheme.background,
        topBar = {
            // Barra superior con el menú ☰, como la de la app de Cordova (spec 0028)
            TopAppBar(
                title = { Text("Mis entrenamientos", fontWeight = FontWeight.Bold) },
                actions = {
                    Box {
                        IconButton(onClick = { menu = !menu }) {
                            Icon(if (menu) Icons.Filled.Close else Icons.Filled.Menu, if (menu) "Cerrar el menú" else "Abrir el menú")
                        }
                        DropdownMenu(expanded = menu, onDismissRequest = { menu = false }) {
                            Seccion.entries.forEach { s ->
                                DropdownMenuItem(
                                    text = { Text(s.titulo, fontWeight = if (s == seccion) FontWeight.Bold else FontWeight.Normal,
                                        color = if (s == seccion) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.onSurface) },
                                    onClick = { seccion = s; menu = false },
                                )
                            }
                        }
                    }
                },
                colors = TopAppBarDefaults.topAppBarColors(containerColor = MaterialTheme.colorScheme.background),
            )
        },
    ) { relleno ->
        val mod = Modifier.padding(relleno)
        when (seccion) {
            Seccion.HOY -> HoyPantalla(d, mod) { ficha = it }
            Seccion.RESUMEN -> ResumenPantalla(d, mod)
            Seccion.AGENDA -> AgendaPantalla(d, mod, { ficha = it }, { act = it })
            Seccion.FORMA -> FormaPantalla(d, mod)
            Seccion.ACTIVIDAD -> ActividadPantalla(d, mod) { act = it }
            Seccion.PLAN -> PlanPantalla(d, mod, { ficha = it }, { act = it })
            Seccion.NUTRICION -> NutricionPantalla(d, mod)
        }
    }
    // Surface: tapa la sección y no deja pasar los toques a lo que hay debajo
    if (abierta != null) Surface(Modifier.fillMaxSize()) { FichaDia(d, abierta, onVolver = { ficha = null }, abrirActividad = { act = it }) }
    if (a != null && actividad != null) Surface(Modifier.fillMaxSize()) { FichaActividad(a, actividad) { act = null } }
    }
}
