#!/usr/bin/env python3
"""Genera las hojas imprimibles (A4, una por día) y la vista de pájaro a partir de tareas.json.

Uso:  python3 plan/imprimibles/build.py
Salida: plan/imprimibles/hojas.html  (imprimir en A4, márgenes "ninguno")
        plan/imprimibles/resumen.html (vista de pájaro para compartir)
"""
import json, html, pathlib

AQUI = pathlib.Path(__file__).parent
D = json.loads((AQUI / "tareas.json").read_text())
e = html.escape

TAG = {"cocina": ("Cocinar", "#ff8c1a"), "congela": ("Congelar", "#3a7bd5"), "nevera": ("Nevera", "#2aa6b8"),
       "compra": ("Compra", "#4b2f9a"), "monta": ("Montar", "#d0367a"), "otro": ("Otro", "#6a6a70")}
FASE = {"congelador": ("Fase congelador", "#3a7bd5"), "fresco": ("Fase fresco", "#2f9a4a"),
        "fuera": ("Fuera", "#9a9aa2"), "dia": ("Día D", "#e0262b")}

FONTS = '<link href="https://fonts.googleapis.com/css2?family=Press+Start+2P&family=Atkinson+Hyperlegible:wght@400;700&display=swap" rel="stylesheet">'

# ---------------------------------------------------------------- hojas A4
def fila(h, t, tag):
    nom, col = TAG.get(tag, TAG["otro"])
    return (f'<tr><td class="ck"><span></span></td><td class="hr">{e(h)}</td><td class="tx">{e(t)}</td>'
            f'<td class="tg"><b style="--c:{col}">{nom}</b></td></tr>')

def cabecera(dia, franja, sub, num, total, rojo=False):
    return (f'<header class="{"rojo" if rojo else ""}"><div><p class="mini">TODOVIEJA 2026 · HOJA {num}/{total}</p>'
            f'<h1>{e(dia)}</h1><p class="fr">{e(franja)}</p></div><p class="sub">{e(sub)}</p></header>')

def pie(extra=""):
    return (f'<footer><p class="nt">Notas</p><div class="lin"></div><div class="lin"></div><div class="lin"></div>'
            f'<p class="hr-o">Horas orientativas · {extra}marca cada casilla con el boli al terminar</p></footer>')

def hoja_dia(d, num, total):
    filas = "".join(f'<tr class="bl"><th colspan="4">{e(b["nombre"])}</th></tr>' + "".join(fila(*t) for t in b["tareas"])
                    for b in d["bloques"])
    n = sum(len(b["tareas"]) for b in d["bloques"])
    denso = " denso" if n > 14 else ""
    return (f'<section class="a4{denso}">{cabecera(d["dia"], d["franja"], d["resumen"], num, total, d["id"]=="30")}'
            f'<p class="cnt">{n} tareas</p><table class="t">{filas}</table>{pie()}</section>')

def fila31(h, yo, ay):
    c = lambda x: (f'<td class="c2"><span class="bx"></span>{e(x)}</td>' if x else '<td class="c2 vac"></td>')
    return f'<tr><td class="hr">{e(h)}</td>{c(yo)}{c(ay)}</tr>'

def tabla31(titulo, filas):
    return (f'<h2>{e(titulo)}</h2><table class="t31"><thead><tr><th></th><th>Yo</th><th>Ayudantes</th></tr></thead>'
            f'<tbody>{"".join(fila31(*f) for f in filas)}</tbody></table>')

def hojas31(num, total):
    x = D["dia31"]
    hora = ('<div class="hito"><span><b>14:00</b> llegan</span><span><b>15:00</b> niños comen</span>'
            '<span><b>17:30</b> bizcocho</span><span><b>22:00</b> cena</span><span><b>23:15</b> tarta Toti</span><span><b>00:00</b> uvas</span></div>')
    reglas = "".join(f"<li>{e(r)}</li>" for r in x["reglas"])
    pags = [
        ("Mañana · de 9:00 a 13:50", "Respira: todo lo demás ya está hecho", tabla31("Mañana", x["manana"]), pie()),
        ("Comida · de 14:00 a 17:30", "De lo ligero a lo intenso", tabla31("Comida", x["comida"]), ""),
        ("Tarde, cena y recena · de 18:00 a 3:00", "Postres terminados a las 23:30",
         tabla31("Tarde", x["tarde"]) + tabla31("Cena", x["cena"]) + tabla31("Recena · 1 de enero", x["recena"]) + f'<div class="reglas"><h2>Reglas de cocina</h2><ul>{reglas}</ul></div>', ""),
    ]
    return "".join(f'<section class="a4 d31{" apretada" if i == 2 else ""}">{cabecera("Jue 31 · Día D", fr, sub, num + i, total, True)}{hora}{cuerpo}{pie_}</section>'
                   for i, (fr, sub, cuerpo, pie_) in enumerate(pags))

def portada(total):
    dias = [d for d in D["dias"]]
    filas = ""
    for d in dias:
        n = sum(len(b["tareas"]) for b in d["bloques"])
        fn, col = FASE[d["fase"]]
        barras = "".join(f'<i class="{"on" if i < d["carga"] else ""}"></i>' for i in range(5))
        filas += (f'<tr class="{d["fase"]}"><td class="ck"><span></span></td><td class="dd">{e(d["dia"])}</td>'
                  f'<td class="rs">{e(d["resumen"])}<small>{e(d["franja"])}</small></td>'
                  f'<td class="nn">{n or "—"}</td><td class="cg">{barras}</td></tr>')
    filas += ('<tr class="dia"><td class="ck"><span></span></td><td class="dd">Jue 31</td><td class="rs">Día D: cuajar, hornear, freír y montar<small>Comida desde las 14:00 · cena a las 22:00</small></td>'
              f'<td class="nn">{sum(len(x) for k,x in D["dia31"].items() if k!="reglas")}</td><td class="cg">' + '<i class="on"></i>' * 5 + '</td></tr>')
    return (f'<section class="a4">{cabecera("Vista de pájaro", "Del 17 al 31 de diciembre", "35 personas · 21 platos · 2 postres", 1, total)}'
            f'<table class="t port"><thead><tr><th></th><th>Día</th><th>Qué toca</th><th>Tareas</th><th>Carga</th></tr></thead><tbody>{filas}</tbody></table>'
            f'<div class="ley"><span><b style="--c:#3a7bd5"></b>17–23 · fase congelador: todo lo que congela</span>'
            f'<span><b style="--c:#9a9aa2"></b>20 y 24–27 · fuera</span><span><b style="--c:#2f9a4a"></b>27–30 · fase fresco: montajes y nevera</span>'
            f'<span><b style="--c:#e0262b"></b>31 · solo cuajar, hornear, freír y montar</span></div>{pie()}</section>')

CSS_HOJAS = """
@page{size:A4;margin:0}
*{box-sizing:border-box}
:root{--ink:#1b1b22;--paper:#fff;--orange:#ff8c1a;--yellow:#ffd84a;--red:#e0262b;--purple:#4b2f9a;--line:#c9c8bd}
html,body{margin:0;background:#d8d7cf}
body{font-family:"Atkinson Hyperlegible",Arial,sans-serif;color:var(--ink);-webkit-print-color-adjust:exact;print-color-adjust:exact}
.a4{width:210mm;height:297mm;margin:10mm auto;background:var(--paper);padding:11mm 12mm 10mm;position:relative;display:flex;flex-direction:column;overflow:hidden;page-break-after:always;box-shadow:0 2px 12px #0002}
header{display:flex;justify-content:space-between;align-items:flex-end;gap:8mm;background:var(--ink);color:#fff;padding:5mm 6mm;margin:0 0 4mm}
header.rojo{background:var(--red)}
header .mini{margin:0 0 2mm;font:7pt "Press Start 2P",monospace;color:var(--yellow)}
header.rojo .mini{color:#fff}
h1{margin:0;font:400 17pt/1.15 "Press Start 2P",monospace;white-space:nowrap}
.fr{margin:2mm 0 0;font-size:12pt}
.sub{margin:0;max-width:62mm;text-align:right;font-size:11pt;font-weight:700;line-height:1.25}
.cnt{margin:0 0 1mm;font-size:9pt;color:#55555e;text-align:right}
table{width:100%;border-collapse:collapse}
.t tr{border-bottom:.3mm solid var(--line)}
.t td{padding:2.3mm 1.5mm;vertical-align:top;font-size:12pt;line-height:1.25}
.t .bl th{text-align:left;padding:4mm 0 1.2mm;font:400 8pt "Press Start 2P",monospace;color:var(--purple);border-bottom:.6mm solid var(--ink)}
.ck{width:9mm}.ck span{display:block;width:6mm;height:6mm;border:.6mm solid var(--ink);margin-top:-.3mm}
.hr{width:15mm;font-weight:700;white-space:nowrap}
.tg{width:20mm;text-align:right}
.tg b{display:inline-block;font-size:7.5pt;padding:.6mm 1.6mm;border:.4mm solid var(--c);color:var(--c);border-radius:1mm;white-space:nowrap}
.denso .t td{padding:1.7mm 1.5mm;font-size:11pt}
.denso .t .bl th{padding-top:3mm}
footer{margin-top:auto;padding-top:4mm}
.nt{margin:0 0 1mm;font:400 7pt "Press Start 2P",monospace;color:#6a6a70}
.lin{border-bottom:.3mm solid var(--line);height:7mm}
.hr-o{margin:2.5mm 0 0;font-size:8pt;color:#6a6a70}
/* día 31 */
.hito{display:flex;justify-content:space-between;gap:2mm;margin:0 0 2mm;padding:2mm 3mm;border:.6mm solid var(--ink);font-size:9.5pt}
.hito b{font-size:11pt}
.d31 h2{margin:3mm 0 1mm;font:400 9pt "Press Start 2P",monospace;color:var(--red)}
.t31{table-layout:fixed}
.t31 thead th{text-align:left;font-size:9pt;text-transform:uppercase;letter-spacing:.06em;color:#55555e;padding:0 1.5mm 1mm;border-bottom:.6mm solid var(--ink)}
.t31 thead th:first-child{width:14mm}
.t31 tr{border-bottom:.3mm solid var(--line)}
.t31 td{padding:2.4mm 1.5mm;vertical-align:top;font-size:12pt;line-height:1.25}
.t31 td.hr{font-size:13pt}
.t31 td.c2{padding-left:8mm;position:relative}
.t31 td.c2{padding-left:9mm}.t31 td.c2 .bx{position:absolute;left:1.5mm;top:2.4mm;width:5.4mm;height:5.4mm;border:.6mm solid var(--ink)}
.t31 td.c2:nth-child(3){background:#fff6d6}
.t31 td.vac:nth-child(3){background:#fffbec}
.apretada .t31 td{padding:1.5mm 1.5mm;font-size:11pt}.apretada .t31 td.c2{padding-left:9mm}.apretada .t31 td.c2 .bx{top:1.6mm;width:4.8mm;height:4.8mm}.apretada h2{margin:2.2mm 0 .8mm}.apretada .reglas ul{font-size:9.5pt;line-height:1.3}
.reglas{margin-top:3mm;border:.6mm solid var(--red);padding:1mm 4mm 2mm}
.reglas ul{margin:0;padding-left:5mm;font-size:10.5pt;line-height:1.35}
/* portada */
.port thead th{text-align:left;font-size:8.5pt;text-transform:uppercase;letter-spacing:.05em;color:#55555e;padding:0 1.5mm 1.5mm;border-bottom:.6mm solid var(--ink)}
.port td{padding:1.4mm 1.5mm;vertical-align:middle;font-size:11pt;line-height:1.2}
.port .dd{width:22mm;font-weight:700;white-space:nowrap}
.port .rs small{display:block;font-size:9pt;color:#6a6a70}
.port .nn{width:14mm;text-align:center;font-weight:700}
.port .cg{width:24mm;white-space:nowrap}
.port .cg i{display:inline-block;width:3.4mm;height:3.4mm;border:.4mm solid var(--ink);margin-right:.6mm}
.port .cg i.on{background:var(--orange)}
.port tr.fuera{color:#8a8a92}
.port tr.fuera .ck span{border-color:#bbb}
.port tr.dia .cg i.on{background:var(--red)}
.port tr td:nth-child(2){border-left:1.6mm solid var(--f)}
.port tr.congelador{--f:#3a7bd5}.port tr.fresco{--f:#2f9a4a}.port tr.fuera{--f:#c9c8c0}.port tr.dia{--f:#e0262b}
.ley{display:grid;grid-template-columns:1fr 1fr;gap:2mm 6mm;margin-top:4mm;font-size:9.5pt}
.ley b{display:inline-block;width:3.5mm;height:3.5mm;background:var(--c);margin-right:2mm;vertical-align:-.4mm}
@media print{html,body{background:#fff}.a4{margin:0;box-shadow:none}}
"""

def hojas():
    trabajo = [d for d in D["dias"] if d["bloques"]]
    total = 1 + len(trabajo) + 3
    cuerpo = portada(total) + "".join(hoja_dia(d, i + 2, total) for i, d in enumerate(trabajo)) + hojas31(len(trabajo) + 2, total)
    return (f'<!doctype html><html lang="es"><head><meta charset="utf-8"><title>Hojas diarias Todovieja</title>{FONTS}'
            f'<style>{CSS_HOJAS}</style></head><body>{cuerpo}</body></html>')

(AQUI / "hojas.html").write_text(hojas())
print("hojas.html ok")

# ---------------------------------------------------------------- vista de pájaro (para compartir)
def resumen():
    dias = D["dias"]
    x = D["dia31"]
    n31 = sum(len(v) for k, v in x.items() if k != "reglas")
    ntot = sum(len(b["tareas"]) for d in dias for b in d["bloques"]) + n31
    ncocina = sum(1 for d in dias if d["bloques"]) + 1
    tarjetas = ""
    for d in dias:
        fn, col = FASE[d["fase"]]
        n = sum(len(b["tareas"]) for b in d["bloques"])
        vidas = "".join(f'<i class="{"on" if i < d["carga"] else ""}"></i>' for i in range(5))
        lista = "".join(f'<li><b>{e(t[0]) if t[0] not in ("", "—") else "·"}</b> {e(t[1])}</li>' for b in d["bloques"] for t in b["tareas"])
        tarjetas += (f'<article class="dia {d["fase"]}"><header><span class="fase">{fn}</span><h3>{e(d["dia"])}</h3>'
                     f'<p class="fr">{e(d["franja"])}</p><div class="carga" aria-label="carga {d["carga"]} de 5">{vidas}</div></header>'
                     f'<p class="rs">{e(d["resumen"])}</p>' + (f'<details><summary>{n} tareas</summary><ul>{lista}</ul></details>' if n else "") + '</article>')
    tarjetas += (f'<article class="dia dia-d"><header><span class="fase">Día D</span><h3>Jue 31</h3><p class="fr">Comida desde las 14:00 · cena a las 22:00</p>'
                 f'<div class="carga">{"<i class=on></i>" * 5}</div></header><p class="rs">Solo cuajar, hornear, freír y montar: {n31} tareas entre el anfitrión y 1–2 ayudantes</p></article>')
    linea = [("09:00", "Últimos cortes y la tortilla", 0), ("14:00", "Llegan: caldo, gildas, tortilla", 1), ("15:00", "Comen los niños", 1),
             ("15:50", "Nigiris, de golpe", 1), ("16:45", "Jefe final: canelón", 1), ("17:30", "Bizcocho de chocolate", 2),
             ("22:00", "Cena", 1), ("23:15", "Tarta de queso de Toti", 2), ("00:00", "Uvas", 3), ("02:00", "Recena: sándwich", 1)]
    hitos = "".join(f'<li class="k{k}"><b>{h}</b><span>{e(t)}</span></li>' for h, t, k in linea)
    return f'''<title>Plan de cocina Todovieja</title>
<meta name="claude:search" content="Vista de pájaro del plan de cocina de una comida y cena de Nochevieja para 35 personas, al estilo de un videojuego de 8 bits. Muestra cada día de preparación del 17 al 31 de diciembre como un nivel, con su carga de trabajo, un resumen y la lista de tareas desplegable, y la línea de tiempo del día 31.">
<meta name="claude:viewport-fit-sides" content="cover">
<link href="https://fonts.googleapis.com/css2?family=Press+Start+2P&family=Pixelify+Sans:wght@400;600&family=Atkinson+Hyperlegible:wght@400;700&display=swap" rel="stylesheet">
<style>
:root{{color-scheme:light;--ink:#1b1b22;--paper:#efeee6;--sky:#8ee6ee;--sky2:#c8f3f0;--orange:#ff8c1a;--yellow:#ffd84a;--red:#e0262b;--purple:#4b2f9a;--blue:#3a7bd5;--green:#2f9a4a;--grey:#9a9aa2}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:var(--sky);color:var(--ink);font:16px/1.5 "Atkinson Hyperlegible",system-ui,sans-serif;overflow-x:clip}}
.band{{padding-block:clamp(28px,4vw,56px);padding-left:max(5vw,16px,env(safe-area-inset-left,0px));padding-right:max(5vw,16px,env(safe-area-inset-right,0px))}}
.wrap{{max-width:1240px;margin:0 auto}}
.px{{background:var(--paper);box-shadow:0 -4px 0 0 var(--ink),0 4px 0 0 var(--ink),-4px 0 0 0 var(--ink),4px 0 0 0 var(--ink),8px 8px 0 0 #0003}}
.hero{{background:linear-gradient(var(--sky),var(--sky2));margin-top:calc(-1*env(safe-area-inset-top,0px));padding-top:calc(env(safe-area-inset-top,0px) + 3rem)}}
.pre{{margin:0;font:600 18px "Pixelify Sans",sans-serif;color:var(--purple)}}
h1{{margin:.3em 0 .4em;font:400 clamp(26px,5vw,52px)/1.15 "Press Start 2P",monospace;color:var(--orange);text-shadow:3px 3px 0 var(--ink),-2px -2px 0 var(--yellow)}}
.lead{{max-width:62ch;font-size:18px;margin:0}}
.stats{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:20px;margin-top:32px}}
.stats div{{padding:16px 18px}}
.stats b{{display:block;font:400 clamp(22px,3vw,32px) "Press Start 2P",monospace;color:var(--red)}}
.stats span{{font:600 17px "Pixelify Sans",sans-serif}}
h2{{margin:0 0 .3em;font:400 clamp(16px,2.2vw,22px)/1.4 "Press Start 2P",monospace}}
.sub{{margin:0 0 24px;max-width:65ch}}
.ley{{display:flex;flex-wrap:wrap;gap:8px 18px;margin:0 0 24px;font:600 16px "Pixelify Sans",sans-serif}}
.ley span::before{{content:"";display:inline-block;width:14px;height:14px;margin-right:8px;vertical-align:-1px;background:var(--c);box-shadow:0 0 0 2px var(--ink)}}
.mapa{{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:26px}}
.dia{{background:var(--paper);box-shadow:0 -4px 0 0 var(--ink),0 4px 0 0 var(--ink),-4px 0 0 0 var(--ink),4px 0 0 0 var(--ink),8px 8px 0 0 #0003;display:flex;flex-direction:column}}
.dia header{{background:var(--c);color:#fff;padding:12px 14px 10px;position:relative}}
.dia.congelador{{--c:var(--blue)}}.dia.fresco{{--c:var(--green)}}.dia.fuera{{--c:var(--grey)}}.dia-d{{--c:var(--red)}}
.fase{{font:600 14px "Pixelify Sans",sans-serif;opacity:.9}}
.dia h3{{margin:2px 0 4px;font:400 18px/1.3 "Press Start 2P",monospace}}
.dia .fr{{margin:0;font-size:14px}}
.carga{{position:absolute;right:12px;top:12px;display:flex;gap:3px}}
.carga i{{width:12px;height:12px;background:#ffffff40;box-shadow:0 0 0 2px var(--ink)}}
.carga i.on{{background:var(--yellow)}}
.rs{{margin:0;padding:12px 14px;font-weight:700}}
.fuera .rs{{color:#6a6a70;font-weight:400}}
details{{padding:0 14px 12px;margin-top:auto}}
summary{{cursor:pointer;font:600 16px "Pixelify Sans",sans-serif;color:var(--purple);padding:6px 0;min-height:44px;display:flex;align-items:center}}
summary:focus-visible{{outline:3px solid var(--orange)}}
details ul{{list-style:none;margin:0;padding:0;font-size:15px}}
details li{{padding:5px 0;border-top:2px dotted #c9c8bd}}
details li b{{display:inline-block;min-width:3.2em;color:var(--red)}}
.d31{{background:var(--ink);color:#fff}}
.d31 h2{{color:var(--yellow)}}
.linea{{list-style:none;margin:28px 0 0;padding:0;display:grid;grid-template-columns:repeat(10,minmax(0,1fr));position:relative}}
.linea::before{{content:"";position:absolute;left:0;right:0;top:9px;height:4px;background:repeating-linear-gradient(90deg,#fff 0 8px,transparent 8px 14px)}}
.linea li{{position:relative;padding-top:30px;padding-right:8px}}
.linea li::before{{content:"";position:absolute;top:0;left:0;width:22px;height:22px;background:var(--orange);box-shadow:0 0 0 3px #fff}}
.linea .k0::before{{background:var(--grey)}}.linea .k2::before{{background:var(--yellow)}}.linea .k3::before{{background:var(--red)}}
.linea b{{display:block;font:400 13px "Press Start 2P",monospace;color:var(--yellow)}}
.linea span{{display:block;margin-top:6px;font-size:15px}}
@media(max-width:760px){{.linea{{grid-template-columns:1fr;gap:14px}}.linea::before{{left:9px;right:auto;top:0;bottom:0;width:4px;height:auto;background:repeating-linear-gradient(180deg,#fff 0 8px,transparent 8px 14px)}}
 .linea li{{padding:0 0 0 40px}}.linea li::before{{top:2px}}.linea span{{margin-top:2px}}}}
footer{{font:600 16px "Pixelify Sans",sans-serif;text-align:center}}
@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<section class="band hero"><div class="wrap">
<p class="pre">Clara y Nico presentan · lo que no se ve</p>
<h1>TODOVIEJA 2026<br>El plan de cocina</h1>
<p class="lead">Para que el 31 sea solo cuajar, hornear, freír y montar, la cocina empieza dos semanas antes. Cada día es un nivel: primero se llena el congelador, luego Navidad fuera, y del 27 al 30 todo lo fresco.</p>
<div class="stats">
<div class="px"><b>35</b><span>personas, de pie</span></div>
<div class="px"><b>21</b><span>platos + 2 postres</span></div>
<div class="px"><b>{ncocina}</b><span>días de cocina</span></div>
<div class="px"><b>{ntot}</b><span>tareas en total</span></div>
<div class="px"><b>3</b><span>cajones de congelador</span></div>
</div></div></section>
<section class="band"><div class="wrap">
<h2>Mapa de niveles</h2>
<p class="sub">La carga de cada día va de 1 a 5 cuadros. Abre cualquier día para ver sus tareas con hora.</p>
<div class="ley"><span style="--c:var(--blue)">Fase congelador</span><span style="--c:var(--grey)">Fuera</span><span style="--c:var(--green)">Fase fresco</span><span style="--c:var(--red)">Día D</span></div>
<div class="mapa">{tarjetas}</div>
</div></section>
<section class="band d31"><div class="wrap">
<h2>El 31, de un vistazo</h2>
<p class="sub">Un anfitrión en la cocina y uno o dos ayudantes emplatando. Comida desde las 14:00 y cena a las 22:00.</p>
<ol class="linea">{hitos}</ol>
</div></section>
<section class="band"><footer class="wrap">Todovieja 2026 · horas orientativas, el plan se ajusta sobre la marcha</footer></section>
'''

(AQUI / "resumen.html").write_text(resumen())
print("resumen.html ok")
