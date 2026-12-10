# Draws the profile README cards into img/, a light and a dark version of each, with subset fonts embedded.
# Run: pip install fonttools brotli pillow && python draw.py
# Needs in fonts/ (SIL Open Font License, from github.com/google/fonts): Archivo.ttf (variable wdth+wght),
# PlexMono.ttf, PlexMonoMed.ttf. Needs assets/linkedin.jpg (your LinkedIn photo). Edit the copy below and rerun.
import base64, html, io, os, re
from functools import lru_cache
from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from PIL import Image, ImageOps

THEMES = {
    'light': dict(bg='#f2f3f0', ink='#121417', mut='#5b6068', rule='#c8cbd0', acc='#2340f5', on_acc='#f2f3f0', acc_mut='#c9d1ff'),
    'dark':  dict(bg='#101215', ink='#eceef1', mut='#9aa1aa', rule='#2b2f36', acc='#7088ff', on_acc='#f2f3f0', acc_mut='#c9d1ff'),
}
PANEL = '#2340f5'  # the one cobalt block, same in both themes
os.makedirs('img', exist_ok=True)

# ---------- type ----------
@lru_cache(None)
def face_at(wdth, wght):
    f = TTFont('fonts/Archivo.ttf')
    return instancer.instantiateVariableFont(f, {'wdth': wdth, 'wght': wght})

@lru_cache(None)
def mono(med=False): return TTFont('fonts/PlexMonoMed.ttf' if med else 'fonts/PlexMono.ttf')

def width(text, size, wdth=100, wght=400, m=False):
    f = mono() if m else face_at(wdth, wght)
    cmap, hm, upm = f.getBestCmap(), f['hmtx'], f['head'].unitsPerEm
    return sum(hm[cmap.get(ord(c), cmap[ord('n')])][0] for c in text) * size / upm

def wrap(text, size, maxw, **kw):
    lines, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if width(t, size, **kw) > maxw and cur: lines.append(cur); cur = w
        else: cur = t
    return lines + [cur]

def esc(s): return html.escape(s, quote=False)

def T(x, y, s, size, fill, wdth=100, wght=400, anchor='start', cls='', extra=''):
    """Archivo text. wdth/wght go through font-stretch/weight plus font-variation-settings for engines that ignore one."""
    st = f"font-stretch:{wdth}%;font-weight:{wght};font-variation-settings:'wdth' {wdth},'wght' {wght}"
    m = re.search(r'style="([^"]*)"', extra)  # merge a dl() delay into the one style attribute
    if m: st += ';' + m.group(1); extra = extra.replace(m.group(0), '')
    return (f'<text x="{x:.1f}" y="{y:.1f}" class="a {cls}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" '
            f'style="{st}" {extra}>{s}</text>')

def M(x, y, s, size, fill, med=False, anchor='start', cls='', extra=''):
    return f'<text x="{x:.1f}" y="{y:.1f}" class="m {cls}" font-size="{size}" font-weight="{500 if med else 400}" fill="{fill}" text-anchor="{anchor}" {extra}>{s}</text>'

def arrow(x, y, s, color, sw=2.2):
    """Small north-east arrow, top-left corner at (x, y), size s."""
    return f'<path d="M{x:.1f} {y + s:.1f} L{x + s:.1f} {y:.1f} M{x + s * .3:.1f} {y:.1f} H{x + s:.1f} V{y + s * .7:.1f}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="square"/>'

def head(w, h, label, bg, css=''):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{html.escape(label)}">
<style>
/*FONTS*/
.a{{font-family:'AR',Helvetica,Arial,sans-serif}}
.m{{font-family:'PM',ui-monospace,Menlo,Consolas,monospace}}
.rise{{transform-box:fill-box;animation:rise .9s cubic-bezier(.16,1,.3,1) both}}
@keyframes rise{{from{{transform:translateY(105%)}}}}
.in{{animation:in .8s cubic-bezier(.16,1,.3,1) both}}
@keyframes in{{from{{opacity:0;transform:translateY(10px)}}}}
.wipe{{animation:wipe 1.1s cubic-bezier(.7,0,.2,1) both}}
@keyframes wipe{{from{{clip-path:inset(0 0 100% 0)}}to{{clip-path:inset(0 0 0 0)}}}}
.grow{{transform-box:fill-box;transform-origin:left;animation:grow 1s cubic-bezier(.16,1,.3,1) both}}
@keyframes grow{{from{{transform:scaleX(0)}}}}
{css}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
''' + (f'<rect width="{w}" height="{h}" fill="{bg}"/>\n' if bg else '')

def dl(s): return f'style="animation-delay:{s:.2f}s"'

# ---------- portrait: cobalt duotone, done once with Pillow ----------
def portrait(w, h):
    im = Image.open('assets/linkedin.jpg').convert('L')
    im = ImageOps.fit(im, (w * 2, h * 2), centering=(.5, .2))
    im = ImageOps.autocontrast(im, cutoff=1)
    im = ImageOps.colorize(im, black='#0b1033', mid=PANEL, white='#e9ecff', midpoint=110)
    b = io.BytesIO(); im.save(b, 'JPEG', quality=82, optimize=True)
    return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()

PORTRAIT = portrait(420, 560)

def screenshot(path, w, crop_h):
    im = Image.open(path).convert('RGB')
    im = im.crop((0, 0, im.width, int(im.width * crop_h / w)))
    im = im.resize((w * 2, crop_h * 2), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, 'JPEG', quality=85, optimize=True)
    return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()

FUDII = screenshot('assets/fudii-home.webp', 300, 490)  # real app screen from fudii.ai
OUT = {}

def build(theme):
    c = THEMES[theme]; bg, ink, mut, rule, acc = c['bg'], c['ink'], c['mut'], c['rule'], c['acc']
    sfx = '' if theme == 'light' else '-dark'

    # ---------- hero ----------
    W, H, L = 1200, 560, 64
    name_w = 640
    size = int(name_w / (width('Nadeem.', 1, 125, 800)))  # largest size where the longer line fits
    lh = size * .86
    y1 = 120 + lh
    sub = wrap('I build AI voice agents, CRM integrations and RAG pipelines that run in production.', 25, 610, wght=400)
    ys = y1 + lh + 58
    s = [M(L, 92, 'AI engineer and full stack developer', 16, mut, cls='in', extra=dl(.05))]
    for i, (line, y) in enumerate([('Zaeem', y1), ('Nadeem<tspan fill="' + acc + '">.</tspan>', y1 + lh)]):
        s.append(f'<clipPath id="ln{i}"><rect x="0" y="{y - lh * 1.02:.0f}" width="{W - 420}" height="{lh * 1.12:.0f}"/></clipPath>'
                 f'<g clip-path="url(#ln{i})"><g class="rise" {dl(.12 + i * .1)}>{T(L - 6, y, line, size, ink, 125, 800, extra="letter-spacing=\"-2\"")}</g></g>')
    for j, l in enumerate(sub):
        s.append(T(L, ys + j * 34, esc(l), 25, ink, cls='in', extra=dl(.45)))
    yo = ys + len(sub) * 34 + 30
    s.append(f'<g class="in" {dl(.6)}>' + M(L, yo, 'Open to remote, full-time SaaS and AI roles', 16, acc, med=True) +
             arrow(L + width('Open to remote, full-time SaaS and AI roles', 16, m=True) + 10, yo - 12, 11, acc, 1.8) + '</g>')
    px = W - 420
    s.append(f'<g class="wipe" {dl(.2)}><image href="{PORTRAIT}" x="{px}" y="0" width="420" height="{H}" preserveAspectRatio="xMidYMid slice"/></g>')
    s.append(f'<rect x="{px - 12}" y="0" width="12" height="{H}" fill="{PANEL}"/>')
    OUT['hero' + sfx] = head(W, H, "Zaeem Nadeem. AI engineer and full stack developer. I build AI voice agents, CRM integrations and RAG pipelines that run in production. Open to remote roles.", bg) + ''.join(s) + '\n</svg>'

    # ---------- links ----------
    for key, label, note in [('portfolio', 'Portfolio', ''), ('linkedin', 'LinkedIn', '3.7k followers'), ('email', 'Email', '')]:
        lw = width(label, 20, 100, 600); nw = width(note, 15, m=True) + 12 if note else 0
        bw = int(lw + nw + 60)
        OUT[f'link-{key}' + sfx] = head(bw, 52, f'{label} {note}'.strip(), None) + T(0, 30, label, 20, ink, 100, 600) + \
            (M(lw + 12, 29, note, 15, mut) if note else '') + arrow(lw + nw + 12, 15, 11, acc, 2) + \
            f'<rect x="0" y="46" width="{bw - 14}" height="2.5" fill="{ink}"/>\n</svg>'

    # ---------- chatley ----------
    W, L = 1200, 64
    s = [T(L, 92, f'Building <tspan fill="{acc}">Chatley.ai</tspan>.', 46, ink, 100, 700, cls='in', extra='letter-spacing="-1.2"')]
    intro = wrap('Full-time at TribeFlow AI / ForthLogic AI since June 2025. Chatley answers business calls around the clock, books the job and routes urgent calls to the right person.', 21, 860)
    for j, l in enumerate(intro): s.append(T(L, 134 + j * 31, esc(l), 21, mut, cls='in', extra=dl(.1)))
    top = 134 + len(intro) * 31 + 30
    s.append(f'<rect x="{L}" y="{top}" width="{W - 2 * L}" height="2.5" fill="{ink}" class="grow" {dl(.2)}/>')
    # flagship on the left
    s.append(f'<g class="in" {dl(.3)}>' + T(L, top + 70, 'White-label', 44, ink, 112, 800, extra='letter-spacing="-1"') + T(L, top + 118, 'platform', 44, ink, 112, 800, extra='letter-spacing="-1"'))
    for j, l in enumerate(wrap('Agencies resell Chatley under their own brand, custom domain and prices. One database, many tenants, isolated cleanly.', 19, 440)):
        s.append(T(L, top + 162 + j * 29, esc(l), 19, mut))
    s.append('</g>')
    # three rows on the right
    rx, rw = 600, W - L - 600
    rows = [('Jobber + Zendesk', 'Agents look up callers and create customers in Jobber mid-call. Finished calls become Zendesk tickets.'),
            ('Call intelligence', 'OpenAI and Gemini features on every call: summaries and insights used by live customers.'),
            ('Partner program', 'Referral tracking, a commission ledger and its admin tools.')]
    ry = top
    for i, (t, dsc) in enumerate(rows):
        g = [T(rx, ry + 42, esc(t), 23, ink, 100, 700)]
        for j, l in enumerate(wrap(dsc, 18, rw)): g.append(T(rx, ry + 73 + j * 26, esc(l), 18, mut))
        hgt = 73 + len(wrap(dsc, 18, rw)) * 26
        if i < 2: g.append(f'<rect x="{rx}" y="{ry + hgt + 4}" width="{rw}" height="1" fill="{rule}"/>')
        s.append(f'<g class="in" {dl(.4 + i * .1)}>' + ''.join(g) + '</g>')
        ry += hgt + 4
    yb = max(ry, top + 162 + 4 * 29) + 46
    s.append(M(L, yb, 'Also: CI/CD with Jest gates, 90%+ test coverage on critical modules, MongoDB Atlas tuning.', 16, mut, cls='in', extra=dl(.8)))
    H = yb + 46
    OUT['chatley' + sfx] = head(W, H, 'Building Chatley.ai at TribeFlow AI / ForthLogic AI: white-label platform, Jobber and Zendesk integrations, OpenAI and Gemini call intelligence, partner program.', bg) + ''.join(s) + '\n</svg>'

    # ---------- Füdii: second shipped product, real app screenshot on the right ----------
    W, H, L = 1200, 530, 64
    sx, sw = W - 64 - 300, 300
    s = [T(L, 100, f'Shipped <tspan fill="{acc}">Füdii</tspan> to Google Play.', 46, ink, 100, 700, cls='in', extra='letter-spacing="-1.2"')]
    lines = wrap('An AI food tracker, also built at TribeFlow AI / ForthLogic AI. Snap a plate, scan a barcode or say what you ate, and get calories and protein back. A GLP-1 mode is next.', 21, sx - L - 70)
    for j, l in enumerate(lines): s.append(T(L, 150 + j * 31, esc(l), 21, mut, cls='in', extra=dl(.1)))
    y = 150 + len(lines) * 31 + 34
    s.append(f'<rect x="{L}" y="{y}" width="{sx - L - 70}" height="1" fill="{rule}"/>')
    feats = [('Photo', 'one picture becomes calories, protein, carbs and fat'), ('Barcode', 'packaged food in seconds'), ('Voice', 'say what you ate, it finds the foods')]
    for i, (k, v) in enumerate(feats):
        yy = y + 44 + i * 40
        s.append(f'<g class="in" {dl(.25 + i * .08)}>' + T(L, yy, k, 21, ink, 100, 700) + T(L + 130, yy, esc(v), 19, mut) + '</g>')
    s.append(f'<g class="in" {dl(.55)}>' + M(L, H - 48, 'Live on Google Play', 16, acc, med=True) + arrow(L + width('Live on Google Play', 16, m=True) + 10, H - 60, 11, acc, 1.8) + '</g>')
    s.append(f'<g class="wipe" {dl(.2)}><image href="{FUDII}" x="{sx}" y="40" width="{sw}" height="{H - 40}" preserveAspectRatio="xMidYMin slice"/></g>')
    s.append(f'<rect x="{sx}" y="40" width="{sw}" height="{H - 40}" fill="none" stroke="{rule}"/>')
    OUT['fudii' + sfx] = head(W, H, 'Shipped Füdii to Google Play: an AI food tracker built at TribeFlow AI / ForthLogic AI. Photo, barcode or voice logging turns meals into calories and protein.', bg) + ''.join(s) + '\n</svg>'

    # ---------- impact: the one cobalt block ----------
    W, H, L = 1200, 330, 64
    s = [M(L, 64, 'Measured in production', 15, c['acc_mut'], cls='in')]
    big = [('60', '%', 'shorter deploy cycle', 'CI/CD pipeline with Jest test gates')]
    small = [('30', '%', 'faster API responses', '15+ endpoints'),
             ('40', '%', 'fewer slow queries', 'MongoDB redesign'),
             ('98', '%', 'less video time', '4 hours to under 5 min')]
    n, u, a, b = big[0]
    s.append(f'<g class="in" {dl(.1)}>' + T(L - 8, 250, f'{n}<tspan font-size="96">{u}</tspan>', 210, c['on_acc'], 70, 800, extra='letter-spacing="-6"') +
             T(L, 290, a, 19, c['on_acc'], 100, 600) + '</g>')
    for i, (n, u, a, b) in enumerate(small):
        x = 460 + i * 232
        s.append(f'<g class="in" {dl(.25 + i * .1)}><rect x="{x - 24}" y="112" width="1" height="190" fill="{c["acc_mut"]}" opacity=".45"/>' +
                 T(x, 200, f'{n}<tspan font-size="48">{u}</tspan>', 96, c['on_acc'], 70, 800, extra='letter-spacing="-3"') +
                 T(x, 248, esc(a), 18, c['on_acc'], 100, 600) + M(x, 278, esc(b), 14, c['acc_mut']) + '</g>')
    OUT['impact' + sfx] = head(W, H, 'Measured in production: 60% shorter deploy cycle, 30% faster API responses, 40% fewer slow queries, 98% less video production time.', PANEL) + ''.join(s) + '\n</svg>'

    # ---------- founder builds ----------
    W, L = 1200, 64
    s = [T(L, 92, 'What I build after hours.', 46, ink, 100, 700, cls='in', extra='letter-spacing="-1.2"')]
    items = [('Zaamin', 'Every order, guaranteed to the door.', 'Multi-tenant SaaS that rescues failed cash-on-delivery orders over WhatsApp, AI voice calls and SMS, then books the fix with the courier.',
              'TypeScript monorepo / Postgres / Redis / Python voice agent / AWS'),
             ('Pakka', 'Your weekly game happens, and nobody fronts the money.', 'Sports app for Pakistan. Captains run a weekly game, players tap in or out from a WhatsApp link, subs fill the gaps and venues get a booking desk.',
              'Mobile + web / H3 geo matching / WhatsApp flows / Urdu and English')]
    y = 132
    for i, (nm, tag, dsc, stack) in enumerate(items):
        s.append(f'<rect x="{L}" y="{y}" width="{W - 2 * L}" height="{2.5 if i == 0 else 1}" fill="{ink if i == 0 else rule}"/>')
        g = [T(L - 4, y + 132, nm, 120, ink, 62, 800, extra='letter-spacing="-3"'), M(L, y + 172, 'Private repo, in progress', 14.5, mut)]
        tx, tw_ = 500, W - L - 500
        g.append(T(tx, y + 58, esc(tag), 22, acc, 100, 650))
        dlines = wrap(dsc, 19, tw_)
        for j, l in enumerate(dlines): g.append(T(tx, y + 96 + j * 28, esc(l), 19, ink))
        g.append(M(tx, y + 96 + len(dlines) * 28 + 20, esc(stack), 14.5, mut))
        s.append(f'<g class="in" {dl(.15 + i * .15)}>' + ''.join(g) + '</g>')
        y += 236
    H = y + 20
    OUT['founder' + sfx] = head(W, H, 'What I build after hours: Zaamin, multi-tenant SaaS that rescues failed cash-on-delivery orders. Pakka, a sports app for Pakistan run from WhatsApp.', bg) + ''.join(s) + '\n</svg>'

    # ---------- stack: one typographic block ----------
    W, L = 1200, 64
    groups = [('Frontend', 'React Next.js TypeScript Redux Tailwind Three.js'), ('Backend', 'Node.js Express MongoDB PostgreSQL Prisma GraphQL Socket.IO'),
              ('AI', 'OpenAI_Agents_SDK Gemini Vercel_AI_SDK RAG Tool_calling TensorFlow.js MediaPipe'),
              ('Cloud', 'AWS Azure Docker Kubernetes GitHub_Actions Vercel Render'), ('Platforms', 'Stripe Twilio Firebase Supabase Auth0')]
    s = [T(L, 92, 'Tools I reach for.', 46, ink, 100, 700, cls='in', extra='letter-spacing="-1.2"')]
    size, lh, x, y, maxx = 26, 42, L, 160, W - L
    sp = width(' ', size)
    toks = []
    for g, items in groups:
        toks.append((g, True))
        toks += [(t.replace('_', ' '), False) for t in items.split()]
    k = 0
    for t, cat in toks:
        wt = width(t, size, 100, 700 if cat else 400) if not cat else width(t, 15, m=True)
        if x + wt > maxx: x, y = L, y + lh
        if cat:
            if x > L: x += 14
            s.append(M(x, y - 3, esc(t), 15, acc, med=True, cls='in', extra=dl(.1 + k * .012)))
            x += wt + 14
        else:
            s.append(T(x, y, esc(t), size, ink, 100, 450, cls='in', extra=dl(.1 + k * .012)))
            x += wt + sp * 1.3
        k += 1
    y += 56
    s.append(f'<rect x="{L}" y="{y}" width="{W - 2 * L}" height="1" fill="{rule}"/>')
    y += 46
    certs = [('AZ-104', 'Azure Administrator Associate'), ('AZ-900', 'Azure Fundamentals'), ('Redis', 'Associate Cloud Operator'), ('Aspire', 'Leaders Program, Cohort 4')]
    for i, (code, what) in enumerate(certs):
        cx = L + i * 268
        s.append(f'<g class="in" {dl(.6 + i * .06)}>' + T(cx, y, code, 30, acc, 100, 800, extra='letter-spacing="-.6"') + T(cx, y + 30, esc(what), 16, mut) + '</g>')
    H = y + 62
    OUT['stack' + sfx] = head(W, H, 'Tools I reach for: React, Next.js, TypeScript, Node.js, Express, MongoDB, PostgreSQL, OpenAI Agents SDK, Gemini, RAG, AWS, Azure, Docker, Kubernetes. Certified Azure Administrator Associate (AZ-104), Azure Fundamentals (AZ-900), Redis Associate Cloud Operator; Aspire Leaders Program.', bg) + ''.join(s) + '\n</svg>'

for th in THEMES: build(th)

# ---------- embed subset fonts and write ----------
def sub_face(path, text, family, extra=''):
    f = TTFont(path)
    o = subset.Options(flavor='woff2', layout_features=['kern', 'liga']); o.notdef_outline = True
    s = subset.Subsetter(o); s.populate(text=text); s.subset(f)
    b = io.BytesIO(); f.flavor = 'woff2'; f.save(b)
    return "@font-face{font-family:'%s';src:url(data:font/woff2;base64,%s) format('woff2');%s}" % (family, base64.b64encode(b.getvalue()).decode(), extra)

for f in os.listdir('img'):
    if f.endswith('.svg'): os.remove(os.path.join('img', f))
for name, svg in OUT.items():
    body = re.sub(r'<style>.*?</style>', '', svg, flags=re.S)
    text = html.unescape(''.join(re.findall(r'>([^<>]+)<', body))) + ' .%'
    css = (sub_face('fonts/Archivo.ttf', text, 'AR', 'font-weight:100 900;font-stretch:62% 125%') +
           sub_face('fonts/PlexMono.ttf', text, 'PM', 'font-weight:400') + sub_face('fonts/PlexMonoMed.ttf', text, 'PM', 'font-weight:500'))
    open(f'img/{name}.svg', 'w', encoding='utf-8').write(svg.replace('/*FONTS*/', css))
    print(f'img/{name}.svg', round(len(svg) / 1024), 'KB +fonts')
