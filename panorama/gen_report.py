#!/usr/bin/env python3
"""Uso: python3 gen_report.py hoja.csv template.html seed_families.json salida.html [--html]
--html: deja la pagina completa (doctype/head/body) para el sitio web; sin el flag sale en forma Artifact.
Regenera el Panorama de Produccion a partir del CSV de la hoja FORMACERO PRODUCCION."""
import csv, json, re, sys, collections, datetime as dt
csv_p, tpl_p, fam_p, out_p = sys.argv[1:5]
rows = list(csv.reader(open(csv_p, encoding='utf-8', errors='replace').read().replace('�', 'Ñ').splitlines(True)))
hdr = next(i for i, r in enumerate(rows) if r and r[0].strip() == '# Orden')
ti = next((i for i, h in enumerate(rows[hdr]) if h.strip().lower() == 'turno'), None)  # columna opcional DIA/NOCHE
rows = rows[hdr+1:]
num = lambda x: float(x.replace('.', '').replace(',', '.') or 0)
fam = json.load(open(fam_p, encoding='utf-8'))
agg = collections.defaultdict(lambda: [0.0, 0.0]); prod_desc = {}; usu = collections.defaultdict(lambda: [0, 0.0])
res_desc = {}; dates = []; omit = 0; total = 0
for r in rows:
    if len(r) < 10 or not r[0].strip().isdigit(): omit += 1; continue
    try: d = dt.datetime.strptime(r[2], '%d/%m/%Y').date()
    except ValueError: omit += 1; continue
    total += 1; dates.append(d); p = r[3]; desc = r[4]
    c = 'C' if p == 'CHATARRA' else 'P' if desc.endswith('PRIMERA') else 'S' if desc.endswith('SEGUNDA') else 'O'
    k = num(r[8]) * num(r[9]); u = num(r[9])
    t = r[ti].strip().upper()[:1] if ti is not None and len(r) > ti else ''  # DIA→D, NOCHE→N
    a = agg[(d.isoformat(), r[6], p, c, t)]; a[0] += k; a[1] += u
    prod_desc[p] = desc; res_desc[r[6]] = r[7]
    usu[r[1]][0] += 1; usu[r[1]][1] += k
    if p not in fam: fam[p] = re.split(r' ESP ', desc)[0]
# Meta automática por línea (u/día): promedio por día activo (lun-vie, con unidades>0) de los 3 mejores meses del año
# (mes válido = al menos 5 días activos; ranking por promedio mensual por día activo)
_day = collections.defaultdict(float)
for (f, r, p, c, t), v in agg.items():
    if c in ('P', 'S'): _day[(r, f)] += v[1]
_m = collections.defaultdict(lambda: collections.defaultdict(list))
for (r, f), u in _day.items():
    if u > 0 and dt.date.fromisoformat(f).weekday() < 5: _m[r][f[:7]].append(u)
meta_auto = {}
for r, months in _m.items():
    ok = [(sum(v) / len(v), m) for m, v in months.items() if len(v) >= 5]
    best = sorted(ok, reverse=True)[:3]
    if best:
        days = [u for _, m in best for u in months[m]]
        meta_auto[r] = round(sum(days) / len(days))
records = [dict(f=f, r=r, p=p, c=c, **({'t': t} if t else {}), k=round(v[0], 2), u=round(v[1], 2)) for (f, r, p, c, t), v in sorted(agg.items())]
data = dict(generado=dt.date.today().isoformat(), fuente='Google Sheets: FORMACERO PRODUCCION', total_filas=total,
            total_filas_omitidas=omit, fecha_min=min(dates).isoformat(), fecha_max=max(dates).isoformat(),
            recurso_desc=res_desc, prod_desc=prod_desc, prod_family={p: fam[p] for p in prod_desc},
            meta_auto=meta_auto, usuarios={u: dict(ordenes=v[0], kg=round(v[1], 2)) for u, v in usu.items()}, records=records)
if total == 0: sys.exit('ERROR: 0 filas')
js = json.dumps(data, ensure_ascii=False).replace('</', '<\\/')
t = open(tpl_p, encoding='utf-8').read().replace('__PROD_DATA__', js)
if '--html' not in sys.argv:
    # forma Artifact: sin doctype/html/head/body externos
    t = re.sub(r'^\s*<!DOCTYPE html>\s*<html[^>]*>\s*<head>', '', t, count=1)
    t = t.replace('</head>', '', 1); t = t.replace('<body>', '', 1)
    t = re.sub(r'</body>\s*</html>\s*$', '', t)
open(out_p, 'w', encoding='utf-8').write(t)
kg = sum(x['k'] for x in records if x['c'] in 'PS')
print(json.dumps(dict(total_filas=total, omitidas=omit, fecha_min=data['fecha_min'], fecha_max=data['fecha_max'], records=len(records), recursos=len(res_desc), productos=len(prod_desc), kg_PS=round(kg, 1))))
