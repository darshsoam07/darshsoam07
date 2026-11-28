import base64, io, os, re, math, html
from fontTools import subset
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, 'src')              # photos (*.b64) and downloaded fonts live here
OUT = os.path.dirname(HERE)                    # repo root: writes assets/dark and assets/light
FONT_BASE = 'https://raw.githubusercontent.com/IBM/plex/master/packages/'
FONT_FILES = {'IBMPlexSans-Medium': 'plex-sans', 'IBMPlexSans-Regular': 'plex-sans',
              'IBMPlexMono-Regular': 'plex-mono', 'IBMPlexMono-Medium': 'plex-mono'}
os.makedirs(f'{ROOT}/fonts', exist_ok=True)
import urllib.request
for _n, _pkg in FONT_FILES.items():           # IBM Plex is SIL OFL 1.1
    _p = f'{ROOT}/fonts/{_n}.ttf'
    if not os.path.exists(_p):
        urllib.request.urlretrieve(f'{FONT_BASE}{_pkg}/fonts/complete/ttf/{_n}.ttf', _p)

# ---------- fonts (subset + embed so type is identical everywhere) ----------
_font_cache = {}
def font_b64(fn, chars):
    key = (fn, chars)
    if key in _font_cache: return _font_cache[key]
    opts = subset.Options(); opts.flavor = 'woff2'; opts.layout_features = ['kern']
    f = TTFont(f'{ROOT}/fonts/{fn}.ttf')
    sub = subset.Subsetter(opts); sub.populate(text=chars); sub.subset(f)
    buf = io.BytesIO(); f.flavor = 'woff2'; f.save(buf)
    _font_cache[key] = base64.b64encode(buf.getvalue()).decode()
    return _font_cache[key]

FACES = {
    'sans4': ('Plex Sans', 400, 'IBMPlexSans-Regular'),
    'sans5': ('Plex Sans', 500, 'IBMPlexSans-Medium'),
    'mono4': ('Plex Mono', 400, 'IBMPlexMono-Regular'),
    'mono5': ('Plex Mono', 500, 'IBMPlexMono-Medium'),
}
def font_css(used, chars):
    out = ''
    for k in used:
        fam, w, fn = FACES[k]
        out += (f"@font-face{{font-family:'{fam}';font-weight:{w};"
                f"src:url(data:font/woff2;base64,{font_b64(fn, chars)}) format('woff2')}}")
    return out

# ---------- tokens ----------
THEMES = {
    'dark': dict(bg='#0E1116', surface='#151A21', line='#242B35', t1='#E6EAF0', t2='#A3ACB9', mute='#7C8694',
                 accent='#2DD4BF', fault='#E0A64A', btn='#E6EAF0', btntxt='#0E1116', ring='#00B4D8', ringfill='#1E293B'),
    'light': dict(bg='#F4F6F8', surface='#FFFFFF', line='#DDE2E8', t1='#0E1116', t2='#455061', mute='#667284',
                  accent='#0F766E', fault='#B45309', btn='#0E1116', btntxt='#F4F6F8', ring='#0891B2', ringfill='#DCE6EE'),
}
SANS = "'Plex Sans',system-ui,-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "'Plex Mono',ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
EASE = 'cubic-bezier(.2,.7,.2,1)'

def svg(w, h, title, body, css, used, t, desc=''):
    c = THEMES[t]
    chars = ''.join(sorted(set(html.unescape(''.join(re.findall(r'>([^<>]+)<', body) + [title]))) | {' '}))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-labelledby="t"><title id="t">{title}</title>'
            f'<style>{font_css(used, chars)}'
            f'text{{font-family:{SANS}}}.m{{font-family:{MONO}}}'
            f'{css}</style>'
            f'<rect width="{w}" height="{h}" fill="{c["bg"]}"/>{body}</svg>')

def bez(p0, p1, p2, p3, t):
    u = 1 - t
    return tuple(u**3*a + 3*u*u*t*b + 3*u*t*t*c + t**3*d for a, b, c, d in zip(p0, p1, p2, p3))

# photos pulled from the original SVGs (photo styling is kept as is)
def grab_image(name):
    return open(f'{ROOT}/{name}-photo.b64', encoding='utf-8').read().strip()
HERO_IMG = grab_image('hero')
CONTACT_IMG = grab_image('contact')

RM = '@media(prefers-reduced-motion:no-preference){'

# ---------- hero 960x330 ----------
def hero(t):
    c = THEMES[t]
    xs = [48, 159, 270, 381, 492]; names = ['client', 'api', 'queue', 'worker', 'database']
    y = 276; L = xs[-1] - xs[0]
    css = (f'.d{{stroke-dasharray:{L};stroke-dashoffset:0}}'
           + RM + f'.d{{animation:draw 1.6s {EASE} .3s backwards}}'
           f'@keyframes draw{{from{{stroke-dashoffset:{L}}}}}'
           + ''.join(f'.n{i}{{animation:pop .4s {EASE} {0.3 + 1.6*i/4:.2f}s backwards}}' for i in range(5))
           + '@keyframes pop{from{opacity:0}}'
           f'.rise{{animation:rise .7s {EASE} backwards}}'
           '@keyframes rise{from{opacity:0;transform:translateY(8px)}}}')
    nodes = ''.join(f'<g class="n{i}"><circle cx="{x}" cy="{y}" r="4" fill="{c["accent"]}"/></g>'
                    for i, (x, n) in enumerate(zip(xs, names)))
    body = (
        f'<g class="rise" style="animation-delay:.05s"><text class="m" x="48" y="72" font-size="13" fill="{c["mute"]}">Computer Science · MIET Meerut · 2028</text></g>'
        f'<g class="rise" style="animation-delay:.15s"><text x="46" y="162" font-size="76" font-weight="500" letter-spacing="-1.5" fill="{c["t1"]}">Darsh Soam</text></g>'
        f'<g class="rise" style="animation-delay:.25s"><text x="48" y="208" font-size="26" fill="{c["t2"]}">Cloud and DevOps engineering</text></g>'
        f'<path d="M{xs[0]} {y}H{xs[-1]}" stroke="{c["line"]}" stroke-width="2"/>'
        f'<path class="d" d="M{xs[0]} {y}H{xs[-1]}" stroke="{c["accent"]}" stroke-width="2"/>'
        + nodes +
        '<defs><clipPath id="b"><path d="M615 16H927V286L899 314H587V44Z"/></clipPath></defs>'
        f'<image clip-path="url(#b)" x="587" y="10" width="340" height="340" href="{HERO_IMG}"/>'
        f'<path d="M587 105V44L615 16H715M834 314H899L927 286V222" fill="none" stroke="#00F5D4" stroke-width="2"/>')
    return svg(960, 330, 'Darsh Soam, Cloud and DevOps engineering', body, css, ['sans4', 'sans5', 'mono4'], t)

# ---------- reliability 960x280 (verified FailureLab flow) ----------
def reliability(t):
    c = THEMES[t]
    y = 190; xs = [48 + 144*i for i in range(7)]
    names = ['api', 'postgresql', 'relay', 'rabbitmq', 'worker', 'toxiproxy', 'inventory']
    kf = ('0%{transform:translate(0px,0px);opacity:0}2%{opacity:1}10%{transform:translate(144px,0px)}'
          '18%{transform:translate(288px,0px)}24%{transform:translate(432px,0px)}30%{transform:translate(576px,0px)}'
          '36%{transform:translate(720px,0px)}41%{transform:translate(576px,0px)}46%{transform:translate(720px,0px)}'
          '51%{transform:translate(576px,0px)}64%{transform:translate(576px,0px)}70%{transform:translate(720px,0px)}'
          '80%{transform:translate(864px,0px);opacity:1}86%{transform:translate(864px,0px);opacity:0}'
          '100%{transform:translate(0px,0px);opacity:0}')
    def vis(name, on, off):  # opacity 0 outside [on, off]
        return (f'.{name}{{opacity:0;animation:{name} 14s linear infinite}}'
                f'@keyframes {name}{{0%,{on-2}%{{opacity:0}}{on}%,{off}%{{opacity:1}}{off+2}%,100%{{opacity:0}}}}')
    css = (RM + f'.pk{{animation:pk 14s linear infinite}}@keyframes pk{{{kf}}}'
           + '.cs{opacity:0}'
           + vis('fl', 36, 66)
           + '.b1{opacity:0;animation:b1 14s linear infinite}@keyframes b1{0%,50%{opacity:1}52%,100%{opacity:0}}'
           + vis('b2', 54, 60) + vis('b3', 64, 68)
           + '.b4{opacity:0;animation:b4 14s linear infinite}@keyframes b4{0%,70%{opacity:0}72%,96%{opacity:1}98%,100%{opacity:0}}}')
    # static (no-motion) state: fault visible, all three breaker states named; animated layers start hidden
    css = css.replace('.fl{opacity:0;', '.fl{')
    css = css.replace('.b1{opacity:0;', '.b1{').replace('.b2{opacity:0;', '.b2{').replace('.b3{opacity:0;', '.b3{').replace('.b4{opacity:0;', '.b4{')
    css = '.b1,.b2,.b3,.b4{display:none}' + css.replace(RM, RM + '.b1,.b2,.b3,.b4{display:inline}', 1)
    nodes = ''.join(
        f'<circle cx="{x}" cy="{y}" r="6" fill="{c["bg"]}" stroke="{c["t2"]}" stroke-width="1.5"/>'
        f'<text class="m" x="{x}" y="{y+34}" text-anchor="{"start" if i == 0 else "end" if i == 6 else "middle"}" font-size="12" fill="{c["mute"]}">{n}</text>'
        for i, (x, n) in enumerate(zip(xs, names)))
    chip = lambda cls, txt, col: f'<text class="m {cls}" x="624" y="{y-38}" text-anchor="middle" font-size="12" fill="{col}">{txt}</text>'
    body = (
        f'<text x="48" y="84" font-size="40" font-weight="500" letter-spacing="-.8" fill="{c["t1"]}">When a request fails</text>'
        f'<text x="48" y="120" font-size="18" fill="{c["t2"]}">Trace the fault, then watch the recovery</text>'
        f'<path d="M{xs[0]} {y}H{xs[5]}" stroke="{c["line"]}" stroke-width="2"/>'
        f'<path d="M{xs[5]} {y}H{xs[6]}" stroke="{c["fault"]}" stroke-width="2" stroke-dasharray="4 6"/>'
        f'<text class="m" x="672" y="{y-12}" text-anchor="middle" font-size="12" fill="{c["mute"]}">max 3 attempts</text>'
        f'<g class="fl"><g stroke="{c["fault"]}" stroke-width="2" stroke-linecap="round"><path d="M835 {y-5}l10 10M845 {y-5}l-10 10"/></g>'
        f'<text class="m" x="840" y="{y-16}" text-anchor="middle" font-size="12" fill="{c["fault"]}">fault</text></g>'
        + nodes
        + chip('cs', 'breaker CLOSED · OPEN · HALF_OPEN', c['mute'])
        + chip('b1', 'breaker CLOSED', c['t2']) + chip('b2', 'breaker OPEN', c['fault'])
        + chip('b3', 'breaker HALF_OPEN', c['fault']) + chip('b4', 'breaker CLOSED', c['accent'])
        + f'<text class="m" x="48" y="262" font-size="12" fill="{c["mute"]}">Outbox delivery is at-least-once. The order UUID is the idempotency key.</text>'
        + f'<circle class="pk" cx="{xs[0]}" cy="{y}" r="5" fill="{c["accent"]}" style="opacity:0"/>')
    css = css.replace('.cs{opacity:0}', '')
    css = css.replace(RM + '.b1,.b2,.b3,.b4{display:inline}', RM + '.b1,.b2,.b3,.b4{display:inline}.cs{display:none}', 1)
    return svg(960, 280, 'When a request fails: order API, PostgreSQL outbox, relay, RabbitMQ, worker, Toxiproxy fault, inventory',
               body, css, ['sans5', 'sans4', 'mono4'], t)

# ---------- tech stack 960x330 ----------
STACK = [
    ('Cloud and provisioning', ['AWS', 'Terraform', 'Kubernetes', 'Linux', 'Bash'], 'learning'),
    ('Delivery', ['Docker', 'Docker Compose', 'GitHub Actions'], ''),
    ('Services and data', ['Python · FastAPI', 'PostgreSQL · pgvector', 'Supabase', 'RabbitMQ', 'React · TypeScript', 'Vite · Tailwind CSS'], ''),
    ('Reliability', ['Transactional outbox', 'Idempotent reservations', 'Bounded retries', 'Circuit breaker', 'SLO watchdog', 'Readiness checks'], ''),
]
def stack(t):
    c = THEMES[t]
    xs = [48, 276, 504, 732]; y = 44; end = 912; L = end - xs[0]
    css = (f'.d{{stroke-dasharray:{L};stroke-dashoffset:0}}' + RM +
           f'.d{{animation:draw 2.2s {EASE} .2s backwards}}@keyframes draw{{from{{stroke-dashoffset:{L}}}}}'
           + ''.join(f'.c{i}{{animation:rise .7s {EASE} {0.2 + 2.2*(xs[i]-48)/L:.2f}s backwards}}' for i in range(4))
           + '@keyframes rise{from{opacity:0;transform:translateY(8px)}}}')
    body = (f'<path d="M{xs[0]} {y}H{end}" stroke="{c["line"]}" stroke-width="2"/>'
            f'<path class="d" d="M{xs[0]} {y}H{end}" stroke="{c["accent"]}" stroke-width="2"/>')
    for i, (title, items, tag) in enumerate(STACK):
        x = xs[i]
        idx = f'0{i+1}' + (f' · {tag}' if tag else '')
        body += (f'<g class="c{i}"><circle cx="{x}" cy="{y}" r="5" fill="{c["accent"]}"/>'
                 f'<text class="m" x="{x}" y="{y+34}" font-size="12" fill="{c["mute"]}">{idx}</text>'
                 f'<text x="{x}" y="{y+66}" font-size="19" font-weight="500" fill="{c["t1"]}">{title}</text>'
                 f'<path d="M{x} {y+82}h196" stroke="{c["line"]}"/>')
        for j, it in enumerate(items):
            body += f'<text class="m" x="{x}" y="{y+114+j*28}" font-size="14" fill="{c["t2"]}">{it}</text>'
        body += '</g>'
    return svg(960, 330, 'Technology stack as a request path: cloud and provisioning (learning), delivery, services and data, reliability',
               body, css, ['sans5', 'mono4'], t)

# ---------- selected work header 960x140 ----------
def work_header(t):
    c = THEMES[t]
    xs = [600, 704, 808, 912]; y = 70; L = xs[-1] - xs[0]
    css = (f'.d{{stroke-dasharray:{L};stroke-dashoffset:0}}' + RM +
           f'.d{{animation:draw 1.4s {EASE} .2s backwards}}@keyframes draw{{from{{stroke-dashoffset:{L}}}}}'
           + ''.join(f'.n{i}{{animation:pop .4s {EASE} {0.2 + 1.4*i/3:.2f}s backwards}}' for i in range(4))
           + '@keyframes pop{from{opacity:0}}}')
    nodes = ''.join(f'<g class="n{i}"><circle cx="{x}" cy="{y}" r="4" fill="{c["accent"]}"/>'
                    f'<text class="m" x="{x}" y="{y+28}" text-anchor="{"end" if i == 3 else "middle"}" font-size="12" fill="{c["mute"]}">0{i+1}</text></g>'
                    for i, x in enumerate(xs))
    body = (f'<text x="48" y="78" font-size="40" font-weight="500" letter-spacing="-.8" fill="{c["t1"]}">Selected work</text>'
            f'<text x="48" y="112" font-size="18" fill="{c["t2"]}">Reliability, commerce, retrieval and ledgers</text>'
            f'<path d="M{xs[0]} {y}H{xs[-1]}" stroke="{c["line"]}" stroke-width="2"/>'
            f'<path class="d" d="M{xs[0]} {y}H{xs[-1]}" stroke="{c["accent"]}" stroke-width="2"/>' + nodes)
    return svg(960, 140, 'Selected work: reliability, commerce, retrieval and ledgers', body, css, ['sans4', 'sans5', 'mono4'], t)

# ---------- project tiles 464x184 (each is a link in the README) ----------
TILES = {
    'failurelab': ('01', 'FailureLab',
                   ['Inject a fault into an order pipeline and watch it recover.',
                    'Transactional outbox, idempotent reservations, SLO watchdog'],
                   'FastAPI · RabbitMQ · PostgreSQL · Toxiproxy'),
    'shoppilot': ('02', 'ShopPilot',
                  ['Storefront, cart and demo checkout with atomic stock',
                   'deduction. Deterministic catalogue recommendations'],
                  'React · TypeScript · FastAPI · PostgreSQL'),
    'queryvault': ('03', 'QueryVault',
                   ['Select documents, ask a question, open the passage behind',
                    'the answer. Text and vector search with row-level security'],
                   'React · Supabase · pgvector · PostgreSQL'),
    'ledgerops': ('04', 'LedgerOps',
                  ['Double-entry ledger with transfers, approvals and simulated',
                   'payment rails, settlement, reconciliation, exceptions'],
                  'FastAPI · PostgreSQL 17 · React · TypeScript'),
}
def tile(key, t):
    c = THEMES[t]; idx, name, lines, tags = TILES[key]
    body = (f'<rect x=".5" y=".5" width="463" height="183" rx="12" fill="{c["surface"]}" stroke="{c["line"]}"/>'
            f'<text class="m" x="24" y="40" font-size="12" fill="{c["accent"]}">{idx}</text>'
            f'<text x="24" y="76" font-size="22" font-weight="500" fill="{c["t1"]}">{name}</text>'
            f'<text x="24" y="104" font-size="14" fill="{c["t2"]}">{lines[0]}</text>'
            f'<text x="24" y="124" font-size="14" fill="{c["t2"]}">{lines[1]}</text>'
            f'<path d="M24 142H440" stroke="{c["line"]}"/>'
            f'<text class="m" x="24" y="165" font-size="12" fill="{c["mute"]}">{tags}</text>'
            f'<path d="M422 159h18m-6-6l6 6l-6 6" fill="none" stroke="{c["accent"]}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>')
    s = svg(464, 184, f'{name}, open repository', body, '', ['sans4', 'sans5', 'mono4'], t)
    return re.sub(r'<rect width="\d+" height="\d+" fill="#[0-9A-Fa-f]{6}"/>', '', s, count=1)

# ---------- contact 960x200 ----------
def contact(t):
    c = THEMES[t]
    xs0, xe = 540, 662; y = 110; L = xe - xs0
    css = (f'.d{{stroke-dasharray:{L};stroke-dashoffset:0}}' + RM +
           f'.d{{animation:draw 1.2s {EASE} .3s backwards}}@keyframes draw{{from{{stroke-dashoffset:{L}}}}}'
           f'.rise{{animation:rise .7s {EASE} backwards}}@keyframes rise{{from{{opacity:0;transform:translateY(8px)}}}}}}')
    body = (f'<text class="m" x="48" y="62" font-size="13" fill="{c["mute"]}">Meerut, India</text>'
            f'<text x="46" y="114" font-size="44" font-weight="500" letter-spacing="-.9" fill="{c["t1"]}">Get in touch</text>'
            f'<text x="48" y="148" font-size="18" fill="{c["t2"]}">Open to internships and entry-level roles</text>'
            f'<path d="M{xs0} {y}H{xe}" stroke="{c["line"]}" stroke-width="2"/>'
            f'<path class="d" d="M{xs0} {y}H{xe}" stroke="{c["accent"]}" stroke-width="2"/>'
            f'<circle cx="{xs0}" cy="{y}" r="4" fill="{c["accent"]}"/>'
            f'<circle cx="754" cy="110" r="91" fill="{c["ringfill"]}" stroke="{c["ring"]}"/>'
            f'<image x="665" y="5" width="179" height="195" href="{CONTACT_IMG}"/>')
    return svg(960, 200, 'Get in touch with Darsh Soam, Meerut, India', body, css, ['sans4', 'sans5', 'mono4'], t)

# ---------- buttons ----------
def button(label, primary, t, w):
    c = THEMES[t]
    fill = c['btn'] if primary else c['surface']
    stroke = c['btn'] if primary else c['line']
    txt = c['btntxt'] if primary else c['t1']
    arrow = c['btntxt'] if primary else c['accent']
    body = (f'<rect x=".5" y=".5" width="{w-1}" height="43" rx="10" fill="{fill}" stroke="{stroke}"/>'
            f'<text x="18" y="27.5" font-size="15" font-weight="500" fill="{txt}">{label}</text>'
            f'<path d="M{w-34} 22h14m-5-5l5 5l-5 5" fill="none" stroke="{arrow}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>')
    s = svg(w, 44, f'{label}', body, '', ['sans5'], t)
    return re.sub(r'<rect width="\d+" height="\d+" fill="#[0-9A-Fa-f]{6}"/>', '', s, count=1)

BTNS = {'email': ('Email', True, 124), 'linkedin': ('LinkedIn', False, 140), 'github': ('GitHub', False, 128)}

ASSETS = {
    'hero': hero, 'reliability': reliability, 'stack': stack, 'work-header': work_header, 'contact': contact,
    **{f'tile-{k}': (lambda t, k=k: tile(k, t)) for k in TILES},
    **{f'btn-{k}': (lambda t, k=k: button(BTNS[k][0], BTNS[k][1], t, BTNS[k][2])) for k in BTNS},
}

for theme in THEMES:
    os.makedirs(f'{OUT}/assets/{theme}', exist_ok=True)
    for name, fn in ASSETS.items():
        s = fn(theme)
        open(f'{OUT}/assets/{theme}/{name}.svg', 'w', encoding='utf-8', newline='\n').write(s)
print('built', len(ASSETS) * 2, 'svgs')
