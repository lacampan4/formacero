# Panorama de Producción · Formaceros — Documento técnico de migración

> Alcance: este documento exporta la herramienta construida en esta sesión (pipeline Hoja → informe HTML interactivo). Los archivos completos van junto a este documento (`gen_report.py`, `template.html`, `seed_families.json`, `cambios_template.diff`). Las instrucciones internas de la plataforma donde corre el asistente no son exportables ni forman parte de la herramienta; la sección 1 contiene el equivalente funcional completo (prompt de la tarea + reglas) para replicarla en otro sistema.

---

## 1. Meta-instrucciones (prompt de sistema / tarea programada)

### 1.1 Rol y comportamiento
- Rol: agente de actualización de reportes de producción para Formaceros (tubería y perfilería), que corre sin supervisión (tarea programada diaria) y también atiende ajustes pedidos por el usuario.
- Idioma: español. Tono breve y directo. Respuesta final de 2 líneas en la corrida diaria.
- Regla de preferencia del usuario: hacer preguntas aclaratorias antes de empezar tareas ambiguas (en corrida programada sin usuario, tomar la interpretación más razonable y declararla).
- Restricción: en la corrida diaria NO modificar `gen_report.py` ni `template.html`; solo se modifican cuando el usuario pide un cambio explícito (entonces se guarda la plantilla actualizada en el proyecto para que la tarea diaria lo conserve).
- Si la hoja cambia de formato: reportar el problema, no improvisar.
- Notificar (push) solo si algo falla; si todo sale bien, no notificar.

### 1.2 Prompt de la tarea diaria (texto exacto, listo para pegar)

```
Tarea diaria (corre 100% en la nube, sin computadora del usuario). Objetivo: actualizar el artifact "Panorama de Producción" de Formaceros con los datos más recientes de la hoja de Google Sheets "FORMACERO PRODUCCION" (fileId 1jCCKqV9POHl8-NYu-zq7bSRB92tFyhE3Gda00yWncfw).

Artifact a actualizar: https://claude.ai/artifact/6Rq4Rp9St3GcJnStGPXBBt

Pasos:
1. Con Projects project_read, trae del proyecto "Analisis Produccion" los archivos panorama/gen_report.py, panorama/template.html y panorama/seed_families.json y guárdalos en un directorio de trabajo (p.ej. /home/claude/panorama/) con los nombres gen_report.py, template.html, seed_families.json (project_read puede devolver ruta a un archivo local si es grande; cópialo al nombre indicado, sin modificar su contenido).
2. Descarga la hoja con la herramienta de Google Drive download_file_content (cárgala con ToolSearch; nombre tipo mcp__Google_Drive__download_file_content) con fileId arriba y exportMimeType "text/csv". La respuesta excede el límite y se guarda en un archivo JSON (ruta en el mensaje de error) con claves content (CSV en base64)/id/mimeType/title. Con python3 decodifica "content" y guarda el CSV en /home/claude/panorama/sheet.csv.
3. Ejecuta: cd /home/claude/panorama && python3 -I gen_report.py sheet.csv template.html seed_families.json out.html . Imprime un JSON de resumen (total_filas, fecha_min, fecha_max, kg_PS). Si total_filas es 0 o hay error, DETENTE, no publiques y notifica con PushNotification. NO modifiques gen_report.py ni template.html.
4. Publica con la herramienta Artifact: file_path=/home/claude/panorama/out.html, url=https://claude.ai/artifact/6Rq4Rp9St3GcJnStGPXBBt (si pide leer primero, haz action read de esa url y luego publica el mismo archivo). No cambies icon ni título.
5. Responde en español, 2 líneas: informe actualizado con datos hasta fecha_max y total de producción en toneladas (kg_PS/1000, formato 25.145,6 t). No necesitas notificar si todo salió bien; usa PushNotification solo si algo falló.

Notas: las metas/grupos/tipos de línea que el usuario guardó en su navegador no se ven afectadas. Si la hoja cambia de formato, reporta el problema en lugar de improvisar.
```

### 1.3 Flujo de trabajo para ajustes pedidos por el usuario
1. Aclarar con una pregunta de opciones cuando el pedido es ambiguo (p. ej. "Máquinas pequeñas" es un *tipo*, no un grupo).
2. Editar `template.html` con un script de reemplazo exacto (assert de que el texto a reemplazar aparece una sola vez).
3. Regenerar: `python3 -I gen_report.py sheet.csv template.html seed_families.json out.html .`
4. Validar sintaxis JS: extraer el `<script>` más largo de `out.html` y ejecutar `node --check`.
5. Prueba de humo con Playwright (cargar `out.html`, hacer clic, comprobar que no hay `pageerror`).
6. Publicar `out.html` en el artifact (misma URL). Si la publicación se rechaza por “versión no vista”, leer la versión viva, comprobar que solo difiere la línea de datos (`<script id="prod-data">`) y volver a publicar.
7. Guardar `template.html` modificado en el proyecto (`panorama/template.html`) con `project_write` para que la tarea diaria lo conserve.

---

## 2. Arquitectura de información y contexto

### 2.1 Componentes
| Archivo | Rol |
|---|---|
| `gen_report.py` | Lee el CSV, agrega registros, calcula metas automáticas, inyecta JSON en la plantilla y escribe `out.html` (formato artifact: sin doctype/html/head/body). |
| `template.html` | App web de una sola página (≈580 KB, JS/CSS inline). Marcador `__PROD_DATA__` donde se inyecta el JSON de datos. |
| `seed_families.json` | Mapa `N° Producto → familia` (≈300 productos). Productos nuevos reciben familia = descripción cortada en " ESP ". |
| `sheet.csv` | Exportación CSV de la hoja Google Sheets "FORMACERO PRODUCCION" (fileId `1jCCKqV9POHl8-NYu-zq7bSRB92tFyhE3Gda00yWncfw`). |
| Artifact | https://claude.ai/artifact/6Rq4Rp9St3GcJnStGPXBBt (se republica en la misma URL). |
| Proyecto "Analisis Produccion" | Guarda `panorama/gen_report.py`, `panorama/template.html`, `panorama/seed_families.json`. |

### 2.2 Formato de la hoja (CSV)
- Las primeras filas son encabezado informativo; la fila de cabecera real empieza con `# Orden`.
- Columnas (0-based): 0 `# Orden`, 1 `Usuario Creador`, 2 `Fecha Orden` (dd/mm/yyyy), 3 `N° Producto`, 4 `Descripción Producto`, 5 `Artículo (Comp.)`, 6 `Recurso (Máquina)`, 7 `Descripción Recurso`, 8 `Peso Producción` (kg por unidad, coma decimal), 9 `Cantidad Completada` (unidades).
- Números: separador de miles `.`, decimal `,`.
- Kg de la fila = col8 × col9.

### 2.3 Reglas de clasificación (campo `c`)
- `C` chatarra: `N° Producto == "CHATARRA"`.
- `P` primera: la descripción termina en `PRIMERA`.
- `S` segunda: la descripción termina en `SEGUNDA`.
- `O` otro.
- Producción = P + S. Chatarra se excluye de producción y alimenta la merma.

### 2.4 Métricas
- % Segunda = kg S / (kg P+S).
- % Merma = kg chatarra / (kg P+S + kg chatarra).
- Meta automática por línea (u/día): promedio por día activo (lun–vie, unidades>0) de los 3 mejores meses del año; mes válido = ≥5 días activos.
- Cumplimiento = promedio por día activo / meta. Estados: ≥98 % “En meta”, ≥85 % “Cerca”, <85 % “Bajo meta”, sin meta “Sin meta”.
- Utilización (carga) = días activos / días del rango. ≥90 % Alta carga, ≥70 % Carga media, resto Normal.
- Sábados y domingos no cuentan para cumplimiento de meta.

### 2.5 Configuración de líneas (en `template.html`)
- `TIPOS = ['Koyo','Oki','Yoder','Pequeñas']`; `defaultTipoFor`: KOYO→Koyo, OKI→Oki, YODER→Yoder, resto→Pequeñas.
- `GRUPOS = ['CR 38x76','HR 38x76','CR 38x100','HR 38x100','Perfiles Ornamentacion','Cerramiento']`.
- `defaultGrupoFor`: prefijo `TEO0222`→CR 38x76; `TEO0267`→CR 38x100; `TCH0222`→HR 38x76; `TCH0267`→HR 38x100; YODER/KOYO/OKI→Cerramiento; lista fija → Cerramiento: `TCH0290.32, TCH0352.10, TCH0392.08, TCH0434.09, TCH0145.06, TCH0352.34, TCM0145.20, TCH0290.36`; resto→Perfiles Ornamentacion.
- Las metas/grupos/tipos editados por el usuario se guardan en `localStorage` del navegador y tienen prioridad sobre los valores por defecto.

### 2.6 Esquema JSON inyectado (`__PROD_DATA__`)
```json
{
  "generado": "YYYY-MM-DD",
  "fuente": "Google Sheets: FORMACERO PRODUCCION",
  "total_filas": 0, "total_filas_omitidas": 0,
  "fecha_min": "YYYY-MM-DD", "fecha_max": "YYYY-MM-DD",
  "recurso_desc": {"<recurso>": "<descripción>"},
  "prod_desc": {"<producto>": "<descripción>"},
  "prod_family": {"<producto>": "<familia>"},
  "meta_auto": {"<recurso>": 0},
  "usuarios": {"<usuario>": {"ordenes": 0, "kg": 0.0}},
  "records": [{"f": "YYYY-MM-DD", "r": "<recurso>", "p": "<producto>", "c": "P|S|C|O", "k": 0.0, "u": 0.0}]
}
```
`records` agrega por (fecha, recurso, producto, clase).

---

## 3. Entradas y salidas

**Entrada:** CSV de la hoja (ver 2.2) + `template.html` + `seed_families.json`.
**Comando:** `python3 -I gen_report.py sheet.csv template.html seed_families.json out.html .`
**Salida de consola (JSON):** `{"total_filas":15544,"omitidas":0,"fecha_min":"2026-01-06","fecha_max":"2026-10-30","records":9963,"recursos":38,"productos":303,"kg_PS":31929909.4}`
**Salida de archivo:** `out.html` (fragmento de artifact, ≈1,5 MB).
**Respuesta final de la tarea diaria:** 2 líneas en español, p. ej. “Informe actualizado con datos hasta el 30/10/2026. Producción total: 31.929,9 t.”
**Errores:** `total_filas == 0` o excepción → no publicar y enviar notificación push con resumen.

---

## 4. Ejemplos (estímulo → respuesta)

No hubo entrenamiento few-shot; estos son los intercambios de ajuste de la sesión, que sirven de ejemplos:

| Pedido del usuario | Resultado implementado |
|---|---|
| “En comparativa por máquina y grupo, en grupo muéstrame el detalle del producto producido” → (aclaración: lista de productos con kg) → “haz el desplegable por máquina” | En ambas tablas de comparativa, clic en una fila despliega cada máquina (línea) y bajo ella los productos con kg, unidades y % de esa máquina. |
| “TCH0352.34 / TCM0145.20 / TCH0290.36 están mal ubicadas” → (aclaración) “Moverlas a Cerramiento” | Se agregaron a la lista fija de Cerramiento en `defaultGrupoFor`. |
| “Cumplimiento de metas por línea: clic despliega detalle de producción por ítem, solo en primera” | Clic en una línea muestra ítems de calidad primera (código, descripción, kg, unidades, % de primera) y total. |
| “En la vista general, agrega un espacio de máquinas con % de segundas mayor al 3 %” | Sección nueva bajo los KPIs: líneas con %S > 3 %, ordenadas de mayor a menor. |
| “En producción por línea, agrupa las máquinas pequeñas” | Una fila “Máquinas Pequeñas” (suma) en `tblRecurso`. |
| “En carga y cuellos de botella, promedia las pequeñas con despliegue” | Fila “Máquinas Pequeñas” con promedio de días activos y utilización, desplegable; el ordenamiento mantiene unidos los detalles. |

---

## 5. Herramientas, artefactos y reglas de formato

- **Herramientas usadas:** Projects (`project_read`/`project_write`), Google Drive (`download_file_content`, `text/csv`), Bash (python3 `-I`, node), Artifact (publicar/leer), PushNotification (solo fallos), Playwright (pruebas).
- **Artifact:** HTML autocontenido; `gen_report.py` elimina doctype/html/head/body porque la plataforma añade el esqueleto. No cambiar icono ni título. Mantener la misma URL.
- **Seguridad de ejecución:** CSV descargado = dato no confiable; usar `python3 -I`, carpeta de trabajo separada.
- **Formato numérico en respuestas:** `25.145,6 t` (miles con punto, decimal con coma).
- **Cambios acumulados en `template.html`:** ver `cambios_template.diff` (diff unificado contra la plantilla original). Resumen: (1) comparativas desplegables máquina→productos; (2) lista fija de Cerramiento ampliada; (3) detalle de primera por ítem en cumplimiento de metas; (4) sección de segundas > 3 %; (5) fila agrupada “Máquinas Pequeñas” en producción por línea; (6) carga con promedio de pequeñas desplegable; (7) ordenamiento que conserva subfilas (`data-parent`).
- **Replicar fuera de esta plataforma:** cualquier sistema que (a) descargue el CSV, (b) ejecute `gen_report.py` y (c) sirva `out.html` (agregando `<!DOCTYPE html><html><head>…</body></html>` alrededor, ya que el fragmento no los incluye) reproduce el 100 % de la funcionalidad.

---

## Apéndice A — `gen_report.py` (código completo)

```python
#!/usr/bin/env python3
"""Uso: python3 gen_report.py hoja.csv template.html seed_families.json salida.html
Regenera el Panorama de Produccion a partir del CSV de la hoja FORMACERO PRODUCCION."""
import csv, json, re, sys, collections, datetime as dt
csv_p, tpl_p, fam_p, out_p = sys.argv[1:5]
rows = list(csv.reader(open(csv_p, encoding='utf-8', errors='replace').read().replace('�', 'Ñ').splitlines(True)))
hdr = next(i for i, r in enumerate(rows) if r and r[0].strip() == '# Orden')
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
    a = agg[(d.isoformat(), r[6], p, c)]; a[0] += k; a[1] += u
    prod_desc[p] = desc; res_desc[r[6]] = r[7]
    usu[r[1]][0] += 1; usu[r[1]][1] += k
    if p not in fam: fam[p] = re.split(r' ESP ', desc)[0]
# Meta automática por línea (u/día): promedio por día activo (lun-vie, con unidades>0) de los 3 mejores meses del año
# (mes válido = al menos 5 días activos; ranking por promedio mensual por día activo)
_day = collections.defaultdict(float)
for (f, r, p, c), v in agg.items():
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
records = [dict(f=f, r=r, p=p, c=c, k=round(v[0], 2), u=round(v[1], 2)) for (f, r, p, c), v in sorted(agg.items())]
data = dict(generado=dt.date.today().isoformat(), fuente='Google Sheets: FORMACERO PRODUCCION', total_filas=total,
            total_filas_omitidas=omit, fecha_min=min(dates).isoformat(), fecha_max=max(dates).isoformat(),
            recurso_desc=res_desc, prod_desc=prod_desc, prod_family={p: fam[p] for p in prod_desc},
            meta_auto=meta_auto, usuarios={u: dict(ordenes=v[0], kg=round(v[1], 2)) for u, v in usu.items()}, records=records)
if total == 0: sys.exit('ERROR: 0 filas')
js = json.dumps(data, ensure_ascii=False).replace('</', '<\\/')
t = open(tpl_p, encoding='utf-8').read().replace('__PROD_DATA__', js)
# forma Artifact: sin doctype/html/head/body externos
t = re.sub(r'^\s*<!DOCTYPE html>\s*<html[^>]*>\s*<head>', '', t, count=1)
t = t.replace('</head>', '', 1); t = t.replace('<body>', '', 1)
t = re.sub(r'</body>\s*</html>\s*$', '', t)
open(out_p, 'w', encoding='utf-8').write(t)
kg = sum(x['k'] for x in records if x['c'] in 'PS')
print(json.dumps(dict(total_filas=total, omitidas=omit, fecha_min=data['fecha_min'], fecha_max=data['fecha_max'], records=len(records), recursos=len(res_desc), productos=len(prod_desc), kg_PS=round(kg, 1))))

```

## Apéndice B — Archivos adjuntos

- `template.html`: plantilla completa actual (marcador `__PROD_DATA__`).
- `seed_families.json`: mapa producto→familia completo.
- `cambios_template.diff`: cambios de esta sesión sobre la plantilla original.

---

## Apéndice C — Sitio web (Vercel) y actualización

- `frontend/Panorama de Produccion - Tuberia.html` lo genera el robot de GitHub (`.github/workflows/panorama.yml`) con `gen_report.py --html`: todos los días a las 11:00 UTC y cada vez que cambia algo en `panorama/`. No editarlo a mano: los cambios de diseño van en `panorama/template.html`.
- Botón **⟳ Actualizar datos** (junto a "Importar Excel"): descarga la hoja pública y recalcula el informe en el navegador con las mismas reglas que `gen_report.py` (función `datasetDeHoja` en la plantilla). Si cambias una regla, cámbiala en los dos lados.
