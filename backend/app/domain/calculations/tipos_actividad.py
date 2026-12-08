"""Tipos de actividad de Garmin: nombre, icono y color (spec 0089, T015). Traslado de ui/tipos.js. Solo datos."""

T = {
    "running": ["Carrera", "🏃", "#f97316"],
    "treadmill_running": ["Cinta", "🏃", "#fb923c"],
    "strength_training": ["Fuerza", "🏋️", "#8b5cf6"],
    "pilates": ["Pilates", "🧘", "#ec4899"],
    "yoga": ["Yoga", "🧘‍♂️", "#14b8a6"],
    "cycling": ["Ciclismo", "🚴", "#22c55e"],
    "indoor_cycling": ["Spinning", "🚴", "#16a34a"],
    "paddelball": ["Pádel", "🎾", "#eab308"],
    "walking": ["Caminata", "🚶", "#0ea5e9"],
}


def ti(t):
    """[nombre, icono, color] de un tipo; los desconocidos salen con su nombre y un reloj."""
    return T.get(t) or [t.replace("_", " "), "⏱️", "#64748b"]
