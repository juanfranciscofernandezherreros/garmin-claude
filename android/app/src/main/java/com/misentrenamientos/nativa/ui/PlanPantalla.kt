package com.misentrenamientos.nativa.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.border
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
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.misentrenamientos.nativa.datos.Datos
import com.misentrenamientos.nativa.datos.PlanPestana
import com.misentrenamientos.nativa.datos.colorDe
import java.time.LocalDate
import java.time.YearMonth
import java.time.format.DateTimeFormatter

/** Plan: las mismas tarjetas y en el mismo orden que renderPl() del dashboard (spec 0034). */
@Composable
fun PlanPantalla(d: Datos, modifier: Modifier, abrir: (String) -> Unit = {}, abrirActividad: (Long) -> Unit = {}) {
    val p = d.planPestana
    if (p == null) { Column(modifier.padding(16.dp)) { Secundario("No hay plan.") }; return }
    LazyColumn(
        modifier.fillMaxSize(),
        contentPadding = PaddingValues(16.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        item { Text("Plan", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold) }
        item {
            Tarjeta(borde = MaterialTheme.colorScheme.primary) {
                Etiqueta("Para qué es este plan")
                Text(conNegritas(p.objetivo), fontSize = 16.sp, lineHeight = 24.sp)
                p.fases.forEachIndexed { i, f ->
                    Column(Modifier.fillMaxWidth().clip(RoundedCornerShape(10.dp)).background(MaterialTheme.colorScheme.background).padding(10.dp)) {
                        Secundario("${i + 1}. ${f.fechas}")
                        Text(f.nombre, fontWeight = FontWeight.Bold)
                        Secundario(f.texto)
                    }
                }
                p.semanaActual?.let { s ->
                    Text(conNegritas("Ahora estás en la <b>semana ${s.n}</b>, fase <b>${s.fase}</b>, con <b>${num(s.km)} km</b> de carrera previstos:"),
                        fontSize = 13.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    Text(conNegritas(s.dias.joinToString(" · ") { x -> "<b>${x.d}</b> ${x.label}" + (if (x.km > 0) " (${num(x.km)} km)" else "") }),
                        fontSize = 13.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                }
                Secundario("Semana tipo desde enero: se corre lunes, miércoles y sábado, y algunas semanas también el viernes; el club es en miércoles alternos; martes y jueves, descanso, movilidad o fuerza suave. Pulsa cualquier día del calendario para ver qué hacer y qué comer.")
            }
        }
        p.media?.let { m -> item { Kpi("${m.dias} días", "para la Media Maratón de Madrid · ${fechaCorta(m.fecha)}", Modifier.fillMaxWidth()) } }
        item {
            Tarjeta {
                Etiqueta("Próximas carreras")
                p.proximas.chunked(2).forEach { fila ->
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        fila.forEach { r -> Kpi(r.distancia + if (r.provisional) " (prov.)" else "", "${r.nombre}\n${fechaCorta(r.fecha)} · en ${r.dias} días", Modifier.weight(1f)) }
                        if (fila.size == 1) Column(Modifier.weight(1f)) {}
                    }
                }
            }
        }
        item { Cumplimiento(p) }
        item { CalendarioMes(d, p, abrir, abrirActividad) }
        item {
            Tarjeta {
                Etiqueta("Ritmos de referencia")
                Secundario(p.ritmosNota)
                p.ritmos.chunked(2).forEach { fila ->
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        fila.forEach { r -> Kpi(r.ritmo, r.nombre, Modifier.weight(1f)) }
                        if (fila.size == 1) Column(Modifier.weight(1f)) {}
                    }
                }
            }
        }
        item {
            Tarjeta {
                Etiqueta("Claves del plan")
                p.claves.forEach { c ->
                    Column(Modifier.fillMaxWidth().clip(RoundedCornerShape(10.dp)).background(MaterialTheme.colorScheme.background).padding(10.dp)) {
                        Text(c.titulo, fontWeight = FontWeight.Bold)
                        Secundario(c.texto)
                    }
                }
            }
        }
    }
}

/** «Cumplimiento del plan» (compliance()): una fila por semana empezada, de la más reciente a la primera. */
@Composable
private fun Cumplimiento(p: PlanPestana) {
    val anchos = listOf(96, 104, 150, 56, 92, 72, 64).map { it.dp }
    val ok = colorEstado("ok"); val ko = colorEstado("bad")
    Tarjeta {
        Etiqueta("Cumplimiento del plan")
        if (p.cumplimiento.isEmpty()) { Secundario("El plan aún no ha empezado"); return@Tarjeta }
        Column(Modifier.horizontalScroll(rememberScrollState())) {
            Row { listOf("Semana", "Fase", "Km de carrera (hecho / previsto)", "Sesión clave", "Larga", "Carrera", "Días con entreno").forEachIndexed { i, t ->
                Text(t, Modifier.width(anchos[i]).padding(end = 6.dp), fontSize = 11.sp, fontWeight = FontWeight.SemiBold, color = MaterialTheme.colorScheme.onSurfaceVariant) } }
            p.cumplimiento.forEach { f ->
                HorizontalDivider(Modifier.width(anchos.fold(0.dp) { a, b -> a + b }), color = MaterialTheme.colorScheme.outline)
                Row(Modifier.background(if (f.live) MaterialTheme.colorScheme.background else Color.Transparent).padding(vertical = 6.dp), verticalAlignment = Alignment.CenterVertically) {
                    Column(Modifier.width(anchos[0])) {
                        Text("${f.n}", fontWeight = FontWeight.Bold, fontSize = 13.sp)
                        Text(fdS(f.lunes) + if (f.live) " · en curso" else "", fontSize = 11.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    }
                    Text(f.fase, Modifier.width(anchos[1]), fontSize = 13.sp)
                    Column(Modifier.width(anchos[2])) {
                        Box(Modifier.width(60.dp).height(6.dp).clip(RoundedCornerShape(3.dp)).background(MaterialTheme.colorScheme.outline)) {
                            Box(Modifier.width((60 * minOf(100, f.pct) / 100).dp).height(6.dp).clip(RoundedCornerShape(3.dp)).background(colorEstado(f.col)))
                        }
                        Text("${fN(f.ak, 1)} / ${num(f.pk)} km (${f.pct}%)", fontSize = 12.sp)
                    }
                    Marca(anchos[3], f.q?.let { if (it) "✓" to ok else "✗" to ko })
                    Marca(anchos[4], f.l?.let { l -> when (l.estado) {
                        "ok" -> "✓ ${fN(l.mx, 1)}/${num(l.km)} km" to ok
                        "warn" -> "${fN(l.mx, 1)}/${num(l.km)} km" to colorEstado("warn")
                        else -> "✗" to ko } })
                    Marca(anchos[5], f.rc?.let { if (it.ok) "✓ ${fT(it.dur)}" to ok else "✗" to ko })
                    Text(if (f.plan > 0) "${f.done}/${f.plan}" else "–", Modifier.width(anchos[6]), fontSize = 13.sp)
                }
            }
        }
        Secundario("Sesión clave = el miércoles se corrió. Larga ✓ si llegaste al 85 % de lo previsto. «Días con entreno» cuenta los días del plan (sin descansos ni libres) en los que hubo actividad.")
    }
}

@Composable
private fun Marca(ancho: Dp, v: Pair<String, Color>?) {
    Text(v?.first ?: "–", Modifier.width(ancho), fontSize = 13.sp, fontWeight = if (v != null) FontWeight.SemiBold else FontWeight.Normal,
        color = v?.second ?: MaterialTheme.colorScheme.onSurfaceVariant)
}

private val LILA_CLUB = Color(0xFF9333EA)
private val LILA_CLUB_OSCURO = Color(0xFF7E22CE)

/** Calendario mensual del plan (renderCal()): noviembre de 2026 a abril de 2027, con la sesión y los km hechos de cada día. */
@Composable
private fun CalendarioMes(d: Datos, p: PlanPestana, abrir: (String) -> Unit, abrirActividad: (Long) -> Unit) {
    val hoy = d.hoyLocal
    val inicial = hoy.take(7).let { t -> if (t < "2026-11") "2026-11" else if (t > "2027-04") "2027-04" else t }
    var mes by rememberSaveable { mutableStateOf(inicial) }
    val ym = YearMonth.parse(mes)
    val primero = ym.atDay(1)
    val inicio = primero.minusDays(((primero.dayOfWeek.value + 6) % 7).toLong())
    val titulo = primero.format(DateTimeFormatter.ofPattern("LLLL 'de' yyyy", ES))
    Tarjeta {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Etiqueta("Calendario · $titulo")
            Row(Modifier.weight(1f), horizontalArrangement = Arrangement.End) {
                listOf(-1L to "←", 1L to "→").forEach { (n, t) ->
                    val k = ym.plusMonths(n).toString()
                    Text(t, fontSize = 18.sp, fontWeight = FontWeight.Bold, modifier = Modifier.clickable(enabled = k in "2026-11".."2027-04") { mes = k }
                        .padding(horizontal = 12.dp, vertical = 4.dp).alpha(if (k in "2026-11".."2027-04") 1f else .3f))
                }
            }
        }
        Row(horizontalArrangement = Arrangement.spacedBy(2.dp)) {
            listOf("Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom").forEach { Text(it, Modifier.weight(1f), fontSize = 10.sp, textAlign = TextAlign.Center, color = MaterialTheme.colorScheme.onSurfaceVariant) }
            Text("Sem.", Modifier.width(44.dp), fontSize = 10.sp, textAlign = TextAlign.Center, color = MaterialTheme.colorScheme.onSurfaceVariant)
        }
        var w = 0
        while (true) {
            val ws = inicio.plusDays(7L * w)
            if (ws.isAfter(ym.atEndOfMonth())) break
            // Como kmPlanSemana() de ui/plan.js (spec 0045): el total semanal del plan; fuera de él, la suma de los días
            val semana = d.semanas.firstOrNull { it.lunes == ws.toString() }
            var pk = semana?.km ?: 0.0; var ak = 0.0
            Row(horizontalArrangement = Arrangement.spacedBy(2.dp)) {
                for (i in 0..6) {
                    val dia = ws.plusDays(i.toLong()); val k = dia.toString()
                    val plan = d.dia(k); val hecho = p.kmDia[k]
                    if (plan != null && semana == null) pk += plan.km
                    if (hecho != null) ak += hecho
                    val enMes = dia.monthValue == ym.monthValue
                    val borde = when { k == hoy -> MaterialTheme.colorScheme.primary; plan?.tipo == "r" -> Color(0xFFEF4444); else -> MaterialTheme.colorScheme.outline }
                    val club = plan?.club == true
                    // El día de club mantiene el lila; si además es hoy, lleva otro borde por fuera (spec 0062)
                    val marco = when {
                        !club -> Modifier.clip(RoundedCornerShape(8.dp)).border(if (k == hoy) 2.dp else 1.dp, borde, RoundedCornerShape(8.dp))
                        else -> (if (k == hoy) Modifier.border(2.dp, borde, RoundedCornerShape(8.dp)).padding(2.dp) else Modifier)
                            .clip(RoundedCornerShape(8.dp)).background(LILA_CLUB.copy(alpha = 0.18f)).border(3.dp, LILA_CLUB, RoundedCornerShape(8.dp))
                    }
                    Column(
                        Modifier.weight(1f).heightIn(min = 60.dp).alpha(if (enMes) 1f else .4f).then(marco)
                            .clickable {
                                if (plan != null) abrir(k) else d.actividad?.lista?.firstOrNull { it.inicio.startsWith(k) }?.let { abrirActividad(it.id) }
                            }.padding(if (club) 3.dp else 2.dp),
                        verticalArrangement = Arrangement.spacedBy(2.dp),
                    ) {
                        Text("${dia.dayOfMonth}", fontSize = 11.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                        if (plan != null && plan.tipo != "rest") {
                            // En el móvil el dashboard oculta el texto de la sesión y deja icono y km
                            Text((if (club) "CLUB
" else "") + plan.icono + if (plan.km > 0) " ${num(plan.km)} km" else "", fontSize = 10.sp,
                                fontWeight = if (club) FontWeight.ExtraBold else FontWeight.SemiBold, color = if (club) Color.White else Color.Unspecified,
                                modifier = Modifier.fillMaxWidth().clip(RoundedCornerShape(4.dp)).background(if (club) LILA_CLUB_OSCURO else plan.colorUi.copy(alpha = 0.12f)).padding(2.dp))
                        }
                        if (hecho != null) Text("✓ ${fN(hecho, 1)} km", fontSize = 10.sp, fontWeight = FontWeight.SemiBold, color = colorEstado("ok"))
                    }
                }
                Column(Modifier.width(44.dp).heightIn(min = 60.dp).clip(RoundedCornerShape(8.dp)).background(MaterialTheme.colorScheme.background),
                    horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.Center) {
                    if (pk > 0) { Text("${Math.round(pk)} km", fontSize = 11.sp, fontWeight = FontWeight.Bold); Text(if (ak > 0) "${fN(ak, 1)} hechos" else "plan", fontSize = 9.sp, color = MaterialTheme.colorScheme.onSurfaceVariant) }
                    else { Text(if (ak > 0) fN(ak, 1) else "–", fontSize = 11.sp, fontWeight = FontWeight.Bold); if (ak > 0) Text("km hechos", fontSize = 9.sp, color = MaterialTheme.colorScheme.onSurfaceVariant) }
                }
            }
            w++
        }
        Secundario("Pulsa un día para ver qué hacer · ⚡ calidad · 🏃 rodaje · 🛣️ larga · 🔥 funcional · 💪 funcional fuerza · 🧘 Pilates · 🚴 cycling · 🥾 libre · 🏋️ fuerza · 🏁 carrera · ✓ hecho · CLUB en lila: entrenamiento con el club")
    }
}
