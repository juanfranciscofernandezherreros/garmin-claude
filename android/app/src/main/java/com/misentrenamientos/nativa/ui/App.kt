package com.misentrenamientos.nativa.ui

import androidx.activity.compose.BackHandler
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.List
import androidx.compose.material.icons.filled.DateRange
import androidx.compose.material.icons.filled.Edit
import androidx.compose.material.icons.filled.Favorite
import androidx.compose.material.icons.filled.Home
import androidx.compose.material.icons.filled.Menu
import androidx.compose.material.icons.filled.Star
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.ModalBottomSheet
import androidx.compose.material3.NavigationBar
import androidx.compose.material3.NavigationBarItem
import androidx.compose.material3.NavigationBarItemDefaults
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
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import com.misentrenamientos.nativa.datos.Carga
import com.misentrenamientos.nativa.datos.Datos

// Las ocho secciones del dashboard, en su orden. abajo = está en la barra inferior; si no, va en «Más» (spec 0035)
private enum class Seccion(val titulo: String, val icono: ImageVector, val abajo: Boolean) {
    HOY("Hoy", Icons.Filled.Home, true),
    RESUMEN("Resumen", Icons.Filled.Star, false),
    AGENDA("Agenda", Icons.Filled.DateRange, true),
    FORMA("Forma", Icons.Filled.Favorite, true),
    ACTIVIDAD("Actividad", Icons.AutoMirrored.Filled.List, true),
    PLAN("Plan", Icons.Filled.DateRange, false),
    NUTRICION("Nutrición", Icons.Filled.Favorite, false),
    NOTAS("Notas", Icons.Filled.Edit, false),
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
    var mas by rememberSaveable { mutableStateOf(false) }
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
                TopAppBar(
                    title = { Text("Mis entrenamientos", fontWeight = FontWeight.Bold) },
                    colors = TopAppBarDefaults.topAppBarColors(containerColor = MaterialTheme.colorScheme.background),
                )
            },
            // Barra de navegación inferior (spec 0035): cuatro secciones y «Más» con las otras tres
            bottomBar = {
                NavigationBar(containerColor = MaterialTheme.colorScheme.surface) {
                    Seccion.entries.filter { it.abajo }.forEach { s ->
                        NavigationBarItem(
                            selected = s == seccion, onClick = { seccion = s },
                            icon = { Icon(s.icono, contentDescription = null) }, label = { Text(s.titulo) },
                            colors = NavigationBarItemDefaults.colors(indicatorColor = MaterialTheme.colorScheme.primaryContainer),
                        )
                    }
                    NavigationBarItem(
                        selected = !seccion.abajo, onClick = { mas = true },
                        icon = { Icon(Icons.Filled.Menu, contentDescription = null) },
                        label = { Text(if (seccion.abajo) "Más" else seccion.titulo) },
                        colors = NavigationBarItemDefaults.colors(indicatorColor = MaterialTheme.colorScheme.primaryContainer),
                    )
                }
            },
        ) { relleno ->
            val mod = Modifier.padding(relleno)
            when (seccion) {
                Seccion.HOY -> HoyPantalla(d, mod, { ficha = it }, { act = it }, { seccion = Seccion.NUTRICION })
                Seccion.RESUMEN -> ResumenPantalla(d, mod)
                Seccion.AGENDA -> AgendaPantalla(d, mod, { ficha = it }, { act = it })
                Seccion.FORMA -> FormaPantalla(d, mod)
                Seccion.ACTIVIDAD -> ActividadPantalla(d, mod) { act = it }
                Seccion.PLAN -> PlanPantalla(d, mod, { ficha = it }, { act = it })
                Seccion.NUTRICION -> NutricionPantalla(d, mod)
                Seccion.NOTAS -> NotasPantalla(mod)
            }
        }
        // «Más»: Resumen, Plan, Nutrición y Notas en una hoja que sube desde abajo
        if (mas) ModalBottomSheet(onDismissRequest = { mas = false }) {
            Column(Modifier.padding(bottom = 24.dp)) {
                Seccion.entries.filter { !it.abajo }.forEach { s ->
                    Text(
                        s.titulo,
                        style = MaterialTheme.typography.titleMedium,
                        fontWeight = if (s == seccion) FontWeight.Bold else FontWeight.Normal,
                        color = if (s == seccion) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.onSurface,
                        modifier = Modifier.fillMaxWidth().clickable { seccion = s; mas = false }.padding(horizontal = 24.dp, vertical = 16.dp),
                    )
                }
            }
        }
        // Surface: tapa la sección y no deja pasar los toques a lo que hay debajo
        if (abierta != null) Surface(Modifier.fillMaxSize()) { FichaDia(d, abierta, onVolver = { ficha = null }, abrirActividad = { act = it }) }
        if (a != null && actividad != null) Surface(Modifier.fillMaxSize()) { FichaActividad(a, actividad) { act = null } }
    }
}
