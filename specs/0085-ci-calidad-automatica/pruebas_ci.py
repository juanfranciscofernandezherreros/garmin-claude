"""Pruebas negativas de la matriz de CI (spec 0085, T006 y T013).

Uso (desde la copia de la rama, con el Python del proyecto):
  python specs/0085-ci-calidad-automatica/pruebas_ci.py

Qué comprueba, sin tocar el repositorio real:
  1. Entradas reales de la matriz: un fallo simulado y una omisión simulada hacen fallar el resultado;
     sin Node en el PATH, las obligatorias que lo necesitan salen OMITIDA (no OK) y el resultado falla.
  2. El plan ficticio pasa la coherencia y tres contradicciones inventadas la hacen fallar.
  3. Una pasada completa de `comprobar.py ci` con un fallo simulado sale con 1 y escribe el resumen
     (en un fichero temporal que hace de $GITHUB_STEP_SUMMARY) con el check como fallido.
  4. Ramas, HEAD y estado del repositorio real quedan igual.

No lee `.env` ni datos, no sincroniza Garmin y no publica nada. Sale con 1 si algo no da lo esperado.
"""
import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

REAL = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REAL))
import comprobar  # noqa: E402

fallos = []


def apunta(bien, que):
    print(f"  {'OK   ' if bien else 'FALLO'} {que}")
    if not bien:
        fallos.append(que)


def huella():
    g = lambda *a: subprocess.run(["git", *a], cwd=REAL, capture_output=True, text=True, encoding="utf-8").stdout
    return g("for-each-ref", "--format=%(refname) %(objectname)"), g("rev-parse", "HEAD"), g("status", "--porcelain")


def matriz(*ids):
    return [e for e in comprobar._matriz_ci() if e[0] in ids]


def en_silencio(f, *a):
    with contextlib.redirect_stdout(io.StringIO()):
        return f(*a)


def main():
    inicial = huella()
    entorno = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    entorno.pop("GITHUB_STEP_SUMMARY", None)

    print("1. Entradas reales de la matriz")
    res, codigo = en_silencio(comprobar._ejecutar_matriz, matriz("reglas", "comparar"))
    apunta(codigo == 0 and [r["estado"] for r in res] == ["OK", "OK"], "reglas y comparar en OK: salida 0")
    res, codigo = en_silencio(comprobar._ejecutar_matriz, matriz("reglas", "comparar"), "fallo:reglas")
    apunta(codigo == 1 and res[0]["estado"] == "ERROR", "fallo simulado en reglas: ERROR y salida 1")
    res, codigo = en_silencio(comprobar._ejecutar_matriz, matriz("reglas", "comparar"), "omision:comparar")
    apunta(codigo == 1 and res[1]["estado"] == "OMITIDA", "omisión simulada en comparar: OMITIDA y salida 1")
    path = os.environ["PATH"]
    try:
        node = Path(comprobar.shutil.which("node")).parent
        os.environ["PATH"] = os.pathsep.join(p for p in path.split(os.pathsep) if p and Path(p) != node)
        res, codigo = en_silencio(comprobar._ejecutar_matriz, matriz("reglas", "comparar", "coherencia", "sintaxis-js"))
    finally:
        os.environ["PATH"] = path
    estados = {r["id"]: r["estado"] for r in res}
    apunta(codigo == 1 and estados == {"reglas": "OK", "comparar": "OMITIDA", "coherencia": "OMITIDA", "sintaxis-js": "OMITIDA"},
           f"sin Node, las obligatorias que lo necesitan quedan OMITIDA y no OK: {estados}")
    # Sin la comprobación previa del requisito, comparar saldría con 0 (solo un aviso): por eso se mira antes
    res, codigo = en_silencio(comprobar._ejecutar_matriz, [("x", "", False, [], "opcional"), *matriz("reglas")])
    apunta(codigo == 0 and res[0]["estado"] == "OMITIDA", "una opcional omitida no hace fallar: salida 0")

    print("2. Coherencia con el plan ficticio")
    plan = json.loads(comprobar.PLAN_FICTICIO.read_text(encoding="utf-8"))
    casos = {
        "plan ficticio tal cual": (lambda q: None, 0),
        "un día con otros km": (lambda q: q["dias"].update({"2099-03-03": {"t": "e", "label": "Rodaje ficticio", "km": 20}}), 1),
        "un texto con otro objetivo": (lambda q: q["textos"].update({"semana_tipo": "Con objetivo 2:05."}), 1),
        "una carrera retirada en un texto": (lambda q: q["textos"].update({"semana_tipo": "La Carrera retirada ficticia."}), 1),
    }
    with tempfile.TemporaryDirectory(prefix="prueba-0085-") as d:
        for nombre, (cambio, esperado) in casos.items():
            q = json.loads(json.dumps(plan))
            cambio(q)
            ruta = Path(d) / "plan.json"
            ruta.write_text(json.dumps(q, ensure_ascii=False), encoding="utf-8")
            r = subprocess.run([sys.executable, str(REAL / "comprobar.py"), "coherencia", str(ruta)], cwd=REAL,
                               capture_output=True, text=True, encoding="utf-8", env=entorno)
            apunta(r.returncode == esperado, f"coherencia, {nombre}: salida {r.returncode}, esperada {esperado}")

        print("3. Pasada completa con un fallo simulado (puede tardar un par de minutos)")
        resumen = Path(d) / "resumen.md"
        r = subprocess.run([sys.executable, str(REAL / "comprobar.py"), "ci"], cwd=REAL, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=1200,
                           env={**entorno, "COMPROBAR_CI_SIMULAR": "fallo:specs", "GITHUB_STEP_SUMMARY": str(resumen)})
        texto = resumen.read_text(encoding="utf-8") if resumen.exists() else ""
        apunta(r.returncode == 1, f"comprobar.py ci con un fallo simulado sale con 1 (salida {r.returncode})")
        apunta(f"## {comprobar.CHECK_CI}: fallido" in texto, "el resumen dice que el check ha fallado")
        apunta("| `specs` — specs cerradas | sí | ❌ ERROR | fallo simulado" in texto, "el resumen marca specs como ERROR")
        apunta(texto.count("⏭️ OMITIDA") == 6, "el resumen enseña las seis opcionales como OMITIDA")
        demas = [l for l in texto.splitlines() if l.startswith("| `") and "| sí |" in l and "`specs`" not in l]
        apunta(len(demas) == sum(e[2] for e in comprobar._matriz_ci()) - 1 and all("✅ OK" in l for l in demas),
               "las demás obligatorias, en OK")

    print("4. Repositorio real")
    apunta(huella() == inicial, "ramas, HEAD y estado del repositorio real, iguales")
    print(f"pruebas de la matriz de CI: {'OK' if not fallos else f'{len(fallos)} fallo(s)'}")
    return 1 if fallos else 0


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(errors="replace")
    except Exception:
        pass
    sys.exit(main())
