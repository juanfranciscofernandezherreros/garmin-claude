package com.misentrenamientos.nativa.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Button
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.misentrenamientos.nativa.datos.ComidaHoy
import com.misentrenamientos.nativa.datos.colorDe
import com.misentrenamientos.nativa.datos.Datos
import com.misentrenamientos.nativa.datos.Dif
import com.misentrenamientos.nativa.datos.Pasos
import com.misentrenamientos.nativa.datos.Recuperacion
import com.misentrenamientos.nativa.datos.Sincronizacion

/** Hoy: las mismas tarjetas y en el mismo orden que renderHoy() del dashboard (spec 0034). */
@Composable
fun HoyPantalla(d: Datos, modifier: Modifier, abrir: (String) -> Unit, abrirActividad: (Long) -> Unit, verNutricion: () -> Unit) {
    val hoy = d.hoyLocal
    val r = d.salud?.recuperacion
    val p = d.salud?.pasos
    LazyColumn(
        modifier.fillMaxSize(),
        contentPadding = PaddingValues(16.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        d.salud?.sincronizacion?.let { s -> item { UltimaSincronizacion(s) } }
        item { SesionHoy(d, hoy, abrir, abrirActividad) }
        if (r != null) item { Valoracion(r) }
        item { QueHacer(d, hoy) }
        // La comida es la del día de la generación: en otro día no se enseña como si fuera la de hoy
        d.comidaHoy?.takeIf { hoy == d.hoy }?.let { c -> item { QueComerHoy(c, verNutricion) } }
        item {
            Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                ProximaCarrera(d, hoy, Modifier.weight(1f))
                EstaSemana(d, hoy, Modifier.weight(1f))
            }
        }
        if (r != null) item { ComoEstas(r) }
        if (p != null) item { PasosHoy(p) }
        item { Secundario("Datos del ${generadoTexto(d.generado)}. Se actualizan al compilar la app.") }
    }
}

/** Cuándo se habló con Garmin por última vez (syncLinea() del dashboard, spec 0052). */
@Composable
private fun UltimaSincronizacion(s: Sincronizacion) {
    Column {
        Secundario(s.texto)
        s.aviso?.let { Text("⚠️ $it", fontSize = 13.sp, fontWeight = FontWeight.Bold, color = colorEstado("warn")) }
    }
}

/** La sesión que enseña la tarjeta Hoy: la de mañana si la de hoy está hecha (tarjetaHoy() de ui/plan.js). */
private fun sesionVisible(d: Datos, hoy: String): Pair<com.misentrenamientos.nativa.datos.Dia?, Boolean> {
    val deHoy = d.dia(hoy)
    val manana = if (deHoy?.hecho == true) d.dia(java.time.LocalDate.parse(hoy).plusDays(1).toString()) else null
    return (manana ?: deHoy) to (manana != null)
}

/** «Qué hacer»: los pasos de esa sesión, como en la ficha del día (spec 0052). */
@Composable
private fun QueHacer(d: Datos, hoy: String) {
    val (dia, esManana) = sesionVisible(d, hoy)
    if (dia == null || dia.pasos.isEmpty()) return
    Tarjeta(borde = dia.colorUi) {
        Etiqueta("Qué hacer")
        Secundario("${if (esManana) "Mañana" else "Hoy"} · ${dia.titulo}")
        dia.pasos.forEachIndexed { i, p ->
            if (i > 0) HorizontalDivider(color = MaterialTheme.colorScheme.outline)
            Column(Modifier.fillMaxWidth()) {
                Text(p.titulo, color = dia.colorUi, fontWeight = FontWeight.SemiBold, style = MaterialTheme.typography.bodyLarge)
                Text(p.texto, style = MaterialTheme.typography.bodyMedium)
            }
        }
    }
}

/** «Qué comer hoy»: tipo de día, cifras y menú de ejemplo (spec 0053). */
@Composable
private fun QueComerHoy(c: ComidaHoy, verNutricion: () -> Unit) {
    val col = colorDe(c.col)
    Tarjeta(borde = col) {
        Etiqueta("Qué comer hoy")
        Secundario(c.tipo)
        c.kp.chunked(2).forEach { fila ->
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                fila.forEach { Kpi(it[0], it[1], Modifier.weight(1f)) }
            }
        }
        c.sinDeficit?.let { Secundario("➕ $it") }
        c.menu.forEachIndexed { i, m ->
            if (i > 0) HorizontalDivider(color = MaterialTheme.colorScheme.outline)
            Column(Modifier.fillMaxWidth()) {
                Text(m[0], color = col, fontWeight = FontWeight.SemiBold, style = MaterialTheme.typography.bodyLarge)
                Text(m[1], style = MaterialTheme.typography.bodyMedium)
            }
        }
        Secundario(c.aviso)
        androidx.compose.material3.TextButton(onClick = verNutricion) { Text("Ver Nutrición") }
    }
}

@Composable
private fun SesionHoy(d: Datos, hoy: String, abrir: (String) -> Unit, abrirActividad: (Long) -> Unit) {
    // Como tarjetaHoy() de ui/plan.js (spec 0043): con lo de hoy hecho, se enseña mañana
    val (dia, esManana) = sesionVisible(d, hoy)
    Tarjeta(borde = dia?.colorUi ?: MaterialTheme.colorScheme.outline) {
        Etiqueta("${if (esManana) "Mañana" else "Hoy"} · ${fechaCorta(dia?.fecha ?: hoy)}")
        if (dia == null) {
            Text("Fuera del plan", style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold)
            return@Tarjeta
        }
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
            IconoDia(dia)
            Column {
                Text(dia.titulo, style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold)
                Secundario((if (dia.km > 0) "${num(dia.km)} km · " else "") + "${dia.comida?.kcal ?: ""} kcal")
            }
        }
        Button(onClick = { abrir(dia.fecha) }) { Text("Ver sesión") }
        if (esManana) {
            // Todas las actividades de hoy en orden de realización
            Secundario("✓ Hoy hecho:")
            d.hechasDe(hoy).sortedBy { it.hora }.forEach { h ->
                androidx.compose.material3.TextButton(onClick = { abrirActividad(h.id) }) { Text(h.texto) }
            }
            androidx.compose.material3.TextButton(onClick = { abrir(hoy) }) { Text("Ver el plan de hoy") }
        }
    }
}

/** «Recuperación · ¿entreno como está previsto?» (ver de recovery()). */
@Composable
private fun Valoracion(r: Recuperacion) {
    val col = colorEstado(r.estado)
    Tarjeta(borde = col) {
        Etiqueta("Recuperación · ¿entreno como está previsto?")
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
            Punto(col, 14)
            Text(r.titulo, fontSize = 18.sp, fontWeight = FontWeight.Bold)
        }
        Secundario(if (r.motivos.isNotEmpty()) "Motivo: " + r.motivos.joinToString(" · ") else r.texto)
        r.faltan?.let { Secundario("⚠️ $it") }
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
        if (s == null) { Secundario("Fuera del plan"); return@Tarjeta }
        // Igual que hero() del dashboard: km de carrera hechos frente a los previstos de la semana
        val fechas = d.diasDeSemana(s)
        val hecho = fechas.flatMap { d.hechasDe(it) }.filter { esCarrera(it.tipo) }.sumOf { it.km }
        // Como kmPlanSemana() de ui/plan.js (spec 0045): el total semanal del plan
        val plan = d.semanas.firstOrNull { it.lunes == fechas.first() }?.km ?: fechas.sumOf { d.dia(it)?.km ?: 0.0 }
        Text("${String.format(ES, "%.1f", hecho)} de ${Math.round(plan)} km", style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.Bold)
        LinearProgressIndicator(
            progress = { if (plan > 0) (hecho / plan).toFloat().coerceIn(0f, 1f) else 0f },
            modifier = Modifier.fillMaxWidth().height(6.dp).clip(RoundedCornerShape(3.dp)),
        )
        // Última actividad, como en el dashboard
        val ultima = d.hechas.keys.maxOrNull()?.let { f -> d.hechasDe(f).maxByOrNull { it.hora }?.let { f to it } }
        if (ultima != null) Secundario("Última actividad: ${ultima.second.nombre.ifEmpty { tipoActividad(ultima.second.tipo).first }} · ${fechaCorta(ultima.first)}")
    }
}

/** «Cómo estás»: sueño, VFC nocturna, pulso en reposo y Body Battery (rest de recovery()), en dos columnas como en el móvil. */
@Composable
private fun ComoEstas(r: Recuperacion) {
    val celdas = buildList<@Composable () -> Unit> {
        r.sueno?.let { s ->
            add {
                Celda("Sueño · " + (if (s.fresca) "anoche" else fdS(s.fecha)), fH(s.h), null,
                    (if (s.pts != null) "puntuación ${fR(s.pts)}/100 · " else "") + "profundo ${fH(s.profundo_h)} · REM ${fH(s.rem_h)}", s.dif, " h")
            }
        }
        r.vfc?.let { v ->
            add {
                Celda("VFC nocturna · " + (if (v.fresca) "anoche" else fdS(v.fecha)), fR(v.ms), "ms",
                    v.estado + (if (v.baja != null) " · tu rango ${fR(v.baja)}–${fR(v.alta)} ms" else ""),
                    null, "", extra = v.media7?.let { "media 7 días: ${fR(it)} ms" })
            }
        }
        r.pulso?.let { p ->
            add {
                Celda("Pulso en reposo · " + (if (p.fresca) "hoy" else fdS(p.fecha)), fR(p.ppm), "ppm", p.media7?.let { "media 7 días: ${Math.round(it)} ppm" } ?: "", p.dif, " ppm")
            }
        }
        add {
            val b = r.bb
            Celda("Body Battery · " + (if (b.fresca) "hoy" else b.fecha?.let { fdS(it) } ?: "sin datos"), fR(b.valor), null,
                (if (b.despertar) "al despertar" else if (b.fresca) "máx. de hoy" else "máx. del día") + " · mín. ${fR(b.min)}", null, "",
                extra = b.estresAyer?.let { "estrés medio ayer: ${fR(it)}" })
        }
    }
    Tarjeta {
        Etiqueta("Cómo estás")
        celdas.chunked(2).forEachIndexed { i, fila ->
            if (i > 0) HorizontalDivider(color = MaterialTheme.colorScheme.outline)
            Row(horizontalArrangement = Arrangement.spacedBy(16.dp)) {
                fila.forEach { c -> Column(Modifier.weight(1f)) { c() } }
                if (fila.size == 1) Column(Modifier.weight(1f)) {}
            }
        }
    }
}

@Composable
private fun Celda(titulo: String, valor: String, unidad: String?, sub: String, dif: Dif?, u: String, extra: String? = null) {
    Column(verticalArrangement = Arrangement.spacedBy(2.dp)) {
        Text(titulo, fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
        Row(verticalAlignment = Alignment.Bottom) {
            Text(valor, fontSize = 26.sp, fontWeight = FontWeight.Bold)
            if (unidad != null) Text(" $unidad", fontSize = 16.sp, color = MaterialTheme.colorScheme.onSurfaceVariant,
                modifier = Modifier.padding(bottom = 3.dp))
        }
        if (sub.isNotEmpty()) Text(sub, fontSize = 13.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
        DifMedia(dif, u)
        if (extra != null) Text(extra, fontSize = 13.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
    }
}

/** «+1,8 h vs media 7 días» en verde o rojo, como cmp() del dashboard. */
@Composable
private fun DifMedia(x: Dif?, u: String) {
    if (x == null) return
    if (x.d == 0.0) { Text("= media 7 días", fontSize = 13.sp, color = MaterialTheme.colorScheme.onSurfaceVariant); return }
    Text("${if (x.d > 0) "+" else "−"}${fR(Math.abs(x.d))}$u vs media 7 días", fontSize = 13.sp,
        color = colorEstado(if (x.bueno) "ok" else "bad"))
}

/** «Pasos y calorías» de daily(). */
@Composable
private fun PasosHoy(p: Pasos) {
    Tarjeta {
        Etiqueta("Pasos y calorías · ${fechaCorta(p.fecha)}")
        FilaGrande(nf(p.pasos), "pasos de ${nf(p.objetivo)}")
        LinearProgressIndicator(
            progress = { (p.pct / 100).toFloat().coerceIn(0f, 1f) },
            color = if (p.pasos >= p.objetivo) colorEstado("ok") else MaterialTheme.colorScheme.primary,
            modifier = Modifier.fillMaxWidth().height(6.dp).clip(RoundedCornerShape(3.dp)),
        )
        FilaGrande(nf(p.kcal), p.textoKcal)
        Secundario("${nf(p.kcal_activas)} activas + ${nf(p.kcal - p.kcal_activas)} en reposo" + (p.enCurso?.let { " · $it" } ?: ""))
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            Kpi(nf(p.pasos7), "pasos/día · 7 días", Modifier.weight(1f))
            Kpi(nf(p.kcal7), "kcal/día · 7 días", Modifier.weight(1f))
            Kpi("${p.diasObjetivo}/${p.dias}", "días con objetivo (30 d)", Modifier.weight(1f))
        }
    }
}

@Composable
private fun FilaGrande(valor: String, texto: String) {
    Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.Bottom) {
        Text(valor, fontSize = 28.sp, fontWeight = FontWeight.Bold, modifier = Modifier.weight(1f))
        Secundario(texto)
    }
}

@Composable
fun Kpi(valor: String, texto: String, modifier: Modifier = Modifier) {
    Column(modifier.clip(RoundedCornerShape(10.dp)).background(MaterialTheme.colorScheme.surfaceVariant).padding(10.dp)) {
        Text(valor, fontSize = 18.sp, fontWeight = FontWeight.Bold)
        Text(texto, fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
    }
}
