"""Una copia temporal de frontend/ para medir la compilación en frío sin tocar la compilación local (spec 0096, P28).

Antes (A-001) el arranque en frío borraba frontend/dist-react/.huella y, si la compilación fallaba, dejaba la web del
usuario sin marca. Ahora se compila en una carpeta propia con las mismas entradas (con sus fechas) y la
`node_modules` existente enlazada, sin instalar nada; al salir, con éxito o con fallo, se borra solo lo propio.
"""
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from frontend import montaje


def _enlazar(origen, destino):
    """node_modules sin copiarla: unión de directorios en Windows (no necesita privilegios) o enlace simbólico."""
    if os.name == "nt":
        r = subprocess.run(["cmd", "/c", "mklink", "/J", str(destino), str(origen)], capture_output=True)
        if r.returncode:
            raise OSError("no se ha podido enlazar node_modules")
    else:
        os.symlink(origen, destino, target_is_directory=True)


def _desenlazar(destino):
    """Quita el enlace sin entrar en él: lo que hay detrás es de otra carpeta y no se borra nunca."""
    if os.path.lexists(destino):
        if os.path.isjunction(destino) or os.path.islink(destino):
            os.rmdir(destino) if os.name == "nt" else os.unlink(destino)


class Compilacion:
    def __init__(self, origen=montaje.RAIZ, temporal=tempfile.mkdtemp):
        self.origen, self._temporal, self.raiz = Path(origen), temporal, None

    def __enter__(self):
        self.raiz = Path(self._temporal(prefix="garmin-claude-frio-"))
        try:
            for nombre in montaje.ENTRADAS:
                fuente = self.origen / nombre
                if fuente.is_dir():
                    (self.raiz / nombre).parent.mkdir(parents=True, exist_ok=True)
                    shutil.copytree(fuente, self.raiz / nombre, copy_function=shutil.copy2,
                                    ignore=shutil.ignore_patterns(*montaje.IGNORADOS))
                elif fuente.is_file():
                    shutil.copy2(fuente, self.raiz / nombre)
            modulos = self.origen / "node_modules"
            if modulos.is_dir():
                _enlazar(modulos, self.raiz / "node_modules")
        except BaseException:
            self.__exit__(None, None, None)
            raise
        return self

    def __exit__(self, *_):
        if self.raiz:
            _desenlazar(self.raiz / "node_modules")
            shutil.rmtree(self.raiz, ignore_errors=True)
        return False
