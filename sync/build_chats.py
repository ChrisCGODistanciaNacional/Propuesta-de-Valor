# build_chats.py v1 (01/01/2027) — arma chats/<asesor>.json para «Historial de Auditorías › Chats» de Propuesta de Valor.
# Entrada: los archivos semanales chats/obs-AAAA-Wxx-n.json del Tablero. Salida: un archivo por asesor + chats/indice.json.
# Regla de Christopher (01/01/2027): la conversación va completa; celulares, DNI, correos y nombres completos del cliente salen como
# asteriscos. Queda el N.º de chat para que él lo busque. Cada corrida SUMA a lo ya publicado (guarda 62 días).
# Uso: python3 -I build_chats.py <carpeta con los obs-*.json> <repo Propuesta-de-Valor>
import json, glob, re, sys, os, unicodedata, difflib, collections
src, repo = sys.argv[1], sys.argv[2]
norm = lambda s: re.sub(r'[^a-z ]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode()).split()
data = json.load(open(os.path.join(repo, 'data.json'), encoding='utf8'))
oficiales = sorted(set(list(data.get('analisis', {}).keys()) + [e.get('ASESOR', '') for e in data.get('evaluacion', [])]) - {''})
def oficial(nom):
    t = norm(nom); best = None
    for o in oficiales:
        to = norm(o)
        ok = sum(1 for w in t if any(difflib.SequenceMatcher(None, w, x).ratio() >= .8 for x in to))
        sc = ok / max(1, len(t))
        if sc >= .99 and (best is None or len(to) < len(norm(best))): best = o
    return best or nom
RX_MAIL = re.compile(r'[\w.+-]+(?:\s?\.\s?[\w+-]+)*\s?@\s?[\w-]+(\s?\.\s?[\w-]+)+')
RX_WA = re.compile(r'https?://\S*(wa\.me|whatsapp\.com)\S*', re.I)
RX_NUM = re.compile(r'\+?\d(?:[\s.\-()]{0,2}\d){6,}')
RX_SOY = re.compile(r'\b((?:me llamo|mi nombre es|mis nombres son|nombres?(?: completos?)?\s*:?)\s+)((?:[A-ZÁÉÍÓÚÑ][\wáéíóúñ]+\s*){1,5})', re.I)
RX_SOLO_NOMBRE = re.compile(r'^\s*(?:[A-ZÁÉÍÓÚÑ][a-záéíóúñA-ZÁÉÍÓÚÑ]+\s+){1,4}[A-ZÁÉÍÓÚÑ][a-záéíóúñA-ZÁÉÍÓÚÑ]+\s*$')
def limpia(txt, cliente):
    t = str(txt or '')
    t = RX_WA.sub('[enlace de WhatsApp *****]', t); t = RX_MAIL.sub('**********', t); t = RX_NUM.sub('*********', t)
    if cliente:
        if RX_SOLO_NOMBRE.match(t) and len(t) < 60: return '**********'
        t = RX_SOY.sub(lambda m: m.group(1) + '**********', t)
    return t.strip()
por = {}
for f in sorted(glob.glob(os.path.join(src, '*.json'))):
    d = json.load(open(f, encoding='utf8'))
    if not (isinstance(d, dict) and 'chats' in d): continue
    for c in d['chats']:
        if c.get('tipo') == 'Muestra': continue
        m = []
        for x in c.get('m', []):
            who = 'c' if x[0] == 'c' else ('b' if (len(x) > 3 and x[3] == 'bot') else 'a')
            tx = limpia(x[2], who == 'c') or '📎 (archivo o imagen)'
            m.append([who, x[1], tx])
        if not m: continue
        camp = c.get('camp') or {}
        r = {'id': str(c['chat']), 't': 'f' if c['tipo'] == 'Buena práctica' else 'o', 'al': c['tipo'] == 'Alerta', 'p': c.get('patron', ''),
             'q': limpia(re.sub(r'\*\*', '', c.get('pasa', '')), False), 'h': limpia(c.get('hacer', ''), False), 'tb': limpia(c.get('tambien', ''), False),
             'ini': c.get('ini', ''), 'fin': c.get('fin', ''), 'tip': c.get('tip', ''), 'car': camp.get('car', ''), 'm': m}
        por.setdefault(oficial(c['nom']), {})[r['id'] + r['p']] = r
os.makedirs(os.path.join(repo, 'chats'), exist_ok=True)
# lo ya publicado se conserva: solo se reemplazan los chats que vienen de nuevo
for f in glob.glob(os.path.join(repo, 'chats', '*.json')):
    if f.endswith('indice.json'): continue
    try:
        d0 = json.load(open(f, encoding='utf8'))
        for r in d0.get('chats', []): por.setdefault(d0['asesor'], {}).setdefault(r['id'] + r['p'], r)
    except Exception: pass
import datetime
hoy = datetime.date.today()
def fecha(r):
    try:
        dd, mm = int(r['ini'][:2]), int(r['ini'][3:5]); y = hoy.year if mm <= hoy.month else hoy.year - 1
        return datetime.date(y, mm, dd)
    except Exception: return hoy
for nom in list(por):
    por[nom] = {k: r for k, r in por[nom].items() if (hoy - fecha(r)).days <= 62}
    if not por[nom]: del por[nom]
slug = lambda s: '-'.join(norm(s))
orden = lambda r: (fecha(r), r['ini'][6:])
idx = {}
for nom, cs in por.items():
    L = sorted(cs.values(), key=orden, reverse=True)
    fn = slug(nom) + '.json'
    json.dump({'asesor': nom, 'chats': L}, open(os.path.join(repo, 'chats', fn), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    idx[nom] = {'f': fn, 'o': sum(1 for r in L if r['t'] == 'o'), 'fo': sum(1 for r in L if r['t'] == 'f')}
fechas = sorted({fecha(r) for cs in por.values() for r in cs.values()})
json.dump({'v': 1, 'desde': fechas[0].strftime('%d/%m'), 'hasta': fechas[-1].strftime('%d/%m'), 'asesores': idx}, open(os.path.join(repo, 'chats', 'indice.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=0)
print(json.dumps({k: (v['o'], v['fo']) for k, v in idx.items()}, ensure_ascii=False))
