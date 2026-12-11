# Draws the profile README cards into img/, a light and a dark version of each, with subset fonts embedded.
# Run: pip install fonttools brotli && python draw.py
# Needs in fonts/ (SIL Open Font License, from github.com/google/fonts): Geist.ttf and GeistMono.ttf (variable).
# Look: a hardware display panel. Dot-matrix figures are drawn as circles from the 5x7 font below, so they
# can light up dot by dot. Edit the copy in build() and rerun.
import base64, html, io, os, re
from functools import lru_cache
from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

THEMES = {
    'light': dict(bg='#efefeb', ink='#121212', mut='#62626a', rule='#cfcfc9', acc='#cc3520', off='#e5e5e0', inv='#121212', on_inv='#efefeb', inv_mut='#9a9a9e'),
    'dark':  dict(bg='#0f0f0f', ink='#ededea', mut='#9a9aa0', rule='#2a2a2a', acc='#ff5a40', off='#191919', inv='#ededea', on_inv='#0f0f0f', inv_mut='#55555b'),
}
os.makedirs('img', exist_ok=True)

# ---------- 5x7 dot-matrix font ----------
GLYPHS = {
    'A': '01110 10001 10001 11111 10001 10001 10001', 'B': '11110 10001 10001 11110 10001 10001 11110',
    'C': '01110 10001 10000 10000 10000 10001 01110', 'D': '11110 10001 10001 10001 10001 10001 11110',
    'E': '11111 10000 10000 11110 10000 10000 11111', 'F': '11111 10000 10000 11110 10000 10000 10000',
    'G': '01110 10001 10000 10111 10001 10001 01111', 'H': '10001 10001 10001 11111 10001 10001 10001',
    'I': '01110 00100 00100 00100 00100 00100 01110', 'K': '10001 10010 10100 11000 10100 10010 10001',
    'L': '10000 10000 10000 10000 10000 10000 11111', 'M': '10001 11011 10101 10101 10001 10001 10001',
    'N': '10001 10001 11001 10101 10011 10001 10001', 'O': '01110 10001 10001 10001 10001 10001 01110',
    'P': '11110 10001 10001 11110 10000 10000 10000', 'R': '11110 10001 10001 11110 10100 10010 10001',
    'S': '01111 10000 10000 01110 00001 00001 11110', 'T': '11111 00100 00100 00100 00100 00100 00100',
    'U': '10001 10001 10001 10001 10001 10001 01110', 'Z': '11111 00001 00010 00100 01000 10000 11111',
    '0': '01110 10001 10011 10101 11001 10001 01110', '1': '00100 01100 00100 00100 00100 00100 01110',
    '2': '01110 10001 00001 00010 00100 01000 11111', '3': '11111 00010 00100 00010 00001 10001 01110',
    '4': '00010 00110 01010 10010 11111 00010 00010', '5': '11111 10000 11110 00001 00001 10001 01110',
    '6': '00110 01000 10000 11110 10001 10001 01110', '7': '11111 00001 00010 00100 01000 01000 01000',
    '8': '01110 10001 10001 01110 10001 10001 01110', '9': '01110 10001 10001 01111 00001 00010 01100',
    '%': '11000 11001 00010 00100 01000 10011 00011', '-': '00000 00000 00000 11111 00000 00000 00000',
    '.': '00 00 00 00 00 11 11', ' ': '000 000 000 000 000 000 000',
}

def dm_cols(text): return sum(len(GLYPHS[ch].split()[0]) for ch in text) + len(text) - 1

def dots(x, y, text, p, on, off=None, d0=0.0, step=.012, accent=None):
    """Dot-matrix text with its top-left at (x, y), pitch p. Lit dots pop in column by column; unlit dots (off)
    give the LED-panel look. accent maps a character index to another colour (e.g. the final full stop)."""
    out, col, r = [], 0, p * .46
    for i, ch in enumerate(text):
        rows = GLYPHS[ch].split(); w = len(rows[0])
        for c in range(w + (1 if i < len(text) - 1 else 0)):
            for rr in range(7):
                cx, cy = x + (col + c) * p + p / 2, y + rr * p + p / 2
                if c < w and rows[rr][c] == '1':
                    fill = (accent or {}).get(i, on)
                    out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{fill}" class="d" style="animation-delay:{d0 + (col + c) * step:.3f}s"/>')
                elif off:
                    out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{off}"/>')
        col += w + 1
    return ''.join(out)

# ---------- text type ----------
@lru_cache(None)
def face_at(path, wght):
    return instancer.instantiateVariableFont(TTFont(path), {'wght': wght})

def width(text, size, wght=400, m=False):
    f = face_at('fonts/GeistMono.ttf' if m else 'fonts/Geist.ttf', wght)
    cmap, hm, upm = f.getBestCmap(), f['hmtx'], f['head'].unitsPerEm
    return sum(hm[cmap.get(ord(c), cmap[ord('n')])][0] for c in text) * size / upm

def wrap(text, size, maxw, wght=400, m=False):
    lines, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if width(t, size, wght, m) > maxw and cur: lines.append(cur); cur = w
        else: cur = t
    return lines + [cur]

def esc(s): return html.escape(s, quote=False)

def T(x, y, s, size, fill, wght=400, anchor='start', cls='', extra='', ls=None):
    l = f' letter-spacing="{ls}"' if ls is not None else ''
    return f'<text x="{x:.1f}" y="{y:.1f}" class="g {cls}" font-size="{size}" font-weight="{wght}" fill="{fill}" text-anchor="{anchor}"{l} {extra}>{s}</text>'

def M(x, y, s, size, fill, wght=400, anchor='start', cls='', extra=''):
    return f'<text x="{x:.1f}" y="{y:.1f}" class="gm {cls}" font-size="{size}" font-weight="{wght}" fill="{fill}" text-anchor="{anchor}" {extra}>{s}</text>'

def arrow(x, y, s, color, sw=2):
    return f'<path d="M{x:.1f} {y + s:.1f} L{x + s:.1f} {y:.1f} M{x + s * .3:.1f} {y:.1f} H{x + s:.1f} V{y + s * .7:.1f}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="square"/>'

def dl(s): return f'style="animation-delay:{s:.2f}s"'

def head(w, h, label, bg, css=''):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{html.escape(label)}">
<style>
/*FONTS*/
.g{{font-family:'G',Helvetica,Arial,sans-serif}}
.gm{{font-family:'GM',ui-monospace,Menlo,Consolas,monospace}}
.d{{transform-box:fill-box;transform-origin:center;animation:dot .4s cubic-bezier(.2,.9,.3,1.5) both}}
@keyframes dot{{from{{opacity:0;transform:scale(.2)}}}}
.in{{animation:in .8s cubic-bezier(.16,1,.3,1) both}}
@keyframes in{{from{{opacity:0;transform:translateY(10px)}}}}
.pulse{{transform-box:fill-box;transform-origin:center;animation:pulse 2s ease-out infinite}}
@keyframes pulse{{from{{opacity:.6;transform:scale(1)}}to{{opacity:0;transform:scale(2.8)}}}}
{css}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
''' + (f'<rect width="{w}" height="{h}" fill="{bg}"/>\n' if bg else '')

def title(x, y, s, ink): return T(x, y, s, 44, ink, 600, cls='in', ls=-1.4)

OUT = {}

def build(theme):
    c = THEMES[theme]; bg, ink, mut, rule, acc, off = c['bg'], c['ink'], c['mut'], c['rule'], c['acc'], c['off']
    sfx = '' if theme == 'light' else '-dark'
    W, L = 1200, 64

    # ---------- hero: the name as a lit LED panel ----------
    name = 'ZAEEM NADEEM.'
    p = (W - 2 * L) / dm_cols(name)
    top = 112
    s = [M(L, 74, 'AI engineer and full stack developer', 15, mut, cls='in')]
    st = 'Open to remote roles'; sw = width(st, 15, m=True)
    s.append(f'<g class="in" {dl(.9)}><circle cx="{W - L - sw - 16:.1f}" cy="69" r="5" fill="{acc}" class="pulse"/><circle cx="{W - L - sw - 16:.1f}" cy="69" r="5" fill="{acc}"/>'
             + M(W - L, 74, st, 15, ink, 500, anchor='end') + '</g>')
    s.append(dots(L, top, name, p, ink, off, d0=.15, accent={len(name) - 1: acc}))
    ys = top + 7 * p + 64
    for j, l in enumerate(wrap('I turn “add AI to the product” into systems that hold up in production.', 30, W - 2 * L, 450)):
        s.append(T(L, ys + j * 40, esc(l), 30, ink, 450, cls='in', extra=dl(.9), ls=-.6)); yl = ys + j * 40
    H = yl + 58
    OUT['hero' + sfx] = head(W, H, 'Zaeem Nadeem. AI engineer and full stack developer. I turn add AI to the product into systems that hold up in production. Open to remote roles.', bg) + ''.join(s) + '\n</svg>'

    # ---------- links ----------
    for key, label, note in [('portfolio', 'Portfolio', ''), ('linkedin', 'LinkedIn', '3.7k followers'), ('email', 'Email', '')]:
        lw = width(label, 20, 600); nw = width(note, 14, m=True) + 12 if note else 0
        bw = int(lw + nw + 56)
        OUT[f'link-{key}' + sfx] = head(bw, 52, f'{label} {note}'.strip(), None) + T(0, 30, label, 20, ink, 600) + \
            (M(lw + 12, 29, note, 14, mut) if note else '') + arrow(lw + nw + 12, 15, 11, acc, 2) + \
            f'<rect x="0" y="46" width="{bw - 14}" height="2" fill="{ink}"/>\n</svg>'

    # ---------- how I work: his principles, each backed by his own story ----------
    s = [title(L, 92, 'How I work.', ink)]
    rules = [('I break things on purpose until I know why they fail.', 'That is how a 45% score on a networking mock exam turned into a passed AZ-104.'),
             ('The boring parts are what keep AI working.', 'Query tuning, tests and CI/CD are why my features survive production, not just the demo.'),
             ('When something breaks, I fix it one small change at a time.', 'No big rewrites. It is how I got nine Google Playground games running, error by error.')]
    y = 132
    for i, (stm, proof) in enumerate(rules):
        s.append(f'<rect x="{L}" y="{y}" width="{W - 2 * L}" height="{2 if i == 0 else 1}" fill="{ink if i == 0 else rule}"/>')
        g, yy = [], y + 56
        for l in wrap(stm, 32, W - 2 * L - 60, 600):
            g.append(T(L + 60, yy, esc(l), 32, ink, 600, ls=-.8)); yy += 40
        g.append(dots(L, y + 28, str(i + 1), 5, acc))
        for l in wrap(proof, 19, W - 2 * L - 60):
            g.append(T(L + 60, yy + 4, esc(l), 19, mut)); yy += 28
        s.append(f'<g class="in" {dl(.12 + i * .12)}>' + ''.join(g) + '</g>')
        y = yy + 30
    H = y + 14
    OUT['how' + sfx] = head(W, H, 'How I work: I break things on purpose until I know why they fail. The boring parts, query tuning, tests and CI/CD, are what keep AI working. When something breaks, I fix it one small change at a time.', bg) + ''.join(s) + '\n</svg>'

    # ---------- work: what he built, the product only as a small label ----------
    s = [title(L, 92, "What I've built at work.", ink)]
    intro = wrap('Full stack developer at TribeFlow AI / ForthLogic AI since June 2025, mostly on Chatley.ai, a platform for AI phone agents.', 20, 900)
    for j, l in enumerate(intro): s.append(T(L, 132 + j * 30, esc(l), 20, mut, cls='in', extra=dl(.08)))
    rows = [('A white-label, multi-tenant platform', 'Agencies resell the product under their own brand and domain, all from one database.', 'Chatley.ai'),
            ('Jobber and Zendesk integrations', 'OAuth, webhooks and mid-call lookups, so voice agents act on real customer data.', 'Chatley.ai'),
            ('Call intelligence on OpenAI and Gemini', 'Summaries and insights on every call, used by live customers.', 'Chatley.ai'),
            ('A CI/CD pipeline with Jest gates', 'Replaced manual releases, with 90%+ test coverage on critical modules.', 'TribeFlow AI'),
            ('Features for Füdii', 'An AI food tracker, now live on Google Play.', 'Füdii')]
    y = 132 + len(intro) * 30 + 28
    dx, tw1, dw = 470, 380, 520
    for i, (t, dsc, ctx) in enumerate(rows):
        s.append(f'<rect x="{L}" y="{y}" width="{W - 2 * L}" height="{2 if i == 0 else 1}" fill="{ink if i == 0 else rule}"/>')
        tl, dlns = wrap(t, 21, tw1, 600), wrap(dsc, 18, dw)
        g = [T(L, y + 40 + j * 28, esc(l), 21, ink, 600) for j, l in enumerate(tl)]
        g += [T(dx, y + 40 + j * 27, esc(l), 18, mut) for j, l in enumerate(dlns)]
        g.append(M(W - L, y + 40, esc(ctx), 14, acc, 500, anchor='end'))
        s.append(f'<g class="in" {dl(.15 + i * .08)}>' + ''.join(g) + '</g>')
        y += 40 + max(len(tl) * 28, len(dlns) * 27) + 14
    y += 34
    s.append(M(L, y, 'Most of this code is private, so the numbers below are where it shows.', 15, mut, cls='in', extra=dl(.6)))
    H = y + 40
    OUT['work' + sfx] = head(W, H, "What I've built at work, at TribeFlow AI / ForthLogic AI since June 2025: a white-label multi-tenant platform, Jobber and Zendesk integrations, OpenAI and Gemini call intelligence, a CI/CD pipeline with Jest gates, and features for Füdii.", bg) + ''.join(s) + '\n</svg>'

    # ---------- numbers: a bento of dot-matrix figures ----------
    top, rh = 40, 176
    cw = (W - 2 * L) / 4
    s = [f'<rect x="{L}" y="{top}" width="{2 * cw:.1f}" height="{2 * rh}" fill="none" stroke="{rule}"/>',
         M(L + 30, top + 46, 'Measured in production', 14, mut, cls='in'),
         dots(L + 30, top + 84, '60%', 17, acc, d0=.1, step=.02),
         T(L + 30, top + 2 * rh - 64, 'shorter deploy cycle', 26, ink, 600, cls='in', extra=dl(.5), ls=-.5),
         T(L + 30, top + 2 * rh - 32, 'A CI/CD pipeline with Jest gates replaced manual releases.', 17, mut, cls='in', extra=dl(.55))]
    small = [(0, 0, '30%', 'faster API responses', '15+ Express endpoints', False),
             (1, 0, '40%', 'fewer slow queries', 'MongoDB schema redesign', False),
             (0, 1, '98%', 'less video production time', 'VideoGen, 4 hours to 5 min', False),
             (1, 1, '3.7K', 'LinkedIn followers', 'I write about what I learn', True)]
    for i, (cx_, cy_, val, lab, sub, inv) in enumerate(small):
        x, yy = L + (2 + cx_) * cw, top + cy_ * rh
        fg, sm = (c['on_inv'], c['inv_mut']) if inv else (ink, mut)
        s.append(f'<rect x="{x:.1f}" y="{yy}" width="{cw:.1f}" height="{rh}" fill="{c["inv"] if inv else "none"}" stroke="{c["inv"] if inv else rule}"/>')
        s.append(dots(x + 24, yy + 26, val, 9, acc if inv else fg, d0=.3 + i * .1))
        s.append(T(x + 24, yy + 124, esc(lab), 17, fg, 600, cls='in', extra=dl(.6 + i * .08)))
        s.append(M(x + 24, yy + 150, esc(sub), 12.5, sm, cls='in', extra=dl(.65 + i * .08)))
    H = top + 2 * rh + 40
    OUT['numbers' + sfx] = head(W, H, 'Measured in production: 60% shorter deploy cycle, 30% faster API responses, 40% fewer slow queries, 98% less video production time, 3.7K LinkedIn followers.', bg) + ''.join(s) + '\n</svg>'

    # ---------- on my own ----------
    s = [title(L, 92, 'What I build on my own.', ink)]
    items = [('ZAAMIN', 'Every order, guaranteed to the door.', 'Multi-tenant SaaS that rescues failed cash-on-delivery orders over WhatsApp, AI voice calls and SMS, then books the fix with the courier.',
              'TypeScript monorepo / Postgres / Redis / Python voice agent / AWS'),
             ('PAKKA', 'Your weekly game happens, and nobody fronts the money.', 'Sports app for Pakistan. Captains run a weekly game, players tap in or out from a WhatsApp link, subs fill the gaps and venues get a booking desk.',
              'Mobile + web / H3 geo matching / WhatsApp flows / Urdu and English')]
    y = 132
    for i, (nm, tag, dsc, stack) in enumerate(items):
        s.append(f'<rect x="{L}" y="{y}" width="{W - 2 * L}" height="{2 if i == 0 else 1}" fill="{ink if i == 0 else rule}"/>')
        g = [dots(L, y + 44, nm, 10, ink, d0=.2 + i * .2), M(L, y + 150, 'Private repo, in progress', 14, mut)]
        tx, tw_ = 500, W - L - 500
        g.append(T(tx, y + 58, esc(tag), 22, acc, 600))
        dlines = wrap(dsc, 19, tw_)
        for j, l in enumerate(dlines): g.append(T(tx, y + 94 + j * 28, esc(l), 19, ink))
        g.append(M(tx, y + 94 + len(dlines) * 28 + 20, esc(stack), 14, mut))
        s.append(f'<g class="in" {dl(.15 + i * .15)}>' + ''.join(g) + '</g>')
        y += 236
    s.append(M(L, y + 30, 'Public and pinned below: a RAG handbook generator and FitViz, an AR try-on that runs in the browser.', 15, mut, cls='in', extra=dl(.5)))
    H = y + 70
    OUT['founder' + sfx] = head(W, H, 'What I build on my own: Zaamin, multi-tenant SaaS that rescues failed cash-on-delivery orders. Pakka, a sports app for Pakistan run from WhatsApp. Plus a public RAG handbook generator and FitViz.', bg) + ''.join(s) + '\n</svg>'

    # ---------- stack: an LED ticker (two rows, opposite directions), static list under reduced motion ----------
    rows_ = ['OPENAI AGENTS SDK / GEMINI / VERCEL AI SDK / RAG / TOOL CALLING / NODE.JS / EXPRESS / MONGODB / POSTGRESQL / PRISMA / GRAPHQL / SOCKET.IO / ',
             'REACT / NEXT.JS / TYPESCRIPT / REDUX / TAILWIND / THREE.JS / AWS / AZURE / DOCKER / KUBERNETES / GITHUB ACTIONS / VERCEL / STRIPE / TWILIO / ']
    s = [title(L, 92, 'Tools I reach for.', ink)]
    py, ph = 128, 132
    s.append(f'<defs><clipPath id="panel"><rect x="{L}" y="{py}" width="{W - 2 * L}" height="{ph}"/></clipPath>'
             f'<pattern id="grille" width="4" height="4" patternUnits="userSpaceOnUse"><path d="M0 0H4V4H0Z M2 .6A1.4 1.4 0 1 0 2.001 .6Z" fill="{c["inv"]}" fill-rule="evenodd"/></pattern></defs>')
    s.append(f'<rect x="{L}" y="{py}" width="{W - 2 * L}" height="{ph}" fill="{c["inv"]}"/>')
    css = ''
    tick = ['<g clip-path="url(#panel)" class="tick">']
    for r, txt in enumerate(rows_):
        tw_ = width(txt, 24, 600, m=True)
        d = 'l' if r == 0 else 'r'
        css += f'.t{d}{{animation:t{d} {tw_ / 40:.0f}s linear infinite}}@keyframes t{d}{{' + (f'to{{transform:translateX(-{tw_:.0f}px)}}' if r == 0 else f'from{{transform:translateX(-{tw_:.0f}px)}}') + '}'
        tick.append(f'<g class="t{d}">' + M(L + 20, py + 54 + r * 50, esc(txt * 3), 24, acc if r == 0 else c['on_inv'], 600) + '</g>')
    tick.append(f'<rect x="{L}" y="{py}" width="{W - 2 * L}" height="{ph}" fill="url(#grille)" opacity=".55"/></g>')
    still = ['<g class="still">']
    for j, l in enumerate(wrap('OpenAI Agents SDK, Gemini, Vercel AI SDK, RAG, tool calling, Node.js, Express, MongoDB, PostgreSQL, Prisma, GraphQL, React, Next.js, TypeScript, Tailwind, AWS, Azure, Docker, Kubernetes, GitHub Actions', 19, W - 2 * L - 48, m=True)):
        still.append(M(L + 24, py + 38 + j * 30, esc(l), 19, c['on_inv']))
    still.append('</g>')
    s += tick + still
    css += '.still{display:none}@media (prefers-reduced-motion:reduce){.tick{display:none}.still{display:inline}}'
    y = py + ph + 64
    certs = [('AZ-104', 'Azure Administrator Associate'), ('AZ-900', 'Azure Fundamentals'), ('REDIS', 'Associate Cloud Operator'), ('ASPIRE', 'Leaders Program, Cohort 4')]
    for i, (code, what) in enumerate(certs):
        cx_ = L + i * 268
        s.append(dots(cx_, y - 38, code, 6, ink, d0=.3 + i * .1, step=.008))
        s.append(T(cx_, y + 24, esc(what), 15, mut, cls='in', extra=dl(.5 + i * .06)))
    H = y + 60
    OUT['stack' + sfx] = head(W, H, 'Tools I reach for: OpenAI Agents SDK, Gemini, Vercel AI SDK, RAG, tool calling, Node.js, Express, MongoDB, PostgreSQL, React, Next.js, TypeScript, AWS, Azure, Docker, Kubernetes, GitHub Actions. Certified Azure Administrator Associate (AZ-104), Azure Fundamentals (AZ-900), Redis Associate Cloud Operator; Aspire Leaders Program.', bg, css) + ''.join(s) + '\n</svg>'

for th in THEMES: build(th)

# ---------- embed subset fonts and write ----------
def sub_face(path, text, family):
    f = TTFont(path)
    o = subset.Options(flavor='woff2', layout_features=['kern', 'liga']); o.notdef_outline = True
    s = subset.Subsetter(o); s.populate(text=text); s.subset(f)
    b = io.BytesIO(); f.flavor = 'woff2'; f.save(b)
    return "@font-face{font-family:'%s';src:url(data:font/woff2;base64,%s) format('woff2');font-weight:100 900}" % (family, base64.b64encode(b.getvalue()).decode())

for f in os.listdir('img'):
    if f.endswith('.svg'): os.remove(os.path.join('img', f))
for name, svg in OUT.items():
    body = re.sub(r'<style>.*?</style>', '', svg, flags=re.S)
    text = html.unescape(''.join(re.findall(r'>([^<>]+)<', body))) + ' .%'
    css = sub_face('fonts/Geist.ttf', text, 'G') + sub_face('fonts/GeistMono.ttf', text, 'GM')
    open(f'img/{name}.svg', 'w', encoding='utf-8').write(svg.replace('/*FONTS*/', css))
    print(f'img/{name}.svg', round(len(svg) / 1024), 'KB +fonts')
