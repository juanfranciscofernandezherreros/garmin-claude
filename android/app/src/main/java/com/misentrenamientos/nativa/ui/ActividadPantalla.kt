package com.misentrenamientos.nativa.ui

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.detectTapGestures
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
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Button
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.drawText
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.rememberTextMeasurer
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.misentrenamientos.nativa.datos.ActLista
import com.misentrenamientos.nativa.datos.Actividad
import com.misentrenamientos.nativa.datos.Combo
import com.misentrenamientos.nativa.datos.Datos
import com.misentrenamientos.nativa.datos.colorDe
import java.time.LocalDate

/** Actividad: periodo, tipo, totales, volumen semanal, por tipo, calendario y lista (como renderLs() del dashboard, spec 0034). */
@Composable
fun ActividadPantalla(d: Datos, modifier: Modifier, abrir: (Long) -> Unit) {
    val a = d.actividad
    if (a == null) { Column(modifier.padding(16.dp)) { Secundario("No hay actividades.") }; return }
    var dias by rememberSaveable { mutableIntStateOf(0) }
    var tipo by rememberSaveable { mutableStateOf("all") }
    var met by rememberSaveable { mutableStateOf("km") }
    var orden by rememberSaveable { mutableStateOf("date") }
    var q by rememberSaveable { mutableStateOf("") }
    var cuantos by rememberSaveable { mutableIntStateOf(20) }
    val periodo = a.periodos.firstOrNull { it.dias == dias } ?: a.periodos.last()
    val combo: Combo = periodo.combos[tipo] ?: periodo.combos["all"] ?: return
    // Lista de 20 en 20 (spec 0029): vuelve a 20 al cambiar periodo, tipo, orden o búsqueda
    LaunchedEffect(dias, tipo, orden, q) { cuantos = 20 }
    // Búsqueda por nombre, tipo o lugar: la misma regla que buscarActividades() de ui/actividad.js
    val lista = combo.orden[orden].orEmpty().mapNotNull { a.act(it) }.filter { r ->
        q.isBlank() || (r.nombre + a.tipo(r.tipo).nombre + r.lugar).lowercase().contains(q.lowercase())
    }
    LazyColumn(
        modifier.fillMaxSize(),
        contentPadding = PaddingValues(16.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        item { Text("Actividad", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold) }
        item {
            Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                    listOf(30 to "30 días", 90 to "90 días", 0 to "Todo").forEach { (n, t) ->
                        Boton(t, n == dias) { dias = n; if (a.periodos.first { it.dias == n }.combos[tipo] == null) tipo = "all" }
                    }
                }
                Row(Modifier.horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                    Boton("Todos ${periodo.total}", tipo == "all") { tipo = "all" }
                    periodo.tipos.forEach { t -> Boton("${a.tipo(t.tipo).nombre} ${t.n}", tipo == t.tipo, colorDe(a.tipo(t.tipo).color)) { tipo = t.tipo } }
                }
            }
        }
        item {
            val T = combo.totales
            Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    Kpi("${T.n}", "Entrenamientos · ${T.dias} días activos", Modifier.weight(1f))
                    Kpi(fN(T.km, 0) + " km", "Distancia total", Modifier.weight(1f))
                }
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    Kpi(fN(T.horas, 1) + " h", "Tiempo total · ${nf(Math.round(T.kcal).toDouble())} kcal", Modifier.weight(1f))
                    Kpi(if (T.rk > 0) fP(T.rk / T.rt) + " /km" else "–", "Ritmo medio carrera · ${T.carreras} carreras", Modifier.weight(1f))
                }
            }
        }
        item {
            Tarjeta {
                Etiqueta("Volumen semanal")
                Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                    listOf("km" to "km", "h" to "horas", "n" to "sesiones").forEach { (m, t) -> Boton(t, m == met) { met = m } }
                }
                val S = combo.semanas[met].orEmpty()
                val f: (Double) -> String = when (met) { "km" -> { v -> fR(Math.round(v * 10) / 10.0) + " km" }; "h" -> { v -> fR(Math.round(v * 10) / 10.0) + " h" }; else -> { v -> "${Math.round(v)}" } }
                Barras(S.map { s -> Barra(s.lunes.substring(8) + "/" + s.lunes.substring(5, 7), s.valor, MaterialTheme.colorScheme.primary, "Semana del ${fechaCorta(s.lunes)} · ${f(s.valor)}") },
                    fmt = { if (met == "n") "${Math.round(it)}" else "" }, paso = maxOf(1, S.size / 6))
            }
        }
        item {
            Tarjeta {
                Etiqueta("Por tipo (tiempo)")
                if (combo.porTipo.isEmpty()) Secundario("Sin datos")
                combo.porTipo.forEach { p ->
                    val t = a.tipo(p.tipo)
                    Column {
                        Row(Modifier.fillMaxWidth()) {
                            Text("${t.icono} ${t.nombre}", modifier = Modifier.weight(1f))
                            Secundario("${fN(p.seg / 3600, 1)} h · ${Math.round(p.pct)}%")
                        }
                        Box(Modifier.fillMaxWidth().height(7.dp).clip(RoundedCornerShape(4.dp)).background(MaterialTheme.colorScheme.outline)) {
                            Box(Modifier.fillMaxWidth((p.pct / 100).toFloat()).height(7.dp).clip(RoundedCornerShape(4.dp)).background(colorDe(t.color)))
                        }
                    }
                }
            }
        }
        item { CalendarioActividad(a, combo, abrir) }
        item {
            Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                OutlinedTextField(q, { q = it }, Modifier.fillMaxWidth(), placeholder = { Text("Buscar por nombre, tipo o lugar…") }, singleLine = true)
                Row(Modifier.horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                    listOf("date" to "Más recientes", "dist" to "Mayor distancia", "dur" to "Mayor duración", "cal" to "Más calorías").forEach { (o, t) -> Boton(t, o == orden) { orden = o } }
                }
            }
        }
        if (lista.isEmpty()) item { Tarjeta { Secundario("Nada que mostrar") } }
        items(lista.take(cuantos), key = { it.id }) { r -> FilaActividad(a, r) { abrir(r.id) } }
        val resto = lista.size - cuantos
        if (resto > 0) item {
            Box(Modifier.fillMaxWidth(), contentAlignment = Alignment.Center) {
                Button(onClick = { cuantos += 20 }) { Text("Ver ${minOf(20, resto)} más (quedan $resto)") }
            }
        }
    }
}

/** Botón de filtro (chip): activo con el color de fondo del tema. */
@Composable
fun Boton(texto: String, activo: Boolean, punto: androidx.compose.ui.graphics.Color? = null, onClick: () -> Unit) {
    Row(
        Modifier.clip(RoundedCornerShape(50))
            .background(if (activo) MaterialTheme.colorScheme.primaryContainer else MaterialTheme.colorScheme.surfaceVariant)
            .clickable(onClick = onClick).padding(horizontal = 12.dp, vertical = 7.dp),
        verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(5.dp),
    ) {
        if (punto != null) Box(Modifier.size(8.dp).clip(RoundedCornerShape(50)).background(punto))
        Text(texto, fontSize = 13.sp, fontWeight = if (activo) FontWeight.Bold else FontWeight.Normal,
            color = if (activo) MaterialTheme.colorScheme.onPrimaryContainer else MaterialTheme.colorScheme.onSurfaceVariant)
    }
}

/** Una actividad de la lista: icono, nombre, fecha y hora, distancia, tiempo, ritmo (si es carrera) y FC. */
@Composable
fun FilaActividad(a: Actividad, r: ActLista, onClick: () -> Unit) {
    val t = a.tipo(r.tipo)
    Tarjeta(Modifier.clickable(onClick = onClick)) {
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
            Box(Modifier.size(40.dp).clip(RoundedCornerShape(12.dp)).background(colorDe(t.color).copy(alpha = 0.16f)), contentAlignment = Alignment.Center) {
                Text(t.icono, fontSize = 18.sp)
            }
            Column(Modifier.weight(1f)) {
                Text(r.nombre.ifEmpty { t.nombre }, fontWeight = FontWeight.SemiBold, maxLines = 1)
                Secundario("${fechaCorta(r.inicio.take(10))} · ${r.inicio.substring(11, 16)} · ${t.nombre}")
            }
        }
        Row(horizontalArrangement = Arrangement.spacedBy(16.dp)) {
            if (r.distancia > 0) Dato(fN(r.distancia / 1000, 2), "km")
            Dato(fT(r.duracion), "tiempo")
            if (r.carrera) Dato(fP(r.velocidad), "/km")
            r.fc?.let { if (it > 0) Dato("${Math.round(it)}", "bpm") }
        }
    }
}

@Composable
private fun Dato(valor: String, texto: String) {
    Row(verticalAlignment = Alignment.Bottom, horizontalArrangement = Arrangement.spacedBy(3.dp)) {
        Text(valor, fontWeight = FontWeight.Bold)
        Text(texto, fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
    }
}

/** Calendario de actividad: una casilla por día (lunes arriba), más intensa cuantos más minutos. Toca un día para verlo. */
@Composable
private fun CalendarioActividad(a: Actividad, c: Combo, abrir: (Long) -> Unit) {
    val desde = LocalDate.parse(c.calendario.desde)
    val hasta = LocalDate.parse(c.calendario.hasta)
    val minutos = c.calendario.dias.associateBy { it.fecha }
    val semanas = ((hasta.toEpochDay() - desde.toEpochDay()) / 7 + 1).toInt()
    val celda = 16.dp; val hueco = 3.dp
    var tocado by remember(c) { mutableStateOf<String?>(null) }
    val activo = MaterialTheme.colorScheme.primary
    val vacio = MaterialTheme.colorScheme.outline
    val texto = MaterialTheme.colorScheme.onSurfaceVariant
    val medidor = rememberTextMeasurer()
    val scroll = rememberScrollState()
    // Empieza en la semana actual (a la derecha), como el calendario del dashboard en el móvil
    LaunchedEffect(c) { scroll.scrollTo(scroll.maxValue) }
    Tarjeta {
        Etiqueta("Calendario de actividad")
        Row(Modifier.horizontalScroll(scroll)) {
            Canvas(
                Modifier.width((celda + hueco) * semanas + 20.dp).height((celda + hueco) * 7).pointerInput(c) {
                    detectTapGestures { p ->
                        val w = ((p.x - 20.dp.toPx()) / (celda + hueco).toPx()).toInt(); val dd = (p.y / (celda + hueco).toPx()).toInt()
                        val f = desde.plusDays((w * 7 + dd).toLong())
                        if (w >= 0 && dd in 0..6 && !f.isAfter(hasta)) tocado = f.toString()
                    }
                },
            ) {
                val cs = celda.toPx(); val gp = hueco.toPx(); val x0 = 20.dp.toPx()
                listOf("L", "", "X", "", "V", "", "D").forEachIndexed { i, l ->
                    if (l.isNotEmpty()) drawText(medidor.measure(l, TextStyle(fontSize = 10.sp, color = texto)), topLeft = Offset(0f, i * (cs + gp)))
                }
                for (w in 0 until semanas) for (dd in 0..6) {
                    val f = desde.plusDays((w * 7 + dd).toLong())
                    if (f.isAfter(hasta)) continue
                    val m = minutos[f.toString()]
                    drawRoundRect(if (m != null && m.min > 0) activo.copy(alpha = m.opacidad.toFloat()) else vacio.copy(alpha = 0.5f),
                        topLeft = Offset(x0 + w * (cs + gp), dd * (cs + gp)), size = Size(cs, cs), cornerRadius = CornerRadius(3.dp.toPx()))
                }
            }
        }
        tocado?.let { f ->
            val m = minutos[f]?.min ?: 0.0
            val del = a.lista.filter { it.inicio.startsWith(f) }
            Row(verticalAlignment = Alignment.CenterVertically) {
                Secundario("${fechaCorta(f)} · " + if (m > 0) "${Math.round(m)} min de actividad" else "Descanso", Modifier.weight(1f))
                if (del.isNotEmpty()) Text("Ver →", color = MaterialTheme.colorScheme.primary, fontWeight = FontWeight.SemiBold,
                    modifier = Modifier.clickable { abrir(del.first().id) })
            }
        } ?: Secundario("Toca un día para ver su actividad")
    }
}
