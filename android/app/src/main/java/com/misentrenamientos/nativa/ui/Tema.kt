package com.misentrenamientos.nativa.ui

import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color

// Mismos colores que el dashboard (variables --bg, --card, --tx, --mut, --bd y --ac de generar_dashboard.py).
// Sin color dinámico de Android, para que la app y la web se parezcan.
private val Claro = lightColorScheme(
    primary = Color(0xFF2563EB), onPrimary = Color.White,
    primaryContainer = Color(0xFFDBE7FE), onPrimaryContainer = Color(0xFF0F172A),
    background = Color(0xFFF5F6F8), onBackground = Color(0xFF0F172A),
    surface = Color.White, onSurface = Color(0xFF0F172A),
    surfaceVariant = Color(0xFFF1F3F6), onSurfaceVariant = Color(0xFF4B5563),
    surfaceContainer = Color.White, outline = Color(0xFFE5E7EB), outlineVariant = Color(0xFFE5E7EB),
)
private val Oscuro = darkColorScheme(
    primary = Color(0xFF6EA0FF), onPrimary = Color(0xFF0B0E13),
    primaryContainer = Color(0xFF1E2A44), onPrimaryContainer = Color(0xFFE8ECF2),
    background = Color(0xFF0B0E13), onBackground = Color(0xFFE8ECF2),
    surface = Color(0xFF141922), onSurface = Color(0xFFE8ECF2),
    surfaceVariant = Color(0xFF1B212C), onSurfaceVariant = Color(0xFFA8B3C2),
    surfaceContainer = Color(0xFF141922), outline = Color(0xFF232A35), outlineVariant = Color(0xFF232A35),
)

/** Colores de estado del dashboard (--ok, --warn, --bad, --neutral) en claro y en oscuro. */
@Composable
fun colorEstado(estado: String): Color {
    val o = isSystemInDarkTheme()
    return Color(when (estado) {
        "ok" -> if (o) 0xFF22C55E else 0xFF16A34A
        "warn" -> if (o) 0xFFEAB308 else 0xFFD97706
        "bad" -> if (o) 0xFFEF4444 else 0xFFDC2626
        else -> 0xFF94A3B8
    })
}

@Composable
fun TemaEntrenamientos(contenido: @Composable () -> Unit) {
    MaterialTheme(colorScheme = if (isSystemInDarkTheme()) Oscuro else Claro, content = contenido)
}
