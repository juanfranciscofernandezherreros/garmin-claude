"""Genera dashboard.html con los datos y el plan de Supabase, y los datos de las apps (APK y app nativa).

La plantilla de la página está aquí (pagina()); el cálculo de los datos, en datos_dashboard.py (spec 0049).
notas_local.py usa las dos cosas para servir el dashboard al día sin generar nada.
"""
import json
import sys
from pathlib import Path

from datos_dashboard import ErrorDatos, construir

ROOT = Path(__file__).parent
UI = ROOT / "ui"

# Tokens de diseño (spec 0087). Comunes: escala de letra (6 tamaños), pesos, espacios (base 4 px), radios y sombras.
# Color: superficie, texto, acento y estado (bien, aviso, mal, neutro), con texto ≥ 4,5:1 sobre --card y --bg en cada tema.
TOKENS_COMUNES = ("--logo-a:#2563eb;--logo-b:#7c3aed;--competicion:#ef4444;--t1:12px;--t2:14px;--t3:16px;--t4:20px;--t5:24px;--t6:32px;--w-n:400;--w-m:600;--w-b:700;"
                  "--s1:4px;--s2:8px;--s3:12px;--s4:16px;--s5:24px;--s6:32px;--r-s:6px;--r:12px;--r-full:999px;"
                  "--font:system-ui,-apple-system,\"Segoe UI\",Roboto,\"Helvetica Neue\",Arial,sans-serif")
TOKENS_CLARO = (TOKENS_COMUNES + ";--bg:#f5f6f8;--card:#fff;--tx:#0f172a;--mut:#4b5563;--bd:#e5e7eb;--ac:#2563eb;--ac-tx:#fff;"
                "--ok:#15803d;--warn:#b45309;--bad:#b91c1c;--neutral:#64748b;--club:#7e22ce;--club-tx:#fff;"
                "--tip-bg:#0f172a;--tip-tx:#fff;--sh:0 1px 2px rgba(15,23,42,.04),0 1px 3px rgba(15,23,42,.05);"
                "--sh-2:0 4px 18px rgba(15,23,42,.10)")
TOKENS_OSCURO = ("--bg:#0b0e13;--card:#141922;--tx:#e8ecf2;--mut:#a8b3c2;--bd:#2a3240;--ac:#6ea0ff;--ac-tx:#0b1220;"
                 "--ok:#4ade80;--warn:#fbbf24;--bad:#f87171;--neutral:#94a3b8;--club:#c084fc;--club-tx:#1a0b2e;"
                 "--tip-bg:#1e293b;--tip-tx:#f1f5f9;--sh:none;--sh-2:0 4px 18px rgba(0,0,0,.45)")

TEMPLATE = r"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Mis entrenamientos</title><meta name="color-scheme" content="light dark">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'%3E%3Ctext y='.9em' font-size='90'%3E%F0%9F%8F%83%3C/text%3E%3C/svg%3E">
<style>
/* ===== Tokens (spec 0087): un solo juego por tema. Todo color, tamaño, espacio, radio y sombra sale de aquí ===== */
:root{color-scheme:light;__CLARO__}
:root[data-theme="dark"]{color-scheme:dark;__OSCURO__}
@media(prefers-color-scheme:dark){:root:not([data-theme="light"]){color-scheme:dark;__OSCURO__}}
*{box-sizing:border-box}html{scroll-behavior:smooth;scrollbar-gutter:stable}/* spec 0087 (FR-020): con o sin barra de desplazamiento, la cabecera no se mueve al cambiar de pestaña */
small{font-size:var(--t1)}h1,h3,h4{font-size:inherit}/* spec 0087: sin tamaños por defecto del navegador fuera de la escala */
body{margin:0;background:var(--bg);color:var(--tx);font:var(--w-n) var(--t2)/1.5 var(--font);-webkit-font-smoothing:antialiased;font-variant-numeric:tabular-nums}
.wrap{max-width:1180px;margin:auto;padding:0 16px 40px}
header{position:sticky;top:0;z-index:5;background:color-mix(in srgb,var(--bg) 88%,transparent);backdrop-filter:blur(8px);border-bottom:1px solid var(--bd)}
.hd{display:flex;gap:12px;align-items:center;flex-wrap:wrap;padding:10px 0}
h1{font-size:var(--t4);margin:0;margin-right:auto}
.tabs,.seg{display:flex;background:var(--card);border:1px solid var(--bd);border-radius:var(--r);padding:2px}
.tabs button,.seg button{border:0;background:none;color:var(--mut);padding:6px 12px;border-radius:var(--r-s);font:inherit;cursor:pointer}
.tabs button.on,.seg button.on{background:var(--ac);color:var(--ac-tx)}
.chips{display:flex;gap:6px;flex-wrap:wrap;padding:0 0 10px}
.chip{border:1px solid var(--bd);background:var(--card);color:var(--tx);border-radius:var(--r-full);padding:4px 10px;font:inherit;font-size:var(--t1);cursor:pointer;display:flex;gap:6px;align-items:center}
.chip.on{border-color:var(--ac);box-shadow:0 0 0 1px var(--ac)}.chip i{width:8px;height:8px;border-radius:var(--r-full)}
.chip em{font-style:normal;color:var(--mut)}
.grid{display:grid;gap:12px;grid-template-columns:repeat(12,1fr);margin-top:14px}
.card{background:var(--card);border:1px solid var(--bd);border-radius:var(--r);padding:14px;box-shadow:var(--sh);min-width:0}
.c3{grid-column:span 3}/* Métricas en número variable (Peso): llenan la fila sin dejar huecos (spec 0087, FR-020) */.kpis{display:flex;flex-wrap:wrap;gap:inherit}.claves{display:grid;gap:8px;grid-template-columns:repeat(var(--col,3),minmax(0,1fr))}@media(max-width:860px){.claves{grid-template-columns:1fr}}.kpis>.card{flex:1 1 calc(100% / var(--col,4) - 14px)}@media(max-width:860px){.kpis>.card{flex-basis:calc(50% - 12px)}}.c4{grid-column:span 4}.c5{grid-column:span 5}.c6{grid-column:span 6}.c7{grid-column:span 7}.c8{grid-column:span 8}.c12{grid-column:span 12}
@media(max-width:860px){.c3{grid-column:span 6}.c4,.c5,.c6,.c7,.c8{grid-column:span 12}}
h2{font-size:var(--t1);text-transform:uppercase;letter-spacing:.04em;margin:0 0 10px;color:var(--mut);font-weight:var(--w-m);display:flex;justify-content:space-between;align-items:center}
/* spec 0087 (FR-020): una métrica junto a una tarjeta más alta se centra en vez de dejar el hueco debajo */.card.kpi{display:flex;flex-direction:column;justify-content:center}.kpi b{display:block;font-size:var(--t5);letter-spacing:-.02em;line-height:1.1}.kpi span{color:var(--mut);font-size:var(--t1)}.kpi small{color:var(--mut)}
svg{display:block;width:100%;height:auto;overflow:visible}svg text{fill:var(--mut);font-size:var(--t1)}
#tip{position:fixed;pointer-events:none;background:var(--tip-bg);color:var(--tip-tx);font-size:var(--t1);padding:5px 8px;border-radius:var(--r-s);display:none;z-index:50;white-space:nowrap}
.list{display:grid;gap:8px;margin-top:14px}
.tools{display:flex;gap:8px;margin-top:14px;flex-wrap:wrap}
input,select{background:var(--card);color:var(--tx);border:1px solid var(--bd);border-radius:var(--r);padding:7px 10px;font:inherit}
input{flex:1;min-width:160px}
.act{display:grid;grid-template-columns:44px 1fr auto;gap:12px;align-items:center;background:var(--card);border:1px solid var(--bd);border-radius:var(--r);padding:10px 12px;cursor:pointer;box-shadow:var(--sh)}
.act:hover{border-color:var(--ac)}
.ic{width:44px;height:44px;border-radius:var(--r);display:grid;place-items:center;font-size:var(--t4)}
.act .n{font-weight:var(--w-m);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.act .s{color:var(--mut);font-size:var(--t1)}
.act .m{display:flex;gap:16px;text-align:right}.act .m div b{display:block;font-size:var(--t3)}.act .m span{font-size:var(--t1);color:var(--mut)}
@media(max-width:620px){.act .m div:nth-child(n+3){display:none}.act .m{gap:12px}}
#dr{position:fixed;inset:0;background:rgba(0,0,0,.45);display:none;z-index:20}
#drc{position:absolute;right:0;top:0;bottom:0;width:min(760px,100%);background:var(--bg);overflow:auto;padding:16px;box-shadow:var(--sh-2)}
.back{border:1px solid var(--bd);background:var(--card);color:var(--tx);border-radius:var(--r);padding:6px 12px;cursor:pointer;font:inherit}
.ncw{display:flex;flex-wrap:wrap;gap:20px;align-items:flex-start}.ncw>div{flex:1 1 300px;min-width:0}
.ncn{display:flex;align-items:center;gap:8px;margin-bottom:10px}.ncn b{flex:1;text-align:center}.ncn button:disabled{opacity:.35;cursor:default}
.ncal{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:4px}.ncal i{font-style:normal;font-size:var(--t1);color:var(--mut);text-align:center}
.ncal button{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;min-height:48px;padding:4px 0;background:var(--card);color:var(--tx);border:1px solid var(--bd);border-top:4px solid var(--bd);border-radius:var(--r);font:inherit;cursor:pointer;overflow:hidden}
.ncal button small{font-size:var(--t1);color:var(--mut)}.ncal button:disabled{opacity:.4;cursor:default}
.ncal button.hoy b{text-decoration:underline;color:color-mix(in srgb,var(--ac) 70%,var(--tx))}.ncal button.sel{background:color-mix(in srgb,var(--ac) 16%,var(--card));box-shadow:0 0 0 2px var(--ac)}
.ncal button:focus-visible{outline:2px solid var(--tx);outline-offset:2px}.ncd{padding-left:12px}
.ritmos{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:var(--s2)}.ritmos>div{border:1px solid var(--bd);border-radius:var(--r-s);padding:var(--s3)}.ritmos span{display:block;font-size:var(--t1);color:var(--mut);font-weight:var(--w-m)}.ritmos b{display:block;font-size:var(--t4);margin-top:2px}.ritmos p{margin:4px 0 0;font-size:var(--t2)}.card>.nota{margin:var(--s3) 0 0}
/* Pie, notas y descargos (spec 0087, H-M8): texto secundario de la escala, legible */.nota,.descargo{font-size:var(--t2);color:var(--mut);line-height:1.45}.descargo{margin:var(--s3) 2px 0}
.kp{display:grid;grid-template-columns:repeat(auto-fit,minmax(110px,1fr));gap:8px;margin:12px 0}
.kp div{background:var(--card);border:1px solid var(--bd);border-radius:var(--r);padding:8px 10px}.kp b{display:block;font-size:var(--t3)}.kp span{font-size:var(--t1);color:var(--mut)}
table{width:100%;border-collapse:collapse;font-size:var(--t2)}th,td{padding:6px 8px;border-bottom:1px solid var(--bd);text-align:right;white-space:nowrap}
th{color:var(--mut);font-weight:var(--w-m);font-size:var(--t1)}td:first-child,th:first-child{text-align:left}
.tw{overflow-x:auto}/* sin scroll vertical interior (spec 0087, FR-017): las tablas largas se pliegan con «Ver las N filas» */
table.larga:not(.todas) tbody tr:nth-child(n+8){display:none}.vermas{margin-top:10px}
.zb{display:flex;height:26px;border-radius:var(--r-s);overflow:hidden;gap:2px}.zb i{display:block;min-width:2px}
.zl{display:flex;gap:12px;flex-wrap:wrap;margin-top:6px;font-size:var(--t1);color:var(--mut)}
.pb{display:inline-block;height:8px;border-radius:var(--r-s);background:var(--ac);vertical-align:middle;margin-left:6px}
.empty{color:var(--mut);padding:30px;text-align:center}
/* Estado común vacío · sin conexión · error (spec 0087, FR-018): neutro, con icono, explicación y la acción solo si sirve */
.estado{display:flex;gap:12px;align-items:flex-start;padding:16px;border-radius:var(--r-s);background:color-mix(in srgb,var(--mut) 8%,transparent);color:var(--tx)}
.estado>svg.i{flex:none;width:24px;height:24px;color:var(--mut);margin-top:1px}
.estado b{display:block}.estado p{margin:4px 0 0;color:var(--mut)}.estado .btn{margin-top:12px}
.estado.est-error>svg.i{color:var(--bad)}
/* comparar entrenamientos (spec 0081) */
.tools .cmpb{margin-top:0;align-self:stretch}.btn.sec{background:transparent;color:var(--tx);border:1px solid var(--bd)}.btn:disabled{opacity:.5;cursor:default}
.cmpbar{display:flex;gap:12px;justify-content:space-between;align-items:center;flex-wrap:wrap;background:var(--card);border:1px solid var(--ac);border-radius:var(--r);padding:10px 12px;margin:12px 0;position:sticky;bottom:12px;z-index:4;box-shadow:var(--sh)}
.cmpbtn{display:flex;gap:8px;flex-wrap:wrap}.cmpbtn .btn{margin-top:0}
.cmpav{margin:8px 0;padding:8px 10px;border-radius:var(--r);border:1px solid var(--warn);color:var(--tx);background:var(--bg);font-size:var(--t2)}
.act.cmp{grid-template-columns:44px 1fr auto}.act.sel{border-color:var(--ac);box-shadow:0 0 0 2px var(--ac)}.act.off{opacity:.45}
.cmpdos{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:12px 0}.cmpact{display:flex;gap:10px;align-items:center;background:var(--bg);border:1px solid var(--bd);border-radius:var(--r);padding:8px;min-width:0}.cmpact b{display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.cmpfs{display:grid;gap:10px}.cmpf{display:grid;grid-template-columns:1fr auto;gap:2px 12px;align-items:center}.cmpf span{display:block;color:var(--mut);font-size:var(--t1)}.cmpd{text-align:right}.cmpd span{color:inherit;opacity:.85}
.cmpbr{grid-column:1/-1;position:relative;height:6px;border-radius:var(--r-s);background:var(--bd)}.cmpbr:before{content:'';position:absolute;left:50%;top:-2px;bottom:-2px;width:1px;background:var(--mut)}.cmpbr i{position:absolute;top:0;height:6px;border-radius:var(--r-s)}
@media(max-width:620px){.cmpdos{grid-template-columns:1fr}}
.cg{display:grid;grid-template-columns:repeat(7,minmax(0,1fr)) 64px;gap:4px}
.ch{font-size:var(--t1);color:var(--mut);text-align:center;padding:2px 0}
.cc{min-height:86px;border:1px solid var(--bd);border-radius:var(--r);padding:4px;cursor:pointer;display:flex;flex-direction:column;gap:3px;min-width:0;overflow:hidden}
.cc.out{opacity:.4}.cc.td{border-color:var(--ac);box-shadow:0 0 0 1px var(--ac)}.cc.sel{background:var(--bg)}.cc.rc{border-color:var(--competicion)}
.cc .dn{font-size:var(--t1);color:var(--mut)}
.chip2{font-size:var(--t1);line-height:1.25;border-radius:var(--r-s);padding:2px 4px;overflow:hidden}.chip2 .lb{display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.chip2 b{font-weight:var(--w-m)}
.done{font-size:var(--t1);color:var(--ok);font-weight:var(--w-m)}
.cc.sm2{cursor:default;align-items:center;justify-content:center;text-align:center;background:var(--bg)}.cc.sm2 b{font-size:var(--t2)}.cc.sm2 span{font-size:var(--t1);color:var(--mut)}
#coherencia{margin:12px 16px 0;padding:10px 14px;background:var(--card);border:1px solid var(--bd);border-left:4px solid var(--warn);border-radius:var(--r);font-size:var(--t2);overflow-wrap:anywhere}#coherencia summary{cursor:pointer;font-weight:var(--w-b)}
.club .chip2{border:3px solid var(--club);background:color-mix(in srgb,var(--club) 18%,transparent);padding:2px}.cg .cc.club.td[data-k]{box-shadow:0 0 0 3px var(--ac)}.cg .cc.club.sel[data-k]{background:color-mix(in srgb,var(--club) 36%,transparent)}
.club .chip2{background:var(--club);color:var(--club-tx)}.clubt{display:block;font-style:normal;font-weight:var(--w-b);font-size:var(--t1);letter-spacing:.04em}.clubk{background:var(--club);color:var(--club-tx);font-weight:var(--w-b);border-radius:var(--r-s);padding:1px 5px}
@media(max-width:620px){.club .chip2{padding:2px 1px;text-align:center}.clubt{font-size:var(--t1);letter-spacing:0}.cg{grid-template-columns:repeat(7,minmax(0,1fr)) 44px;gap:2px}.cc{min-height:60px;padding:2px}.chip2 .lb{display:none}.cc.sm2 b{font-size:var(--t1)}}
/* ===== capa de diseño ===== */
[hidden]{display:none!important}

header{background:color-mix(in srgb,var(--bg) 85%,transparent)}
.hd{padding:12px 0}
.brand{display:flex;align-items:center;gap:10px;margin-right:auto;min-width:0}
.logo{width:36px;height:36px;border-radius:var(--r);background:linear-gradient(135deg,var(--logo-a),var(--logo-b));display:grid;place-items:center;font-size:var(--t4);flex:none}
.brand h1{font-size:var(--t3);font-weight:var(--w-b);letter-spacing:-.01em;margin:0}.brand small{display:block;color:var(--mut);font-size:var(--t1);font-weight:var(--w-n)}
.tabs button,.seg button{font-weight:var(--w-m);transition:background .15s,color .15s}.tabs button:hover:not(.on),.seg button:hover:not(.on){color:var(--tx)}
/* ===== navbar superior fijo, solo texto, con ☰ en pantallas estrechas (specs 0026, 0027 y 0028) ===== */
header.topbar{position:sticky;top:0;z-index:10;background:color-mix(in srgb,var(--bg) 86%,transparent);backdrop-filter:saturate(1.4) blur(12px);-webkit-backdrop-filter:saturate(1.4) blur(12px);border-bottom:1px solid var(--bd);transition:box-shadow .2s}
header.topbar.sc{box-shadow:var(--sh-2)}
header.topbar .wrap{padding-bottom:0}
header.topbar .hd{display:flex;flex-wrap:wrap;align-items:center;gap:0 12px;padding:0;min-height:64px}
header.topbar .brand{margin-right:auto;flex:0 1 auto;padding:10px 0}
header.topbar .temasel{flex:none;position:relative}
#temas{position:absolute;right:0;top:calc(100% + 6px);z-index:30;min-width:180px;display:grid;gap:2px;padding:6px;background:var(--card);border:1px solid var(--bd);border-radius:var(--r);box-shadow:var(--sh-2)}
#temas[hidden]{display:none}
#temas button{min-height:44px;display:flex;align-items:center;gap:10px;padding:0 12px;border:0;background:none;color:var(--tx);font:inherit;font-size:var(--t3);text-align:left;border-radius:var(--r-s);cursor:pointer}
#temas button:hover{background:color-mix(in srgb,var(--tx) 6%,transparent)}
#temas button[aria-checked="true"]{color:var(--ac);font-weight:var(--w-m);background:color-mix(in srgb,var(--ac) 12%,transparent)}
#temas button:focus-visible{outline:2px solid var(--ac);outline-offset:-2px}
#temas svg{width:18px;height:18px;flex:none;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
#tabs{display:flex;gap:2px;align-self:stretch;background:none;border:0;border-radius:0;padding:0}
#tabs button{position:relative;display:flex;align-items:center;padding:0 12px;border-radius:0;background:none;color:var(--mut);font-size:var(--t2);font-weight:var(--w-m);white-space:nowrap;cursor:pointer;transition:color .15s}
#tabs button::after{content:"";position:absolute;left:12px;right:12px;bottom:0;height:3px;border-radius:var(--r-s) var(--r-s) 0 0;background:var(--ac);transform:scaleX(0);transition:transform .2s}
#tabs button:hover:not(.on){color:var(--tx)}
#tabs button.on{background:none;color:var(--ac)}
#tabs button.on::after{transform:scaleX(1)}
#tabs button:focus-visible{outline:2px solid var(--ac);outline-offset:-4px;border-radius:var(--r)}
header.topbar .sub{display:flex;gap:10px;align-items:center;flex-wrap:wrap}
header.topbar .sub:has(>:not([hidden])){padding:10px 0}
header.topbar .sub .chips{padding:0}
@media(max-width:1199px){header.topbar .brand small{display:none}}
@media(max-width:1399px){body.con-sincro header.topbar .brand small{display:none}}/* con sincronizar en la cabecera no cabe (spec 0087); la fecha sigue en el pie y en Hoy */
#navtg{display:none;flex:none;border:1px solid var(--bd);background:var(--card);color:var(--tx);border-radius:var(--r);width:40px;height:36px;cursor:pointer;place-items:center;padding:0}
#navtg svg{width:20px;height:20px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round}
#navtg .x{display:none}header.topbar.open #navtg .x{display:block}header.topbar.open #navtg .m{display:none}
header.topbar.open{box-shadow:var(--sh-2);background:var(--bg);backdrop-filter:none;-webkit-backdrop-filter:none}/* menú ☰ abierto: fondo opaco (spec 0029) */
/* < 1100 px (specs 0028 y 0065): botón ☰ y menú desplegable en vertical bajo la barra, solo texto */
@media(max-width:1099px){
 #navtg{display:grid}
 #tabs{display:none;order:3;flex:0 0 100%;flex-direction:column;gap:2px;padding:6px 0 12px;border-top:1px solid var(--bd);max-height:calc(100vh - 80px);overflow-y:auto}
 header.topbar.open #tabs{display:flex;animation:navIn .18s ease-out}
 #tabs button{height:44px;padding:0 12px;border-radius:var(--r);font-size:var(--t3)}
 #tabs button::after{display:none}
 #tabs button:hover:not(.on){background:color-mix(in srgb,var(--tx) 6%,transparent)}
 #tabs button.on{background:color-mix(in srgb,var(--ac) 12%,transparent)}
}
@keyframes navIn{from{opacity:0;transform:translateY(-6px)}to{opacity:1;transform:none}}
/* spec 0030: franja de recuperación, leyenda de sueño, frases del entrenador e icono de tema */
.rsg{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:0}.rsi{padding:2px 16px;border-left:1px solid var(--bd);min-width:0}.rsi:first-child{border-left:0;padding-left:0}
.rsi>span{display:block;color:var(--mut);font-size:var(--t1)}.rsi>b{display:block;font-size:var(--t5);font-weight:var(--w-b);margin:2px 0}.rsi small{color:var(--mut)}
@media(max-width:860px){.rsg{grid-template-columns:1fr 1fr;gap:14px 0}.rsi:nth-child(odd){border-left:0;padding-left:0}.rsi{padding:0 12px}}
.slg{display:flex;flex-wrap:wrap;gap:4px 12px;margin-top:8px;font-size:var(--t1);color:var(--mut)}.slg span{display:inline-flex;align-items:center;gap:5px}.slg i{width:10px;height:10px;border-radius:var(--r-s);display:inline-block}
.secT{margin:26px 2px 0;font-size:var(--t1);font-weight:var(--w-m);text-transform:uppercase;letter-spacing:.06em;color:var(--mut)}
ul.cmsg{margin:10px 0 0;padding-left:20px}ul.cmsg li{margin:4px 0}.cmas{margin-top:6px}.cmas>summary{cursor:pointer;color:var(--ac);font-weight:var(--w-m);font-size:var(--t2)}
#theme{display:grid;place-items:center;padding:0}#theme svg{width:18px;height:18px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
.icon-btn{border:1px solid var(--bd);background:var(--card);color:var(--tx);border-radius:var(--r);width:36px;height:36px;cursor:pointer;font-size:var(--t3)}
.card{border-radius:var(--r);padding:16px;transition:box-shadow .15s,border-color .15s}
h2{font-size:var(--t1);letter-spacing:.06em;margin-bottom:12px}
.kpi b{font-size:var(--t5);font-weight:var(--w-b)}
.grid{gap:14px;margin-top:16px}
button:focus-visible,.act:focus-visible,.cc:focus-visible,input:focus-visible,select:focus-visible{outline:2px solid var(--ac);outline-offset:2px}
.act{transition:border-color .15s,transform .15s}.act:hover{transform:translateY(-1px)}
.cc{transition:border-color .15s,background .15s}.cc[data-k]:hover{border-color:var(--ac)}
#dr{backdrop-filter:blur(2px)}
#drc{padding:20px;animation:sl .2s ease-out}#drc .back{position:sticky;top:0;z-index:3;box-shadow:var(--sh)}
@keyframes sl{from{transform:translateX(28px);opacity:0}to{transform:none;opacity:1}}
.hero{display:grid;grid-template-columns:1.5fr 1fr 1fr;grid-template-areas:"hoy car sem" "rec rec rec" "que que que" "com com com";gap:14px;margin-top:16px}
.h-hoy{grid-area:hoy}.h-car{grid-area:car}.h-sem{grid-area:sem}.h-rec{grid-area:rec}.h-que{grid-area:que}.h-com{grid-area:com}.hero .dias{font-size:var(--t6);font-weight:var(--w-b);margin-top:auto}
.hero .card{display:flex;flex-direction:column;gap:6px}
.hero .big{font-size:var(--t4);font-weight:var(--w-b);letter-spacing:-.01em;line-height:1.25}
.hero .row{display:flex;align-items:center;gap:12px}
.btn{align-self:flex-start;border:0;background:var(--ac);color:var(--ac-tx);border-radius:var(--r);padding:8px 14px;font:inherit;font-weight:var(--w-m);cursor:pointer;margin-top:auto}
.bar{height:8px;border-radius:var(--r-full);background:var(--bd);overflow:hidden}.bar i{display:block;height:100%;border-radius:var(--r-full);background:var(--ac)}
/* móvil: sesión, valoración de recuperación y, debajo, carrera y semana en una fila compacta (spec 0008) */
@media(max-width:860px){.hero{grid-template-columns:1fr 1fr;grid-template-areas:"hoy hoy" "rec rec" "que que" "com com" "car sem"}.h-car,.h-sem{padding:12px}.h-car .big,.h-sem .big{font-size:var(--t3)}.hero .dias{font-size:var(--t4)}.h-car .sm,.h-sem .sm{font-size:var(--t1)}}
.cv{display:flex;gap:10px;align-items:center;flex-wrap:wrap}.cv i{width:14px;height:14px;border-radius:var(--r-full);flex:none}.cv b{font-size:var(--t4)}
.cmsg{font-size:var(--t3);line-height:1.6;margin-top:10px}
.ckp{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:10px}.ckp div{background:var(--bg);border:1px solid var(--bd);border-radius:var(--r);padding:10px 12px}.ckp b{display:block;font-size:var(--t4);font-weight:var(--w-b)}.ckp span{color:var(--mut);font-size:var(--t1)}
.ckp .prota{grid-column:1/-1;border-color:var(--ac)}.ckp .prota b{font-size:var(--t6)}/* métrica protagonista de Resumen (spec 0087, FR-019) */
/* Secciones de consulta plegadas (spec 0087, FR-016): título pulsable, contenido al desplegar */
.card.plg>h2{cursor:pointer;min-height:44px;display:flex;align-items:center;justify-content:space-between;gap:var(--s2);margin:-8px 0}
.card.plg>h2::after{content:"";flex:none;width:8px;height:8px;border-right:2px solid var(--mut);border-bottom:2px solid var(--mut);transform:rotate(45deg);margin:0 4px 4px auto;transition:transform .15s}
.card.plg.abierta>h2::after{transform:rotate(-135deg);margin-bottom:-4px}.card.plg.abierta>h2{margin-bottom:var(--s2)}
.card.plg:not(.abierta)>:not(h2){display:none!important}.card.plg:not(.abierta){align-self:start}
@media(min-width:861px){.card.dosc>.cl{display:grid;grid-template-columns:1fr 1fr;column-gap:var(--s5)}}.card.plg>h2:focus-visible{outline:2px solid var(--ac);outline-offset:2px;border-radius:var(--r-s)}
.clamp3{display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.enlace{background:none;border:0;color:var(--ac);font:inherit;font-weight:var(--w-m);padding:0;min-height:44px;cursor:pointer}
.bloq{background:var(--bg);border-radius:var(--r);padding:10px 12px}.bloq.ya{box-shadow:inset 0 0 0 2px var(--ac)}
.bloqs{display:grid;gap:8px;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));margin-top:8px}
details.plgd{margin-top:8px}details.plgd>summary{cursor:pointer;color:var(--ac);font-weight:var(--w-m);min-height:44px;display:flex;align-items:center}
.ag{margin-top:10px}.agh{display:flex;justify-content:space-between;gap:10px;align-items:flex-start}.agh .pl{cursor:pointer}
.agv{font-size:var(--t1);font-weight:var(--w-m);padding:3px 10px;border-radius:var(--r-full);max-width:55%;text-align:right;flex:none}
.aga{padding:3px 0;cursor:pointer;color:var(--ac)}
/* recuperación del día en una sola línea de texto (spec 0008) */
.agr{margin-top:6px;font-size:var(--t1);line-height:1.5;color:var(--mut)}.agr b{color:var(--tx)}.agr span+span::before{content:" · "}
/* franja de próximos días (spec 0008) */
.agf{margin-top:8px;padding:10px 14px}.agft{font-size:var(--t1);font-weight:var(--w-m);color:var(--mut);text-transform:uppercase;letter-spacing:.04em;margin-bottom:2px}
.agfl{display:flex;gap:10px;padding:5px 0;cursor:pointer;border-top:1px solid var(--bd);font-size:var(--t2)}.agfl:first-of-type{border-top:0}.agfl b{min-width:58px;flex:none}
.agn{margin:8px 0 0;font-size:var(--t2);line-height:1.45}
.agwk>summary{cursor:pointer;list-style:none;user-select:none}.agwk>summary::-webkit-details-marker{display:none}
.agwk>summary>span:first-child::before{content:"▸";display:inline-block;width:1em;transition:transform .15s}.agwk[open]>summary>span:first-child::before{transform:rotate(90deg)}
.agwk:not([open])>summary{background:var(--card);border:1px solid var(--bd);border-radius:var(--r);padding:10px 12px;margin-top:10px}.agw{margin:22px 2px 2px;font-weight:var(--w-m);color:var(--mut);font-size:var(--t2);display:flex;justify-content:space-between;gap:8px}
.cl{display:grid;gap:10px}.cl>div{display:grid;grid-template-columns:30px 1fr;gap:8px;align-items:start}.cl .e{font-size:var(--t4);line-height:1.2}.cl b{display:block}.cl span{color:var(--mut)}
.cg2 h2 b{color:var(--ok)}.cw2 h2 b{color:var(--warn)}
footer{color:var(--mut);font-size:var(--t2);line-height:1.5;text-align:center;padding:28px 16px 36px}
/* «Sincronizar con Garmin» (spec 0058): en la cabecera, junto al tema, para no tapar contenido (spec 0087, FR-020) */
#sincro{flex:none;display:grid;place-items:center;padding:0;color:var(--ac)}
#sincro[hidden]{display:none}#sincro:hover{background:color-mix(in srgb,var(--ac) 10%,var(--card))}#sincro:focus-visible{outline:2px solid var(--ac);outline-offset:2px}
#sincro svg{width:18px;height:18px;fill:none;stroke:currentColor;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round}
#sincro:disabled{cursor:progress;color:var(--mut)}#sincro:disabled svg{animation:gira 1s linear infinite}
@keyframes gira{to{transform:rotate(360deg)}}
#sincmsg{position:fixed;right:20px;top:76px;z-index:40;max-width:min(360px,calc(100vw - 40px));box-sizing:border-box;padding:10px 14px;border-radius:var(--r);background:var(--card);color:var(--tx);border:1px solid var(--bd);box-shadow:var(--sh-2);font-size:var(--t2);overflow-wrap:anywhere;cursor:pointer}
#sincmsg:empty{display:none}
/* Iconos SVG monocromos (spec 0087, FR-013): heredan el color y el tamaño del texto */
svg.i{display:inline-block;width:1.15em;height:1.15em;vertical-align:-.2em;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round;flex:none}
nav.barra,#pest{display:none}
@media(max-width:620px){.brand small{display:none}.tabs button,.seg button{padding:6px 9px}
 .hd{gap:8px}.chips{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none;padding-bottom:12px}.chips::-webkit-scrollbar{display:none}.chip{flex:none}}
/* Notas (spec 0042) */
#cm .cmdia,#cm .cmhist{display:flex;flex-wrap:wrap;gap:6px;align-items:center}#cm .cmhist{margin-top:6px}#cm .cmhist .sel{border-color:var(--ac);box-shadow:0 0 0 1px var(--ac)}#cm button:disabled{opacity:.4}
#cm input,#cm select,#cm textarea{font:inherit;color:var(--tx);background:var(--bg);border:1px solid var(--bd);border-radius:var(--r);padding:8px;max-width:100%;box-sizing:border-box}
#cm .cmform{display:grid;gap:8px;max-width:520px;margin-top:12px}#cm .cmform .btn{justify-self:start}#cm .btn.sec{background:transparent;color:var(--tx);border:1px solid var(--bd)}
#cm .nota{display:flex;flex-wrap:wrap;gap:8px;align-items:flex-start;border-top:1px solid var(--bd);padding:10px 0 2px;margin-top:8px}#cm .cmm{font-weight:var(--w-b);min-width:104px}#cm .nt{flex:1;min-width:150px;white-space:pre-wrap;overflow-wrap:anywhere}#cm .nota textarea{flex:1 1 100%}#cm .nbs{display:flex;gap:6px;margin-left:auto}
.artl{display:grid;gap:4px;width:100%;text-align:left;font:inherit;color:var(--tx);background:var(--bg);border:1px solid var(--bd);border-radius:var(--r);padding:12px 14px;margin-top:8px;cursor:pointer}.artl:hover{border-color:var(--ac)}.artl b{font-size:var(--t3)}.artl small{color:var(--mut)}
.art{line-height:1.6;overflow-wrap:anywhere}.art>*{max-width:760px}.art h1{font-size:var(--t4);margin:14px 0 2px;line-height:1.25}.art h3{margin:22px 0 4px;font-size:var(--t3)}.art p{margin:8px 0}.art ul{margin:8px 0;padding-left:20px}.art li{margin:4px 0}
.artf{display:grid;gap:8px;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));margin:10px 0}.artf>div{display:grid;gap:4px;align-content:start;background:var(--bg);border-radius:var(--r);padding:10px 12px}
.artd{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:10px 0}.artd>.sm{flex:1 1 100%}.art .artd button{max-width:100%;text-align:left;white-space:normal}
#no .nform form{display:grid;gap:8px;max-width:520px}
#no input,#no textarea{font:inherit;font-size:var(--t3);color:var(--tx);background:var(--bg);border:1px solid var(--bd);border-radius:var(--r);padding:10px;width:100%;min-width:0}
#no .nota{display:flex;flex-wrap:wrap;gap:8px;justify-content:space-between;align-items:flex-start;border-top:1px solid var(--bd);padding:10px 0 2px;margin-top:8px}
#no .nt{white-space:pre-wrap;overflow-wrap:anywhere;flex:1 1 220px;min-width:0}
#no .nbs{display:flex;gap:6px}
</style></head><body>
<header class="topbar"><div class="wrap">
 <div class="hd"><div class="brand"><div class="logo">🏃</div><div><h1>Mis entrenamientos</h1><b id="pest" aria-hidden="true"></b><small>Media de Madrid · 4 abr 2027 · actualizado __BUILT__</small></div></div>
  <div class="tabs" id="tabs" role="navigation" aria-label="Secciones"><button data-t="hoy" class="on" aria-current="page">Hoy</button><button data-t="rs">Resumen</button><button data-t="ag">Agenda</button><button data-t="rd">Forma</button><button data-t="ls">Actividad</button><button data-t="pl">Plan</button><button data-t="ar">Artículos</button><button data-t="nu">Nutrición</button><button data-t="no">Notas</button><button data-t="ps">Peso</button></div>
  <button type="button" id="sincro" class="icon-btn" hidden title="Sincronizar con Garmin" aria-label="Sincronizar con Garmin"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 11a8 8 0 0 0-14.3-4.9L4 8"/><path d="M4 3v5h5"/><path d="M4 13a8 8 0 0 0 14.3 4.9L20 16"/><path d="M20 21v-5h-5"/></svg></button>
  <div class="temasel"><button type="button" class="icon-btn" id="theme" aria-haspopup="true" aria-expanded="false" aria-controls="temas" aria-label="Tema">◐</button>
   <div id="temas" role="menu" aria-label="Tema" hidden><button type="button" role="menuitemradio" data-v="">Automático</button><button type="button" role="menuitemradio" data-v="light">Claro</button><button type="button" role="menuitemradio" data-v="dark">Oscuro</button></div></div>
  <button id="navtg" type="button" aria-controls="tabs" aria-expanded="false" aria-label="Abrir el menú"><svg class="m" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg><svg class="x" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg></button></div>
 <div class="sub"><div class="seg" id="rng"><button data-r="30">30 días</button><button data-r="90">90 días</button><button data-r="0" class="on">Todo</button></div>
 <div class="chips" id="chips"></div></div>
</div></header>
<div class="wrap"><div id="hoy"></div><div id="rs" hidden></div><div id="ag" hidden></div><div id="rd" hidden></div><div id="ls" hidden></div><div id="pl" hidden></div><div id="ar" hidden></div><div id="nu" hidden></div><div id="no" hidden></div><div id="ps" hidden></div></div>
<footer>Datos de Garmin Connect · __NACT__ actividades · leídos de Supabase el __BUILT__<span id="recarga" hidden> · <a href="?fresco=1" style="color:var(--ac)">Volver a leer</a></span></footer>
<div id="sincmsg" role="status" title="Pulsa para cerrar"></div>
<nav class="barra" aria-label="Secciones principales"><div id="mas" hidden><button data-t="rd">Forma</button><button data-t="ls">Actividad</button><button data-t="ar">Artículos</button><button data-t="nu">Nutrición</button><button data-t="no">Notas</button><button data-t="ps">Peso</button></div>
 <button data-t="hoy"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg><span>Hoy</span></button>
 <button data-t="ag"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/></svg><span>Agenda</span></button>
 <button data-t="pl"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 6h11M9 12h11M9 18h11"/><path d="M4 6h.01M4 12h.01M4 18h.01"/></svg><span>Plan</span></button>
 <button data-t="rs"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/></svg><span>Resumen</span></button>
 <button id="masb" type="button" aria-controls="mas" aria-expanded="false"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="5" cy="12" r="1.5"/><circle cx="12" cy="12" r="1.5"/><circle cx="19" cy="12" r="1.5"/></svg><span>Más</span></button></nav>
<div id="dr" role="dialog" aria-modal="true"><div id="drc"></div></div><div id="tip"></div>
<script id="dj" type="application/json">__DATA__</script>
<script id="xj" type="application/json">__DET__</script>
<script id="pj" type="application/json">__PLAN__</script>
<script>
let D=JSON.parse(dj.textContent),X=JSON.parse(xj.textContent);
/*__TIPOS_JS__*/
/*__ICONOS_JS__*/
/*__FORMATO_JS__*/
const $=s=>document.querySelector(s);
const tip=$('#tip');
function tipOn(e,h){tip.innerHTML=h;tip.style.display='block';tip.style.left=Math.min(e.clientX+12,innerWidth-tip.offsetWidth-8)+'px';tip.style.top=(e.clientY+14)+'px'}
const tipOff=()=>tip.style.display='none';
let st={range:0,type:'all',tab:'hoy',q:'',sort:'date',met:'km',pm:'',pd:'',nm:'',nd:''};
const cutoff=()=>st.range?iso(new Date(Date.now()-st.range*864e5)):'';
const filt=()=>filtrarActividades(st.range,st.type);  // ui/actividad.js (spec 0034)

/* ---------- gráficos ---------- */
// paso: lista de pasos posibles para el eje (p. ej. [1,2,3] horas); el eje sube al múltiplo siguiente con ≤ 4 intervalos (spec 0017)
function bars(el,data,{fmt=v=>v,color='var(--ac)',h=190,colors,paso,tfmt}={}){
 const W=640,p=30,n=data.length;if(!n){el.innerHTML='<div class="empty">Sin datos</div>';return}
 let mx=Math.max(1e-9,...data.map(d=>d[1])),nt=3;
 if(paso){const s=paso.find(s=>Math.ceil(mx/s)<=4)||paso.at(-1);nt=Math.max(1,Math.ceil(mx/s));mx=nt*s}
 const bw=(W-p)/n,ch=h-p-8,tf=tfmt||fmt;
 let s=`<svg viewBox="0 0 ${W} ${h}">`;
 for(let i=0;i<=nt;i++){const y=8+ch*(1-i/nt);s+=`<line x1="${p}" x2="${W}" y1="${y}" y2="${y}" stroke="var(--bd)"/><text x="${p-4}" y="${y+3}" text-anchor="end">${tf(mx*i/nt)}</text>`}
 data.forEach((d,i)=>{const bh=ch*d[1]/mx,x=p+i*bw;
  s+=`<rect data-i="${i}" x="${x+bw*.12}" y="${8+ch-bh}" width="${bw*.76}" height="${Math.max(bh,0)}" rx="${Math.min(3,bw/4)}" fill="${colors?colors[i]:color}"/>`;
  if(n<=14||i%Math.ceil(n/10)==0)s+=`<text x="${x+bw/2}" y="${h-10}" text-anchor="middle">${d[2]||d[0]}</text>`});
 el.innerHTML=s+'</svg>';
 el.querySelectorAll('rect').forEach(r=>{const d=data[+r.dataset.i];r.onmousemove=e=>tipOn(e,`<b>${d[3]||d[0]}</b><br>${fmt(d[1])}`);r.onmouseleave=tipOff;r.style.opacity=.9;})}
// Spec 0087 (FR-004 a FR-007): un dominio por eje. Las series comparten el eje izquierdo salvo las que piden eje:1, que se
// dibujan con su propio eje rotulado a la derecha (nunca dos escalas sobre un eje). Con 20 puntos o más, el dominio va del
// percentil 2 al 98: los atípicos se pintan en el borde, huecos, y se cuentan; el tooltip da su valor real.
function line(el,xs,sers,{h=150,xfmt=v=>v,invert=false,W=640,dots=false,recorte,desc,leyenda=true}={}){
 // sers:[{y:[],color,fmt,label,eje?}]
 const S0=sers.filter(q=>q.y.some(a=>a!=null));
 if(!S0.length||xs.length<2){el.innerHTML='<div class="empty">Sin datos</div>';return}
 const dual=S0.some(q=>q.eje===1),p=38,pr=dual?44:6,H=h,x0=xs[0],x1=xs.at(-1)||1;
 const dominio=eje=>{const v=S0.filter(q=>(q.eje||0)===eje).flatMap(q=>q.y.filter(a=>a!=null)).sort((a,b)=>a-b);if(!v.length)return null;
  const rc=recorte??v.length>=20,qt=f=>v[Math.min(v.length-1,Math.max(0,Math.round(f*(v.length-1))))];
  let lo=rc?qt(.02):v[0],hi=rc?qt(.98):v.at(-1);if(hi==lo){hi+=1;lo-=1}const pd=(hi-lo)*.08;return{lo:lo-pd,hi:hi+pd}};
 const DM=[dominio(0),dominio(1)];
 // Si al redondear dos marcas dicen lo mismo, se abre el dominio hasta que las tres se distingan
 DM.forEach((d,e)=>{const q=S0.find(z=>(z.eje||0)===e);if(!d||!q)return;
  for(let k=0;k<30;k++){const m=(d.lo+d.hi)/2,t=[d.lo,m,d.hi].map(q.fmt);if(t[0]!==t[1]&&t[1]!==t[2])break;const r=(d.hi-d.lo)*.75;d.lo=m-r;d.hi=m+r}});
 const S=S0.map(q=>({...q,...DM[q.eje||0]}));
 const X_=v=>p+(W-p-pr)*(v-x0)/(x1-x0||1);
 const Y=(q,v)=>{const f=Math.min(1,Math.max(0,(v-q.lo)/(q.hi-q.lo)));return 8+(H-26)*(invert?f:1-f)};
 const fuera=(q,v)=>v<q.lo||v>q.hi;
 let s=`<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${(desc||'Gráfico de '+S.map(q=>q.label).join(' y ')+', del '+xfmt(x0)+' al '+xfmt(x1)).replace(/"/g,'')}">`;
 // Marcas del eje: tres, sin repetir la misma etiqueta (redondeo)
 const marcas=(q,x,anc)=>{let prev=null;for(let i=0;i<=2;i++){const v=q.lo+(q.hi-q.lo)*i/2,y=+Y(q,v).toFixed(1),t=q.fmt(v);
  if(anc==='end')s+=`<line x1="${p}" x2="${W-pr}" y1="${y}" y2="${y}" stroke="var(--bd)"/>`;if(t!==prev)s+=`<text x="${x}" y="${y+3}" text-anchor="${anc}">${t}</text>`;prev=t}};
 marcas(S.find(q=>!(q.eje||0))||S[0],p-4,'end');if(dual)marcas(S.find(q=>q.eje===1),W-pr+4,'start');
 let nf=0;
 S.forEach(q=>{let d='';q.y.forEach((v,i)=>{if(v!=null)d+=(d&&q.y[i-1]!=null?'L':'M')+X_(xs[i]).toFixed(1)+' '+Y(q,v).toFixed(1)});
  s+=`<path d="${d}" fill="none" stroke="${q.color}" stroke-width="1.8" stroke-linejoin="round"/>`;
  q.y.forEach((v,i)=>{if(v==null)return;if(fuera(q,v)){nf++;s+=`<circle cx="${X_(xs[i]).toFixed(1)}" cy="${Y(q,v).toFixed(1)}" r="3.5" fill="var(--card)" stroke="${q.color}" stroke-width="1.5"/>`}
   else if(dots)s+=`<circle cx="${X_(xs[i]).toFixed(1)}" cy="${Y(q,v).toFixed(1)}" r="${i===q.y.length-1?3.5:2}" fill="${q.color}"/>`})});
 const xm=x0+(x1-x0)/2;
 s+=`<text x="${p}" y="${H-4}">${xfmt(x0)}</text>`+(W>=260&&xs.length>2?`<text x="${X_(xm).toFixed(1)}" y="${H-4}" text-anchor="middle">${xfmt(xm)}</text>`:'')+`<text x="${W-pr}" y="${H-4}" text-anchor="end">${xfmt(x1)}</text>`;
 if(nf)s+=`<text x="${W-pr}" y="10" text-anchor="end">${nf} ${nf>1?'valores fuera':'valor fuera'} de escala (○)</text>`;
 s+=`<line id="cx" y1="8" y2="${H-18}" stroke="var(--mut)" opacity="0" /><rect class="hov" x="${p}" y="0" width="${W-p-pr}" height="${H-14}" fill="transparent"/></svg>`;
 // Con más de una serie, leyenda junto al gráfico; con dos ejes, dice a cuál va cada una (FR-004, FR-007)
 const ley=leyenda&&S.length>1?`<div class="sm" style="margin-top:4px">`+S.map(q=>`<span aria-hidden="true" style="color:${q.color}">●</span> ${q.label}`+(dual?(q.eje===1?' (eje derecho)':' (eje izquierdo)'):'')).join(' · ')+`</div>`:'';
 el.innerHTML=s+ley;const svg=el.firstChild,ov=svg.querySelector('.hov'),cx=svg.querySelector('#cx');
 ov.onmousemove=e=>{const r=svg.getBoundingClientRect(),fx=(e.clientX-r.left)/r.width*W,t=x0+(fx-p)/(W-p-pr)*(x1-x0);
  let b=0,bd=1e18;xs.forEach((v,i)=>{const dd=Math.abs(v-t);if(dd<bd){bd=dd;b=i}});
  cx.setAttribute('x1',X_(xs[b]));cx.setAttribute('x2',X_(xs[b]));cx.setAttribute('opacity',.6);
  tipOn(e,`<b>${xfmt(xs[b])}</b>`+S.map(q=>`<br><span style="color:${q.color}">●</span> ${q.label}: ${q.y[b]==null?'–':q.fmt(q.y[b])}`).join(''))};
 ov.onmouseleave=()=>{tipOff();cx.setAttribute('opacity',0)}}

/* ---------- RESUMEN ---------- */
/* ---------- portada: hoy, próxima carrera, semana ---------- */
// Spec 0087: texto en el color de un tipo, mezclado con el del texto para que pase AA en los dos temas
// Spec 0087 (H-M6): en «Ritmos de referencia», el ritmo es el dato (grande) y la explicación, texto secundario
const RITMO_DATO=/^(\d+:\d{2}(?:\s*[–-]\s*\d+:\d{2})?\s*\/km)[\s,;]*(.*)$/;
const tinta=c=>`color-mix(in srgb,${c} 55%,var(--tx))`;
// Spec 0087 (FR-018): estado común vacío · sin conexión · error, con explicación y, solo si sirve, la acción que lo resuelve
const estado=(tipo,titulo,texto,accion='')=>`<div class="estado est-${tipo}" role="${tipo==='error'?'alert':'status'}">${icono({vacio:'calendario',sinconexion:'enchufe',error:'aviso'}[tipo],'')}<div><b>${titulo}</b>${texto?`<p>${texto}</p>`:''}${accion}</div></div>`;
// Un fallo al hablar con el programa local: si falta (fichero suelto, APK o otro servidor) reintentar no resuelve nada; si no respondió, sí
const estadoLocal=(e,id)=>[NOTAS_AVISO,COMIDAS_AVISO].includes(e.message)
 ?estado('sinconexion','Disponible con el programa local',escN(e.message))
 :estado('sinconexion','Sin conexión con el programa del dashboard',escN(e.message),`<button class="btn sec" type="button" id="${id}">Volver a intentarlo</button>`);
const pasosSesion=(S,col)=>S.map((s,i)=>`<div style="display:flex;gap:12px;padding:9px 0;${i?'border-top:1px solid var(--bd)':''}"><b style="min-width:120px;color:${tinta(col)}">${s[0]}</b><span>${s[1]}</span></div>`).join('');
function hero(ver=''){
 const today=iso(new Date()),M=dayPlan(),T0=tarjetaHoy(today,M),dia=T0.fecha,p=M[dia];
 const nx=PL.races.find(r=>r.fecha>=today);
 const d0=new Date(today+'T00:00');d0.setDate(d0.getDate()-((d0.getDay()+6)%7));
 const pk=kmPlanSemana(iso(d0),M);let ak=0;for(let i=0;i<7;i++){const x=new Date(d0);x.setDate(x.getDate()+i);const k=iso(x);
  D.forEach(r=>{if(RUN(r.type)&&dayKey(r.startTimeLocal)===k)ak+=r.distance/1000})}
 const days=nx?Math.round((new Date(nx.fecha+'T00:00')-new Date(today+'T00:00'))/864e5):0;
 const last=D[0];
 // pasos de la misma sesión que enseña la tarjeta Hoy, con steps() como la ficha del día (spec 0052)
 const wk=p&&PL.weeks.find(x=>x.n===p.w),pasos=p?steps(p,wk,dia,M):[];
 // Spec 0087 (FR-015): el título de la sesión ya está en la tarjeta principal; aquí solo las indicaciones
 const pasosQ=pasos.filter(([t,x])=>!(t==='Sesión'&&String(x).trim()===String(p?.label||'').trim()));
 const que=pasosQ.length?`<div class="card h-que" style="border-left:4px solid ${COL[p.t]}"><h2>Qué hacer</h2><div>${pasosSesion(pasosQ,COL[p.t])}</div></div>`:'';
 // comida de hoy (spec 0053): siempre la de hoy, aunque la tarjeta de la sesión ya enseñe mañana. Datos de ui/nutricion.js
 const C=comidaDeHoy(today,M);
 const com=C?`<div class="card h-com" style="border-left:4px solid ${C.col}"><h2>Qué comer hoy</h2><div class="sm">${C.tipo}</div><div class="kp" style="margin:0">${C.kp.map(([b,t])=>`<div><b>${b}</b><span>${t}</span></div>`).join('')}</div>`+
  (C.sinDeficit?`<div class="sm">➕ ${C.sinDeficit}</div>`:'')+`<div>${pasosSesion(C.menu,C.col)}</div><div class="sm">${C.aviso}</div>`+
  `<a href="#" style="color:var(--ac)" onclick="irA('nu');return false">Ver Nutrición</a></div>`:'';
 return `<div class="hero">`+
  `<div class="card h-hoy" style="border-left:4px solid ${p?COL[p.t]:'var(--bd)'}"><h2>${T0.hecho?'Mañana':'Hoy'} · ${fD(dia+' 00:00')}</h2>${p?`<div class="row"><div class="ic" style="background:${COL[p.t]}22">${ICO[p.t]||'😴'}</div><div><div class="big">${p.label}</div><div class="sm">${p.km?fR(p.km)+' km · ':''}${(nutDay(dia,p)||{}).kcal||''} kcal</div></div></div><button class="btn" onclick="openSession('${dia}')">Ver sesión</button>`:'<div class="big">Fuera del plan</div>'}${T0.hecho?`<div class="sm">✓ Hoy hecho:${hechasDelDia(today).map(r=>`<div style="margin-top:4px"><a href="#" style="color:var(--ac)" onclick="openAct(${r.activityId});return false">${escN(textoHecha(r))}</a></div>`).join('')}<div style="margin-top:8px"><a href="#" style="color:var(--mut)" onclick="openSession('${today}');return false">Ver el plan de hoy</a></div></div>`:''}</div>`+ver+que+com+
  `<div class="card h-car"><h2>Próxima carrera</h2>${nx?`<div class="big">${nx.nombre}</div><div class="sm">${nx.distancia} · ${fD(nx.fecha+' 00:00')}${nx.provisional?' · fecha provisional':''}</div><div class="dias">${days===0?'¡Hoy!':days+' días'}</div>`:'<div class="sm">Sin carreras próximas</div>'}</div>`+
  `<div class="card h-sem"><h2>Esta semana</h2><div class="big">${fN(ak,1)} <span class="sm">de ${Math.round(pk)} km</span></div><div class="bar"><i style="width:${pk?Math.min(100,ak/pk*100):0}%"></i></div><div class="sm" style="margin-top:auto">Última actividad: <a href="#" style="color:var(--ac)" onclick="openAct(${last.activityId});return false">${last.activityName||ti(last.type)[0]}</a> · ${fD(last.startTimeLocal)}</div></div>`+
 `</div>`}
/* ---------- umbral de lactato ---------- */
// PL.lt: {fecha, velocidad (m/s), fc, potencia (W)} (spec 0015). LTS: [nombre, clave, color, nº del contenedor #ltN]
/*__FORMA_JS__*/
function ltCard(){
 // Cálculo en ui/forma.js (spec 0034), el mismo que recibe la app nativa; aquí solo se pinta
 const U=umbralDatos();if(!U)return '';
 const fd=d=>new Date(d+'T00:00').toLocaleDateString('es',{day:'numeric',month:'short',year:'2-digit'});
 const wt=U.peso;
 const kpi=K=>{const {nombre:n,color:c,i}=K,a=K.ultimo;
  const val=i===1?fP(a.velocidad)+' <small>/km</small>':i===2?a.fc+' <small>ppm</small>':a.potencia+' <small>W</small>';
  const good=v=>K.mejor==='menos'?v<0:K.mejor==='mas'?v>0:null;
  const ch=(v,txt)=>{if(!v)return `<span class="sm">= ${txt}</span>`;const g=good(v),u=i===1?' s/km':i===2?' ppm':' W';
   return `<span style="color:${g==null?'var(--mut)':g?'var(--ok)':'var(--bad)'};font-weight:var(--w-m)">${v>0?'+':'−'}${Math.abs(v)}${u}</span> <span class="sm">${txt}</span>`};
  return `<div class="card c4" style="border-top:3px solid ${c}"><h2>${n} en umbral</h2><div style="font-size:var(--t6);font-weight:var(--w-b);letter-spacing:-.02em">${val}</div>`+
   (i===3&&wt?`<div class="sm">${fN((a.potencia/wt),2)} W/kg con ${fR(wt)} kg</div>`:'')+
   `<div style="margin-top:6px">${K.anterior?ch(K.anterior.v,'desde el '+fd(K.anterior.fecha)):''}</div><div>${K.inicio?ch(K.inicio.v,'desde el '+fd(K.inicio.fecha)):''}</div>`+
   `<div id="lt${i}" style="margin-top:8px"></div></div>`};
 return `<div class="grid"><div class="card c12" style="border-left:4px solid ${PALETA.naranja};padding-bottom:10px"><h2>Umbral de lactato <small style="text-transform:none;letter-spacing:0">· estimación de Garmin · última actualización ${fd(U.fecha)} · ${U.mediciones} mediciones</small></h2>`+
  `<div class="sm">Ritmo, pulso y potencia que puedes mantener ~1 h. Garmin lo recalcula tras carreras exigentes; si el ritmo baja con la misma FC, estás mejorando.</div></div>`+
  U.kpis.map(kpi).join('')+`</div>`}

function ltCharts(){
 const xf=v=>new Date(v).toLocaleDateString('es',{day:'numeric',month:'short',year:'2-digit'}),fm=v=>Math.floor(v)+':'+pad(Math.round(v%1*60)%60);
 const U=umbralDatos();if(!U)return;
 U.kpis.forEach(({nombre:n,color:c,i,serie:P})=>{const el=$('#lt'+i);if(!el)return;
  line(el,P.map(r=>+new Date(r.fecha+'T00:00')),[{y:P.map(r=>r.y),color:c,label:n,
   fmt:i===1?v=>fm(v)+' /km':i===2?v=>Math.round(v)+' ppm':v=>Math.round(v)+' W'}],{W:Math.max(260,el.clientWidth||320),h:140,invert:i===1,xfmt:xf,dots:true})})}
let ltRz;addEventListener('resize',()=>{clearTimeout(ltRz);ltRz=setTimeout(ltCharts,150)});
/* ---------- pasos y calorías ---------- */
function daily(){
 const P=pasosDatos();if(!P)return '';
 const nf=v=>v.toLocaleString('es-ES');
 return `<div class="grid"><div class="card c12"><h2>Pasos y calorías · ${fD(P.fecha+' 00:00')}</h2>
  <div style="display:flex;justify-content:space-between;align-items:baseline"><b style="font-size:var(--t5)">${nf(P.pasos)}</b><span class="sm">pasos de ${nf(P.objetivo)}</span></div>
  <div class="bar" style="margin:6px 0 14px"><i style="width:${P.pct}%;background:${P.pasos>=P.objetivo?'var(--ok)':'var(--ac)'}"></i></div>
  <div style="display:flex;justify-content:space-between;align-items:baseline"><b style="font-size:var(--t5)">${nf(P.kcal)}</b><span class="sm">${P.textoKcal}</span></div>
  <div class="sm">${nf(P.kcal_activas)} activas + ${nf(P.kcal-P.kcal_activas)} en reposo${P.enCurso?' · '+P.enCurso:''}</div>
  <div class="kp" style="margin-bottom:0"><div><b>${nf(P.pasos7)}</b><span>pasos/día · 7 días</span></div><div><b>${nf(P.kcal7)}</b><span>kcal/día · 7 días</span></div><div><b>${P.diasObjetivo}/${P.dias}</b><span>días con objetivo (30 d)</span></div></div></div>
</div>`}
// pasos y calorías de los últimos 30 días: en Forma (spec 0030)
function dailyHist(){if(!(PL.stats||[]).length)return '';
 return `<div class="grid"><div class="card c12"><h2>Pasos y calorías · 30 días <span class="seg" id="dm"><button data-m="0" class="${!st.dm?'on':''}">tabla</button><button data-m="1" class="${st.dm===1?'on':''}">gráfica pasos</button><button data-m="3" class="${st.dm===3?'on':''}">gráfica calorías</button></span></h2><div id="dg"></div></div></div>`}
function dailyTable(el){
 const S=(PL.stats||[]).slice(-30).reverse(),nf=v=>v.toLocaleString('es-ES'),A={};
 D.forEach(r=>{const k=dayKey(r.startTimeLocal);(A[k]=A[k]||[]).push(ti(r.type)[1])});
 el.innerHTML=`<div class="tw"><table><thead><tr><th>Fecha</th><th>Pasos</th><th>Objetivo</th><th style="text-align:left;min-width:90px">%</th><th>Kcal totales</th><th>Activas</th><th>Reposo</th><th style="text-align:left">Actividad</th></tr></thead><tbody>${S.map(r=>{const p=Math.round(r.pasos/r.objetivo*100),ok=r.pasos>=r.objetivo;
  return `<tr><td>${new Date(r.fecha+'T00:00').toLocaleDateString('es',{weekday:'short',day:'numeric',month:'short'})}</td><td><b>${nf(r.pasos)}</b></td><td>${nf(r.objetivo)}</td><td style="text-align:left"><span style="display:inline-block;width:50px;height:6px;border-radius:var(--r-s);background:var(--bd);vertical-align:middle;margin-right:6px"><i style="display:block;height:6px;border-radius:var(--r-s);width:${Math.min(100,p)}%;background:${ok?'var(--ok)':'var(--neutral)'}"></i></span>${p}%</td><td><b>${nf(r.kcal)}</b></td><td>${nf(r.kcal_activas)}</td><td>${nf(r.kcal-r.kcal_activas)}</td><td style="text-align:left">${(A[r.fecha]||[]).join(' ')}</td></tr>`}).join('')}</tbody></table></div>`}
function dailyChart(){const el=$('#dg');if(!el)return;
 document.querySelectorAll('#dm button').forEach(b=>b.onclick=()=>{st.dm=+b.dataset.m;document.querySelectorAll('#dm button').forEach(x=>x.classList.toggle('on',x===b));dailyChart()});
 if(!st.dm)return dailyTable(el);
 const S=(PL.stats||[]).slice(-30),m=st.dm===3?'kcal':'pasos';
 bars(el,S.map(r=>[r.fecha,r[m],r.fecha.slice(8)+'/'+r.fecha.slice(5,7),fD(r.fecha+' 00:00')+(m==='pasos'?` · objetivo ${r.objetivo.toLocaleString('es-ES')}`:` · ${r.kcal_activas} activas`)]),{fmt:v=>Math.round(v).toLocaleString('es-ES')+(m==='pasos'?' pasos':' kcal'),colors:S.map(r=>m==='pasos'?(r.pasos>=r.objetivo?'var(--ok)':'var(--neutral)'):PALETA.naranja)})}
/* ---------- RESUMEN: entrenador personal (datos de coach.py) ---------- */
/*__RESUMEN_JS__*/
function renderRs(){const C=PL.coach;
 if(!C){$('#rs').innerHTML=`<div class="card" style="margin-top:16px">${estado('vacio','Todavía no hay resumen','Aparece cuando haya actividades sincronizadas.')}</div>`;return}
 const li=(a,emp)=>a.length?`<div class="cl">${a.map(x=>`<div><div class="e">${x[0]}</div><div><b>${x[1]}</b><span>${x[2]}</span></div></div>`).join('')}</div>`:`<div class="sm">${emp}</div>`;
 // Spec 0087 (FR-015): una alerta que está en «A vigilar» no se repite en «Prioridades»; su «qué hacer» va con ella
 const tW=new Set(C.watch.map(x=>x[1])),qh=Object.fromEntries(C.actions.filter(x=>tW.has(x[1])).map(x=>[x[1],x[2]]));
 const acciones=C.actions.filter(x=>!tW.has(x[1])),vigilar=C.watch.map(x=>qh[x[1]]?[x[0],x[1],`${x[2]}<br><b>Qué hacer:</b> ${qh[x[1]]}`]:x);
 // Spec 0087 (FR-019): una métrica protagonista (la predicción de la media, si la hay) y las demás, secundarias
 // Spec 0087 (FR-020): si una lista es mucho más larga que la otra, cada una ocupa su fila (sin media tarjeta vacía); la larga, en dos columnas
 const nG=C.good.length,nV=vigilar.length,apil=Math.max(nG,nV)>1.6*Math.max(1,Math.min(nG,nV)),cG=apil?'c12'+(nG>nV?' dosc':''):'c6',cV=apil?'c12'+(nV>nG?' dosc':''):'c6';
 const kp=C.kpi.findIndex(k=>/predicci/i.test(k[1])),K=kp>0?[C.kpi[kp],...C.kpi.filter((_,i)=>i!==kp)]:C.kpi;
 $('#rs').innerHTML=`<div class="grid">`+
  `<div class="card c12" style="border-left:4px solid ${C.verdict[0]}"><h2>Tu entrenador · análisis del ${fD(C.date+' 00:00')}</h2><div class="cv"><i style="background:${C.verdict[0]}"></i><b>${C.verdict[1]}</b></div>${(()=>{const F=C.msg_partes||[C.msg],li=x=>`<li>${x}</li>`;// frases del entrenador en lista (spec 0030)
   return `<ul class="cmsg">${F.slice(0,3).map(li).join('')}</ul>`+(F.length>3?`<details class="cmas"><summary>Ver análisis completo</summary><ul class="cmsg">${F.slice(3).map(li).join('')}</ul></details>`:'')})()}</div>`+
  `<div class="card c12"><h2>Números clave</h2><div class="ckp">${K.map((k,i)=>`<div${i?'':' class="prota"'}><b>${k[0]}</b><span>${k[1]}</span></div>`).join('')}</div></div>`+
  `<div class="card c7"><h2>Prioridades de esta semana</h2>${li(acciones,'Sin plan para esta semana.')}</div>`+
  `<div class="card c5"><h2>Volumen semanal · real vs plan</h2><div id="cvol"></div><div class="sm" style="margin-top:6px"><span aria-hidden="true" style="color:var(--ac)">■</span> real · <span aria-hidden="true" style="color:${PALETA.gris}">■</span> plan · <span aria-hidden="true" style="color:${PALETA.gris_claro}">■</span> semana en curso (plan)</div></div>`+
  `<div class="card ${cV} cw2"><h2><span><b>!</b> A vigilar</span></h2>${li(vigilar,'Nada importante que corregir. ¡Sigue así!')}</div>`+
  `<div class="card ${cG} cg2"><h2><span><b>✓</b> Lo que va bien</span></h2>${li(C.good,'Aún no hay suficientes datos.')}</div>`+
  (C.info.length?`<div class="card c12"><h2>Notas</h2>${li(C.info,'')}</div>`:'')+
  `</div><p class="descargo">Orientación automática a partir de tus datos de Garmin y del plan. No sustituye a un entrenador ni a un médico.</p>`;
 // semana en curso: barra del plan en gris claro hasta que lo hecho la supere (volBarras() en ui/resumen.js, spec 0034)
 const VB=volBarras(C.vol),VC={curso:PALETA.gris_claro,real:'var(--ac)',plan:PALETA.gris};
 bars($('#cvol'),VB.map(v=>[v.lunes,v.valor,v.lunes.slice(8)+'/'+v.lunes.slice(5,7),'Semana del '+fD(v.lunes+' 00:00')+(v.real!=null?` · hecho ${v.real} km`:'')+(v.plan!=null?` · plan ${v.plan} km`:'')]),
  {fmt:v=>Math.round(v)+' km',h:170,colors:VB.map(v=>VC[v.tipo])})}
/* ---------- HOY: recuperación ---------- */
// PL.health: objetos {fecha, sueno_h, sueno_pts, profundo_h, rem_h, vfc, vfc_7d, vfc_estado, vfc_baja, vfc_alta, fc_reposo, bb_despertar, bb_max, bb_min, estres} (spec 0007)
/*__SALUD_JS__*/
function recovery(){
 // Cálculo en ui/salud.js (spec 0034), el mismo que recibe la app nativa; aquí solo se pinta
 const R=recuperacionDatos();if(!R)return {ver:'',rest:''};
 const col='var(--'+R.estado+')';
 const cmp=(x,u)=>{if(!x)return '';if(!x.d)return `<small>= media 7 días</small>`;
  return `<small style="color:${x.bueno?'var(--ok)':'var(--bad)'}">${x.d>0?'+':'−'}${fR(Math.abs(x.d))}${u} vs media 7 días</small>`};
 // franja compacta (spec 0030): las cuatro métricas de recuperación en una sola tarjeta
 const tile=(lab,val,sub,extra='')=>`<div class="rsi"><span>${lab}</span><b>${val}</b><small>${sub}</small>${extra?'<br>'+extra:''}</div>`;
 const S=R.sueno,V=R.vfc,P=R.pulso,B=R.bb;
 const sl=S?tile('Sueño · '+(S.fresca?'anoche':fdS(S.fecha)),fH(S.h),(S.pts!=null?`puntuación ${S.pts}/100 · `:'')+`profundo ${fH(S.profundo_h)} · REM ${fH(S.rem_h)}`,cmp(S.dif,' h')):'';
 const hv=V?tile('VFC nocturna · '+(V.fresca?'anoche':fdS(V.fecha)),V.ms+' <small>ms</small>',`${V.estado}${V.baja?` · tu rango ${V.baja}–${V.alta} ms`:''}`,V.media7?`<small>media 7 días: ${V.media7} ms</small>`:''):'';
 const rh=P?tile('Pulso en reposo · '+(P.fresca?'hoy':fdS(P.fecha)),P.ppm+' <small>ppm</small>',P.media7?`media 7 días: ${Math.round(P.media7)} ppm`:'',cmp(P.dif,' ppm')):'';
 const bb=tile('Body Battery · '+(B.fresca?'hoy':B.fecha?fdS(B.fecha):'sin datos'),(B.valor??'–')+'',B.despertar?`al despertar · mín. ${B.min??'–'}`:`${B.fresca?'máx. de hoy':'máx. del día'} · mín. ${B.min??'–'}`,B.estresAyer!=null?`<small>estrés medio ayer: ${B.estresAyer}</small>`:'');
 // Valoración (va en la portada, justo bajo la sesión de hoy: spec 0008) y resto de la recuperación
 const ver=`<div class="card h-rec" style="border-left:4px solid ${col}"><h2>Recuperación · ¿entreno como está previsto?</h2>`+
  `<div style="display:flex;gap:12px;align-items:center;flex-wrap:wrap"><span style="width:14px;height:14px;border-radius:var(--r-full);background:${col};flex:none"></span><b style="font-size:var(--t4)">${R.titulo}</b><span class="sm">${R.motivos.length?'Motivo: '+R.motivos.join(' · '):R.texto}</span></div>`+
  (R.faltan?`<div class="sm" style="margin-top:6px">⚠️ ${R.faltan}</div>`:'')+
  `</div>`;
 return {ver,rest:`<div class="grid"><div class="card c12"><h2>Cómo estás</h2><div class="rsg">${sl}${hv}${rh}${bb}</div></div></div>`}}
// gráficas de 30 días de recuperación: en Forma (spec 0030), con leyenda de colores del sueño
function recHist(){if(!(PL.health||[]).length)return '';
 const lg=[['var(--ok)','≥ 80 bueno'],['var(--warn)','60–79 regular'],['var(--bad)','< 60 flojo'],['var(--neutral)','sin datos']];
 return `<div class="grid"><div class="card c6"><h2>Sueño · 30 días</h2><div id="h1"></div><div class="slg">Puntuación: ${lg.map(x=>`<span><i style="background:${x[0]}"></i>${x[1]}</span>`).join('')}</div></div>`+
  `<div class="card c6"><h2>VFC nocturna y pulso en reposo · 30 días</h2><div id="h2"></div></div></div>`}
function recCharts(){
 const H=(PL.health||[]).slice(-30);if(!H.length||!$('#h1'))return;
 const sc=s=>'var(--'+nivelSueno(s)+')';  // umbrales en ui/forma.js
 bars($('#h1'),H.map(r=>[r.fecha,r.sueno_h||0,r.fecha.slice(8)+'/'+r.fecha.slice(5,7),fdS(r.fecha)+(r.sueno_h==null?' · sin datos':` · puntuación ${r.sueno_pts??'–'}`)]),{fmt:v=>fH(v),colors:H.map(r=>sc(r.sueno_pts)),h:170,paso:[1,2,3],tfmt:v=>Math.round(v)+' h'});
 const el=$('#h2');line(el,H.map(r=>+new Date(r.fecha+'T00:00')),[{y:H.map(r=>r.vfc),color:PALETA.azul,fmt:v=>Math.round(v)+' ms',label:'VFC'},{y:H.map(r=>r.fc_reposo),color:PALETA.rojo,eje:1,fmt:v=>Math.round(v)+' ppm',label:'FC reposo'}],
  {W:Math.max(300,el.clientWidth||640),h:170,xfmt:v=>new Date(v).toLocaleDateString('es',{day:'numeric',month:'short'}),dots:true})}
// cuándo se habló con Garmin por última vez (spec 0052)
function syncLinea(){const S=sincronizacionDatos();
 return `<div class="sm" style="margin-top:12px">${S.texto}${S.aviso?` <b style="color:var(--warn)">⚠️ ${S.aviso}</b>`:''}</div>`}
function renderHoy(){const R=recovery();$('#hoy').innerHTML=syncLinea()+hero(R.ver)+R.rest+daily()}

/* ---------- RENDIMIENTO ---------- */
const xfY=v=>new Date(v).toLocaleDateString('es',{day:'numeric',month:'short',year:'2-digit'});
const fmM=v=>Math.floor(v)+':'+pad(Math.round(v%1*60)%60);
// punto más cercano a hace n días
function vo2Card(){
 const V=vo2Datos();if(!V)return '';
 const ch=(x,txt)=>{const d=x.d;return `<div><span style="color:${d>0?'var(--ok)':d<0?'var(--bad)':'var(--mut)'};font-weight:var(--w-m)">${d>0?'+':d<0?'−':'='}${d?fR(Math.abs(d)):''}</span> <span class="sm">${txt} (${fD(x.fecha+' 00:00')})</span></div>`};
 return `<div class="card c6" style="border-top:3px solid ${PALETA.azul}"><h2>VO2 max · carrera</h2><div style="font-size:var(--t6);font-weight:var(--w-b)">${fR(V.valor)}</div>${ch(V.tresMeses,'en 3 meses')}${ch(V.unAnyo,'en un año')}<div id="vo" style="margin-top:8px"></div></div>`}
function predCard(){
 const Pd=predDatos();if(!Pd)return '';
 const ch=d=>{if(d==null)return '–';return `<span style="color:${d<0?'var(--ok)':d>0?'var(--bad)':'var(--mut)'}">${d<0?'−':d>0?'+':''}${fT(Math.abs(d))}</span>`};
 return `<div class="card c6" style="border-top:3px solid ${PALETA.indigo}"><h2>Predicción de carrera · Garmin</h2><div class="tw" style="max-height:none"><table><thead><tr><th>Distancia</th><th>Tiempo</th><th>Ritmo</th><th>vs 3 meses</th><th>vs 1 año</th></tr></thead><tbody>`+
  Pd.filas.map(F=>`<tr><td><b>${F.nombre}</b></td><td><b>${F.t?fT(F.t):'–'}</b></td><td>${F.t?fP(F.metros/F.t)+' /km':'–'}</td><td>${ch(F.tresMeses)}</td><td>${ch(F.unAnyo)}</td></tr>`).join('')+
  `</tbody></table></div><div class="sm" style="margin-top:8px">${Pd.nota}</div><div class="sm" style="margin-top:8px">Evolución de la predicción de la media:</div><div id="pr" style="margin-top:8px"></div></div>`}
// Zapatillas, estado de entrenamiento y equilibrio de carga (spec 0055). Cálculos en ui/forma.js
function garminCards(){
 const hoy=iso(new Date()),esc=t=>String(t).replace(/</g,'&lt;');
 const dia=f=>f===hoy?'<div class="sm">Dato de hoy</div>':`<div class="sm" style="color:var(--warn)">⚠️ Dato del ${fD(f+' 00:00')}: no es de hoy</div>`;
 const vacia='<div class="sm">Todavía no hay datos de Garmin. Aparecerán tras sincronizar.</div>';
 const Z=zapatillasDatos(),E=estadoDatos(),Q=equilibrioDatos();
 const z=`<div class="card c4"><h2>Zapatillas</h2>`+(!Z?vacia:Z.pares.map(p=>`<div style="margin-bottom:10px"><b>${esc(p.nombre)}</b><div style="font-size:var(--t5);font-weight:var(--w-b)">${fN(p.km,1)} <span class="sm">km${p.limite_km?' de '+p.limite_km:''}</span></div>`+
   (p.pct==null?'':`<div class="bar" role="img" aria-label="${p.pct} % del límite"><i style="width:${p.pct}%;background:var(--${p.estado})"></i></div>`)+
   (p.actividades!=null?`<div class="sm">${p.actividades} actividades</div>`:'')+(p.aviso?`<div class="sm" style="color:var(--${p.estado});font-weight:var(--w-m)">⚠️ ${p.aviso}</div>`:'')+`</div>`).join('')+dia(Z.fecha))+`</div>`;
 const e=`<div class="card c4"><h2>Estado de entrenamiento</h2>`+(!E?vacia:`<div style="font-size:var(--t5);font-weight:var(--w-b)">${esc(E.titulo)}</div>${dia(E.fecha)}<div class="kp" style="margin-bottom:0">${E.filas.map(([b,t])=>`<div><b>${esc(b)}</b><span>${t}</span></div>`).join('')}</div><div class="sm" style="margin-top:6px">Valoración de Garmin; puede no coincidir con la del Resumen.</div>`)+`</div>`;
 const q=`<div class="card c4"><h2>Equilibrio de carga <small style="text-transform:none;letter-spacing:0">· 4 semanas</small></h2>`+(!Q?vacia:(Q.titulo?`<div style="font-size:var(--t4);font-weight:var(--w-b)">${esc(Q.titulo)}</div>`:'')+dia(Q.fecha)+
   Q.filas.map(f=>`<div style="margin-top:10px"><div style="display:flex;justify-content:space-between;gap:8px"><b>${f.nombre}</b><span>${f.valor??'–'}</span></div>`+
    `<div style="position:relative;height:10px;border-radius:var(--r-s);background:var(--bd);overflow:hidden;margin:4px 0" role="img" aria-label="${f.nombre}: ${f.valor??'sin dato'}${f.situacion?', '+f.situacion+' del objetivo':''}"><i style="position:absolute;left:0;top:0;bottom:0;width:${f.pct}%;background:var(--${f.estado})"></i><i style="position:absolute;top:0;bottom:0;left:${f.desde}%;width:${f.ancho}%;border:2px solid var(--tx);border-radius:var(--r-s);opacity:.6"></i></div>`+
    `<div class="sm">${f.situacion?`${f.situacion[0].toUpperCase()+f.situacion.slice(1)} · objetivo ${f.min}–${f.max}`:'Sin objetivo'}</div></div>`).join(''))+`</div>`;
 return `<div class="grid">${z}${e}${q}</div>`}
function renderRd(){
 // Cálculos en ui/forma.js (spec 0034): récords, marcas y series de carrera, los mismos que recibe la app nativa
 const MK=marcasDatos(),{longest,best,me,mc,mv}=MK;
 let h=garminCards()+ltCard()+'<div class="grid">'+vo2Card()+predCard()+
  `<div class="card c4"><h2>Ritmo en carrera <small style="text-transform:none;letter-spacing:0">· media móvil 5</small></h2><div id="g4"></div></div>`+
  `<div class="card c4"><h2>FC media en carrera</h2><div id="g5"></div></div>`+
  `<div class="card c4"><h2>Eficiencia <small style="text-transform:none;letter-spacing:0">· metros por latido</small></h2><div id="g6"></div><div class="sm">Más metros por latido = vas más rápido con el mismo pulso.</div></div>`+
  `<div class="card c12"><h2>Mejores marcas <small style="text-transform:none;letter-spacing:0">· ≈ = estimado proporcional (carrera algo más larga)</small></h2><div id="pb"></div>`+
  `<div class="kp" style="margin-bottom:0">${[longest&&['Carrera más larga',fN((longest.distance/1000),2)+' km',longest],best&&['Mejor ritmo ≥5 km',fP(best.averageSpeed)+' /km',best],
   me&&['Mayor desnivel',Math.round(me.elevationGain)+' m',me],mc&&['Más calorías',Math.round(mc.calories)+' kcal',mc],mv?.vO2MaxValue&&['Mejor VO2 max',mv.vO2MaxValue,mv]]
   .filter(Boolean).map(x=>`<div style="cursor:pointer" onclick="openAct(${x[2].activityId})"><b>${x[1]}</b><span>${x[0]} · ${fD(x[2].startTimeLocal)}</span></div>`).join('')}</div></div></div>`;
 $('#rd').innerHTML=h+`<div class="secT">Recuperación y actividad diaria · 30 días</div>`+recHist()+dailyHist();ltCharts();recCharts();dailyChart();
 const cw=id=>Math.max(260,$(id)?.clientWidth||320);
 const V=PL.vo2||[];if(V.length&&$('#vo'))line($('#vo'),V.map(r=>+new Date(r.fecha+'T00:00')),[{y:V.map(r=>r.valor),color:PALETA.azul,fmt:v=>fN(v,1),label:'VO2 max'}],{W:cw('#vo'),h:140,xfmt:xfY,dots:V.length<=60});// diario (spec 0068): con muchos valores, solo la línea
 const P=(predDatos()||{serie:[]}).serie;if(P.length>1&&$('#pr'))line($('#pr'),P.map(r=>+new Date(r.fecha+'T00:00')),[{y:P.map(r=>r.media&&r.media/60),color:PALETA.indigo,fmt:v=>fT(v*60),label:'Media maratón'}],{W:cw('#pr'),h:140,invert:true,xfmt:xfY,dots:P.length<=60});
 // ritmo, FC y eficiencia
 const CS=carrerasSeries();
 // Spec 0087 (FR-006): eje de tiempo real; con más de 10 meses, las fechas llevan año para que no se confundan
 const rx=CS.inicio.map(s=>+new Date(s.replace(' ','T'))),largo=rx.length>1&&rx.at(-1)-rx[0]>300*864e5,xf=v=>new Date(v).toLocaleDateString('es',largo?{day:'numeric',month:'short',year:'2-digit'}:{day:'numeric',month:'short'});
 line($('#g4'),rx,[{y:CS.ritmo,color:`color-mix(in srgb,${PALETA.naranja} 35%,transparent)`,fmt:fmM,label:'Ritmo'},{y:CS.ritmoMedia,color:PALETA.naranja,fmt:fmM,label:'Media móvil'}],{W:cw('#g4'),h:160,invert:true,xfmt:xf});
 line($('#g5'),rx,[{y:CS.fc,color:PALETA.rojo,fmt:v=>Math.round(v)+' ppm',label:'FC media'}],{W:cw('#g5'),h:160,xfmt:xf});
 line($('#g6'),rx,[{y:CS.ef,color:`color-mix(in srgb,${PALETA.verde} 35%,transparent)`,fmt:v=>fN(v,2)+' m',label:'Metros/latido'},{y:CS.efMedia,color:PALETA.verde,fmt:v=>fN(v,2)+' m',label:'Media móvil'}],{W:cw('#g6'),h:160,xfmt:xf});
 // mejores marcas
 const PB=MK.marcas;
 if(!PB.some(p=>p[0]===st.pbd))st.pbd=PB[0]?.[0];
 const cur=PB.find(p=>p[0]===st.pbd);
 $('#pb').innerHTML=`<div class="chips" style="padding:0 0 10px">${PB.map(p=>`<button class="chip ${p[0]===st.pbd?'on':''}" data-d="${p[0]}">${p[0]} <em>${p[2][0].ap?'≈ ':''}${fT(p[2][0].t)}</em></button>`).join('')}</div>`+
  (cur?`<div class="tw"><table><thead><tr><th>#</th><th>Tiempo</th><th>Ritmo</th><th>Fecha</th><th style="text-align:left">Carrera</th><th>Distancia</th></tr></thead><tbody>${cur[2].map((e,i)=>`<tr style="cursor:pointer" onclick="openAct(${e.r.activityId})"><td>${['🥇','🥈','🥉'][i]||i+1}</td><td><b>${e.ap?'≈ ':''}${fT(e.t)}</b></td><td>${fP(cur[1]/e.t)} /km</td><td>${fD(e.r.startTimeLocal)}</td><td style="text-align:left;max-width:260px;overflow:hidden;text-overflow:ellipsis">${e.r.activityName||''}</td><td>${fN((e.r.distance/1000),2)} km</td></tr>`).join('')}</tbody></table></div>`:'<div class="empty">Sin carreras</div>');
 document.querySelectorAll('#pb .chip').forEach(b=>b.onclick=()=>{st.pbd=b.dataset.d;renderRd()});
}

/* ---------- ENTRENAMIENTOS ---------- */
/*__ACTIVIDAD_JS__*/
/*__COMPARAR_JS__*/
function renderLs(){
 st.lsn=20;// lista de 20 en 20 (spec 0029): vuelve a 20 al cambiar periodo, tipo o pestaña
 // Cálculos en ui/actividad.js (spec 0034), los mismos que recibe la app nativa; aquí solo se pinta
 const R0=filt(),TT=totalesActividades(R0),runs={length:TT.carreras};
 const km=TT.km,hs=TT.horas,cal=TT.kcal,rk=TT.rk,rt=TT.rt,days=TT.dias;
 const K=(b,l,s='')=>`<div class="card kpi c3"><b>${b}</b><span>${l}</span>${s?`<br><small>${s}</small>`:''}</div>`;
 $('#ls').innerHTML=`<div class="grid">`+K(R0.length,'Entrenamientos',days+' días activos')+K(fN(km,0)+' km','Distancia total')+K(fN(hs,1)+' h','Tiempo total',Math.round(cal).toLocaleString('es')+' kcal')+K(rk?fP(rk/rt)+' /km':'–','Ritmo medio carrera',runs.length+' carreras')+
  `<div class="card c8"><h2>Volumen semanal <span class="seg" id="met"><button data-m="km" class="${st.met=='km'?'on':''}">km</button><button data-m="h" class="${st.met=='h'?'on':''}">horas</button><button data-m="n" class="${st.met=='n'?'on':''}">sesiones</button></span></h2><div id="g1"></div></div>`+
  `<div class="card c4"><h2>Por tipo (tiempo)</h2><div id="g2"></div></div>`+
  `<div class="card c12"><h2>Calendario de actividad</h2><div id="g3"></div></div></div>`+
  `<div class="tools"><input id="q" placeholder="Buscar por nombre, tipo o lugar…" value="${st.q}"><select id="so"><option value="date">Más recientes</option><option value="dist">Mayor distancia</option><option value="dur">Mayor duración</option><option value="cal">Más calorías</option></select><button class="btn cmpb${st.cmp?' sec':''}" id="cmpb">${st.cmp?'Salir de comparar':'Comparar entrenamientos'}</button></div><div class="list" id="lst"></div><div id="lsm" style="text-align:center;margin:16px 0"></div><div id="cmpbar"></div>`;
 const list=()=>{let L=ordenarActividades(buscarActividades(R0,st.q,t=>ti(t)[0]),st.sort);
  cmpBarra(L);const sel=st.cmp?cmpSel():[];
  const resto=L.length-st.lsn;L=L.slice(0,st.lsn);
  $('#lsm').innerHTML=resto>0?`<button class="btn" id="lsmb">Ver ${Math.min(20,resto)} más (quedan ${resto})</button>`:'';
  if(resto>0)$('#lsmb').onclick=()=>{st.lsn+=20;list()};
  $('#lst').innerHTML=L.map(r=>{const t=ti(r.type),run=RUN(r.type);
  const cs=st.cmp?(sel.some(x=>x.activityId===r.activityId)?' sel':sel.length&&sel[0].type!==r.type?' off':''):'';
  return `<div class="act${st.cmp?' cmp':''}${cs}" onclick="tocaAct(${r.activityId})"${st.cmp?` role="checkbox" aria-checked="${cs===' sel'}"`:''}><div class="ic" style="background:${t[2]}22">${t[1]}</div><div style="min-width:0"><div class="n">${r.activityName||t[0]}</div><div class="s">${fD(r.startTimeLocal)} · ${r.startTimeLocal.slice(11,16)} · ${t[0]}</div></div><div class="m">${r.distance>0?`<div><b>${fN((r.distance/1000),2)}</b><span>km</span></div>`:''}<div><b>${fT(r.duration)}</b><span>tiempo</span></div>${run?`<div><b>${fP(r.averageSpeed)}</b><span>/km</span></div>`:''}${r.averageHR?`<div><b>${Math.round(r.averageHR)}</b><span>bpm</span></div>`:''}</div></div>`}).join('')||'<div class="empty">Nada que mostrar</div>'};
 list();
 $('#cmpb').onclick=()=>{st.cmp=st.cmp?null:{sel:[],aviso:null};renderLs()};  // spec 0081
 $('#so').value=st.sort;$('#so').onchange=e=>{st.sort=e.target.value;st.lsn=20;list()};
 $('#q').oninput=e=>{st.q=e.target.value;st.lsn=20;list()};
 // semanal
 const W=volumenSemanalAct(R0,st.met);
 const wf={km:v=>fR(Math.round(v*10)/10)+' km',h:v=>fR(Math.round(v*10)/10)+' h',n:v=>Math.round(v)};
 bars($('#g1'),W.map(([k,v])=>[k,v,k.slice(5).split('-').reverse().join('/'),'Semana del '+fD(k+' 00:00')]),{fmt:wf[st.met]});
 document.querySelectorAll('#met button').forEach(b=>b.onclick=()=>{st.met=b.dataset.m;renderLs()});
 // tipos
 $('#g2').innerHTML=porTipoAct(R0).map(({tipo:t,seg:v,pct})=>`<div style="margin:7px 0"><div style="display:flex;justify-content:space-between"><span>${ti(t)[1]} ${ti(t)[0]}</span><span style="color:var(--mut)">${fN((v/3600),1)} h · ${Math.round(pct)}%</span></div><div style="height:7px;border-radius:var(--r-s);background:var(--bd);margin-top:3px"><div style="height:7px;border-radius:var(--r-s);width:${pct}%;background:${ti(t)[2]}"></div></div></div>`).join('')||'<div class="empty">Sin datos</div>';
 // calendario
 const CA=calendarioAct(R0,st.range),mp=CA.minutos,end=new Date(),a0=CA.desde;
 const nw=Math.ceil((end-a0)/(7*864e5))+1,cs=Math.min(16,Math.floor(1080/nw)),gp=3,nd=Object.values(mp).filter(m=>m>0).length;let s=`<svg viewBox="0 0 ${nw*(cs+gp)+24} ${7*(cs+gp)+16}" role="img" aria-label="Calendario de actividad: ${nd} ${nd===1?'día':'días'} con actividad en ${nw} semanas">`;
 ['L','','X','','V','','D'].forEach((l,i)=>s+=`<text x="0" y="${i*(cs+gp)+cs-3}">${l}</text>`);
 for(let w=0;w<nw;w++)for(let d=0;d<7;d++){const x=new Date(a0);x.setDate(x.getDate()+w*7+d);if(x>end)continue;const k=iso(x),m=mp[k]||0;
  const o=opacidadCal(m);s+=`<rect data-k="${k}" data-m="${Math.round(m)}" x="${24+w*(cs+gp)}" y="${d*(cs+gp)}" width="${cs}" height="${cs}" rx="3" fill="${m?'var(--ac)':'var(--bd)'}" opacity="${m?o:.5}"/>`}
 $('#g3').innerHTML=s+'</svg>';
 $('#g3').querySelectorAll('rect').forEach(r=>{r.onmousemove=e=>tipOn(e,`<b>${fD(r.dataset.k+' 00:00')}</b><br>${r.dataset.m>0?r.dataset.m+' min de actividad':'Descanso'}`);r.onmouseleave=tipOff;
  if(+r.dataset.m)r.onclick=()=>{const f=D.find(x=>dayKey(x.startTimeLocal)==r.dataset.k);f&&openAct(f.activityId)}});
}

/* ---------- DETALLE ---------- */
function openAct(id){
 const r=D.find(x=>x.activityId==id),d=X[id]||{},run=RUN(r.type),t=ti(r.type);
 // qué datos se enseñan: kpisActividad() de ui/actividad.js (spec 0034)
 const KF={dist:v=>[fN((v/1000),2)+' km','Distancia'],tiempo:v=>[fT(v),'Tiempo'],ritmo:v=>[fP(v)+' /km','Ritmo medio'],fc:v=>[Math.round(v[0])+' / '+Math.round(v[1]),'FC media / máx'],kcal:v=>[Math.round(v),'Kcal'],
  desnivel:v=>[Math.round(v)+' m','Desnivel +'],efecto:v=>[fN(v,1),'Efecto aeróbico'],carga:v=>[Math.round(v),'Carga'],vo2:v=>[v,'VO2 max'],
  zancada:v=>[fN(v/100,2)+' m','Longitud de zancada'],contacto:v=>[Math.round(v)+' ms','Contacto con el suelo'],oscilacion:v=>[fN(v,1)+' cm','Oscilación vertical'],relacion:v=>[fN(v,1)+' %','Relación vertical']};
 const kp=kpisActividad(r).map(([k,v])=>KF[k](v));
 let h=`<button class="back" onclick="closeAct()">← Volver</button><div style="display:flex;gap:12px;align-items:center;margin:14px 0 2px"><div class="ic" style="background:${t[2]}22">${t[1]}</div><div><h1 style="font-size:var(--t4)">${r.activityName||t[0]}</h1><div style="color:var(--mut)">${fD(r.startTimeLocal)} · ${r.startTimeLocal.slice(11,16)} · ${t[0]}${r.locationName?' · '+r.locationName:''}${d.wx?` · ${d.wx[0]}°C, ${d.wx[1]}% hum., viento ${d.wx[2]}`:''}</div></div></div>`;
 h+=`<div class="kp">${kp.map(x=>`<div><b>${x[0]}</b><span>${x[1]}</span></div>`).join('')}</div>`;
 if(d.zones?.length){const tot=d.zones.reduce((a,z)=>a+z[1],0)||1,cs=[PALETA.gris,PALETA.azul,PALETA.verde,PALETA.amarillo,PALETA.rojo];
  h+=`<div class="card" style="margin-bottom:12px"><h2>Zonas de frecuencia cardíaca</h2><div class="zb">${d.zones.map(z=>`<i style="width:${z[1]/tot*100}%;background:${cs[z[0]-1]}"></i>`).join('')}</div><div class="zl">${d.zones.map(z=>`<span><span aria-hidden="true" style="color:${cs[z[0]-1]}">●</span> Z${z[0]} · ${fT(z[1])} (${Math.round(z[1]/tot*100)}%)</span>`).join('')}</div></div>`}
 const s=d.s;if(s?.t){h+='<div class="card" style="margin-bottom:12px"><h2>Evolución</h2>';const ids=[];
  const add=(k,title)=>{ids.push([k,title]);h+=`<div style="color:var(--mut);font-size:var(--t1);margin-top:6px">${title}</div><div id="dg_${k}"></div>`};
  if(s.hr)add('hr','Frecuencia cardíaca');if(s.sp&&run)add('sp','Ritmo (min/km)');if(s.el)add('el','Altitud (m)');if(s.cad&&run)add('cad','Cadencia');if(s.pw&&run)add('pw','Potencia (W)');
  h+='</div>';$('#drc').innerHTML=h;
  const xf=v=>fT(v),cfg={hr:[PALETA.rojo,v=>Math.round(v)+' bpm','FC'],sp:[PALETA.naranja,v=>fP(v),'Ritmo'],el:[PALETA.verde,v=>Math.round(v)+' m','Altitud'],cad:[PALETA.violeta,v=>Math.round(v)+' ppm','Cadencia'],pw:[PALETA.cian,v=>Math.round(v)+' W','Potencia']};
  ids.forEach(([k])=>{let y=s[k];if(k==='sp')y=ritmoDetalle(y);line($('#dg_'+k),s.t,[{y,color:cfg[k][0],fmt:cfg[k][1],label:cfg[k][2]}],{h:120,xfmt:xf,invert:false})})}
 else $('#drc').innerHTML=h;
 let h2='';
 if(d.laps?.length>1&&r.distance>0){const mx=Math.max(...d.laps.map(l=>l[4]||0)),mn=Math.min(...d.laps.filter(l=>l[4]>0.5).map(l=>l[4]));
  h2+=`<div class="card" style="margin-bottom:12px"><h2>Vueltas</h2><div class="tw"><table><thead><tr><th>#</th><th>Km</th><th>Tiempo</th><th>Ritmo</th><th>FC</th><th>Máx</th><th>Desn+</th><th>Cad</th><th>W</th></tr></thead><tbody>${d.laps.map((l,i)=>`<tr><td>${i+1}</td><td>${fN((l[0]/1000),2)}</td><td>${fT(l[1])}</td><td>${fP(l[4])}<span class="pb" style="width:${l[4]>0.5?20+60*(l[4]-mn)/((mx-mn)||1):0}px"></span></td><td>${l[2]??'–'}</td><td>${l[3]??'–'}</td><td>${l[5]??'–'}</td><td>${l[6]||'–'}</td><td>${l[7]||'–'}</td></tr>`).join('')}</tbody></table></div></div>`}
 if(d.sets?.length){h2+=`<div class="card"><h2>Series</h2><div class="tw"><table><thead><tr><th>#</th><th>Ejercicio</th><th>Reps</th><th>Peso</th><th>Tiempo</th></tr></thead><tbody>${d.sets.map((x,i)=>`<tr><td>${i+1}</td><td style="text-align:left">${(x[0]||'–').replace(/_/g,' ').toLowerCase()}</td><td>${x[1]??'–'}</td><td>${x[2]?Math.round(x[2]/10)/100+' kg':'–'}</td><td>${fT(x[3])}</td></tr>`).join('')}</tbody></table></div></div>`}
 $('#drc').insertAdjacentHTML('beforeend',h2);
 $('#dr').style.display='block';$('#drc').scrollTop=0;document.body.style.overflow='hidden'}
function closeAct(){$('#dr').style.display='none';document.body.style.overflow='';tipOff();
 if(st.cmpAbierta){st.cmpAbierta=false;if(st.cmp){st.cmp.sel=[];st.cmp.aviso=null}renderLs()}}  // al volver de una comparación (spec 0081)

/* ---------- COMPARAR ENTRENAMIENTOS (spec 0081). Lógica en ui/comparar.js; aquí solo se pinta ---------- */
// Tocar una actividad de la lista: en modo de comparación la marca; si no, abre su detalle
function tocaAct(id){if(!st.cmp)return openAct(id);const r=D.find(x=>x.activityId==id);
 const m=marcarComparar(cmpSel(),r);st.cmp.sel=m.sel.map(x=>x.activityId);st.cmp.aviso=m.aviso;renderLs()}
function cmpSel(){return st.cmp.sel.map(id=>D.find(x=>x.activityId==id)).filter(Boolean)}
// Barra del modo de comparación: cuántas hay marcadas, avisos y botones
function cmpBarra(L){const b=$('#cmpbar');if(!st.cmp){b.innerHTML='';return}
 const sel=cmpSel(),av=st.cmp.aviso||avisoComparar(L,sel),n=sel.length;
 b.innerHTML=`<div class="cmpbar"><div><b>${n} de 2 marcadas</b>${n?` · ${ti(sel[0].type)[0]}`:''}<div class="sm">${n<2?'Toca dos actividades del mismo deporte. La más antigua será la referencia.':'Listas para comparar.'}</div>${av?`<div class="cmpav" role="status">${av}</div>`:''}</div>`+
  `<div class="cmpbtn"><button class="btn" id="cmpgo"${n<2?' disabled':''}>${n<2?`Comparar (falta${n?'':'n'} ${2-n})`:'Comparar'}</button><button class="btn sec" id="cmpno">Cancelar</button></div></div>`;
 $('#cmpgo').onclick=()=>openCmp();$('#cmpno').onclick=()=>{st.cmp=null;renderLs()}}
// Pantalla de la comparación, en el mismo panel que el detalle de una actividad
function openCmp(){const sel=cmpSel();if(sel.length<2)return;const c=compararActividades(sel[0],sel[1]);
 const cab=(r,et)=>{const t=ti(r.type);return `<div class="cmpact"><div class="ic" style="background:${t[2]}22">${t[1]}</div><div style="min-width:0"><div class="sm">${et}</div><b>${r.activityName||t[0]}</b><div class="sm">${fD(r.startTimeLocal)} · ${r.startTimeLocal.slice(11,16)}</div></div></div>`};
 let h=`<button class="back" onclick="closeAct()">← Volver</button><h1 style="font-size:var(--t4);margin:14px 0 4px">Comparar entrenamientos</h1>`;
 if(!c.comparable)h+=`<div class="cmpav" role="alert">${c.motivo}</div>`;
 else{
  h+=`<div class="sm">${c.deporte} · ${c.dias===1?'1 día':c.dias+' días'} entre las dos · los porcentajes son respecto a la más antigua</div><div class="cmpdos">${cab(c.ref,'Referencia (la más antigua)')}${cab(c.nueva,'Más reciente')}</div>`;
  h+=c.avisos.map(a=>`<div class="cmpav" role="note">⚠️ ${a}</div>`).join('');
  const lee=f=>f.sinDatos?'':f.color==='ok'?'mejora':f.color==='bad'?'empeora':f.sentido==='igual'?'igual':'';
  h+=`<div class="card" style="margin:12px 0"><h2>Diferencias</h2><div class="cmpfs">${c.filas.map(f=>`<div class="cmpf"><div><b>${f.etiqueta}</b><span>${fmtValorCmp(f.clave,f.ref)} → ${fmtValorCmp(f.clave,f.nueva)}</span></div>`+
   (f.sinDatos?`<div class="cmpd"><b>Sin datos</b></div>`:`<div class="cmpd"${f.color==='neutral'?'':` style="color:var(--${f.color})"`}><b>${fmtDifCmp(f.clave,f.dif)||'0'}</b><span>${fmtPctCmp(f.pct)}${lee(f)?' · '+lee(f):''}</span></div>`)+
   `<div class="cmpbr" aria-hidden="true">${f.sinDatos||!f.barra?'':`<i style="${f.barra<0?'right':'left'}:50%;width:${Math.abs(f.barra)/CMP_U.barra*50}%;background:var(--${f.color})"></i>`}</div></div>`).join('')}</div>`+
   `<div class="sm" style="margin-top:8px">Verde: mejora; rojo: empeora. En gris, lo que no es mejor ni peor por sí mismo o no se puede interpretar (por ejemplo, con distancias o desniveles muy distintos). Las barras llegan hasta ±${CMP_U.barra} %.</div></div>`;
  h+=`<div class="card"><h2>Resumen</h2><div id="cmpres" aria-live="polite"></div><div class="cmpbtn" style="margin-top:10px"><button class="btn sec" id="cmpcp">Copiar para Claude</button></div><div id="cmpcpm" class="sm" aria-live="polite"></div>`+
   `<div class="sm" style="margin-top:8px">El resumen se hace en este ordenador con las cifras de arriba; nada sale de él. «Copiar para Claude» copia esas cifras (sin nombre, fecha ni lugar) por si quieres pegarlas tú en Claude.</div></div>`}
 $('#drc').innerHTML=h;st.cmpAbierta=true;$('#dr').style.display='block';$('#drc').scrollTop=0;document.body.style.overflow='hidden';
 if(c.comparable){cmpResumen(c);$('#cmpcp').onclick=()=>cmpCopiar(c)}}
// Resumen: se pinta después de las métricas; si falla, se explica y se puede reintentar
function cmpResumen(c){const el=$('#cmpres');el.innerHTML='<div class="sm">Preparando el resumen…</div>';
 setTimeout(()=>{try{el.innerHTML=resumenComparacion(c).map(f=>`<p style="margin:0 0 6px">${f}</p>`).join('')}
  catch(e){el.innerHTML='<div class="cmpav" role="alert">No se ha podido preparar el resumen. Las métricas de arriba son correctas.</div><button class="btn sec" id="cmpre">Reintentar</button>';$('#cmpre').onclick=()=>cmpResumen(c)}},60)}
// Copiar para Claude: al portapapeles o, si el navegador no deja, en un cuadro para copiarlo a mano
function cmpCopiar(c){const t=textoParaClaude(c),m=$('#cmpcpm'),aMano=()=>{m.innerHTML='<div style="margin:8px 0 4px">No se ha podido copiar solo. Selecciona el texto y cópialo:</div><textarea readonly rows="9" style="width:100%;font:inherit;font-size:var(--t1);background:var(--bg);color:var(--tx);border:1px solid var(--bd);border-radius:var(--r);padding:8px"></textarea>';const ta=m.querySelector('textarea');ta.value=t;ta.focus();ta.select()};
 if(navigator.clipboard?.writeText)navigator.clipboard.writeText(t).then(()=>{m.textContent='Copiado. Pégalo en Claude si quieres que te lo explique.'},aMano);else aMano()}
$('#dr').onclick=e=>{if(e.target.id==='dr')closeAct()};addEventListener('keydown',e=>{if(e.key==='Escape')closeAct()});

/* ---------- control ---------- */
/* ---------- PLAN ---------- */
let PL=JSON.parse(pj.textContent);
// Cumplimiento semanal: km previstos frente a hechos, sesión clave, larga, carrera y sesiones del plan hechas
function compliance(today){
 // Cálculo en ui/plan.js (spec 0034), el mismo que recibe la app nativa; aquí solo se pinta
 const ok='<span style="color:var(--ok);font-weight:var(--w-m)">✓</span>',ko='<span style="color:var(--bad);font-weight:var(--w-m)">✗</span>',na='<span class="sm">–</span>';
 const rows=cumplimientoDatos(today).map(F=>{const {live,ak,pk,pct}=F,col='var(--'+F.col+')';
  const q=F.q==null?null:F.q?ok:ko;
  const l=F.l==null?null:F.l.estado==='ok'?ok+` <span class="sm">${fN(F.l.mx,1)}/${fR(F.l.km)} km</span>`:F.l.estado==='warn'?`<span style="color:var(--warn)">${fN(F.l.mx,1)}/${fR(F.l.km)} km</span>`:ko;
  const rc=F.rc==null?null:F.rc.ok?ok+` <span class="sm">${fT(F.rc.dur)}</span>`:ko;
  return `<tr${live?' style="background:var(--bg)"':''}><td><b>${F.n}</b> <span class="sm">${fdS(F.lunes)}${live?' · en curso':''}</span></td><td style="text-align:left">${F.fase}</td>`+
   `<td style="text-align:left"><span style="display:inline-block;width:60px;height:6px;border-radius:var(--r-s);background:var(--bd);vertical-align:middle;margin-right:6px"><i style="display:block;height:6px;border-radius:var(--r-s);width:${Math.min(100,pct)}%;background:${col}"></i></span>${fN(ak,1)} / ${fR(pk)} km <span class="sm">(${pct}%)</span></td>`+
   `<td>${q??na}</td><td>${l??na}</td><td>${rc??na}</td><td>${F.plan?`${F.done}/${F.plan}`:'–'}</td></tr>`}).join('');
 return `<div class="card c12"><h2>Cumplimiento del plan</h2>${rows?`<div class="tw" style="max-height:none"><table><thead><tr><th>Semana</th><th style="text-align:left">Fase</th><th style="text-align:left">Km de carrera (hecho / previsto)</th><th>Sesión clave</th><th>Larga</th><th>Carrera</th><th>Días con entreno</th></tr></thead><tbody>${rows}</tbody></table></div><div class="sm" style="margin-top:8px">Sesión clave = el miércoles se corrió. Larga ✓ si llegaste al 85 % de lo previsto. «Días con entreno» cuenta los días del plan (sin descansos ni libres) en los que hubo actividad.</div>`:'<div class="empty">El plan aún no ha empezado</div>'}</div>`}
function renderPl(){
 const today=iso(new Date());
 if(!st.pm){const t=today.slice(0,7),[m0,m1]=MESES_PLAN;st.pm=t<m0?m0:t>m1?m1:t}
 const dd=s=>Math.ceil((new Date(s+'T00:00')-new Date(today+'T00:00'))/864e5);
 const fdd=s=>new Date(s+'T00:00').toLocaleDateString('es',{day:'numeric',month:'short',year:'2-digit'});
 const half=PL.races.find(r=>r.nombre.startsWith('Media'));
 const up=PL.races.filter(r=>dd(r.fecha)>=0);
 let h=`<div class="grid"><div class="card c12" style="border-left:4px solid var(--ac)"><h2>Para qué es este plan</h2>
  <div class="clamp3" style="font-size:var(--t3);line-height:1.5">${OBJETIVO_PLAN}</div><button type="button" class="enlace" onclick="this.textContent=this.previousElementSibling.classList.toggle('clamp3')?'Ver más':'Ver menos'">Ver más</button>
  ${(()=>{const SA=semanaActualPlan(today);if(!SA)return '';
   return `<div class="sm" style="margin-top:12px">Ahora estás en la <b>semana ${SA.n}</b>, fase <b>${SA.fase}</b> (bloque ${SA.bloque}), con <b>${fR(SA.km)} km</b> de carrera previstos:<br>${SA.dias.map(x=>`<b>${x.d}</b> ${x.label}${x.km?' ('+fR(x.km)+' km)':''}`).join(' · ')}</div>`})()}
  ${(()=>{// Spec 0087 (FR-016, FR-019): el bloque actual destacado; los demás, plegados
   const bq=(p,i,ya)=>`<div class="bloq${ya?' ya':''}"><div class="sm">Bloque ${i+1} · ${p[0]}${ya?' · <b>ahora</b>':''}</div><b>${p[1]}</b><div class="sm" style="margin-top:2px">${p[2]}</div></div>`;
   const ia=BLOQUES.findIndex(b=>today>=b.desde&&today<=b.hasta);
   return (ia>=0?`<div style="margin-top:12px">${bq(FASES_PLAN[ia],ia,true)}</div>`:'')+
    `<details class="plgd"><summary>Ver los ${FASES_PLAN.length} bloques del plan</summary><div class="bloqs">${FASES_PLAN.map((p,i)=>bq(p,i,i===ia)).join('')}</div></details>`})()}
  <div class="sm" style="margin-top:6px">${SEMANA_TIPO}</div></div>
  <div class="card kpi c4"><b>${Math.max(0,dd(half.fecha))} días</b><span>para la Media Maratón de Madrid</span><br><small>${fdd(half.fecha)}</small></div>`+
 `<div class="card c8"><h2>Próximas carreras</h2><div class="kp">${up.map(r=>`<div><b>${r.distancia}${r.provisional?' <small style="font-weight:var(--w-n)">(prov.)</small>':''}</b><span>${r.nombre}<br>${fdd(r.fecha)} · en ${dd(r.fecha)} días</span></div>`).join('')}</div></div>`+
 compliance(today)+
 `<div class="card c12" id="cal"></div>`+
 `<div class="card c12"><h2>Ritmos de referencia</h2><div class="ritmos">${TX.ritmos.map(x=>{const m=x[1].match(RITMO_DATO);return `<div><span>${x[0]}</span>${m?`<b>${m[1]}</b>${m[2]?`<p>${m[2][0].toUpperCase()+m[2].slice(1)}</p>`:''}`:`<p>${x[1]}</p>`}</div>`}).join('')}</div>${TX.ritmos_nota?`<p class="nota">${TX.ritmos_nota}</p>`:''}</div>`+
 `<div class="card c12"><h2>Claves del plan</h2><div class="claves" style="--col:${Math.ceil(TX.claves.length/Math.ceil(TX.claves.length/4))}">${TX.claves.map(x=>`<div style="background:var(--bg);border-radius:var(--r);padding:10px 12px"><b>${x[0]}</b><div class="sm" style="margin-top:4px">${x[1]}</div></div>`).join('')}</div></div>`+
 '</div>';$('#pl').innerHTML=h;renderCal()}

/*__PLAN_JS__*/
function openSession(k){
 const M=dayPlan(),p=M[k];if(!p)return;const wk=PL.weeks.find(x=>x.n===p.w),S=steps(p,wk,k,M);
 const a=D.filter(r=>dayKey(r.startTimeLocal)===k);
 const col=COL[p.t],ic=ICO[p.t]||'😴';
 let h=`<button class="back" onclick="closeAct()">← Volver</button><div style="display:flex;gap:12px;align-items:center;margin:14px 0"><div class="ic" style="background:${col}22">${ic}</div><div><h1 style="font-size:var(--t4)">${p.label}</h1><div style="color:var(--mut)">${fD(k+' 00:00')}${p.km?' · '+fR(p.km)+' km':''} · Semana ${wk.n} · ${subtituloFase(k,wk)}${wkTag(wk)}</div></div></div>`;
 h+=`<div class="card"><h2>Qué hacer</h2>${pasosSesion(S,col)}</div>`;
 if(kmAKm(p))h+=`<div class="card" style="margin-top:12px"><h2>Km a km (objetivo 55:53 · cotas oficiales: salida 718 m, meta 574 m)</h2><div class="tw" style="max-height:none"><table><thead><tr><th>Km</th><th>Ritmo</th><th>Acumulado</th><th style="text-align:left">Tramo</th></tr></thead><tbody>${TX.zara_km.map((z,i)=>`<tr><td>${i+1}</td><td>${z[0]}</td><td>${z[1]}</td><td style="text-align:left;white-space:normal">${z[2]}</td></tr>`).join('')}</tbody></table></div></div>`;
 const nd=nutDay(k,p);if(nd)h+=`<div class="card" style="margin-top:12px;border-left:4px solid ${nd.col}"><h2>Alimentación</h2>Día <b>${nd.name.toLowerCase()}</b> · ${nd.kcal} kcal · carbohidratos ${nd.hc} · proteína ~140 g${nd.why?` <span class="sm">(sin déficit: ${nd.why})</span>`:''}</div>`;
 h+=a.length?`<div class="card" style="margin-top:12px"><h2>Hecho ✓</h2>${a.map(r=>`<div style="cursor:pointer;color:var(--ac);padding:4px 0" onclick="openAct(${r.activityId})">${ti(r.type)[1]} ${r.activityName||ti(r.type)[0]} · ${r.distance>0?fN((r.distance/1000),2)+' km · ':''}${fT(r.duration)} →</div>`).join('')}</div>`:'';
 $('#drc').innerHTML=h;$('#dr').style.display='block';$('#drc').scrollTop=0;document.body.style.overflow='hidden'}

/* ---------- calendario mensual ---------- */
function renderCal(){
 const M=dayPlan(),el=$('#cal'),[Y,Mo]=st.pm.split('-').map(Number),first=new Date(Y,Mo-1,1),last=new Date(Y,Mo,0),today=iso(new Date());
 const start=new Date(first);start.setDate(1-((first.getDay()+6)%7));
 const act=carrerasPorDia();  // ui/plan.js
 const I=ICO,C=COL;
 let h=`<h2><span>Calendario · ${first.toLocaleDateString('es',{month:'long',year:'numeric'})}</span><span><button class="back" id="pm0">←</button> <button class="back" id="pm1">→</button></span></h2><div class="cg">`+['Lun','Mar','Mié','Jue','Vie','Sáb','Dom','Semana'].map(x=>`<div class="ch">${x}</div>`).join('');
 for(let w=0;;w++){const ws=new Date(start);ws.setDate(ws.getDate()+7*w);if(ws>last)break;const pk=kmPlanSemana(iso(ws),M);let ak=0;
  for(let i=0;i<7;i++){const d=new Date(ws);d.setDate(d.getDate()+i);const k=iso(d),p=M[k],a=act[k],inM=d.getMonth()===Mo-1;
   if(a)ak+=a.reduce((x,r)=>x+r.distance/1000,0);
   h+=`<div class="cc${inM?'':' out'}${k===today?' td':''}${k===st.pd?' sel':''}${p&&p.t==='r'?' rc':''}${esClub(p)?' club':''}" data-k="${k}"><div class="dn">${d.getDate()}</div>`+
    (p&&p.t!=='rest'?`<div class="chip2"${esClub(p)?'><em class="clubt">CLUB</em>':` style="border-left:3px solid ${C[p.t]};background:${C[p.t]}1f">`}<span class="lb">${p.label}</span><b>${I[p.t]} ${p.km?fR(p.km)+' km':''}</b></div>`:'')+
    (a?`<div class="done">✓ ${fN(a.reduce((x,r)=>x+r.distance/1000,0),1)} km</div>`:'')+`</div>`}
  h+=pk?`<div class="cc sm2"><b>${Math.round(pk)} km</b><span>${ak?fN(ak,1)+' hechos':'plan'}</span></div>`:`<div class="cc sm2"><b>${ak?fN(ak,1):'–'}</b><span>${ak?'km hechos':''}</span></div>`}
 h+='</div>';const p=M[st.pd];
 h+=`<div class="sm" style="margin-top:8px">Pulsa un día para ver qué hacer · ⚡ calidad · 🏃 rodaje · 🛣️ larga · 🔥 funcional · 💪 funcional fuerza · 🧘 Pilates · 🚴 spinning · 🥾 libre · 🏋️ fuerza · 🏁 carrera · ✓ hecho · <span class="clubk">CLUB</span> en lila: entrenamiento con el club</div>`;
 el.innerHTML=h;
 const go=n=>{const x=new Date(Y,Mo-1+n,1),k=x.getFullYear()+'-'+pad(x.getMonth()+1);if(k>=MESES_PLAN[0]&&k<=MESES_PLAN[1]){st.pm=k;renderCal()}};
 $('#pm0').onclick=()=>go(-1);$('#pm1').onclick=()=>go(1);
 el.querySelectorAll('.cc[data-k]').forEach(c=>c.onclick=()=>{const k=c.dataset.k;if(M[k])openSession(k);else{const a=D.find(r=>dayKey(r.startTimeLocal)===k);a&&openAct(a.activityId)}})}

/* ---------- AGENDA: resumen de cada día (plan, lo hecho, recuperación y valoración) ---------- */
/*__AGENDA_JS__*/
function renderAg(){
 // Cálculos en ui/agenda.js (spec 0034), los mismos que recibe la app nativa; aquí solo se pinta
 const G=agendaDatos(st.agn||30),{M,today,fut}=G;
 const franja=fut.length?`<div class="card agf"><div class="agft">Próximos días</div>`+fut.map(k=>{const p=M[k],dl=diaCorto(k);
  return `<div class="agfl" onclick="openSession('${k}')"><b>${dl}</b><span>${ICO[p.t]||'😴'} ${p.label}${p.km?' · '+fR(p.km)+' km':''}</span></div>`}).join('')+`</div>`:'';
 // semanas plegables (spec 0029): la actual y la anterior abiertas, las más antiguas plegadas
 let h='',cw='',wi=0;
 G.dias.forEach(({k,p,a,h:hh,s,R})=>{
  const w=wkOf(k);if(w!==cw){cw=w;const [ak,pk]=agendaSemana(w,M),e=new Date(w+'T00:00');e.setDate(e.getDate()+6);
   h+=(wi?'</details>':'')+`<details class="agwk"${wi<2?' open':''}><summary class="agw"><span>Semana del ${fD(w+' 00:00')} al ${fD(iso(e)+' 00:00')}</span><span>🏃 ${fN(ak,1)}${pk?' de '+Math.round(pk):''} km</span></summary>`;wi++}
  const dl=diaLargo(k);
  h+=`<div class="card ag" style="border-left:4px solid ${R.c}${k>today?';opacity:.75':''}"><div class="agh"><div>`+
   `<b>${dl}</b>${k===today?' <span class="agv" style="background:var(--ac);color:var(--ac-tx);padding:1px 8px">Hoy</span>':''}`+
   `<div class="sm${p?' pl':''}"${p?` onclick="openSession('${k}')"`:''}>${p?`${ICO[p.t]||'😴'} Plan: ${p.label}${p.km?' · '+fR(p.km)+' km':''}`:'Fuera del plan'}</div></div>`+
   `<span class="agv" style="color:${tinta(R.c)};background:color-mix(in srgb,${R.c} 12%,transparent)">${R.v}</span></div>`+
   a.map(r=>`<div class="aga" onclick="openAct(${r.activityId})">${lineaActividad(r)} →</div>`).join('')+
   ((hh||s)&&k<=today?`<div class="agr">`+saludDia(hh,s).map(([x,b,y])=>`<span>${x}<b>${b}</b>${y}</span>`).join('')+`</div>`:'')+
   (R.txt?`<p class="agn">${R.txt}</p>`:'')+`</div>`+(k===today?franja:'')});
 h+=wi?'</details>':'';
 h+=G.mas?`<div style="text-align:center;margin:16px 0"><button class="btn" id="agm">Ver 30 días más</button></div>`:'';
 const n=st.agn||30;$('#ag').innerHTML=h;const b=$('#agm');if(b)b.onclick=()=>{st.agn=n+30;renderAg()}}
/* ---------- NUTRICIÓN ---------- */
/*__NUTRICION_JS__*/
// Calendario y comida del día elegido. Los datos salen de calendarioNutricion() de ui/nutricion.js.
// foco: selector del botón que debe conservar el foco al repintar (para usarlo con el teclado)
function pintarCalNu(foco){
 const el=$('#ncal'),today=iso(new Date()),C=calendarioNutricion(today,dayPlan(),today);
 if(!C){el.innerHTML=estado('vacio','El plan no tiene días','Añade semanas o días al plan para ver aquí el calendario.');return}
 const esc=t=>t.replace(/</g,'&lt;');
 if(!C.dias[st.nd])st.nd=C.inicial;
 if(!C.meses.some(m=>m.mes===st.nm))st.nm=st.nd.slice(0,7);
 const i=C.meses.findIndex(m=>m.mes===st.nm),m=C.meses[i],D1=C.dias[st.nd],c=D1.comida;
 const celda=x=>!x?'<span></span>':`<button type="button" data-d="${x.fecha}" class="${x.fecha===st.nd?'sel ':''}${x.fecha===today?'hoy':''}" ${x.col?`style="border-top-color:${x.col}"`:'disabled'} aria-label="${x.etiqueta}" aria-pressed="${x.fecha===st.nd}"${x.fecha===today?' aria-current="date"':''}><b>${x.dia}</b><small>${x.tipo||'–'}</small></button>`;
 el.innerHTML=`<div class="ncw"><div>`+
  `<div class="ncn"><button type="button" class="btn" data-m="-1" aria-label="Mes anterior" ${i?'':'disabled'}>‹</button><b aria-live="polite">${m.titulo}</b><button type="button" class="btn" data-m="1" aria-label="Mes siguiente" ${i<C.meses.length-1?'':'disabled'}>›</button><button type="button" class="btn" data-hoy="1">Hoy</button></div>`+
  `<div class="ncal">${['Lun','Mar','Mié','Jue','Vie','Sáb','Dom'].map(x=>`<i>${x}</i>`).join('')}${m.semanas.flat().map(celda).join('')}</div>`+
  `<div class="slg">${C.leyenda.map(([col,n])=>`<span><i style="background:${col}"></i>${n}</span>`).join('')}</div></div>`+
  `<div class="ncd" style="border-left:4px solid ${c.col}" aria-live="polite"><b style="font-size:var(--t4)">${D1.titulo}</b><div class="sm">${c.tipo} · ${esc(D1.sesion)}</div>`+
  `<div class="kp">${c.kp.map(([b,t])=>`<div><b>${b}</b><span>${t}</span></div>`).join('')}</div>`+
  (c.sinDeficit?`<div class="sm">➕ ${c.sinDeficit}</div>`:'')+`${pasosSesion(c.menu,c.col)}<div class="sm" style="margin-top:8px">${c.aviso}</div></div></div>`;
 const repintar=f=>pintarCalNu(f);
 el.querySelectorAll('[data-d]').forEach(b=>b.onclick=()=>{st.nd=b.dataset.d;repintar(`[data-d="${st.nd}"]`)});
 el.querySelectorAll('[data-m]').forEach(b=>b.onclick=()=>{st.nm=C.meses[i+ +b.dataset.m].mes;repintar(`[data-m="${b.dataset.m}"]:not(:disabled),[data-hoy]`)});
 el.querySelector('[data-hoy]').onclick=()=>{st.nd=C.inicial;st.nm=st.nd.slice(0,7);repintar('[data-hoy]')};
 if(foco)el.querySelector(foco)?.focus()}
// Artículos (spec 0065). st.art: el que se está leyendo. Todo el texto del plan se pinta escapado
function bloqueArticulo(b){
 if(b.tipo==='apartado')return `<h3>${escN(b.texto)}</h3>`;
 if(b.tipo==='parrafo')return `<p>${escN(b.texto)}</p>`;
 if(b.tipo==='lista')return `<ul>${b.elementos.map(x=>`<li>${escN(x)}</li>`).join('')}</ul>`;
 // Cada fila es una ficha: se lee igual de bien en el móvil, sin tablas anchas
 if(b.tipo==='tabla')return `<div class="artf">${b.filas.map(f=>`<div><b>${escN(f[0])}</b>${f.slice(1).map((c,i)=>`<span><span class="sm">${escN(b.cabecera[i+1])}</span> ${escN(c)}</span>`).join('')}</div>`).join('')}</div>`;
 if(b.tipo==='fechas')return `<div class="artd"><span class="sm">${escN(b.titulo)}</span>${b.dias.length?b.dias.map(d=>`<button type="button" class="back" data-d="${d.fecha}" title="Ver la sesión">${d.fecha.slice(8)}/${d.fecha.slice(5,7)} · ${escN(d.label)}</button>`).join(''):'<span class="sm">No hay ninguno en el calendario.</span>'}</div>`;
 return ''}
function renderAr(){
 const el=$('#ar'),A=st.art&&articuloVista(st.art);
 if(A){el.innerHTML=`<div class="grid"><article class="card c12 art"><button type="button" class="back" id="artv">← Todos los artículos</button><h1>${escN(A.titulo)}</h1><div class="sm">${fD(A.fecha+' 00:00')}</div>${A.bloques.map(bloqueArticulo).join('')}</article></div>`;
  $('#artv').onclick=()=>{st.art=null;renderAr();scrollTo({top:0,behavior:'instant'})};
  el.querySelectorAll('[data-d]').forEach(b=>b.onclick=()=>openSession(b.dataset.d));return}
 st.art=null;const lista=articulos();
 el.innerHTML=`<div class="grid"><div class="card c12"><h2>Artículos</h2>${lista.length?lista.map(a=>`<button type="button" class="artl" data-a="${escN(a.id)}"><b>${escN(a.titulo)}</b><span>${escN(a.resumen)}</span><small>${fD(a.fecha+' 00:00')} · Leer →</small></button>`).join(''):'<div class="empty">Todavía no hay artículos. Pídele a Claude que escriba uno.</div>'}</div></div>`;
 el.querySelectorAll('[data-a]').forEach(b=>b.onclick=()=>{st.art=b.dataset.a;renderAr();scrollTo({top:0,behavior:'instant'})})}
// Agenda de comidas (spec 0064). st.cm: apuntes ya leídos; st.cmDia: día a la vista; st.cmBorrador: lo escrito sin
// enviar, para no perderlo si la página se vuelve a pintar
let cmTurno=0;
async function cargarComidas(){
 const el=$('#cm'),turno=++cmTurno;if(!el)return;
 if(!st.cm)el.innerHTML='<div class="empty">Cargando tu agenda…</div>';
 try{const lista=await comidasApi('GET','');if(turno!==cmTurno)return;st.cm=lista;pintarComidas()}
 catch(e){if(turno!==cmTurno)return;
  el.innerHTML=estadoLocal(e,'cmreintentar');
  const b=$('#cmreintentar');if(b)b.onclick=()=>cargarComidas()}}
function pintarComidas(){
 const el=$('#cm');if(!el||!st.cm)return;
 const hoy=iso(new Date());if(!st.cmDia||st.cmDia>hoy)st.cmDia=hoy;
 const dia=st.cmDia,lista=comidasDelDia(st.cm,dia),M=dayPlan(),nd=M[dia]&&nutDay(dia,M[dia]);
 const mover=n=>{const d=new Date(dia+'T12:00');d.setDate(d.getDate()+n);return iso(d)};
 const b=st.cmBorrador&&st.cmBorrador.dia===dia?st.cmBorrador:{dia,texto:'',momento:momentoPropuesto(new Date().getHours(),lista)};
 const opciones=sel=>MOMENTOS_COMIDA.map(([v,t])=>`<option value="${v}"${v===sel?' selected':''}>${t}</option>`).join('');
 el.innerHTML=`<div class="cmdia"><button type="button" class="back" data-dia="${mover(-1)}" aria-label="Día anterior">←</button>
  <input type="date" id="cmfecha" value="${dia}" max="${hoy}" aria-label="Día">
  <button type="button" class="back" data-dia="${mover(1)}" aria-label="Día siguiente"${dia>=hoy?' disabled':''}>→</button>${dia!==hoy?`<button type="button" class="back" data-dia="${hoy}">Hoy</button>`:''}</div>
  <div style="margin-top:10px"><b>${diaLargo(dia)}</b>${dia===hoy?' <span class="sm">· hoy</span>':''}${nd?` <span class="sm">· el plan recomienda un día <b style="color:${tinta(nd.col)}">${nd.name.toLowerCase()}</b> (${nd.kcal} kcal)</span>`:''}</div>
  ${lista.length?lista.map(c=>`<div class="nota" data-id="${Number(c.id)}" data-momento="${Number(c.momento)}"><span class="cmm">${nombreMomento(c.momento)}</span><span class="nt">${escN(c.texto)}</span><span class="nbs"><button type="button" class="btn sec" data-ed>Editar</button><button type="button" class="btn sec" data-del>Borrar</button></span></div>`).join(''):'<div class="empty">Sin apuntes este día.</div>'}
  <form id="cmnueva" class="cmform"><select id="cmmomento" aria-label="Momento del día">${opciones(b.momento)}</select>
  <textarea id="cmtexto" maxlength="2000" rows="2" placeholder="Qué has comido" aria-label="Qué has comido" required>${escN(b.texto)}</textarea>
  <button class="btn" type="submit">Añadir</button></form><div id="cmerr" class="sm" role="alert" style="color:var(--warn)"></div>
  ${(()=>{const ds=diasConComidas(st.cm,14);return ds.length?`<div class="sm" style="margin-top:14px">Últimos días con apuntes</div><div class="cmhist">${ds.map(d=>`<button type="button" class="back${d.fecha===dia?' sel':''}" data-dia="${d.fecha}">${diaCorto(d.fecha)}/${d.fecha.slice(5,7)} · ${d.apuntes}</button>`).join('')}</div>`:''})()}`;
 const ver=k=>{if(k&&k<=hoy){st.cmDia=k;st.cmBorrador=null;pintarComidas()}};
 el.querySelectorAll('[data-dia]').forEach(x=>x.onclick=()=>ver(x.dataset.dia));
 $('#cmfecha').onchange=ev=>ver(ev.target.value);
 const guardarBorrador=()=>{st.cmBorrador={dia,texto:$('#cmtexto').value,momento:+$('#cmmomento').value}};
 $('#cmtexto').oninput=guardarBorrador;$('#cmmomento').onchange=guardarBorrador;
 const error=t=>{$('#cmerr').textContent=t};
 // Si falla, el formulario se queda como está para no perder lo escrito
 const enviar=async(boton,accion,despues)=>{boton.disabled=true;try{await accion();if(despues)despues();await cargarComidas()}catch(e){boton.disabled=false;error('No se ha guardado. '+e.message)}};
 $('#cmnueva').onsubmit=ev=>{ev.preventDefault();const texto=$('#cmtexto').value.trim(),momento=+$('#cmmomento').value;
  if(!texto){error('Escribe qué has comido.');return}
  enviar($('#cmnueva button'),()=>comidasApi('POST','',{fecha:dia,momento,texto}),()=>{st.cmBorrador=null})};
 el.querySelectorAll('.nota').forEach(fila=>{
  const id=Number(fila.dataset.id),borrar=fila.querySelector('[data-del]');
  borrar.onclick=()=>{if(confirm('¿Borrar este apunte?'))enviar(borrar,()=>comidasApi('DELETE','/'+id))};
  fila.querySelector('[data-ed]').onclick=()=>{
   const texto=fila.querySelector('.nt').textContent;
   fila.innerHTML=`<select aria-label="Momento del día">${opciones(+fila.dataset.momento)}</select><textarea rows="2" maxlength="2000" aria-label="Qué has comido">${escN(texto)}</textarea><span class="nbs"><button type="button" class="btn" data-ok>Guardar</button><button type="button" class="btn sec" data-cancel>Cancelar</button></span>`;
   fila.querySelector('[data-cancel]').onclick=()=>pintarComidas();
   const ok=fila.querySelector('[data-ok]');
   ok.onclick=()=>{const t=fila.querySelector('textarea').value.trim();
    if(!t){error('El texto no puede estar vacío.');return}
    enviar(ok,()=>comidasApi('PATCH','/'+id,{momento:+fila.querySelector('select').value,texto:t}))}}});
}
function renderNu(){
 // Cálculos y textos en ui/nutricion.js (spec 0034), los mismos que recibe la app nativa; aquí solo se pinta
 const today=iso(new Date()),V=nutricionVista(today),s=V.peso;
 const esc=t=>t.replace(/</g,'&lt;');
 let h=`<div class="grid">`+
  `<div class="card c12" style="border-left:4px solid var(--ac)"><h2>Mi agenda de comidas</h2><div id="cm"></div></div>`+
  `<div class="card c12" style="border-left:4px solid var(--ok)"><h2>Gasto y pérdida prevista</h2><div class="kp" style="margin-top:0">`+
   V.gasto.map(([b,t])=>`<div><b>${b}</b><span>${t}</span></div>`).join('')+`</div>`+
   `<div class="tw" style="max-height:none;margin-top:6px"><table><thead><tr><th>Escenario</th><th>Gasto diario</th><th>Perdido a 31/01</th><th>Peso a 31/01</th><th>Llegas a ${V.meta} kg</th></tr></thead><tbody>`+
   V.escenarios.map(e=>`<tr>${e.map(c=>`<td>${c}</td>`).join('')}</tr>`).join('')+
   `</tbody></table></div><div class="sm" style="margin-top:8px">${V.notaGasto}</div></div>`+
  V.kpis.map(([b,t,sm])=>`<div class="card kpi c3"><b>${esc(b)}</b><span>${t}</span><br><small>${sm}</small></div>`).join('');
 // calendario de comidas (spec 0054): lo pinta pintarCalNu() dentro de la tarjeta
 h+=`<div class="card c12"><h2>Calendario de comidas</h2><div id="ncal"></div></div>`;
 // tabla
 h+=`<div class="card c6"><h2>Calorías por tipo de día</h2><div class="tw" style="max-height:none"><table><thead><tr><th>Tipo</th><th>Cuándo</th><th>Con déficit</th><th>Sin déficit</th><th>Carbohidratos</th></tr></thead><tbody>${V.tipos.map(t=>`<tr><td><span aria-hidden="true" style="color:${t.col}">●</span> ${t.nombre}</td><td style="text-align:left;white-space:normal">${t.cuando}</td><td>${t.con}</td><td>${t.sin}</td><td>${t.hc}</td></tr>`).join('')}</tbody></table></div><div class="sm" style="margin-top:8px">${V.notaTipos}</div></div>`;
 h+=`<div class="card c6"><h2>Peso</h2><div id="wg"></div></div>`;
 // menús: los tres en una fila, sin uno suelto debajo (spec 0087, FR-020)
 const menu=(t,items)=>`<div class="card c4"><h2>${t}</h2>${items.map((x,i)=>`<div style="display:flex;gap:12px;padding:7px 0;${i?'border-top:1px solid var(--bd)':''}"><b style="min-width:110px">${x[0]}</b><span>${x[1]}</span></div>`).join('')}</div>`;
 V.menus.forEach(m=>{h+=menu(m.titulo,m.items)});
 h+=`<div class="card c12"><h2>Reglas</h2>${V.reglas.map((x,i)=>`<div style="display:flex;gap:12px;padding:7px 0;${i?'border-top:1px solid var(--bd)':''}"><b style="min-width:190px">${x[0]}</b><span>${x[1]}</span></div>`).join('')}</div></div>`;
 $('#nu').innerHTML=h;
 pintarCalNu();
 cargarComidas();
 if(s.length>=2)line($('#wg'),s.map(x=>+new Date(x.fecha+'T00:00')),[{y:s.map(x=>x.kg),color:PALETA.azul,fmt:v=>fN(v,1)+' kg',label:'Peso'},{y:s.map(()=>70),color:PALETA.verde,fmt:v=>fN(v,1)+' kg',label:'Objetivo'}],{xfmt:v=>new Date(v).toLocaleDateString('es',{day:'numeric',month:'short'})});
 else $('#wg').innerHTML=`<div class="empty">${V.sinPeso}</div>`}

/* ---------- PESO (spec 0060): mediciones de la báscula. Cálculos en ui/peso.js; aquí solo se pinta ---------- */
/*__PESO_JS__*/
function renderPs(){
 const B=basculaDatos(iso(new Date()));
 const fl=d=>new Date(d+'T00:00').toLocaleDateString('es',{weekday:'long',day:'numeric',month:'long'});
 const fc=d=>new Date(d+'T00:00').toLocaleDateString('es',{day:'numeric',month:'short'});
 const val=(v,dec)=>v==null?'–':fN(v,dec);
 const rev=`<div class="sm">Revisión de los lunes · próxima: ${fl(B.proxima)}</div>`;
 if(B.vacio){$('#ps').innerHTML=`<div class="grid"><div class="card c12"><h2>Última medición</h2>${rev}<div class="empty">${B.aviso}</div></div></div>`;return}
 const col=e=>e==='ok'?'var(--ok)':e==='bad'?'var(--bad)':'var(--mut)';
 const dif=c=>c.desde==null?'<span class="sm">primera medición</span>':!c.dif?`<span class="sm">= desde el ${fc(c.desde)}</span>`:
  `<span style="color:${col(c.estado)};font-weight:var(--w-m)">${c.dif>0?'▲ +':'▼ −'}${fN(Math.abs(c.dif),c.dec)}${c.unidad?' '+c.unidad:''}</span> <span class="sm">desde el ${fc(c.desde)}</span>`;
 let h=`<div class="grid"><div class="card c12" style="border-left:4px solid var(--ac)"><h2>Última medición</h2>`+
  `<div><b>${fl(B.fecha)}</b> · báscula · ${B.mediciones} ${B.mediciones===1?'medición':'mediciones'}</div>${rev}</div>`+
  `<div class="c12 kpis" style="--col:${Math.ceil(B.campos.length/Math.ceil(B.campos.length/4))}">`+B.campos.map(c=>`<div class="card kpi"><b>${val(c.valor,c.dec)}${c.unidad?` <small>${c.unidad}</small>`:''}</b><span>${c.nombre}</span><br><small>${dif(c)}</small></div>`).join('')+`</div>`;
 h+=`<div class="card c6"><h2>Evolución del peso</h2><div id="psg1"></div></div><div class="card c6"><h2>Grasa y agua</h2><div id="psg2"></div></div>`;
 h+=`<div class="card c12"><h2>Historial de la báscula</h2><div class="tw" style="max-height:none"><table><thead><tr><th>Fecha</th>${B.columnas.map(c=>`<th>${c.nombre}${c.unidad?` (${c.unidad})`:''}</th>`).join('')}</tr></thead><tbody>`+
  B.historial.map(m=>`<tr><td>${fD(m.fecha+' 00:00')}</td>${B.columnas.map(c=>`<td>${val(m[c.clave],c.dec)}</td>`).join('')}</tr>`).join('')+`</tbody></table></div></div></div>`;
 $('#ps').innerHTML=h;
 const xf=v=>new Date(v).toLocaleDateString('es',{day:'numeric',month:'short'}),t=x=>+new Date(x.fecha+'T00:00');
 const graf=(el,A,Bs,ua,ub,na,nb,ca,cb)=>{if(A.length<2){el.innerHTML=`<div class="empty">Con dos mediciones aparece la gráfica.</div>`;return}
  const mapa=Object.fromEntries(Bs.map(x=>[x.fecha,x.y]));
  line(el,A.map(t),[{y:A.map(x=>x.y),color:ca,fmt:v=>fN(v,1)+' '+ua,label:na},{y:A.map(x=>mapa[x.fecha]??null),color:cb,eje:1,fmt:v=>fN(v,1)+' '+ub,label:nb}],{xfmt:xf,dots:true});
  };
 graf($('#psg1'),B.series.peso,B.series.musculo,'kg','kg','Peso','Músculo',PALETA.azul,PALETA.violeta);
 graf($('#psg2'),B.series.grasa,B.series.agua,'%','%','Grasa','Agua',PALETA.naranja,PALETA.turquesa)}

/* ---------- NOTAS (spec 0042): agenda de notas guardada en Supabase ---------- */
/*__NOTAS_JS__*/
/*__COMIDAS_JS__*/
/*__ARTICULOS_JS__*/
const escN=t=>String(t).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
// Las guarda notas_local.py, el programa que sirve el dashboard en el ordenador («Abrir dashboard.bat»)
let notasTurno=0;
const NOTAS_AVISO='Las notas se escriben y se leen en el ordenador: abre el dashboard con «Abrir dashboard.bat». Si abres el fichero suelto o usas el móvil, esta pestaña no puede guardarlas.';
class NotasError extends Error{constructor(texto,sinPrograma){super(texto);this.sinPrograma=!!sinPrograma}}
async function notasApi(metodo,ruta,cuerpo){
 if(!location.protocol.startsWith('http'))throw new NotasError(NOTAS_AVISO,true);
 let r,d;
 try{r=await fetch('api/notas'+ruta,{method:metodo,headers:{'X-Notas':'1','Content-Type':'application/json'},body:cuerpo?JSON.stringify(cuerpo):undefined})}
 catch(e){throw new NotasError('No responde el programa del dashboard. Vuelve a abrirlo con «Abrir dashboard.bat».',true)}
 // Sin el programa (otro servidor o la app del móvil) no llega JSON
 if(!(r.headers.get('content-type')||'').includes('application/json'))throw new NotasError(NOTAS_AVISO,true);
 try{d=await r.json()}catch(e){throw new NotasError('Respuesta no válida.')}
 if(!r.ok)throw new NotasError(d.error||'No se ha podido completar.');
 return d;
}
function notasDia(d){
 return `<div class="card c12" style="border-left:4px solid ${d.hoy?'var(--ac)':d.futuro?'var(--neutral)':'var(--bd)'}"><b>${diaLargo(d.fecha)}</b>${d.hoy?' <span class="sm">· hoy</span>':''}`+
  d.notas.map(n=>`<div class="nota" data-id="${Number(n.id)}"><span class="nt">${escN(n.texto)}</span><span class="nbs"><button class="btn sec" data-ed="${Number(n.id)}">Editar</button><button class="btn sec" data-del="${Number(n.id)}">Borrar</button></span></div>`).join('')+`</div>`;
}
async function renderNo(){
 const el=$('#no'),turno=++notasTurno;
 el.innerHTML='<div class="empty">Cargando notas…</div>';
 let notas;
 try{notas=await notasApi('GET','')}
 catch(e){if(turno!==notasTurno)return;
  el.innerHTML=`<div class="card c12"><h2>Tus notas</h2><p>Una agenda de notas por fecha.</p>${estadoLocal(e,'nreintentar')}</div>`;
  const b=el.querySelector('#nreintentar');if(b)b.onclick=()=>renderNo();return}
 if(turno!==notasTurno)return;
 const dias=agruparNotas(notas,iso(new Date()));
 el.innerHTML=`<div class="grid"><div class="card c12 nform"><h2>Nueva nota</h2><form id="nnueva"><input type="date" id="nfecha" value="${iso(new Date())}" aria-label="Fecha" required>
  <textarea id="ntexto" maxlength="2000" rows="3" placeholder="Qué quieres apuntar" aria-label="Texto de la nota" required></textarea>
  <button class="btn" type="submit">Añadir nota</button></form><div id="nerr" class="sm" role="alert" style="color:var(--warn)"></div></div>`+
  (dias.length?dias.map(notasDia).join(''):`<div class="card c12">${estado('vacio','Todavía no hay notas','Escribe la primera con el formulario de arriba.')}</div>`)+`</div>`;
 notasEnlazar(el);
}
function notasEnlazar(el){
 const fallo=e=>{el.querySelector('#nerr').textContent='No se ha guardado. '+e.message;el.querySelector('#nerr').scrollIntoView({block:'nearest'})};
 // Si falla, el formulario se queda como está para no perder lo escrito
 const enviar=async(boton,accion)=>{boton.disabled=true;try{await accion();renderNo()}catch(e){boton.disabled=false;fallo(e)}};
 el.querySelector('#nnueva').onsubmit=ev=>{ev.preventDefault();
  const f=el.querySelector('#nfecha').value,t=el.querySelector('#ntexto').value.trim();
  if(!f||!t){el.querySelector('#nerr').textContent='Falta la fecha o el texto.';return}
  enviar(el.querySelector('#nnueva button'),()=>notasApi('POST','',{fecha:f,texto:t}))};
 el.querySelectorAll('[data-del]').forEach(b=>b.onclick=()=>{if(confirm('¿Borrar esta nota?'))enviar(b,()=>notasApi('DELETE','/'+b.dataset.del))});
 el.querySelectorAll('[data-ed]').forEach(b=>b.onclick=()=>{
  const fila=b.closest('.nota'),texto=fila.querySelector('.nt').textContent;
  fila.innerHTML=`<textarea rows="3" maxlength="2000" aria-label="Texto de la nota">${escN(texto)}</textarea><span class="nbs"><button class="btn" data-ok>Guardar</button><button class="btn sec" data-cancel>Cancelar</button></span>`;
  fila.querySelector('[data-cancel]').onclick=()=>renderNo();
  fila.querySelector('[data-ok]').onclick=ev=>{const t=fila.querySelector('textarea').value.trim();
   if(!t){el.querySelector('#nerr').textContent='El texto no puede estar vacío.';return}
   enviar(ev.target,()=>notasApi('PATCH','/'+Number(fila.dataset.id),{texto:t}))};
 });
}

// Los filtros de periodo y tipo solo afectan a Entrenamientos
// ir a una pestaña desde un enlace de la página
function irA(t){st.tab=t;setTab();scrollTo({top:0,behavior:'instant'})}
function setTab(){document.querySelectorAll('#tabs button,nav.barra [data-t]').forEach(b=>{const on=b.dataset.t===st.tab;b.classList.toggle('on',on);if(on)b.setAttribute('aria-current','page');else b.removeAttribute('aria-current')});
 $('#masb').classList.toggle('on',!!$('#mas [data-t="'+st.tab+'"]'));$('#pest').textContent=$('#tabs [data-t="'+st.tab+'"]').textContent;['hoy','rs','ag','rd','ls','pl','ar','nu','no','ps'].forEach(t=>$('#'+t).hidden=st.tab!==t);$('#chips').hidden=$('#rng').hidden=st.tab!=='ls';({hoy:renderHoy,rs:renderRs,ag:renderAg,rd:renderRd,ls:renderLs,pl:renderPl,ar:renderAr,nu:renderNu,no:renderNo,ps:renderPs})[st.tab]()}
function renderChips(){const TP=tiposPeriodo(st.range);  // ui/actividad.js (spec 0034)
 $('#chips').innerHTML=`<button class="chip ${st.type==='all'?'on':''}" data-t="all">Todos <em>${TP.total}</em></button>`+TP.tipos.map(([t,n])=>`<button class="chip ${st.type===t?'on':''}" data-t="${t}"><i style="background:${ti(t)[2]}"></i>${ti(t)[0]} <em>${n}</em></button>`).join('');
 document.querySelectorAll('.chip').forEach(b=>b.onclick=()=>{st.type=b.dataset.t;renderChips();setTab()})}
addEventListener('scroll',()=>$('header.topbar').classList.toggle('sc',scrollY>4),{passive:true});// sombra del menú al bajar (spec 0026)
// botón ☰ (spec 0028): en pantallas estrechas despliega el menú; se cierra al elegir, con clic fuera y con Escape
function navMenu(abrir){const hd=$('header.topbar'),tg=$('#navtg');hd.classList.toggle('open',abrir);tg.setAttribute('aria-expanded',abrir);tg.setAttribute('aria-label',abrir?'Cerrar el menú':'Abrir el menú')}
$('#navtg').onclick=e=>{e.stopPropagation();navMenu(!$('header.topbar').classList.contains('open'))};
document.addEventListener('click',e=>{if($('header.topbar').classList.contains('open')&&!e.target.closest('header.topbar'))navMenu(false)});
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&$('header.topbar').classList.contains('open')){navMenu(false);$('#navtg').focus()}});
document.querySelectorAll('#tabs button,nav.barra [data-t]').forEach(b=>b.onclick=()=>{navMenu(false);masMenu(false);st.tab=b.dataset.t;setTab();scrollTo({top:0,behavior:'instant'})});
// barra inferior del móvil (spec 0087, FR-008): «Más» abre las otras seis pestañas; se cierra al elegir, con clic fuera y con Escape
function masMenu(abrir){$('#mas').hidden=!abrir;$('#masb').setAttribute('aria-expanded',abrir)}
$('#masb').onclick=e=>{e.stopPropagation();masMenu($('#mas').hidden)};
document.addEventListener('click',e=>{if(!$('#mas').hidden&&!e.target.closest('nav.barra'))masMenu(false)});
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!$('#mas').hidden){masMenu(false);$('#masb').focus()}});
// En el móvil, los filtros de Actividad salen de la cabecera fija y van encima de la lista (spec 0087, FR-009)
(()=>{const sub=$('header.topbar .sub'),hd=$('header.topbar .wrap'),mq=matchMedia('(max-width:860px)');
 const colocar=()=>{if(mq.matches){if(sub.parentElement===hd)$('#ls').before(sub)}else if(sub.parentElement!==hd)hd.append(sub)};
 colocar();mq.addEventListener?.('change',colocar)})();// al cambiar de pestaña, arriba de golpe (spec 0008)
document.querySelectorAll('#rng button').forEach(b=>b.onclick=()=>{st.range=+b.dataset.r;document.querySelectorAll('#rng button').forEach(x=>x.classList.toggle('on',x===b));st.type='all';renderChips();setTab()});
/* tema claro / oscuro / automático (preferencia local del navegador). Spec 0087 (FR-010): un menú con las tres opciones
   con nombre; el botón anuncia la activa («Tema: claro») y el menú la marca (aria-checked) */
(()=>{const r=document.documentElement,b=$('#theme'),seq=['','light','dark'],sv=d=>`<svg viewBox="0 0 24 24" aria-hidden="true">${d}</svg>`,
 lab={'':sv('<circle cx="12" cy="12" r="8"/><path d="M12 4a8 8 0 0 1 0 16z" fill="currentColor"/>'),'light':sv('<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>'),'dark':sv('<path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/>')};// iconos del tema (spec 0030)
 let t='';try{t=localStorage.getItem('theme')||''}catch(e){}
 const nom={'':'automático',light:'claro',dark:'oscuro'},M=$('#temas'),op=[...M.querySelectorAll('button')];
 op.forEach(o=>o.insertAdjacentHTML('afterbegin',lab[o.dataset.v]));
 const ap=()=>{if(t)r.dataset.theme=t;else delete r.dataset.theme;b.innerHTML=lab[t];b.title=b.ariaLabel='Tema: '+nom[t];op.forEach(o=>o.setAttribute('aria-checked',o.dataset.v===t))};ap();
 const abre=v=>{M.hidden=!v;b.setAttribute('aria-expanded',v);if(v)(op.find(o=>o.dataset.v===t)||op[0]).focus()};
 window.temaMenu=abre;
 b.onclick=e=>{e.stopPropagation();abre(M.hidden)};
 op.forEach(o=>o.onclick=()=>{t=o.dataset.v;try{localStorage.setItem('theme',t)}catch(e){}ap();abre(false);b.focus();setTab()});
 M.addEventListener('keydown',e=>{const i=op.indexOf(document.activeElement);if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();op[(i+(e.key==='ArrowDown'?1:2))%3].focus()}else if(e.key==='Escape'){abre(false);b.focus()}else if(e.key==='Tab')abre(false)});
 document.addEventListener('click',e=>{if(!M.hidden&&!M.contains(e.target))abre(false)})})();
// Spec 0087 (FR-013): los emojis de los datos se pintan como iconos SVG; las notas del usuario y los campos de texto no se tocan
function conIconos(raiz){const w=document.createTreeWalker(raiz,NodeFilter.SHOW_TEXT,{acceptNode:n=>{
  return EMOJI_HAY.test(n.nodeValue)&&!n.parentElement?.closest('textarea,input,select,option,svg,script,style,title,.nt')?1:3}});
 const L=[];while(w.nextNode())L.push(w.currentNode);
 L.forEach(n=>{const f=document.createDocumentFragment(),t=n.nodeValue,M=[...t.matchAll(new RegExp(EMOJI_RE.source,'gu'))];let u=0;if(!M.length)return;
  for(const m of M){if(m.index>u)f.append(t.slice(u,m.index));const tp=document.createElement('template');tp.innerHTML=icono(EMOJI_ICONO[m[1]]);f.append(tp.content);u=m.index+m[0].length}
  if(u<t.length)f.append(t.slice(u));n.replaceWith(f)})}
// Spec 0087 (FR-017): tablas sin scroll interior. Cada celda lleva el nombre de su columna, para que en el móvil
// la fila se lea como tarjeta (ui/mobile.css); con más de 8 filas se ven 7 y un botón «Ver las N filas»
function tablas(raiz){(raiz.matches('table')?[raiz]:[...raiz.querySelectorAll('table')]).forEach(tb=>{if(tb.dataset.tm)return;tb.dataset.tm=1;
 const H=[...tb.querySelectorAll('thead th')].map(x=>x.textContent.trim());if(!H.length)return;tb.classList.add('tm');
 const F=tb.querySelectorAll('tbody tr');F.forEach(tr=>[...tr.children].forEach((td,i)=>{if(H[i])td.dataset.l=H[i]}));
 if(F.length>8){tb.classList.add('larga');const b=document.createElement('button'),n=F.length;b.type='button';b.className='btn sec vermas';b.textContent=`Ver las ${n} filas`;
  b.onclick=()=>{b.textContent=tb.classList.toggle('todas')?'Ver menos':`Ver las ${n} filas`};(tb.closest('.tw')||tb).after(b)}})}
// Spec 0087 (FR-016): las secciones de consulta salen plegadas; se abren al pulsar el título y siguen abiertas al volver
const PLEGABLES=/^(Ejemplo ·|Reglas|Calorías por tipo de día|Gasto y pérdida prevista|Mejores marcas|Pasos y calorías · 30|Ritmo en umbral|FC en umbral|Potencia en umbral|Claves del plan|Ritmos de referencia|Cumplimiento del plan|Predicción de carrera · Garmin)/,abiertas=new Set();
function plegables(raiz){[raiz,...raiz.querySelectorAll('.card')].filter(c=>c.matches('.card')).forEach(c=>{const h=c.querySelector(':scope>h2');if(!h||c.dataset.plg)return;
 const t=h.textContent.trim();if(!PLEGABLES.test(t))return;c.dataset.plg=1;c.classList.add('plg');
 const k=t.slice(0,24),ab=()=>{const o=abiertas.has(k);c.classList.toggle('abierta',o);h.setAttribute('aria-expanded',o)};
 h.tabIndex=0;h.setAttribute('role','button');ab();
 const tg=e=>{if(e.target.closest('button,a,input,select'))return;abiertas.has(k)?abiertas.delete(k):abiertas.add(k);ab()};
 h.onclick=tg;h.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();tg(e)}}})}
new MutationObserver(ms=>ms.forEach(m=>m.addedNodes.forEach(x=>{if(x.nodeType===1){conIconos(x);tablas(x);plegables(x)}else if(x.nodeType===3&&x.parentElement)conIconos(x.parentElement)}))).observe(document.body,{childList:true,subtree:true});
conIconos(document.body);tablas(document.body);plegables(document.body);
renderChips();setTab();
// Servido por notas_local.py (spec 0049): enlace para volver a leer Supabase
if(location.protocol.startsWith('http'))$('#recarga').hidden=false;
// Sincronizar con Garmin desde la página (spec 0058): botón flotante azul, abajo a la derecha, en todas las pestañas.
// Solo con notas_local.py (http con puerto); la APK de Cordova se sirve como https://localhost y no puede sincronizar
(()=>{const b=$('#sincro'),msg=$('#sincmsg'),CLAVE='sincro-resumen';
 if(!(location.protocol==='http:'&&location.port))return;
 b.hidden=false;document.body.classList.add('con-sincro');
 // Contradicciones del plan (spec 0063): solo en el dashboard del ordenador
 const errores=coherencia(iso(new Date()));
 if(errores.length){const a=document.createElement('details');a.id='coherencia';
  const t=document.createElement('summary');t.textContent=`⚠️ El plan tiene ${errores.length} ${errores.length>1?'contradicciones':'contradicción'}`;
  const ul=document.createElement('ul');errores.forEach(x=>{const li=document.createElement('li');li.textContent=x;ul.append(li)});
  a.append(t,ul);document.querySelector('header').after(a)}
 let quitar;const aviso=(texto,segundos)=>{clearTimeout(quitar);msg.textContent=texto;if(segundos)quitar=setTimeout(()=>msg.textContent='',segundos*1000)};
 msg.onclick=()=>aviso('');
 try{const r=sessionStorage.getItem(CLAVE);if(r){aviso(r,12);sessionStorage.removeItem(CLAVE)}}catch(e){}
 b.onclick=async()=>{b.disabled=true;b.setAttribute('aria-label','Sincronizando…');b.title='Sincronizando…';
  aviso('Sincronizando con Garmin… Puede tardar un minuto.');
  let texto;
  try{const r=await fetch('api/sincronizar',{method:'POST',headers:{'X-Notas':'1'}});
   const d=(r.headers.get('content-type')||'').includes('application/json')?await r.json():{};
   if(r.ok){texto='Sincronizado'+String(d.resumen||'').replace(/^Sync OK/,'');
    try{sessionStorage.setItem(CLAVE,texto)}catch(e){}
    location.href=location.pathname+'?fresco=1';return}
   texto=d.error||'No se ha podido sincronizar.'}
  catch(e){texto='No responde el programa del dashboard. Vuelve a abrirlo con «Abrir dashboard.bat».'}
  aviso(texto);b.disabled=false;b.setAttribute('aria-label','Sincronizar con Garmin');b.title='Sincronizar con Garmin'}})();
</script></body></html>"""


def js(o, **kw):
    return json.dumps(o, separators=(",", ":"), **kw).replace("</", "<\\/")


def pagina(datos):
    """El HTML completo del dashboard con estos datos (los de construir())."""
    html = TEMPLATE.replace("__CLARO__", TOKENS_CLARO).replace("__OSCURO__", TOKENS_OSCURO).replace("__BUILT__", datos["leido"]).replace("__NACT__", str(len(datos["D"]))) \
        .replace("__DATA__", js(datos["D"], ensure_ascii=False)).replace("__DET__", js(datos["X"])).replace("__PLAN__", js(datos["PL"], ensure_ascii=False))
    # Diseño móvil (el mismo en la web y en la APK): ui/mobile.css y ui/mobile.js se incrustan en el HTML
    # Lógica del plan (spec 0033): ui/plan.js, la misma que usa la app nativa
    # Salud de Hoy (spec 0034): ui/salud.js, el mismo cálculo que recibe la app nativa
    # Secciones del dashboard que comparten cálculo con la app nativa (spec 0034): tipos, Actividad, Forma y Resumen
    html = html.replace("/*__FORMATO_JS__*/", (UI / "formato.js").read_text(encoding="utf-8").rstrip("\n"), 1)
    html = html.replace("/*__AGENDA_JS__*/", (UI / "agenda.js").read_text(encoding="utf-8").rstrip("\n"), 1)
    html = html.replace("/*__NUTRICION_JS__*/", (UI / "nutricion.js").read_text(encoding="utf-8").rstrip("\n"), 1)
    html = html.replace("/*__NOTAS_JS__*/", (UI / "notas.js").read_text(encoding="utf-8").rstrip("\n"), 1)  # spec 0042
    html = html.replace("/*__ARTICULOS_JS__*/", (UI / "articulos.js").read_text(encoding="utf-8").rstrip("\n"), 1)  # spec 0065
    html = html.replace("/*__COMIDAS_JS__*/", (UI / "comidas.js").read_text(encoding="utf-8").rstrip("\n"), 1)  # spec 0064
    html = html.replace("/*__TIPOS_JS__*/", (UI / "tipos.js").read_text(encoding="utf-8").rstrip("\n"), 1)
    html = html.replace("/*__ICONOS_JS__*/", (UI / "iconos.js").read_text(encoding="utf-8").rstrip("\n"), 1)  # spec 0087
    html = html.replace("/*__ACTIVIDAD_JS__*/", (UI / "actividad.js").read_text(encoding="utf-8").rstrip("\n"), 1)
    html = html.replace("/*__COMPARAR_JS__*/", (UI / "comparar.js").read_text(encoding="utf-8").rstrip("\n"), 1)  # spec 0081
    html = html.replace("/*__FORMA_JS__*/", (UI / "forma.js").read_text(encoding="utf-8").rstrip("\n"), 1)
    html = html.replace("/*__RESUMEN_JS__*/", (UI / "resumen.js").read_text(encoding="utf-8").rstrip("\n"), 1)
    html = html.replace("/*__SALUD_JS__*/", (UI / "salud.js").read_text(encoding="utf-8").rstrip("\n"), 1)
    html = html.replace("/*__PESO_JS__*/", (UI / "peso.js").read_text(encoding="utf-8").rstrip("\n"), 1)  # spec 0060
    html = html.replace("/*__PLAN_JS__*/", (UI / "plan.js").read_text(encoding="utf-8").rstrip("\n"), 1)
    _css = (UI / "mobile.css").read_text(encoding="utf-8")
    _js = (UI / "mobile.js").read_text(encoding="utf-8")
    assert html.count("</style></head>") == 1 and html.endswith("</script></body></html>")
    html = html.replace("</style></head>", _css + "</style></head>", 1)
    html = html[: -len("</body></html>")] + "<script>" + _js + "</script></body></html>"
    return html


# ----------------------------------------------------------------------------- app del reloj (spec 0059)

RELOJ = ROOT / "connectiq" / "resources" / "jsonData"
RELOJ_SEMANAS = 5          # semana actual y 4 más: una fichero por semana para no pasar de la memoria del reloj
_COLOR_ESTADO = {"ok": 0x16A34A, "warn": 0xEAB308, "bad": 0xDC2626, "neutral": 0x94A3B8}


def _texto_reloj(s):
    """Texto para las fuentes del reloj: sin emojis ni signos que no tienen (–, −, comillas tipográficas)."""
    s = str(s or "").replace("–", "-").replace("—", "-").replace("−", "-").replace("“", "\"").replace("”", "\"")
    s = s.replace("‘", "'").replace("’", "'").replace("…", "...").replace("·", "-")
    s = "".join(c for c in s if ord(c) <= 0x24F)
    return " ".join(s.split())


def _num_reloj(v, d=1):
    """Número con coma, como fN() del dashboard; enteros sin decimales."""
    if v is None:
        return "-"
    v = float(v)
    return str(round(v)) if d == 0 or v == int(v) else f"{v:.{d}f}".replace(".", ",")


def _color_reloj(c):
    c = str(c or "")
    if c.startswith("#") and len(c) == 7:
        return int(c[1:], 16)
    return next((v for k, v in _COLOR_ESTADO.items() if k in c), _COLOR_ESTADO["neutral"])


def _tiempo_reloj(seg):
    seg = int(seg or 0)
    h, m, s = seg // 3600, seg // 60 % 60, seg % 60
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def datos_reloj(datos, carpeta=RELOJ):
    """Escribe los datos de la app del reloj a partir de datos.json de la app nativa (misma lógica que el dashboard).

    hoy.json para la vista rápida, sem0…sem4.json con los días y sus pasos, y reloj.json con el Resumen, la semana,
    las carreras y la forma. Sin peso ni actividades. Devuelve el número de días exportados."""
    from datetime import date, timedelta
    hoy = date.fromisoformat(datos["hoy"])
    lunes = hoy - timedelta(days=hoy.weekday())
    carpeta.mkdir(parents=True, exist_ok=True)
    por_fecha = {a["fecha"]: a for a in datos.get("agenda", [])}
    rapida, n = [], 0
    for s in range(RELOJ_SEMANAS):
        dias = []
        for i in range(7):
            f = (lunes + timedelta(days=7 * s + i)).isoformat()
            a = por_fecha.get(f)
            if not a:
                continue
            km = _num_reloj(a.get("km") or 0)
            dia = {"f": f, "t": a.get("tipo", ""), "ti": _texto_reloj(a.get("titulo")), "km": km,
                   "w": a.get("semana") or 0, "fa": _texto_reloj(a.get("fase")), "h": bool(a.get("hecho")),
                   "c": _color_reloj(a.get("color")),
                   "p": [[_texto_reloj(p["titulo"]), _texto_reloj(p["texto"])] for p in a.get("pasos", [])]}
            dias.append(dia)
            rapida.append([f, dia["ti"], km, dia["c"], dia["h"]])
            n += 1
        _escribir_reloj(carpeta / f"sem{s}.json", {"lunes": (lunes + timedelta(days=7 * s)).isoformat(), "dias": dias})
    _escribir_reloj(carpeta / "hoy.json", {"l": lunes.isoformat(), "d": rapida})

    pp = datos.get("planPestana") or {}
    r = datos.get("resumen")
    puntos = lambda L: [[_texto_reloj(x.get("titulo")), _texto_reloj(x.get("texto"))] for x in L or []]
    res = {"f": r.get("fecha", ""), "ti": _texto_reloj(r.get("titulo")), "c": _color_reloj(r.get("color")),
           "fr": [_texto_reloj(x) for x in r.get("frases", [])],
           "kpi": [[_texto_reloj(k.get("valor")), _texto_reloj(k.get("texto"))] for k in r.get("kpi", [])],
           "pr": puntos(r.get("prioridades")), "vi": puntos(r.get("vigilar"))} if r else None
    sem = next((c for c in pp.get("cumplimiento", []) if c.get("lunes") == lunes.isoformat()), None)
    sa = pp.get("semanaActual") or {}
    semana = {"n": sa.get("n") or (sem or {}).get("n") or 0, "fa": _texto_reloj(sa.get("fase") or (sem or {}).get("fase")),
              "ak": _num_reloj((sem or {}).get("ak") or 0), "pk": _num_reloj((sem or {}).get("pk") or sa.get("km") or 0, 0),
              "pct": (sem or {}).get("pct") or 0}
    carreras = [{"f": c["fecha"], "n": _texto_reloj(c["nombre"]), "d": _texto_reloj(c.get("distancia")),
                 "pv": bool(c.get("provisional"))} for c in pp.get("proximas", [])]
    sal = datos.get("salud") or {}
    rec, pas = sal.get("recuperacion") or {}, sal.get("pasos") or {}
    fo = datos.get("forma") or {}
    vo2, pred = fo.get("vo2") or {}, fo.get("pred") or {}
    forma = {
        "rec": {"ti": _texto_reloj(rec.get("titulo")), "tx": _texto_reloj(rec.get("texto")),
                "c": _color_reloj(rec.get("estado"))} if rec else None,
        "pasos": {"p": pas.get("pasos") or 0, "o": pas.get("objetivo") or 0, "pct": pas.get("pct") or 0,
                  "f": pas.get("fecha", "")} if pas else None,
        "sueno": [[x["fecha"], _num_reloj(x.get("sueno_h")), x.get("sueno_pts") or 0]
                  for x in (fo.get("salud30") or [])[-7:] if x.get("sueno_h") is not None],
        "vo2": _num_reloj(vo2.get("valor"), 0) if vo2.get("valor") else None,
        "pred": [[_texto_reloj(x["nombre"]), _tiempo_reloj(x.get("t"))] for x in pred.get("filas", []) if x.get("t")],
    }
    gen = datos.get("generado", "")
    _escribir_reloj(carpeta / "reloj.json", {"v": 1, "gen": f"{gen[8:10]}/{gen[5:7]} {gen[11:16]}",
                                             "l": lunes.isoformat(), "res": res,
                                             "sem": semana, "car": carreras, "forma": forma})
    return n


def _sin_nulos(o):
    """Quita las claves con None: la app comprueba si una clave está en lugar de tratar nulos."""
    if isinstance(o, dict):
        return {k: _sin_nulos(v) for k, v in o.items() if v is not None}
    if isinstance(o, list):
        return [_sin_nulos(v) for v in o]
    return o


def _escribir_reloj(ruta, obj):
    from comprobar import RELOJ_MAX_BYTES  # mismo límite que vigila comprobar.py connectiq
    t = json.dumps(_sin_nulos(obj), ensure_ascii=False, separators=(",", ":"))
    ruta.write_text(t, encoding="utf-8")
    if len(t.encode("utf-8")) > RELOJ_MAX_BYTES:
        print(f"Aviso: {ruta.name} ocupa {len(t.encode('utf-8'))} bytes; puede no caber en la memoria del reloj")


def main():
    from datetime import datetime
    try:
        datos = construir()
    except ErrorDatos as e:
        sys.exit(str(e))
    rows, DET, PLAN = datos["D"], datos["X"], datos["PL"]
    html = pagina(datos)
    (ROOT / "dashboard.html").write_text(html, encoding="utf-8")
    print("dashboard.html generado:", len(rows), "actividades,", round(len(html) / 1024), "KB")
    # APK (spec 0032): el www de la app es este mismo HTML más cordova.js, así la web y la APK nunca se separan
    from comprobar import html_apk as _html_apk
    if (ROOT / "apk" / "config.xml").exists():
        (ROOT / "apk" / "www").mkdir(exist_ok=True)
        (ROOT / "apk" / "www" / "index.html").write_text(_html_apk(html), encoding="utf-8")
        print("apk/www/index.html actualizado (mismo dashboard + cordova.js)")
    # App nativa (spec 0033): los mismos datos y la misma lógica del plan (ui/plan.js), exportados con Node a datos.json
    if (ROOT / "android" / "app").exists():
        import shutil as _sh, subprocess as _sp, tempfile as _tf
        _node = _sh.which("node")
        if not _node:
            print("Aviso: sin Node no se exportan los datos de la app nativa (android/)")
        else:
            with _tf.TemporaryDirectory() as _d:
                _ent = Path(_d) / "entrada.json"
                _ent.write_text(json.dumps({"PL": PLAN, "D": rows, "X": DET, "generado": datetime.now().strftime("%Y-%m-%dT%H:%M"),
                                            "hoy": datetime.now().strftime("%Y-%m-%d")}, ensure_ascii=False), encoding="utf-8")
                _r = _sp.run([_node, str(UI / "exportar_app.js"), str(_ent),
                              str(ROOT / "android" / "app" / "src" / "main" / "assets" / "datos.json")],
                             capture_output=True, text=True, encoding="utf-8", errors="replace")
            print(_r.stdout.strip() or "Aviso: la exportación de la app nativa no ha dicho nada")
            if _r.returncode:
                print("Aviso: no se han exportado los datos de la app nativa:", _r.stderr.strip()[-300:])
            # App del reloj (spec 0059): un recorte de esos mismos datos, dentro de connectiq/ y fuera de git
            elif (ROOT / "connectiq" / "manifest.xml").exists():
                _app = json.loads((ROOT / "android" / "app" / "src" / "main" / "assets" / "datos.json").read_text(encoding="utf-8"))
                print("connectiq/resources/jsonData/ actualizado:", datos_reloj(_app), "días del plan para el reloj")

    # Comprobación automática del HTML generado (spec 0005) y, si pasa, en un navegador sin ventana (spec 0016):
    # si algo falla, sale con error para que «Actualizar dashboard.bat» se pare y lo enseñe.
    from comprobar import dashboard as _comprobar, navegador as _comprobar_navegador, servidor as _comprobar_servidor
    # Coherencia entre pestañas (spec 0063): se enseña, pero no impide tener el dashboard
    from comprobar import coherencia as _coherencia
    _coherencia(datos=PLAN)
    _codigo = _comprobar(ROOT / "dashboard.html")
    _codigo = _codigo or _comprobar_navegador(ROOT / "dashboard.html")
    # Defensas de api/sincronizar del programa local (spec 0058), con una sincronización falsa: no llama a Garmin
    sys.exit(_codigo or _comprobar_servidor())


if __name__ == "__main__":
    main()
