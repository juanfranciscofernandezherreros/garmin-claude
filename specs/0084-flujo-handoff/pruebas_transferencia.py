"""Pruebas aisladas de `comprobar.py transferencia` (spec 0084, T011–T014).

Uso (desde la copia de la rama, con el Python del proyecto):
  python specs/0084-flujo-handoff/pruebas_transferencia.py

Qué hace:
  - Clona la rama activa en una carpeta temporal (sin enlaces duros), con la subida
    desactivada, hooks activos, una rama de prueba propia y un autor ficticio.
  - Lanza escenarios válidos y negativos contra el `comprobar.py` del clon, con los
    handoff fuera del clon, y comprueba el código de salida y el motivo.
  - Comprueba que cada ejecución no cambia nada en el clon, que la subida falla y que
    el repositorio real (ramas, `main`, `origin/main` y estado de la copia) queda igual.
  - Borra la carpeta temporal al terminar.

No lee `.env` ni datos (no se clonan: están fuera de git), no sincroniza Garmin y no
publica nada. Sale con 1 si algún escenario no da lo esperado.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REAL = Path(__file__).resolve().parents[2]
SPEC = "0084-flujo-handoff"
RAMA_PRUEBA = "chore/0084-prueba-transferencia"
fallos = []


def git(cwd, *args, check=True):
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r


def huella_real():
    """Lo que no puede cambiar en el repositorio real."""
    refs = git(REAL, "for-each-ref", "--format=%(refname) %(objectname)", "refs/heads", "refs/remotes", "refs/tags").stdout
    return {"refs": refs, "estado": git(REAL, "status", "--porcelain").stdout, "head": git(REAL, "rev-parse", "HEAD").stdout}


def handoff(dir_h, nombre, clon, **cambios):
    campos = {
        "Spec": SPEC, "Rama": RAMA_PRUEBA, "Copia oficial": str(clon),
        "Agente emisor": "Codex", "Agente receptor": "Claude Code", "Estado": "implementación",
        "Fase completada": "T001–T010", "Siguiente tarea autorizada": "T011",
        "Commit base": git(clon, "rev-parse", "HEAD").stdout.strip(),
        "Aprobaciones": "spec y plan aprobados (ficticio)", "Comprobaciones": "prueba aislada",
        "Bloqueos": "ninguno", "Fecha": "2026-12-07",
    }
    for k, v in cambios.items():
        k = k.replace("_", " ").capitalize()
        if v is None:
            campos.pop(k, None)
        else:
            campos[k] = v
    ruta = dir_h / f"{nombre}.md"
    ruta.write_text("# Handoff de prueba\n\n" + "".join(f"- **{k}**: {v}\n" for k, v in campos.items()), encoding="utf-8")
    return ruta


def validar(clon, ruta):
    r = subprocess.run([sys.executable, str(clon / "comprobar.py"), "transferencia", str(ruta)], cwd=clon,
                       capture_output=True, text=True, encoding="utf-8", errors="replace",
                       env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    return r.returncode, r.stdout + r.stderr


def caso(tarea, nombre, clon, ruta, esperado, motivo=None):
    antes = git(clon, "status", "--porcelain").stdout
    codigo, salida = validar(clon, ruta)
    bien = codigo == esperado and (motivo is None or motivo in salida)
    if git(clon, "status", "--porcelain").stdout != antes:
        bien = False
        salida += "\n(el comprobador ha cambiado el estado del clon)"
    print(f"  {'OK   ' if bien else 'FALLO'} {tarea} {nombre}: salida {codigo}, esperada {esperado}")
    if not bien:
        fallos.append(f"{tarea} {nombre}")
        print("        " + salida.replace("\n", "\n        "))


def main():
    # En GitHub Actions la PR se prueba con HEAD suelto (spec 0085): se clona el commit, no la rama
    rama_real = git(REAL, "symbolic-ref", "--short", "-q", "HEAD", check=False).stdout.strip() or "HEAD suelto"
    inicial = huella_real()
    base = Path(tempfile.mkdtemp(prefix="prueba-0084-"))
    try:
        clon, dir_h = base / "copia", base / "handoffs"
        dir_h.mkdir()
        git(base, "clone", "-q", "--no-hardlinks", "--no-checkout", str(REAL), str(clon))
        git(clon, "fetch", "-q", str(REAL), "HEAD")
        git(clon, "remote", "set-url", "--push", "origin", "no-push-prueba-aislada")
        git(clon, "config", "core.hooksPath", ".githooks")
        git(clon, "config", "user.name", "Prueba 0084")
        git(clon, "config", "user.email", "prueba@example.invalid")
        git(clon, "switch", "-q", "-c", RAMA_PRUEBA, "FETCH_HEAD")
        assert not (clon / ".env").exists() and not (clon / "data").exists(), "el clon no debe tener .env ni data/"
        # Punto de partida fijo, aunque la spec real ya esté cerrada: en curso y con T011 como siguiente
        spec_md, tasks_md = clon / "specs" / SPEC / "spec.md", clon / "specs" / SPEC / "tasks.md"
        texto = spec_md.read_text(encoding="utf-8")
        spec_md.write_text(re.sub(r"^\*\*Estado\*\*: .*$", "**Estado**: en curso", texto, flags=re.M), encoding="utf-8")
        texto = tasks_md.read_text(encoding="utf-8")
        tasks_md.write_text(re.sub(r"^- \[X\] (T01[1-7])", r"- [ ] \1", texto, flags=re.M), encoding="utf-8")
        if git(clon, "status", "--porcelain").stdout:
            git(clon, "commit", "-q", "-m", "test(0084): punto de partida de la prueba", "--", str(spec_md), str(tasks_md))
        print(f"Clon aislado de {rama_real} en {clon}")

        # T011: handoff válido, en los dos sentidos
        caso("T011", "Codex → Claude Code, válido", clon, handoff(dir_h, "valido", clon), 0)
        caso("T011", "Claude Code → Codex, válido", clon, handoff(dir_h, "valido-codex", clon, agente_emisor="Claude Code",
                                                                  agente_receptor="Codex", estado="análisis"), 0)

        # T012: escenarios negativos
        caso("T012", "rama incorrecta", clon, handoff(dir_h, "rama", clon, rama="feature/0084-otra"), 1, "rama activa")
        caso("T012", "tarea obsoleta", clon, handoff(dir_h, "tarea", clon, siguiente_tarea_autorizada="T004"), 1, "primera tarea pendiente es T011")
        caso("T012", "campo obligatorio ausente", clon, handoff(dir_h, "campo", clon, bloqueos=None), 1, "sin campo obligatorio")
        caso("T012", "campo sin completar", clon, handoff(dir_h, "hueco", clon, fecha="<AAAA-MM-DD>"), 1, "vacío o sin completar")
        caso("T012", "estado desconocido", clon, handoff(dir_h, "estado", clon, estado="hecho"), 1, "estado no reconocido")
        caso("T012", "commit base inexistente", clon, handoff(dir_h, "commit", clon, commit_base="0" * 40), 1, "no existe el commit base")
        huerfano = git(clon, "commit-tree", "HEAD^{tree}", "-m", "chore(0084): huérfano de prueba").stdout.strip()
        caso("T012", "commit base de otro historial", clon, handoff(dir_h, "ajeno", clon, commit_base=huerfano), 1, "no es antecesor de HEAD")
        caso("T012", "spec inexistente", clon, handoff(dir_h, "spec", clon, spec="9999-no-existe"), 1, "no existe la spec")

        valido = handoff(dir_h, "valido-2", clon)
        (clon / "cambio-ajeno.txt").write_text("cambio que no es de la tarea\n", encoding="utf-8")
        caso("T012", "cambios ajenos sin confirmar", clon, valido, 1, "cambios sin confirmar")
        if not (clon / "cambio-ajeno.txt").exists():
            fallos.append("T012 el cambio ajeno no se conserva")
        (clon / "cambio-ajeno.txt").unlink()

        git(clon, "config", "--unset", "core.hooksPath")
        caso("T012", "hooks desactivados", clon, valido, 1, "core.hooksPath no es .githooks")
        git(clon, "config", "core.hooksPath", "otra-ruta")
        caso("T012", "hooks en otra ruta", clon, valido, 1, "core.hooksPath no es .githooks")
        git(clon, "config", "core.hooksPath", ".githooks")

        original = spec_md.read_text(encoding="utf-8")
        sin_plan = "\n".join(l for l in original.splitlines() if "aprueba el plan" not in l) + "\n"
        spec_md.write_text(sin_plan, encoding="utf-8")
        git(clon, "commit", "-q", "-m", "test(0084): spec de prueba sin aprobación del plan", "--", str(spec_md))
        caso("T012", "aprobación del plan ausente", clon, handoff(dir_h, "sin-plan", clon), 1, "aprobación del plan")
        sin_spec = "\n".join(l for l in sin_plan.splitlines() if "aprueba la spec" not in l) + "\n"
        spec_md.write_text(sin_spec.replace("**Estado**: en curso", "**Estado**: borrador"), encoding="utf-8")
        git(clon, "commit", "-q", "-m", "test(0084): spec de prueba en borrador", "--", str(spec_md))
        caso("T012", "aprobación de la spec ausente y borrador", clon, handoff(dir_h, "sin-spec", clon), 1, "aprobación de la spec")
        caso("T012", "spec en borrador", clon, handoff(dir_h, "borrador", clon), 1, "debe estar «aprobada» o «en curso»")
        git(clon, "reset", "-q", "--hard", "HEAD~2")  # solo en el clon temporal

        # T013: concurrencia y copias no registradas
        otra = base / "otra-copia"
        git(clon, "worktree", "add", "-q", "--force", str(otra), RAMA_PRUEBA)
        caso("T013", "misma rama en otra copia de trabajo", clon, handoff(dir_h, "concurrente", clon), 1, "usada por otros worktrees")
        caso("T013", "validar desde la copia concurrente", otra, handoff(dir_h, "desde-otra", clon), 1, "copia oficial")
        git(clon, "worktree", "remove", "--force", str(otra))
        caso("T013", "sin la copia concurrente, vuelve a ser válido", clon, handoff(dir_h, "sin-concurrencia", clon), 0)
        no_registrada = base / "copia-no-registrada"
        git(base, "clone", "-q", "--no-hardlinks", "--branch", RAMA_PRUEBA, str(clon), str(no_registrada))
        git(no_registrada, "config", "core.hooksPath", ".githooks")
        caso("T013", "copia de prueba no registrada en el handoff", no_registrada, handoff(dir_h, "no-registrada", clon), 1, "copia oficial")

        # T014: nada se publica ni cambia en el repositorio real
        r = git(clon, "push", "origin", f"HEAD:refs/heads/{RAMA_PRUEBA}", check=False)
        print(f"  {'OK   ' if r.returncode != 0 else 'FALLO'} T014 la subida desde el clon falla (salida {r.returncode})")
        if r.returncode == 0:
            fallos.append("T014 la subida no está desactivada")
        remoto = base / "remoto-desnudo.git"
        git(base, "init", "-q", "--bare", str(remoto))
        r = git(clon, "push", str(remoto), "HEAD:refs/heads/main", check=False)
        rechazo = r.returncode != 0 and "main" in (r.stdout + r.stderr)
        print(f"  {'OK   ' if rechazo else 'FALLO'} T014 pre-push rechaza subir a main (salida {r.returncode})")
        if not rechazo:
            fallos.append("T014 pre-push no rechaza main")
        git(clon, "switch", "-q", "-C", "main")   # una «main» local del clon, aunque el checkout no la tenga (CI)
        (clon / "fuera-de-rama.txt").write_text("x\n", encoding="utf-8")
        git(clon, "add", "fuera-de-rama.txt")
        r = git(clon, "commit", "-q", "-m", "chore: prueba en main", check=False)
        print(f"  {'OK   ' if r.returncode != 0 else 'FALLO'} T014 pre-commit rechaza commits en main (salida {r.returncode})")
        if r.returncode == 0:
            fallos.append("T014 pre-commit deja commitear en main")
        final = huella_real()
        for clave in inicial:
            iguales = inicial[clave] == final[clave]
            print(f"  {'OK   ' if iguales else 'FALLO'} T014 el repositorio real conserva {clave}")
            if not iguales:
                fallos.append(f"T014 cambia {clave} del repositorio real")
    finally:
        def _solo_lectura(func, ruta, _):
            Path(ruta).chmod(0o700)
            func(ruta)
        shutil.rmtree(base, onexc=_solo_lectura)
    print(f"pruebas de transferencia: {'OK' if not fallos else f'{len(fallos)} fallo(s)'}")
    return 1 if fallos else 0


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(errors="replace")
    except Exception:
        pass
    sys.exit(main())
