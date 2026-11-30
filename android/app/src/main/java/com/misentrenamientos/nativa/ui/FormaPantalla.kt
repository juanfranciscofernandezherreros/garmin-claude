package com.misentrenamientos.nativa.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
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
import com.misentrenamientos.nativa.datos.EquilibrioCarga
import com.misentrenamientos.nativa.datos.EstadoEntreno
import com.misentrenamientos.nativa.datos.Zapatillas
import com.misentrenamientos.nativa.datos.Forma
import com.misentrenamientos.nativa.datos.KpiUmbral
import com.misentrenamientos.nativa.datos.Record
import com.misentrenamientos.nativa.datos.colorDe
import java.time.LocalDate
import java.time.format.DateTimeFormatter

/** Forma: las mismas tarjetas y en el mismo orden que renderRd() del dashboard (spec 0034). */
@Composable
fun FormaPantalla(d: Datos, modifier: Modifier) {
    val f = d.forma
    LazyColumn(
        modifier.fillMaxSize(),
        contentPadding = PaddingValues(16.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        item { Text("Forma", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold) }
        if (f == null) { item { Tarjeta { Secundario("No hay datos de forma.") } }; return@LazyColumn }
        item { TarjetaZapatillas(f.zapatillas, d.hoyLocal) }
        item { TarjetaEstado(f.estado, d.hoyLocal) }
        item { TarjetaEquilibrio(f.equilibrio, d.hoyLocal) }
        f.umbral?.let { u ->
            item {
                Tarjeta(borde = Color(0xFFF97316)) {
                    Etiqueta("Umbral de lactato · estimación de Garmin")
                    Secundario("Última actualización ${fechaCorta(u.fecha)} · ${u.mediciones} mediciones")
                    Secundario("Ritmo, pulso y potencia que puedes mantener ~1 h. Garmin lo recalcula tras carreras exigentes; si el ritmo baja con la misma FC, estás mejorando.")
                }
            }
            u.kpis.forEach { k -> item { TarjetaUmbral(k, u.peso) } }
        }
        f.vo2?.let { v ->
            item {
                Tarjeta(borde = Color(0xFF0EA5E9)) {
                    Etiqueta("VO2 max · carrera")
                    Text(fR(v.valor), fontSize = 30.sp, fontWeight = FontWeight.Bold)
                    listOf(v.tresMeses to "en 3 meses", v.unAnyo to "en un año").forEach { (c, txt) ->
                        Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                            Text((if (c.d > 0) "+" else if (c.d < 0) "−" else "=") + (if (c.d != 0.0) fR(Math.abs(c.d)) else ""),
                                fontWeight = FontWeight.SemiBold, color = if (c.d > 0) colorEstado("ok") else if (c.d < 0) colorEstado("bad") else MaterialTheme.colorScheme.onSurfaceVariant)
                            Secundario("$txt (${fechaCorta(c.fecha)})")
                        }
                    }
                    Lineas(v.serie.map { diaX(it.fecha) }, listOf(Serie(v.serie.map { it.valor }, Color(0xFF0EA5E9), "VO2 max") { fN(it, 1) }),
                        { ejeFecha(it, true) }, alto = 140, puntos = true)
                }
            }
        }
        f.pred?.let { p ->
            item {
                Tarjeta(borde = Color(0xFF6366F1)) {
                    Etiqueta("Predicción de carrera · Garmin")
                    Fila(listOf("Distancia", "Tiempo", "Ritmo", "vs 3 meses", "vs 1 año"), cabecera = true)
                    p.filas.forEach { r ->
                        Fila(listOf(r.nombre, r.t?.let { fT(it) } ?: "–", r.t?.let { fP(r.metros / it) + " /km" } ?: "–",
                            difTiempo(r.tresMeses), difTiempo(r.unAnyo)),
                            colores = listOf(null, null, null, colorDif(r.tresMeses), colorDif(r.unAnyo)))
                    }
                    Secundario("Actualizada el ${fechaCorta(p.fecha)}. Objetivo del plan para la media: 2:15, que se revisa tras la tirada larga del 13/03. Garmin tiende a ser optimista: tómalo como techo, no como ritmo de carrera.")
                    if (p.serie.size > 1) {
                        Secundario("Evolución de la predicción de la media:")
                        Lineas(p.serie.map { diaX(it.fecha) }, listOf(Serie(p.serie.map { it.media?.let { m -> m / 60 } }, Color(0xFF6366F1), "Media maratón") { fT(it * 60) }),
                            { ejeFecha(it, true) }, alto = 140, invertir = true, puntos = true)
                    }
                }
            }
        }
        f.series?.let { s ->
            val x = s.inicio.map { diaX(it) }
            item {
                Tarjeta {
                    Etiqueta("Ritmo en carrera · media móvil 5")
                    Lineas(x, listOf(Serie(s.ritmo, Color(0x55F97316), "Ritmo", ::fmM), Serie(s.ritmoMedia, Color(0xFFF97316), "Media móvil", ::fmM)),
                        { ejeFecha(it) }, alto = 160, invertir = true)
                }
            }
            item {
                Tarjeta {
                    Etiqueta("FC media en carrera")
                    Lineas(x, listOf(Serie(s.fc, Color(0xFFEF4444), "FC media") { "${Math.round(it)} ppm" }), { ejeFecha(it) }, alto = 160)
                }
            }
            item {
                Tarjeta {
                    Etiqueta("Eficiencia · metros por latido")
                    Lineas(x, listOf(Serie(s.ef, Color(0x5516A34A), "Metros/latido") { fN(it, 2) + " m" },
                        Serie(s.efMedia, Color(0xFF16A34A), "Media móvil") { fN(it, 2) + " m" }), { ejeFecha(it) }, alto = 160)
                    Secundario("Más metros por latido = vas más rápido con el mismo pulso.")
                }
            }
        }
        item { MejoresMarcas(f) }
        item { Text("Recuperación y actividad diaria · 30 días", style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.Bold) }
        if (f.salud30.isNotEmpty()) {
            item {
                Tarjeta {
                    Etiqueta("Sueño · 30 días")
                    Barras(f.salud30.map { r ->
                        Barra(r.fecha.substring(8) + "/" + r.fecha.substring(5, 7), r.sueno_h ?: 0.0, colorEstado(r.nivel),
                            fdS(r.fecha) + if (r.sueno_h == null) " · sin datos" else " · ${fH(r.sueno_h)} · puntuación ${r.sueno_pts?.let { fR(it) } ?: "–"}")
                    }, fmt = { "" }, paso = 5)
                    Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                        listOf("ok" to "≥ 80 bueno", "warn" to "60–79 regular", "bad" to "< 60 flojo", "neutral" to "sin datos").forEach { (e, t) ->
                            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(3.dp)) {
                                Box(Modifier.size(8.dp).clip(RoundedCornerShape(2.dp)).background(colorEstado(e)))
                                Text(t, fontSize = 11.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                            }
                        }
                    }
                }
            }
            item {
                Tarjeta {
                    Etiqueta("VFC nocturna y pulso en reposo · 30 días")
                    Lineas(f.salud30.map { diaX(it.fecha) },
                        listOf(Serie(f.salud30.map { it.vfc }, Color(0xFF0EA5E9), "VFC") { "${Math.round(it)} ms" },
                            Serie(f.salud30.map { it.fc_reposo }, Color(0xFFEF4444), "FC reposo") { "${Math.round(it)} ppm" }),
                        { ejeFecha(it) }, alto = 170, puntos = true)
                }
            }
        }
        if (f.pasos30.isNotEmpty()) item { Pasos30Tarjeta(d, f) }
    }
}

@Composable
private fun TarjetaUmbral(k: KpiUmbral, peso: Double?) {
    val c = colorDe(k.color)
    val a = k.ultimo
    Tarjeta(borde = c) {
        Etiqueta("${k.nombre} en umbral")
        val (valor, unidad) = when (k.i) {
            1 -> fP(a.velocidad) to "/km"
            2 -> fR(a.fc) to "ppm"
            else -> fR(a.potencia) to "W"
        }
        Row(verticalAlignment = Alignment.Bottom) {
            Text(valor, fontSize = 30.sp, fontWeight = FontWeight.Bold)
            Text(" $unidad", fontSize = 16.sp, color = MaterialTheme.colorScheme.onSurfaceVariant, modifier = Modifier.padding(bottom = 4.dp))
        }
        if (k.i == 3 && peso != null && a.potencia != null) Secundario("${fN(a.potencia / peso, 2)} W/kg con ${fR(peso)} kg")
        k.anterior?.let { CambioUmbral(k, it.v, "desde el ${fechaCorta(it.fecha)}") }
        k.inicio?.let { CambioUmbral(k, it.v, "desde el ${fechaCorta(it.fecha)}") }
        Lineas(k.serie.map { diaX(it.fecha) },
            listOf(Serie(k.serie.map { it.y }, c, k.nombre) { v -> when (k.i) { 1 -> fmM(v) + " /km"; 2 -> "${Math.round(v)} ppm"; else -> "${Math.round(v)} W" } }),
            { ejeFecha(it, true) }, alto = 140, invertir = k.i == 1, puntos = true)
    }
}

/** Cambio del umbral (ch() de ltCard): en ritmo, s/km (menos es mejor); en potencia, más es mejor; en FC, neutro. */
@Composable
private fun CambioUmbral(k: KpiUmbral, v: Double, txt: String) {
    Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
        if (v == 0.0) { Secundario("= $txt"); return@Row }
        val u = when (k.i) { 1 -> " s/km"; 2 -> " ppm"; else -> " W" }
        val bueno = when (k.mejor) { "menos" -> v < 0; "mas" -> v > 0; else -> null }
        Text((if (v > 0) "+" else "−") + fR(Math.abs(v)) + u, fontWeight = FontWeight.SemiBold,
            color = when (bueno) { null -> MaterialTheme.colorScheme.onSurfaceVariant; true -> colorEstado("ok"); false -> colorEstado("bad") })
        Secundario(txt)
    }
}

private fun difTiempo(d: Double?): String = if (d == null) "–" else (if (d < 0) "−" else if (d > 0) "+" else "") + fT(Math.abs(d))

@Composable
private fun colorDif(d: Double?): Color? = when {
    d == null -> null
    d < 0 -> colorEstado("ok")
    d > 0 -> colorEstado("bad")
    else -> MaterialTheme.colorScheme.onSurfaceVariant
}

/** Fila de tabla con columnas de igual ancho. */
@Composable
fun Fila(celdas: List<String>, cabecera: Boolean = false, colores: List<Color?> = emptyList(), pesos: List<Float> = emptyList()) {
    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(4.dp)) {
        celdas.forEachIndexed { i, c ->
            Text(c, modifier = Modifier.weight(pesos.getOrElse(i) { 1f }),
                fontSize = if (cabecera) 11.sp else 13.sp,
                fontWeight = if (cabecera || i == 0) FontWeight.SemiBold else FontWeight.Normal,
                color = colores.getOrNull(i) ?: if (cabecera) MaterialTheme.colorScheme.onSurfaceVariant else MaterialTheme.colorScheme.onSurface)
        }
    }
}

/** Mejores marcas: botones por distancia con la mejor, tabla de las 10 mejores y récords (como renderRd()). */
@Composable
private fun MejoresMarcas(f: Forma) {
    var sel by rememberSaveable { mutableStateOf(f.marcas.firstOrNull()?.nombre) }
    Tarjeta {
        Etiqueta("Mejores marcas · ≈ = estimado proporcional")
        if (f.marcas.isEmpty()) { Secundario("Sin carreras"); return@Tarjeta }
        Row(Modifier.horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
            f.marcas.forEach { m ->
                val on = m.nombre == sel
                Text("${m.nombre}  ${if (m.top[0].aprox) "≈ " else ""}${fT(m.top[0].t)}",
                    fontSize = 13.sp, fontWeight = if (on) FontWeight.Bold else FontWeight.Normal,
                    color = if (on) MaterialTheme.colorScheme.onPrimaryContainer else MaterialTheme.colorScheme.onSurfaceVariant,
                    modifier = Modifier.clip(RoundedCornerShape(50))
                        .background(if (on) MaterialTheme.colorScheme.primaryContainer else MaterialTheme.colorScheme.surfaceVariant)
                        .clickable { sel = m.nombre }.padding(horizontal = 12.dp, vertical = 6.dp))
            }
        }
        val cur = f.marcas.firstOrNull { it.nombre == sel } ?: f.marcas.first()
        Fila(listOf("#", "Tiempo", "Ritmo", "Fecha", "Distancia"), cabecera = true, pesos = listOf(.5f, 1f, 1f, 1.1f, 1f))
        cur.top.forEachIndexed { i, e ->
            HorizontalDivider(color = MaterialTheme.colorScheme.outline)
            Column {
                Fila(listOf(listOf("🥇", "🥈", "🥉").getOrElse(i) { "${i + 1}" }, (if (e.aprox) "≈ " else "") + fT(e.t),
                    fP(cur.metros / e.t) + " /km", fechaCorta(e.fecha.take(10)), fN(e.km, 2) + " km"), pesos = listOf(.5f, 1f, 1f, 1.1f, 1f))
                if (e.nombre.isNotEmpty()) Text(e.nombre, fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant, maxLines = 1)
            }
        }
        val R = f.records
        val recs = listOfNotNull(
            R.larga?.let { Triple("Carrera más larga", fN(it.valor, 2) + " km", it) },
            R.ritmo?.let { Triple("Mejor ritmo ≥5 km", fP(it.valor) + " /km", it) },
            R.desnivel?.let { Triple("Mayor desnivel", "${Math.round(it.valor)} m", it) },
            R.calorias?.let { Triple("Más calorías", "${Math.round(it.valor)} kcal", it) },
            R.vo2?.let { Triple("Mejor VO2 max", fR(it.valor), it) },
        )
        recs.chunked(2).forEach { fila ->
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                fila.forEach { (t, v, r: Record) -> Kpi(v, "$t · ${fechaCorta(r.fecha.take(10))}", Modifier.weight(1f)) }
                if (fila.size == 1) Column(Modifier.weight(1f)) {}
            }
        }
    }
}

/** Pasos y calorías · 30 días: tabla, gráfica de pasos o de calorías (dailyHist() y dailyChart()). */
@Composable
private fun Pasos30Tarjeta(d: Datos, f: Forma) {
    var modo by rememberSaveable { mutableIntStateOf(0) }
    Tarjeta {
        Etiqueta("Pasos y calorías · 30 días")
        Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
            listOf(0 to "tabla", 1 to "gráfica pasos", 3 to "gráfica calorías").forEach { (m, t) ->
                val on = m == modo
                Text(t, fontSize = 13.sp, fontWeight = if (on) FontWeight.Bold else FontWeight.Normal,
                    color = if (on) MaterialTheme.colorScheme.onPrimaryContainer else MaterialTheme.colorScheme.onSurfaceVariant,
                    modifier = Modifier.clip(RoundedCornerShape(50))
                        .background(if (on) MaterialTheme.colorScheme.primaryContainer else MaterialTheme.colorScheme.surfaceVariant)
                        .clickable { modo = m }.padding(horizontal = 12.dp, vertical = 6.dp))
            }
        }
        val S = f.pasos30
        when (modo) {
            0 -> {
                Fila(listOf("Fecha", "Pasos", "%", "Kcal", "Activas", "Act."), cabecera = true, pesos = listOf(1.3f, 1f, .7f, 1f, .9f, .9f))
                S.reversed().forEach { r ->
                    val pct = Math.round(r.pasos / r.objetivo * 100)
                    val ok = r.pasos >= r.objetivo
                    HorizontalDivider(color = MaterialTheme.colorScheme.outline)
                    Fila(listOf(fdS(r.fecha), nf(r.pasos), "$pct%", nf(r.kcal), nf(r.kcal_activas),
                        d.hechasDe(r.fecha).joinToString(" ") { tipoActividad(it.tipo).second }),
                        colores = listOf(null, null, if (ok) colorEstado("ok") else null),
                        pesos = listOf(1.3f, 1f, .7f, 1f, .9f, .9f))
                }
            }
            1 -> Barras(S.map { r ->
                Barra(r.fecha.substring(8) + "/" + r.fecha.substring(5, 7), r.pasos, colorEstado(if (r.pasos >= r.objetivo) "ok" else "neutral"),
                    "${fechaCorta(r.fecha)} · ${nf(r.pasos)} pasos · objetivo ${nf(r.objetivo)}")
            }, fmt = { "" }, paso = 5)
            else -> Barras(S.map { r ->
                Barra(r.fecha.substring(8) + "/" + r.fecha.substring(5, 7), r.kcal, Color(0xFFF97316),
                    "${fechaCorta(r.fecha)} · ${nf(r.kcal)} kcal · ${nf(r.kcal_activas)} activas")
            }, fmt = { "" }, paso = 5)
        }
    }
}

// ---- Zapatillas, estado de entrenamiento y equilibrio de carga (garminCards() del dashboard, spec 0055)

private const val SIN_GARMIN = "Todavía no hay datos de Garmin. Aparecerán tras sincronizar."

@Composable
private fun DiaDelDato(fecha: String, hoy: String) {
    if (fecha == hoy) Secundario("Dato de hoy")
    else Text("⚠️ Dato del ${fechaCorta(fecha)}: no es de hoy", fontSize = 13.sp, color = colorEstado("warn"))
}

@Composable
private fun TarjetaZapatillas(z: Zapatillas?, hoy: String) {
    Tarjeta {
        Etiqueta("Zapatillas")
        if (z == null) { Secundario(SIN_GARMIN); return@Tarjeta }
        z.pares.forEach { p ->
            Text(p.nombre, fontWeight = FontWeight.Bold)
            Text(fN(p.km, 1) + " km" + (p.limite_km?.let { " de ${fR(it)}" } ?: ""), fontSize = 24.sp, fontWeight = FontWeight.Bold)
            p.pct?.let {
                LinearProgressIndicator(progress = { (it / 100).toFloat().coerceIn(0f, 1f) }, color = colorEstado(p.estado),
                    modifier = Modifier.fillMaxWidth().height(6.dp).clip(RoundedCornerShape(3.dp)))
            }
            p.actividades?.let { Secundario("$it actividades") }
            p.aviso?.let { Text("⚠️ $it", fontSize = 13.sp, fontWeight = FontWeight.SemiBold, color = colorEstado(p.estado)) }
        }
        DiaDelDato(z.fecha, hoy)
    }
}

@Composable
private fun TarjetaEstado(e: EstadoEntreno?, hoy: String) {
    Tarjeta {
        Etiqueta("Estado de entrenamiento")
        if (e == null) { Secundario(SIN_GARMIN); return@Tarjeta }
        Text(e.titulo, fontSize = 24.sp, fontWeight = FontWeight.Bold)
        DiaDelDato(e.fecha, hoy)
        e.filas.chunked(2).forEach { fila ->
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                fila.forEach { Kpi(it[0], it[1], Modifier.weight(1f)) }
                if (fila.size == 1) Column(Modifier.weight(1f)) {}
            }
        }
        Secundario("Valoración de Garmin; puede no coincidir con la del Resumen.")
    }
}

@Composable
private fun TarjetaEquilibrio(q: EquilibrioCarga?, hoy: String) {
    Tarjeta {
        Etiqueta("Equilibrio de carga · 4 semanas")
        if (q == null) { Secundario(SIN_GARMIN); return@Tarjeta }
        q.titulo?.let { Text(it, fontSize = 18.sp, fontWeight = FontWeight.Bold) }
        DiaDelDato(q.fecha, hoy)
        q.filas.forEach { f ->
            Row(Modifier.fillMaxWidth()) {
                Text(f.nombre, Modifier.weight(1f), fontWeight = FontWeight.Bold)
                Text(f.valor?.let { fR(it) } ?: "–")
            }
            LinearProgressIndicator(progress = { (f.pct / 100).toFloat().coerceIn(0f, 1f) }, color = colorEstado(f.estado),
                modifier = Modifier.fillMaxWidth().height(8.dp).clip(RoundedCornerShape(4.dp)))
            Secundario(f.situacion?.let { s -> s.replaceFirstChar { it.uppercase() } + " · objetivo ${fR(f.min ?: 0.0)}–${fR(f.max ?: 0.0)}" } ?: "Sin objetivo")
        }
    }
}
