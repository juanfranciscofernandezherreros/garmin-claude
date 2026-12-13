"""Pruebas aisladas de `comprobar.py auditoria` (spec 0086).

Uso:  python specs/0086-auditoria-independiente/pruebas_auditoria.py

Crea un repositorio temporal con una spec ficticia, una copia de `comprobar.py` y un cambio con un defecto
deliberado; valida informes inventados (bloqueado, corregido, obsoleto, con observaciones, mal formados…) y
comprueba el código de salida y el motivo. Comprueba además que el validador no cambia nada: ni en el
repositorio temporal ni en el real. Sin remoto, sin credenciales, sin datos y sin Garmin ni Supabase.

Estos informes son inventados: prueban el validador, no la capacidad de un auditor para encontrar defectos.
Sale con 1 si algún caso no da lo esperado.
"""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REAL = Path(__file__).resolve().parents[2]
SPEC = "9999-cambio-ficticio"
CAMPOS = ("Spec", "Commit auditado", "Commit anterior", "Auditor", "Estado", "Riesgo", "Justificación del riesgo",
          "Nivel de auditoría", "Veredicto", "Ciclos de corrección", "Verificación final", "CI", "Fecha")
fallos = []


def git(cwd, *args):
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        raise RuntimeError(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r.stdout.strip()


def huella(repo):
    return (git(repo, "for-each-ref", "--format=%(refname) %(objectname)"), git(repo, "rev-parse", "HEAD"),
            git(repo, "--no-optional-locks", "status", "--porcelain", "-uall"))


def informe(repo, commit, hallazgos=(), comprobaciones=(("ci", "sí", "superada", ""),), **cambios):
    campos = dict(zip(CAMPOS, (SPEC, commit, "ninguno", "Codex", "verificada", "funcional", "cambia un cálculo",
                               "independiente", "APROBADA", "0", "no", "ejecución ficticia", "2026-12-07")))
    nombres = {"ci": "CI", "commit": "Commit auditado", "anterior": "Commit anterior", "justificacion": "Justificación del riesgo",
               "nivel": "Nivel de auditoría", "ciclos": "Ciclos de corrección", "final": "Verificación final"}
    for k, v in cambios.items():
        campos[nombres.get(k, k.capitalize())] = v
    t = "# Informe de prueba\n\n" + "".join(f"- **{k}**: {v}\n" for k, v in campos.items() if v is not None)
    t += "\n## Comprobaciones\n\n| Comprobación | Obligatoria | Resultado | Motivo |\n|---|---|---|---|\n"
    t += "".join("| " + " | ".join(f) + " |\n" for f in comprobaciones)
    t += "\n## Hallazgos\n\n| ID | Gravedad | Fichero y líneas | Descripción | Evidencia | Impacto | Resolución | Estado |\n"
    t += "|---|---|---|---|---|---|---|---|\n" + "".join("| " + " | ".join(h) + " |\n" for h in hallazgos)
    ruta = repo / "specs" / SPEC / "audit.md"
    ruta.write_text(t, encoding="utf-8")
    return ruta


def hallazgo(ident="H1", gravedad="P1", estado="abierto", evidencia="media([2, 4]) devuelve 6 y debe dar 3"):
    return (ident, gravedad, "calculo.py:2", "La media no divide", evidencia, "Resultado erróneo", "Dividir entre len()", estado)


def caso(repo, nombre, ruta, esperado, motivo=None, objetivo=None):
    antes, contenido = huella(repo), ruta.read_bytes()
    args = [sys.executable, str(repo / "comprobar.py"), "auditoria", str(ruta)] + ([objetivo] if objetivo else [])
    r = subprocess.run(args, cwd=repo, capture_output=True, text=True, encoding="utf-8", errors="replace",
                       env={**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONDONTWRITEBYTECODE": "1"})
    salida = r.stdout + r.stderr
    bien = r.returncode == esperado and (motivo is None or motivo in salida) and "Traceback" not in salida
    if huella(repo) != antes or ruta.read_bytes() != contenido:
        bien, salida = False, salida + "\n(el validador ha cambiado el repositorio o el informe)"
    print(f"  {'OK   ' if bien else 'FALLO'} {nombre}: salida {r.returncode}, esperada {esperado}")
    if not bien:
        fallos.append(nombre)
        print("        " + salida.replace("\n", "\n        "))


def confirmar(repo, mensaje, *ficheros):
    git(repo, "add", *ficheros)
    git(repo, "commit", "-q", "-m", mensaje)
    return git(repo, "rev-parse", "HEAD")


def main():
    inicial = huella(REAL)
    base = Path(tempfile.mkdtemp(prefix="prueba-0086-"))
    try:
        repo = base / "repo"
        carpeta = repo / "specs" / SPEC
        carpeta.mkdir(parents=True)
        git(base, "init", "-q", "-b", "feature/9999-cambio-ficticio", str(repo))
        for k, v in (("user.name", "Prueba 0086"), ("user.email", "prueba@example.invalid"), ("core.hooksPath", "sin-hooks")):
            git(repo, "config", k, v)
        shutil.copy(REAL / "comprobar.py", repo / "comprobar.py")
        for f in ("spec.md", "plan.md", "tasks.md", "handoff.md"):
            (carpeta / f).write_text(f"# {f} ficticio\n", encoding="utf-8")
        (repo / "calculo.py").write_text("def media(v):\n    return sum(v) / len(v)\n", encoding="utf-8")
        confirmar(repo, "base", "comprobar.py", "calculo.py", "specs")
        (repo / "calculo.py").write_text("def media(v):\n    return sum(v)\n", encoding="utf-8")   # defecto deliberado
        defecto = confirmar(repo, "cambio con defecto deliberado", "calculo.py")

        print("Veredictos y bloqueo (historias 1 y 2)")
        bloqueado = dict(estado="corregir", veredicto="BLOQUEADA")
        caso(repo, "P1 abierto, BLOQUEADA", informe(repo, defecto, [hallazgo()], **bloqueado), 1, "no se puede integrar")
        caso(repo, "P0 abierto declarado APROBADA", informe(repo, defecto, [hallazgo(gravedad="P0")]), 1, "el veredicto es BLOQUEADA")
        caso(repo, "P1 «aceptado» no vale", informe(repo, defecto, [hallazgo(estado="aceptado")]), 1, "no se puede aceptar")
        caso(repo, "P2 sin aceptar", informe(repo, defecto, [hallazgo(gravedad="P2")], veredicto="APROBADA CON OBSERVACIONES"),
             1, "el veredicto es BLOQUEADA")
        aceptado = [hallazgo(gravedad="P2", estado="aceptado"), hallazgo("H2", "P3", "aceptado")]
        caso(repo, "P2 y P3 aceptados: con observaciones", informe(repo, defecto, aceptado, veredicto="APROBADA CON OBSERVACIONES"), 0)
        caso(repo, "observaciones declaradas como APROBADA", informe(repo, defecto, aceptado), 1, "APROBADA CON OBSERVACIONES")
        caso(repo, "sin hallazgos y CI superado: APROBADA", informe(repo, defecto), 0)
        ci_omitida = (("ci", "no", "omitida", "no ejecutada por decisión del propietario"),)
        caso(repo, "CI omitida con motivo: APROBADA", informe(repo, defecto, comprobaciones=ci_omitida), 0,
             "1 omitida(s)")
        omitida = (("ci", "sí", "superada", ""), ("navegador", "no", "omitida", "sin dashboard"))
        caso(repo, "opcional omitida con motivo", informe(repo, defecto, comprobaciones=omitida), 0, "1 omitida(s)")
        caso(repo, "omitida sin motivo", informe(repo, defecto, comprobaciones=(("ci", "sí", "superada", ""), ("x", "no", "omitida", ""))),
             1, "omitida sin motivo")
        for r in ("fallida", "omitida"):
            caso(repo, f"ci {r} declarada APROBADA", informe(repo, defecto, comprobaciones=(("ci", "sí", r, "motivo"),)), 1,
                 "el veredicto es BLOQUEADA")
        caso(repo, "sin fila ci", informe(repo, defecto, comprobaciones=(("docs", "sí", "superada", ""),)), 1, "falta la comprobación «ci»")

        print("Formato del informe")
        caso(repo, "campo ausente", informe(repo, defecto, ci=None), 1, "campo «ci»")
        caso(repo, "veredicto inventado", informe(repo, defecto, veredicto="CASI"), 1, "no es APROBADA")
        caso(repo, "estado en curso", informe(repo, defecto, estado="en curso"), 1, "todavía no sirve")
        caso(repo, "estado y veredicto contradictorios", informe(repo, defecto, estado="corregir"), 1, "no cuadra")
        caso(repo, "hallazgo sin evidencia", informe(repo, defecto, [hallazgo(evidencia="")], **bloqueado), 1, "sin evidencia")
        caso(repo, "hallazgos con el mismo ID", informe(repo, defecto, [hallazgo(), hallazgo()], **bloqueado), 1, "ID repetido")
        caso(repo, "gravedad inventada", informe(repo, defecto, [hallazgo(gravedad="P9")], **bloqueado), 1, "gravedad P0")
        caso(repo, "hash abreviado", informe(repo, defecto[:10]), 1, "hash completo")
        caso(repo, "commit inexistente", informe(repo, "0" * 40), 1, "no existe el commit")
        (carpeta / "plan.md").rename(base / "plan.md")
        caso(repo, "sin plan.md", informe(repo, defecto), 1, "sin él la auditoría no es válida")
        (base / "plan.md").rename(carpeta / "plan.md")

        print("Riesgo (historia 4)")
        caso(repo, "menor con comprobaciones automáticas", informe(repo, defecto, riesgo="menor", nivel="automática", auditor="Claude Code"), 0)
        caso(repo, "funcional independiente", informe(repo, defecto), 0)
        caso(repo, "crítico sin auditoría independiente", informe(repo, defecto, riesgo="crítico", nivel="automática"), 1, "exige auditoría independiente")
        caso(repo, "independiente auditada por quien implementa", informe(repo, defecto, auditor="Claude Code"), 1, "no puede auditar")
        caso(repo, "riesgo inventado", informe(repo, defecto, riesgo="medio"), 1, "no es menor")

        print("Vigencia, corrección y reauditoría (historia 3)")
        ruta = informe(repo, defecto)
        confirmar(repo, "versionar el informe", f"specs/{SPEC}/audit.md")
        (carpeta / "handoff.md").write_text("# handoff actualizado\n", encoding="utf-8")
        confirmar(repo, "handoff", f"specs/{SPEC}/handoff.md")
        caso(repo, "commits de audit.md y handoff.md no invalidan", ruta, 0)
        (repo / "calculo.py").write_text("def media(v):\n    return sum(v) / len(v)\n", encoding="utf-8")
        caso(repo, "cambio sin confirmar: obsoleto", informe(repo, defecto), 1, "informe obsoleto")
        corregido = confirmar(repo, "corregir el defecto", "calculo.py")
        caso(repo, "el informe anterior queda obsoleto", informe(repo, defecto), 1, "informe obsoleto")
        caso(repo, "el mismo informe contra el commit auditado", informe(repo, defecto), 0, objetivo=defecto)
        uno = dict(anterior=defecto, ciclos="1")
        caso(repo, "reauditoría del commit corregido", informe(repo, corregido, [hallazgo(estado="corregido")], **uno), 0)
        caso(repo, "corregido sin ciclo de corrección", informe(repo, corregido, [hallazgo(estado="corregido")]), 1, "sin ningún ciclo")
        caso(repo, "corrección sin commit nuevo", informe(repo, corregido, anterior=corregido, ciclos="1"), 1, "commit nuevo")
        caso(repo, "corrección sin commit anterior", informe(repo, corregido, ciclos="1"), 1, "hash completo auditado antes")
        agotado = dict(anterior=defecto, ciclos="2", final="sí", **bloqueado)
        caso(repo, "dos ciclos sin resolver: decide el propietario", informe(repo, corregido, [hallazgo()], **agotado), 1, "decide el propietario")
        caso(repo, "tres ciclos", informe(repo, corregido, anterior=defecto, ciclos="3", final="no"), 1, "el límite son 2")
        caso(repo, "dos ciclos sin marcar la verificación final", informe(repo, corregido, anterior=defecto, ciclos="2"), 1, "verificación final")
        caso(repo, "verificación final que aprueba", informe(repo, corregido, [hallazgo(estado="corregido")], anterior=defecto,
                                                             ciclos="2", final="sí"), 0)
        git(repo, "checkout", "-q", "--", ".")
        (repo / "calculo.py").write_text("def media(v):\n    return 0\n", encoding="utf-8")
        confirmar(repo, "cambio posterior", "calculo.py")
        (repo / "calculo.py").write_text("def media(v):\n    return sum(v) / len(v)\n", encoding="utf-8")
        confirmar(repo, "deshacerlo", "calculo.py")
        caso(repo, "un cambio deshecho después también invalida", informe(repo, corregido), 1, "informe obsoleto")

        print("Aislamiento")
        print(f"  {'OK   ' if huella(REAL) == inicial else 'FALLO'} el repositorio real conserva ramas, HEAD y estado")
        if huella(REAL) != inicial:
            fallos.append("repositorio real")
    finally:
        def _solo_lectura(func, ruta, _):
            Path(ruta).chmod(0o700)
            func(ruta)
        shutil.rmtree(base, onexc=_solo_lectura)
    print(f"pruebas de auditoría: {'OK' if not fallos else f'{len(fallos)} fallo(s)'}")
    return 1 if fallos else 0


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(errors="replace")
    except Exception:
        pass
    sys.exit(main())
