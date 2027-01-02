# build_chats.py v1 (01/01/2027) — arma chats/<asesor>.json para «Historial de Auditorías › Chats» de Propuesta de Valor.
# Entrada: los archivos semanales chats/obs-AAAA-Wxx-n.json del Tablero. Salida: un archivo por asesor + chats/indice.json.
# Regla de Christopher (01/01/2027): la conversación va completa; celulares, DNI, correos y nombres completos del cliente salen como
# asteriscos. Queda el N.º de chat para que él lo busque. Cada corrida SUMA a lo ya publicado (guarda 62 días).
# Desde el 01/01/2027 23:55 los archivos se publican CIFRADOS (AES-256-GCM, clave derivada con PBKDF2 de la clave del equipo):
# en el repositorio público no se lee nada; la página los abre solo con la clave. La clave NUNCA va en el repo ni en este script:
# llega por la variable de entorno CGO_CHATS_CLAVE. Tampoco va el nombre del cliente: solo el N.º de chat.
# Uso: CGO_CHATS_CLAVE='...' python3 build_chats.py <carpeta con los obs-*.json> <repo Propuesta-de-Valor>
import json, glob, re, sys, os, unicodedata, difflib, collections, base64, hashlib
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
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
RX_SALUDO = re.compile(r'\b((?i:hola+|buen(?:os)? d[ií]as?|buenas (?:tardes|noches)|estimad[oa]|gracias|perfecto|listo|claro|genial|excelente|entiendo|comprendo|disculpa|mira|oye|sr\.?|sra\.?|srta\.?|señor(?:a|ita)?|don|doña)[,!]?\s+\W{0,3})((?:[A-ZÁÉÍÓÚÑ][a-záéíóúñ]{2,}|[A-ZÁÉÍÓÚÑ]{3,})(?:\s+(?:[A-ZÁÉÍÓÚÑ][a-záéíóúñ]{2,}|[A-ZÁÉÍÓÚÑ]{3,})){0,3})')
NO_NOMBRE = set('busco quiero vi debido podrías podrias espero bienvenido bienvenida sigues esta quedan mi deseo necesito tengo soy te le me tu su la el los las un una universidad continental uc ing ingeniería ingenieria derecho psicología psicologia administración administracion contabilidad educación educacion marketing arquitectura enfermería enfermeria medicina sistemas industrial civil empresarial nexus excel distancia pregrado carrera estoy para por con que como cuando donde gracias buenos buenas dios si no ya muy bien qué cómo cuál'.split())
ASESORES = set()
def tapa_saludo(t, propios=None):
    def f(m):
        ws = m.group(2).split()
        if ws[0].lower() in NO_NOMBRE or norm(ws[0])[:1] and norm(ws[0])[0] in (ASESORES if propios is None else propios): return m.group(0)
        return m.group(1) + '*****'
    return RX_SALUDO.sub(f, t)
def limpia(txt, cliente):
    t = str(txt or '')
    t = RX_WA.sub('[enlace de WhatsApp *****]', t); t = RX_MAIL.sub('**********', t); t = RX_NUM.sub('*********', t)
    if cliente:
        if RX_SOLO_NOMBRE.match(t) and len(t) < 60: return '**********'
        t = RX_SOY.sub(lambda m: m.group(1) + '**********', t)
    t = tapa_saludo(t)
    return t.strip()
ASESORES.update(w for o in oficiales for w in norm(o))
CLAVE = os.environ.get('CGO_CHATS_CLAVE', '')
if len(CLAVE) < 12: sys.exit('ALTO: falta la clave del equipo en CGO_CHATS_CLAVE (no se publica nada sin cifrar).')
IDXF = os.path.join(repo, 'chats', 'indice.json')
try: old = json.load(open(IDXF, encoding='utf8'))
except Exception: old = {}
ITER = 310000
SAL = base64.b64decode(old['sal']) if old.get('sal') else os.urandom(16)
KEY = hashlib.pbkdf2_hmac('sha256', CLAVE.encode(), SAL, ITER, 32)
def cifra(b): iv = os.urandom(12); return base64.b64encode(iv + AESGCM(KEY).encrypt(iv, b, None)).decode()
def descifra(t): raw = base64.b64decode(t); return AESGCM(KEY).decrypt(raw[:12], raw[12:], None)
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
for f in glob.glob(os.path.join(repo, 'chats', '*.enc')):
    try:
        d0 = json.loads(descifra(open(f, encoding='utf8').read()))
        for r in d0.get('chats', []): por.setdefault(d0['asesor'], {}).setdefault(r['id'] + r['p'], r)
    except Exception: pass
import datetime
hoy = datetime.date.today()
def fecha(r):
    try:
        dd, mm = int(r['ini'][:2]), int(r['ini'][3:5]); y = hoy.year if mm <= hoy.month else hoy.year - 1
        return datetime.date(y, mm, dd)
    except Exception: return hoy
# vocativo al inicio del mensaje del asesor («María, te cuento…»): se tapa si no es una muletilla frecuente (Genial, Listo, Perfecto…)
RX_VOC = re.compile(r'^(\W{0,4})([A-ZÁÉÍÓÚÑ][a-záéíóúñ]{2,}|[A-ZÁÉÍÓÚÑ]{3,})([,!]\s)')
frec = collections.Counter(m.group(2).lower() for cs in por.values() for r in cs.values() for x in r['m'] if x[0] == 'a' for m in [RX_VOC.match(x[2])] if m)
def tapa_voc(t, propios):
    m = RX_VOC.match(t)
    if not m: return t
    w = m.group(2).lower()
    if frec[w] >= 10 or w in NO_NOMBRE or (norm(w)[:1] and norm(w)[0] in propios): return t
    return m.group(1) + '*****' + t[m.end(2):]
for nom in list(por):
    propios = set(norm(nom))
    for r in por[nom].values():
        for x in r['m']:
            x[2] = tapa_saludo(x[2], propios)
            if x[0] == 'a': x[2] = tapa_voc(x[2], propios)
    por[nom] = {k: r for k, r in por[nom].items() if (hoy - fecha(r)).days <= 62}
    if not por[nom]: del por[nom]
slug = lambda s: '-'.join(norm(s))
orden = lambda r: (fecha(r), r['ini'][6:])
idx = {}
for nom, cs in por.items():
    L = sorted(cs.values(), key=orden, reverse=True)
    fn = slug(nom) + '.enc'
    open(os.path.join(repo, 'chats', fn), 'w', encoding='utf8').write(cifra(json.dumps({'asesor': nom, 'chats': L}, ensure_ascii=False, separators=(',', ':')).encode('utf8')))
    idx[nom] = {'f': fn, 'o': sum(1 for r in L if r['t'] == 'o'), 'fo': sum(1 for r in L if r['t'] == 'f')}
fechas = sorted({fecha(r) for cs in por.values() for r in cs.values()})
json.dump({'v': 2, 'sal': base64.b64encode(SAL).decode(), 'iter': ITER, 'prueba': cifra(b'CGO-OK'), 'desde': fechas[0].strftime('%d/%m'), 'hasta': fechas[-1].strftime('%d/%m'), 'asesores': idx}, open(IDXF, 'w', encoding='utf8'), ensure_ascii=False, indent=0)
print(json.dumps({k: (v['o'], v['fo']) for k, v in idx.items()}, ensure_ascii=False))
