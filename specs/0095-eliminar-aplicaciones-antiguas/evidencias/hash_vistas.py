import sys, json, hashlib
sys.path.insert(0, "backend"); sys.path.insert(0, ".")
from datetime import datetime
from app.services import vistas_service
from backend.tests.integration.entradas_sinteticas import GENERADO, entradas
from backend.tests.integration import test_vistas
m = datetime.fromisoformat(GENERADO).astimezone()
for var in ("completa", "escasa"):
    D, X, PL = test_vistas.datos(var)
    r = vistas_service.componer(D, X, PL, m)
    c = json.dumps({"version": r["version"], "today": r["today"], "views": r["views"]}, sort_keys=True, ensure_ascii=False)
    print(var, r["version"], sorted(r["views"]), hashlib.sha256(c.encode()).hexdigest())
