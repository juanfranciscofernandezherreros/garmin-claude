package com.misentrenamientos.nativa.ui

import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp

/** Pestaña Notas (spec 0042). En esta versión las notas se usan en el ordenador; la app lo explica, como la de Cordova. */
@Composable
fun NotasPantalla(modifier: Modifier = Modifier) {
    LazyColumn(modifier, contentPadding = PaddingValues(16.dp)) {
        item {
            Tarjeta {
                Etiqueta("Tus notas")
                Text("Una agenda de notas por fecha.")
                Secundario("Las notas se escriben y se leen en el ordenador: abre el dashboard con «Abrir dashboard.bat». Si abres el fichero suelto o usas el móvil, esta pestaña no puede guardarlas.")
            }
        }
    }
}
