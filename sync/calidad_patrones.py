#!/usr/bin/env python3
"""Patrones de calidad → avisos de Conti (v1 · 24/12/2026, aprobado por Christopher).

Lee data.json (evaluaciones de Calidad) y arma, por asesor, como máximo 1 aviso de puntaje y 1 de hábito:
  · Puntaje: últimas 3 llamadas evaluadas vs las 3 anteriores (mínimo 5). ±8 puntos o más → felicita o avisa. Una vez por semana.
  · Hábito: un punto que falta en 2 días evaluados seguidos (3 si le falta a más del 70 % del equipo en la semana).
            Se vuelve a avisar solo cuando la racha llega a 2, 3, 5, 8 o 12 días.
  · Corrección: un punto que faltaba en 2 de los 3 días anteriores y ya no sale en los 2 últimos → felicita. Una vez por semana.
No repite un aviso ya escrito en '🐯 ALERTAS' (lo reconoce por la columna F «Nota», que empieza con «calidad|»).

Uso:
  python3 -I sync/calidad_patrones.py --quien <archivo JSON de get_values '👤 QUIÉN ES QUIÉN'!A4:F60>
                                      --alertas <archivo JSON de get_values '🐯 ALERTAS'!A:F>
                                      [--ahora "dd/mm/aaaa HH:MM"] [--data data.json]
Imprime un JSON: {"rows": [[A,B,C,D,E,F], ...], "resumen": "...", "datos_al": "dd/mm/aaaa"}.
Solo escribe en pantalla: no cambia ningún archivo.
"""
import argparse, collections as C, datetime, json, os, re, sys, unicodedata

AQUI = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument('--data', default=os.path.join(os.path.dirname(AQUI), 'data.json'))
ap.add_argument('--quien', required=True)
ap.add_argument('--alertas', default='')
ap.add_argument('--ahora', default='')
a = ap.parse_args()

SALUDO = {'Nicol': 'Alisson'}          # cómo le gusta que la llamen (la columna A de la hoja sigue siendo «Nicol»)
UMBRAL = 8                             # puntos de cambio en el puntaje
RACHAS = (2, 3, 5, 8, 12)              # días evaluados seguidos en que se avisa un hábito
FRASE = {'encuesta': 'invitar al cliente a la encuesta al cerrar',
         'presentacion': 'presentarte con tu nombre y usar el nombre del cliente desde el saludo',
         'despedida': 'despedirte con tu nombre y el de la Universidad Continental',
         'inversion': 'explicar la inversión completa y en orden (monto, conceptos y descuento)',
         'seguimiento': 'cerrar con día y hora exactos', 'admision': 'explicar completo el proceso de admisión',
         'parciales': 'hacer cierres parciales', 'valor': 'dar 2 diferenciales conectados con el cliente',
         'indagacion': 'preguntar la motivación antes de proponer', 'convalidacion': 'no adelantar porcentajes de convalidación',
         'erronea': 'cuidar que el dato sea exacto', 'tipificacion': 'tipificar bien la llamada'}
PRIORIDAD = ['presentacion', 'despedida', 'inversion', 'encuesta', 'seguimiento', 'admision', 'valor', 'indagacion',
             'parciales', 'convalidacion', 'erronea', 'tipificacion']

def plano(s):
    s = unicodedata.normalize('NFD', str(s or '').lower())
    return re.sub(r'\s+', ' ', ''.join(c for c in s if unicodedata.category(c) != 'Mn'))
def toks(n): return {t for t in re.split(r'[^a-zñ]+', plano(n)) if len(t) > 2}
def valores(path):
    if not path or not os.path.exists(path): return []
    t = open(path, encoding='utf-8').read(); i = t.find('{')
    try: return json.loads(t[i:]).get('values', [])
    except Exception: return []
def fecha(r):
    m = re.match(r'(\d{1,2})/(\d{1,2})/(\d{4})', str(r.get('FECHA DE EVA.') or r.get('Fecha') or ''))
    try: return datetime.date(int(m.group(3)), int(m.group(2)), int(m.group(1))) if m else None
    except ValueError: return None
def pct(v):
    m = re.search(r'(\d+(?:[.,]\d+)?)', str(v or ''))
    if not m: return None
    x = float(m.group(1).replace(',', '.'))
    return x / 100 if x > 100 else x        # «6538 %» → 65,38 %

# temas: los mismos de build_data.py (una sola fuente) + despedida
src = open(os.path.join(AQUI, 'build_data.py'), encoding='utf-8').read()
TEMAS = eval(re.search(r'TEMAS_HALLAZGOS = (\[.*?\n\])', src, re.S).group(1), {'__builtins__': {}})
TEMAS.append(('despedida', 'Despedida incompleta', r'despid'))

d = json.load(open(a.data, encoding='utf-8'))
por = C.defaultdict(list)
for r in d.get('evaluacion', []):
    f, s = fecha(r), pct(r.get('Score cualitativo'))
    if not f or s is None: continue
    op = ' '.join(str(v) for k, v in r.items() if 'Oportunidades' in k and v and str(v) != 'None')
    por[str(r.get('ASESOR', '')).strip()].append((f, s, {t for t, _, rx in TEMAS if re.search(rx, plano(op))}))

# asesores vigentes: los de «👤 QUIÉN ES QUIÉN» con rol Asesor
quien = [(str(x[0]).strip(), str(x[1]).strip()) for x in valores(a.quien)
         if len(x) >= 6 and str(x[0]).strip() and str(x[5]).strip().lower().startswith('asesor') and '@' in str(x[3])]
ev_de = {}
for corto, crm in quien:
    ev = []
    for n, lista in por.items():
        if len(toks(n) & toks(crm)) >= 2: ev += lista
    if ev: ev_de[corto] = sorted(ev, key=lambda e: e[0])

ya = {str(x[5]).strip() for x in valores(a.alertas) if len(x) >= 6 and str(x[5]).startswith('calidad|')}
ahora = datetime.datetime.strptime(a.ahora, '%d/%m/%Y %H:%M') if a.ahora else datetime.datetime.utcnow() - datetime.timedelta(hours=5)
vence = ahora.replace(hour=20, minute=0) if ahora.hour < 15 else (ahora + datetime.timedelta(days=1)).replace(hour=13, minute=0)
if vence.weekday() == 6: vence += datetime.timedelta(days=1)          # domingo → lunes
puso = 'Claude · calidad ' + ahora.strftime('%H:%M')

if not ev_de:
    print(json.dumps({'rows': [], 'resumen': 'sin evaluaciones para cruzar', 'datos_al': ''}, ensure_ascii=False)); sys.exit(0)
hoy = max(e[0] for v in ev_de.values() for e in v); desde = hoy - datetime.timedelta(days=6)
sem = 'S%02d' % hoy.isocalendar()[1]
activos = [n for n, ev in ev_de.items() if ev[-1][0] >= desde]
equipo = {t for t, _, _ in TEMAS if activos and sum(1 for n in activos if any(t in e[2] for e in ev_de[n] if e[0] >= desde)) / len(activos) > 0.7}

rows, cuenta = [], C.Counter()
def poner(corto, msg, pose, clave, tipo):
    if clave in ya: return
    rows.append([corto, msg, pose, vence.strftime('%d/%m/%Y %H:%M'), puso, clave]); cuenta[tipo] += 1

for corto in sorted(activos):
    ev = ev_de[corto]; nom = SALUDO.get(corto, corto)
    if len(ev) >= 5:
        u = [e[1] for e in ev[-3:]]; p = [e[1] for e in ev[-6:-3]]
        du, dp = sum(u) / len(u), sum(p) / len(p); dif = round(du - dp)
        if dif >= UMBRAL:
            poner(corto, f'🎉 {nom}, tu calidad subió {dif} puntos: de {dp:.0f} % a {du:.0f} % en tus últimas 3 llamadas evaluadas. ¡Sigue así!',
                  'celebra', f'calidad|sube|{corto}|{sem}', 'felicitación')
        elif dif <= -UMBRAL:
            poner(corto, f'📉 {nom}, tu calidad bajó {abs(dif)} puntos (de {dp:.0f} % a {du:.0f} %) en tus últimas 3 llamadas evaluadas. Mira tu Historial de Auditorías: hoy toca recuperarla.',
                  'alerta', f'calidad|baja|{corto}|{sem}', 'baja')
    dias = C.OrderedDict()
    for f, s, t in ev: dias.setdefault(f, set()).update(t)
    L = list(dias.items()); racha = {}
    for t in PRIORIDAD:
        k = 0
        for f, ts in reversed(L):
            if t in ts: k += 1
            else: break
        racha[t] = k
    rec = [t for t in PRIORIDAD if racha[t] >= (3 if t in equipo else 2)]
    if rec:
        t = rec[0]; k = max(x for x in RACHAS if x <= racha[t])
        poner(corto, f'🎧 {nom}, Calidad indica que en tus últimos {racha[t]} días evaluados faltó {FRASE[t]}. Hazlo en tu próxima llamada y lo levantas.',
              'esfuerzo', f'calidad|habito|{corto}|{t}|{k}', 'hábito')
    else:
        for t in PRIORIDAD:
            if len(L) >= 5 and sum(1 for f, ts in L[-5:-2] if t in ts) >= 2 and all(t not in ts for f, ts in L[-2:]):
                poner(corto, f'👏 {nom}, ya corregiste un punto: en tus últimos 2 días evaluados sí lograste {FRASE[t]}. ¡Bien ahí!',
                      'celebra', f'calidad|corrige|{corto}|{t}|{sem}', 'felicitación'); break

resumen = ' · '.join(f'{v} de {k}' for k, v in cuenta.most_common()) or 'sin avisos nuevos'
print(json.dumps({'rows': rows, 'resumen': resumen, 'datos_al': hoy.strftime('%d/%m/%Y'), 'asesores': len({r[0] for r in rows})}, ensure_ascii=False))
