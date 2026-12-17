"""Forma de los datos que viajan dentro de dashboard, vistas, plan y comparación (spec 0093, FR-004).

Solo documentan el contrato: se vuelcan en OpenAPI (app/api/openapi.py) para generar los tipos del frontend.
Las respuestas siguen declaradas como objetos y listas, así que aquí no se valida, filtra ni transforma nada.
La prueba del contrato comprueba que las respuestas sintéticas caben en estas formas.
"""
from typing import Any, Literal, Optional, Union

from pydantic import BaseModel, ConfigDict

from app.schemas.entrenamientos_pdf import PasoSesion

Num = Union[int, float]
Texto3 = tuple[str, str, str]
Par = tuple[str, str]


class Forma(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Abierta(BaseModel):
    """Secciones que escribe el usuario en el plan: pueden llevar claves que el dashboard no lee."""
    model_config = ConfigDict(extra="allow")


# ---------- datos del dashboard (D, X, PL) ----------

class Actividad(Forma):
    activityId: int
    activityName: Optional[str]
    startTimeLocal: str
    distance: Optional[Num]
    duration: Optional[Num]
    calories: Optional[Num]
    averageHR: Optional[Num]
    maxHR: Optional[Num]
    elevationGain: Optional[Num]
    averageSpeed: Optional[Num]
    aerobicTrainingEffect: Optional[Num]
    vO2MaxValue: Optional[Num]
    activityTrainingLoad: Optional[Num]
    locationName: Optional[str]
    avgStrideLength: Optional[Num]
    avgGroundContactTime: Optional[Num]
    avgVerticalOscillation: Optional[Num]
    avgVerticalRatio: Optional[Num]
    type: str
    fs: list[Optional[Num]]


# Vuelta: m, s, FC media, FC máx., m/s, desnivel, cadencia y potencia
Vuelta = tuple[Optional[Num], Optional[Num], Optional[Num], Optional[Num], Optional[Num], Optional[Num],
               Optional[Num], Optional[Num]]
Zona = tuple[Num, Num, Optional[Num]]  # número, segundos y pulso desde el que empieza
Clima = tuple[Num, Optional[Num], Optional[Num]]  # °C, humedad y viento
Ejercicio = tuple[Optional[str], Optional[Num], Optional[Num], Num]  # nombre, repeticiones, peso (g) y segundos


class SeriesActividad(Forma):
    t: Optional[list[Optional[Num]]] = None
    hr: Optional[list[Optional[Num]]] = None
    sp: Optional[list[Optional[Num]]] = None
    el: Optional[list[Optional[Num]]] = None
    cad: Optional[list[Optional[Num]]] = None
    pw: Optional[list[Optional[Num]]] = None


class DetalleActividad(Forma):
    laps: list[Vuelta]
    zones: list[Zona]
    wx: Optional[Clima] = None
    s: Optional[SeriesActividad] = None
    sets: Optional[list[Ejercicio]] = None


class Carrera(Abierta):
    fecha: str
    nombre: str
    distancia: Optional[str] = None
    provisional: Optional[Union[bool, int]] = None


class Semana(Abierta):
    n: int
    lunes: str
    fase: str
    km: Num
    larga: Optional[Union[Num, str]] = None
    clave: Optional[str] = None
    cuestas: Optional[str] = None
    carrera: Optional[str] = None


class SesionDia(Abierta):
    t: str
    label: str
    km: Optional[Num] = None


class Objetivo(Abierta):
    media: str
    peso_kg: Num
    texto: str


class Bloque(Abierta):
    desde: str
    hasta: str
    nombre: str
    texto: Optional[str] = None


class Textos(Abierta):
    objetivo: Objetivo
    bloques: list[Bloque]
    semana_tipo: str


class Pesaje(Forma):
    fecha: str
    kg: Num


class PesoPlan(Forma):
    profile: Optional[Num]
    series: list[Pesaje]


class Bascula(Forma):
    fecha: str
    peso: Optional[Num] = None
    imc: Optional[Num] = None
    puntuacion: Optional[Num] = None
    grasa: Optional[Num] = None
    grasa_perder: Optional[Num] = None
    agua: Optional[Num] = None
    visceral: Optional[Num] = None
    osea: Optional[Num] = None
    musculo: Optional[Num] = None
    proteina: Optional[Num] = None
    basal: Optional[Num] = None
    edad: Optional[Num] = None


class Umbral(Forma):
    fecha: str
    velocidad: Optional[Num]
    fc: Optional[Num]
    potencia: Optional[Num]


class PasosDia(Forma):
    fecha: str
    pasos: Num
    objetivo: Num
    kcal: Num
    kcal_activas: Num


class SaludDia(Forma):
    fecha: str
    sueno_h: Optional[Num]
    sueno_pts: Optional[Num]
    profundo_h: Optional[Num]
    rem_h: Optional[Num]
    vfc: Optional[Num]
    vfc_7d: Optional[Num]
    vfc_estado: Optional[str]
    vfc_baja: Optional[Num]
    vfc_alta: Optional[Num]
    fc_reposo: Optional[Num]
    bb_despertar: Optional[Num]
    bb_max: Optional[Num]
    bb_min: Optional[Num]
    estres: Optional[Num]


class Vo2Dia(Forma):
    fecha: str
    valor: Num


class PrediccionDia(Forma):
    fecha: str
    t5k: Optional[Num]
    t10k: Optional[Num]
    media: Optional[Num]
    maraton: Optional[Num]


class Coach(Forma):
    vol: list[tuple[str, Optional[Num], Optional[Num]]]
    date: str
    verdict: Par
    msg: str
    msg_partes: list[str]
    good: list[Texto3]
    watch: list[Texto3]
    info: list[Texto3]
    actions: list[Texto3]
    kpi: list[Par]
    days_since_run: Optional[int]


class PlanDashboard(Forma):
    races: list[Carrera]
    weeks: list[Semana]
    detail: dict[str, Any]
    dias: dict[str, SesionDia]
    textos: Textos
    weight: PesoPlan
    bascula: list[Bascula]
    lt: list[Umbral]
    stats: list[PasosDia]
    sync: Optional[str]
    health: list[SaludDia]
    vo2: list[Vo2Dia]
    pred: list[PrediccionDia]
    material: Optional[dict[str, Any]]
    estado: Optional[dict[str, Any]]
    equilibrio: Optional[dict[str, Any]]
    coach: Optional[Coach]


class PlanGuardado(Abierta):
    """El plan tal como está en la base (GET /plan)."""
    carreras: list[Carrera]
    semanas: list[Semana]
    detalle: dict[str, Any]
    dias: dict[str, SesionDia]
    textos: dict[str, Any]


# ---------- vistas ----------

class Paso(Forma):
    titulo: str
    texto: str


class ComidaResumen(Forma):
    nombre: str
    color: str
    kcal: str
    hc: str
    motivo: Optional[str]


class DiaAgendaPlan(Forma):
    fecha: str
    tipo: Optional[str]
    titulo: Optional[str]
    km: Num
    semana: Optional[int]
    fase: str
    color: str
    icono: str
    club: bool
    pendiente: bool
    hecho: bool
    macro: str
    etiqueta: str
    kmAKm: bool
    pasos: list[Paso]
    comida: Optional[ComidaResumen]
    tarjeta: str


class SesionPlanDia(Forma):
    """Una sesión de un día en PLAN (spec 0099). guion: momento y texto de la base; pasos: los publicados."""
    id: str
    origen: Literal["base", "publicacion"]
    titulo: str
    deporte: Literal["carrera", "otro", "descanso"]
    fecha: str
    estado: Literal["prevista", "programada", "creada_sin_programar", "programacion_incierta",
                    "resultado_desconocido"]
    tipo: Optional[str]
    color: str
    icono: str
    km: Optional[Num]
    club: bool
    detalleDisponible: bool
    guion: list[Paso]
    pasos: list[PasoSesion]
    cumplimiento: Literal["hecho", "pendiente", "no_hecho", "sin_asignar", "no_cuenta"]
    actividadId: Optional[int]
    aviso: Optional[str]


class DiaPlan(Forma):
    sesiones: list[SesionPlanDia]
    pendientes: list[SesionPlanDia]
    actividadesIds: list[int]


class PublicadaDia(Forma):
    id: str
    titulo: str
    programada: bool
    incierta: bool  # sin confirmar: no se sabe si se creó o si quedó programada


class Hecha(Forma):
    id: int
    texto: str
    tipo: Optional[str]
    nombre: str
    km: Num
    duracion_s: Num
    fc: Optional[Num]
    hora: str


class Diferencia(Forma):
    d: Num
    bueno: bool


class Sueno(Forma):
    fecha: str
    fresca: bool
    h: Num
    pts: Optional[Num]
    profundo_h: Optional[Num]
    rem_h: Optional[Num]
    dif: Optional[Diferencia]


class Vfc(Forma):
    fecha: str
    fresca: bool
    ms: Optional[Num]
    estado: str
    baja: Optional[Num]
    alta: Optional[Num]
    media7: Optional[Num]


class Pulso(Forma):
    fecha: str
    fresca: bool
    ppm: Optional[Num]
    media7: Optional[Num]
    dif: Optional[Diferencia]


class BodyBattery(Forma):
    fecha: Optional[str]
    fresca: bool
    valor: Optional[Num]
    despertar: bool
    min: Optional[Num]
    estresAyer: Optional[Num]


Estado = Literal["ok", "warn", "bad", "neutral"]


class Recuperacion(Forma):
    nivel: int
    estado: Estado
    titulo: str
    texto: str
    motivos: list[str]
    faltan: Optional[str]
    sueno: Optional[Sueno]
    vfc: Optional[Vfc]
    pulso: Optional[Pulso]
    bb: BodyBattery


class PasosHoy(Forma):
    fecha: str
    textoKcal: str
    enCurso: Optional[str]
    pasos: Num
    objetivo: Num
    kcal: Num
    kcal_activas: Num
    pct: Optional[Num]
    pasos7: Num
    kcal7: Num
    diasObjetivo: int
    dias: int


class Sincronizacion(Forma):
    texto: str
    aviso: Optional[str]


class Salud(Forma):
    recuperacion: Optional[Recuperacion]
    pasos: Optional[PasosHoy]
    sincronizacion: Sincronizacion


class Zapatilla(Forma):
    nombre: Optional[str]
    km: Optional[Num]
    actividades: Optional[Num]
    limite_km: Optional[Num]
    pct: Optional[Num]
    estado: Estado
    aviso: Optional[str]


class Zapatillas(Forma):
    fecha: Optional[str]
    pares: list[Zapatilla]


class EstadoEntrenamiento(Forma):
    fecha: Optional[str]
    titulo: str
    filas: list[Par]


class FilaEquilibrio(Forma):
    nombre: str
    valor: Optional[Num]
    min: Optional[Num]
    max: Optional[Num]
    pct: Num
    desde: Num
    ancho: Num
    situacion: Optional[str]
    estado: Estado


class Equilibrio(Forma):
    fecha: Optional[str]
    titulo: Optional[str]
    filas: list[FilaEquilibrio]


class Cambio(Forma):
    v: Num
    fecha: str


class PuntoY(Forma):
    fecha: str
    y: Num


class KpiUmbral(Forma):
    nombre: str
    clave: str
    color: str
    i: int
    ultimo: Umbral
    anterior: Optional[Cambio]
    inicio: Optional[Cambio]
    mejor: Optional[str]
    serie: list[PuntoY]


class UmbralVista(Forma):
    fecha: str
    mediciones: int
    peso: Optional[Num]
    kpis: list[KpiUmbral]


class CambioVo2(Forma):
    d: Num
    fecha: str


class Vo2Vista(Forma):
    valor: Num
    fecha: str
    tresMeses: CambioVo2
    unAnyo: CambioVo2
    serie: list[Vo2Dia]


class FilaPrediccion(Forma):
    nombre: str
    clave: str
    metros: Num
    t: Optional[Num]
    tresMeses: Optional[Num]
    unAnyo: Optional[Num]


class PuntoMedia(Forma):
    fecha: str
    media: Optional[Num]


class PrediccionVista(Forma):
    fecha: str
    nota: str
    filas: list[FilaPrediccion]
    serie: list[PuntoMedia]


class SeriesCarreras(Forma):
    inicio: list[str]
    ritmo: list[Num]
    ritmoMedia: list[Optional[Num]]
    fc: list[Optional[Num]]
    ef: list[Optional[Num]]
    efMedia: list[Optional[Num]]


class Mejor(Forma):
    t: Num
    aprox: bool
    id: int
    fecha: str
    nombre: str
    km: Num


class Marca(Forma):
    nombre: str
    metros: Num
    top: list[Mejor]


class Record(Forma):
    id: int
    fecha: str
    nombre: str
    km: Num
    valor: Num


class Records(Forma):
    larga: Optional[Record]
    ritmo: Optional[Record]
    desnivel: Optional[Record]
    calorias: Optional[Record]
    vo2: Optional[Record]


class Sueno30(Forma):
    fecha: str
    sueno_h: Optional[Num]
    sueno_pts: Optional[Num]
    nivel: Estado
    vfc: Optional[Num]
    fc_reposo: Optional[Num]


class Pasos30(Forma):
    fecha: str
    pasos: Optional[Num] = None
    objetivo: Optional[Num] = None
    kcal: Optional[Num] = None
    kcal_activas: Optional[Num] = None
    pct: Optional[Num]


class FormaVista(Forma):
    zapatillas: Optional[Zapatillas]
    estado: Optional[EstadoEntrenamiento]
    equilibrio: Optional[Equilibrio]
    umbral: Optional[UmbralVista]
    vo2: Optional[Vo2Vista]
    pred: Optional[PrediccionVista]
    series: SeriesCarreras
    marcas: list[Marca]
    records: Records
    salud30: list[Sueno30]
    pasos30: list[Pasos30]


class TipoActividad(Forma):
    nombre: str
    icono: str
    color: str


class Totales(Forma):
    n: int
    dias: int
    km: Num
    horas: Num
    kcal: Num
    rk: Num
    rt: Num
    carreras: int


class Orden(Forma):
    date: list[int]
    dist: list[int]
    dur: list[int]
    cal: list[int]


class ValorSemana(Forma):
    lunes: str
    valor: Num


class VolumenSemanas(Forma):
    km: list[ValorSemana]
    h: list[ValorSemana]
    n: list[ValorSemana]


class PorTipo(Forma):
    tipo: str
    seg: Num
    pct: Num


class DiaCalor(Forma):
    fecha: str
    min: Num
    opacidad: Num


class CalendarioActividad(Forma):
    desde: str
    hasta: str
    dias: list[DiaCalor]


class Combo(Forma):
    totales: Totales
    orden: Orden
    semanas: VolumenSemanas
    porTipo: list[PorTipo]
    calendario: CalendarioActividad


class TipoN(Forma):
    tipo: str
    n: int


class Periodo(Forma):
    dias: int
    total: int
    tipos: list[TipoN]
    combos: dict[str, Combo]


class FilaLista(Forma):
    id: int
    tipo: Optional[str]
    nombre: str
    inicio: str
    lugar: str
    distancia: Num
    duracion: Num
    kcal: Num
    velocidad: Num
    fc: Optional[Num]
    carrera: bool


class Kpi(Forma):
    clave: str
    v: Optional[Num]
    v2: Optional[Num] = None


class FichaActividad(Forma):
    kpis: list[Kpi]
    wx: Optional[Clima]
    zonas: list[Zona]
    s: Optional[SeriesActividad]
    vueltas: list[Vuelta]
    series: list[Ejercicio]
    zonasPct: list[Optional[Num]]


class ActividadVista(Forma):
    tipos: dict[str, TipoActividad]
    periodos: list[Periodo]
    lista: list[FilaLista]


class SesionCorta(Forma):
    icono: str
    label: Optional[str]
    km: Num


class ActividadDia(Forma):
    id: int
    texto: str


class DiaAgenda(Forma):
    fecha: str
    semana: str
    dl: str
    esHoy: bool
    plan: Optional[SesionCorta]
    v: str
    c: str
    txt: str
    acts: list[ActividadDia]
    salud: list[Texto3]
    publicadas: list[PublicadaDia]


class SemanaAgenda(Forma):
    titulo: str
    km: str


class Futuro(Forma):
    fecha: str
    dl: str
    icono: str
    label: Optional[str]
    km: Num
    publicadas: list[PublicadaDia]


class AgendaDias(Forma):
    hoy: str
    dias: list[DiaAgenda]
    semanas: dict[str, SemanaAgenda]
    futuros: list[Futuro]


class TipoDieta(Forma):
    col: str
    nombre: str
    cuando: str
    con: str
    sin: str
    hc: str


class Menu(Forma):
    titulo: str
    items: list[Par]


class Nutricion(Forma):
    gasto: list[Par]
    escenarios: list[tuple[str, str, str, str, str]]
    meta: str
    notaGasto: str
    kpis: list[Texto3]
    tipos: list[TipoDieta]
    notaTipos: str
    peso: list[Pesaje]
    sinPeso: str
    menus: list[Menu]
    reglas: list[Par]


class ComidaDia(Forma):
    tipo: str
    col: str
    kp: list[Par]
    menu: list[Par]
    sinDeficit: Optional[str]
    aviso: str


class Celda(Forma):
    fecha: str
    dia: int
    col: Optional[str]
    tipo: Optional[str]
    etiqueta: str


class Mes(Forma):
    mes: str
    titulo: str
    semanas: list[list[Optional[Celda]]]


class DiaComida(Forma):
    titulo: str
    sesion: str
    comida: ComidaDia


class CalendarioComidas(Forma):
    meses: list[Mes]
    dias: dict[str, DiaComida]
    inicial: str
    leyenda: list[Par]


class Fase(Forma):
    fechas: str
    nombre: str
    texto: Optional[str]


class DiaSemana(Forma):
    d: str
    label: str
    km: Num


class SemanaActual(Forma):
    n: int
    fase: str
    bloque: str
    km: Num
    dias: list[DiaSemana]


class Media(Forma):
    fecha: str
    dias: int


class Proxima(Forma):
    nombre: str
    distancia: Optional[str]
    provisional: bool
    fecha: str
    dias: int


class Larga(Forma):
    estado: Literal["ok", "warn", "ko"]
    mx: Num
    km: Optional[Num]


class CarreraSemana(Forma):
    ok: bool
    dur: Optional[Num]


class Cumplimiento(Forma):
    n: int
    lunes: str
    fase: str
    live: bool
    ak: Num
    pk: Num
    pct: Num
    col: Estado
    q: Optional[bool]
    l: Optional[Larga]
    rc: Optional[CarreraSemana]
    plan: int
    done: int
    sesiones: Optional[int] = None
    sesionesHechas: Optional[int] = None


class Ritmo(Forma):
    nombre: str
    ritmo: str


class Clave(Forma):
    titulo: str
    texto: str


class ZaraKm(Forma):
    ritmo: str
    acumulado: str
    tramo: str


class PlanPestana(Forma):
    objetivo: str
    semanaTipo: str
    mesDesde: str
    mesHasta: str
    fases: list[Fase]
    coloresFase: dict[str, str]
    semanaActual: Optional[SemanaActual]
    media: Optional[Media]
    proximas: list[Proxima]
    cumplimiento: list[Cumplimiento]
    ritmos: list[Ritmo]
    ritmosNota: Optional[str]
    claves: list[Clave]
    kmDia: dict[str, Num]
    zaraKm: list[ZaraKm]
    diasPorFecha: dict[str, DiaPlan]


class Punto(Forma):
    icono: str
    titulo: str
    texto: str


class KpiResumen(Forma):
    valor: str
    texto: str


class Barra(Forma):
    lunes: str
    real: Optional[Num]
    plan: Optional[Num]
    valor: Num
    tipo: Literal["real", "plan", "curso"]


class Resumen(Forma):
    fecha: Optional[str]
    titulo: str
    color: str
    frases: list[str]
    kpi: list[KpiResumen]
    prioridades: list[Punto]
    bien: list[Punto]
    vigilar: list[Punto]
    notas: list[Punto]
    volumen: list[Barra]


class KmSemana(Forma):
    plan: Num
    hecho: Num


class CampoPeso(Forma):
    clave: str
    nombre: str
    unidad: str
    dec: int
    valor: Num
    dif: Optional[Num]
    desde: Optional[str]
    estado: Optional[Literal["ok", "bad"]]


class Columna(Forma):
    clave: str
    nombre: str
    unidad: str
    dec: int


class SeriesPeso(Forma):
    peso: list[PuntoY]
    musculo: list[PuntoY]
    grasa: list[PuntoY]
    agua: list[PuntoY]


class PesoVista(Forma):
    vacio: bool
    proxima: str
    aviso: Optional[str] = None
    fecha: Optional[str] = None
    mediciones: Optional[int] = None
    campos: Optional[list[CampoPeso]] = None
    series: Optional[SeriesPeso] = None
    columnas: Optional[list[Columna]] = None
    historial: Optional[list[Bascula]] = None


class DiaFecha(Forma):
    fecha: str
    label: str


class BloqueArticulo(Abierta):
    tipo: str
    texto: Optional[str] = None
    elementos: Optional[list[str]] = None
    cabecera: Optional[list[str]] = None
    filas: Optional[list[list[str]]] = None
    titulo: Optional[str] = None
    dias: Optional[list[DiaFecha]] = None


class Articulo(Abierta):
    id: str
    titulo: str
    fecha: str
    resumen: str
    bloques: list[BloqueArticulo]


class SemanaPlan(Forma):
    n: int
    lunes: str
    fase: str
    km: Num
    larga: Optional[Union[Num, str]] = None
    clave: Optional[str] = None
    cuestas: Optional[str] = None
    carrera: Optional[str] = None


class CarreraVista(Forma):
    fecha: str
    nombre: str
    distancia: Optional[str]
    provisional: bool


class Vistas(Forma):
    version: int
    generado: str
    hoy: str
    agenda: list[DiaAgendaPlan]
    hechas: dict[str, list[Hecha]]
    salud: Salud
    forma: FormaVista
    actividad: ActividadVista
    agendaDias: AgendaDias
    nutricion: Nutricion
    comidaHoy: Optional[ComidaDia]
    calendarioComidas: Optional[CalendarioComidas]
    planPestana: PlanPestana
    semanas: list[SemanaPlan]
    carreras: list[CarreraVista]
    resumen: Optional[Resumen]
    kmSemanas: dict[str, KmSemana]
    peso: PesoVista
    articulos: list[Articulo]
    coherencia: list[str]


class VistasParciales(Forma):
    """Spec 0106 (P6): sin plan o sin actividades, lo que no depende del plan."""
    hechas: dict[str, list[Hecha]]
    actividad: ActividadVista
    peso: PesoVista


# ---------- comparación ----------

class TextoFila(Forma):
    ref: str
    nueva: str
    dif: str
    pct: str


class FilaComparacion(Forma):
    clave: str
    etiqueta: str
    ref: Optional[Num]
    nueva: Optional[Num]
    dif: Optional[Num]
    pct: Optional[Num]
    sentido: Optional[Literal["mejor", "peor", "igual"]]
    sinDatos: bool
    color: Literal["ok", "bad", "neutral"]
    barra: Num
    texto: TextoFila


# Dónde va cada forma: respuesta -> propiedad -> tipo
PROPIEDADES = {
    # Spec 0106: sin plan o sin datos, el plan y las vistas son nulos (estado_plan y estado_datos dicen por qué)
    "DashboardResponse": {"data": list[Actividad], "details": dict[str, DetalleActividad], "plan": Optional[PlanDashboard]},
    "VistasResponse": {"views": Optional[Vistas], "parciales": Optional[VistasParciales]},
    "DetalleActividadResponse": {"detalle": FichaActividad},
    "PlanResponse": {"plan": PlanGuardado},
    "ComparacionResponse": {"ref": Optional[Actividad], "nueva": Optional[Actividad], "filas": list[FilaComparacion]},
}
