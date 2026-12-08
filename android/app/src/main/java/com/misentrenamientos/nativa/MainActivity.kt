package com.misentrenamientos.nativa

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import com.misentrenamientos.nativa.datos.cargarDatos
import com.misentrenamientos.nativa.ui.App
import com.misentrenamientos.nativa.ui.TemaEntrenamientos

/** App nativa (spec 0033): lee assets/datos.json, que escribe generar_dashboard.py, y lo pinta con Compose. */
class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        val carga = cargarDatos(this)
        setContent { TemaEntrenamientos { App(carga) } }
    }
}
