# Draws every card of the profile README into img/ with subset fonts embedded, so GitHub shows the real type.
# Run: pip install fonttools brotli && python draw.py  (put SpaceGrotesk.ttf + JetBrainsMono.ttf from github.com/google/fonts in fonts/)
# Edit the text in this file, rerun, commit img/. Fonts: Space Grotesk + JetBrains Mono (SIL Open Font License).
import base64, html, io, os, re
from fontTools import subset
from fontTools.ttLib import TTFont

BG, CARD, LINE, TXT, MUT, DIM, ACC, INK, BLUE = '#0a0c0f', '#0f1216', '#232a33', '#eef1f4', '#9aa3ad', '#5d6670', '#4ff0b0', '#05140d', '#8ab4ff'
FONTS = {'SG': 'fonts/SpaceGrotesk.ttf', 'JB': 'fonts/JetBrainsMono.ttf'}
os.makedirs('img', exist_ok=True)
_tt = {k: TTFont(v) for k, v in FONTS.items()}

def tw(text, size, f='SG', bold=False):
    """Text width in px from the font's own advances (default instance; bold SG runs ~4% wider)."""
    t = _tt[f]; cmap = t.getBestCmap(); hm = t['hmtx']; upm = t['head'].unitsPerEm
    w = sum(hm[cmap.get(ord(c), cmap[ord('n')])][0] for c in text) * size / upm
    return w * (1.04 if bold and f == 'SG' else 1)

def esc(s): return html.escape(s, quote=False)

def head(w, h, label, css=''):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{html.escape(label)}">
<style>
/*FONTS*/
.s{{font-family:'SG',-apple-system,'Segoe UI',Helvetica,Arial,sans-serif}}
.m{{font-family:'JB',ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}}
.up{{animation:up .8s cubic-bezier(.2,.8,.2,1) both}}
@keyframes up{{from{{opacity:0;transform:translateY(14px)}}}}
.fade{{animation:fade .6s ease both}}@keyframes fade{{from{{opacity:0}}}}
.blink{{animation:blink 1.05s steps(1) infinite}}@keyframes blink{{50%{{opacity:0}}}}
.pulse{{transform-box:fill-box;transform-origin:center;animation:pulse 2s ease-out infinite}}
@keyframes pulse{{from{{opacity:.7;transform:scale(1)}}to{{opacity:0;transform:scale(2.6)}}}}
{css}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<defs><pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24 0H0V24" fill="none" stroke="#151a20" stroke-width="1"/></pattern></defs>
'''

def card(w, h, grid=True):
    return (f'<rect width="{w}" height="{h}" rx="20" fill="{CARD}"/>' + (f'<rect width="{w}" height="{h}" rx="20" fill="url(#grid)"/>' if grid else '') +
            f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="19.5" fill="none" stroke="{LINE}"/>')

def d(s): return f'style="animation-delay:{s:.2f}s"'

def chip(x, y, t, hot=False, size=14, delay=0):
    cw = tw(t, size, 'JB') + 28
    s = (f'<g class="up" {d(delay)}><rect x="{x:.0f}" y="{y}" width="{cw:.0f}" height="34" rx="17" fill="{"#0f2a20" if hot else "#141920"}" stroke="{ACC if hot else "#2a323c"}"/>'
         f'<text x="{x + 14:.0f}" y="{y + 22}" class="m" font-size="{size}" fill="{ACC if hot else "#d6dbe0"}">{esc(t)}</text></g>')
    return s, cw

def heading(x, y, title, sub='', delay=0):
    s = f'<text x="{x}" y="{y}" class="s up" font-size="30" font-weight="700" letter-spacing="-.8" fill="{TXT}" {d(delay)}>{esc(title)}</text>'
    if sub: s += f'<text x="{x + tw(title, 30, bold=True) - .8 * len(title) + 16:.0f}" y="{y}" class="m fade" font-size="13" fill="{DIM}" {d(delay + .2)}>{esc(sub)}</text>'
    return s

OUT = {}
def save(name, svg): OUT[name] = svg

# ---------- hero ----------
MARK = f'''<rect x="0" y="0" width="150" height="150" rx="34" fill="#0f2a20" stroke="{ACC}" stroke-width="2"/>
<path d="M42 46 H108 L42 104 H108" fill="none" stroke="{ACC}" stroke-width="11" stroke-linecap="round" stroke-linejoin="round"/>
<circle cx="42" cy="46" r="9" fill="{CARD}" stroke="{ACC}" stroke-width="5"/><circle cx="108" cy="104" r="9" fill="{CARD}" stroke="{ACC}" stroke-width="5"/>
<circle cx="75" cy="75" r="6" fill="{TXT}"/>'''
W, H = 1200, 330
hi = "Hi, I'm "
x0 = 236
chips, cx = [], x0
for i, (t, hot) in enumerate([('AI agents', 1), ('RAG pipelines', 1), ('MERN + Next.js', 0), ('Azure AZ-104', 0)]):
    s, cw = chip(cx, 238, t, hot, delay=.55 + i * .08); chips.append(s); cx += cw + 10
pill_t = 'open to remote roles'; pw = tw(pill_t, 14, 'JB') + 50
save('hero', head(W, H, "Hi, I'm Zaeem. Full stack developer. I ship AI agents and RAG pipelines to production.",
  '.mark{transform-box:fill-box;transform-origin:center;animation:mk .9s cubic-bezier(.34,1.56,.64,1) both}@keyframes mk{from{opacity:0;transform:scale(.7) rotate(-8deg)}}') + card(W, H) + f'''
<g transform="translate(48,60)"><g class="mark">{MARK}</g></g>
<text x="{x0}" y="122" class="s up" font-size="66" font-weight="700" letter-spacing="-2.2" fill="{TXT}" {d(.1)}>{esc(hi)}<tspan fill="{ACC}">Zaeem</tspan></text>
<rect x="{x0 + tw(hi + 'Zaeem', 66, bold=True) - 2.2 * 13 + 10:.0f}" y="74" width="8" height="52" fill="{ACC}" class="blink"/>
<text x="{x0 + 2}" y="172" class="s up" font-size="24" fill="#c9d0d6" {d(.25)}>Full stack developer. I ship AI agents and RAG pipelines to production.</text>
<text x="{x0 + 2}" y="208" class="m up" font-size="15" fill="{MUT}" {d(.35)}>Multan, Pakistan  ·  ForthLogic AI  ·  building Chatley.ai for US clients</text>
{''.join(chips)}
<g class="fade" {d(.9)}><rect x="{W - 40 - pw:.0f}" y="36" width="{pw:.0f}" height="36" rx="18" fill="#0f2a20" stroke="#1f5a43"/>
<circle cx="{W - 40 - pw + 22:.0f}" cy="54" r="5" fill="{ACC}" class="pulse"/><circle cx="{W - 40 - pw + 22:.0f}" cy="54" r="5" fill="{ACC}"/>
<text x="{W - 40 - pw + 36:.0f}" y="59" class="m" font-size="14" fill="{ACC}">{pill_t}</text></g>
</svg>''')

# ---------- link buttons ----------
for name, label, sub, hot in [('btn-portfolio', 'Portfolio', 'zaeemforge ↗', 1), ('btn-linkedin', 'LinkedIn', '', 0), ('btn-email', 'Email', '', 0), ('btn-repos', 'Repositories', '', 0)]:
    bw = int(tw(label, 16, 'JB') + (tw(sub, 13, 'JB') + 12 if sub else 0) + 40)
    fg, bg, bd = (INK, ACC, ACC) if hot else (TXT, '#141920', '#2a323c')
    save(name, head(bw, 46, label) + f'''<rect x="1" y="1" width="{bw-2}" height="44" rx="12" fill="{bg}" stroke="{bd}"/>
<text x="20" y="29" class="m" font-size="16" font-weight="700" fill="{fg}">{esc(label)}{f'<tspan font-weight="400" fill="#0d3b2a" font-size="13" dx="12">{esc(sub)}</tspan>' if sub else ''}</text>
</svg>''')

# ---------- impact ----------
tiles = [('60%', 'shorter deploy cycle', 'CI/CD pipeline + Jest gates', 60),
         ('30%', 'faster API responses', 'across 15+ Express endpoints', 30),
         ('40%', 'fewer slow queries', 'schema redesign, N+1 removed', 40),
         ('98%', 'less video production time', '4 hours down to under 5 min', 98)]
W, H = 1200, 290
tw_, gap, ty = 264, 16, 92
parts = [heading(48, 62, 'Shipped impact', 'measured in production', .05)]
for i, (num, what, how, pct) in enumerate(tiles):
    x = 48 + i * (tw_ + gap); hot = i == 0
    fill, fg, sub, bar_bg = (ACC, INK, '#0d3b2a', '#3cc890') if hot else ('#121820', TXT, MUT, '#1d242d')
    parts.append(f'''<g class="up" {d(.15 + i * .1)}><rect x="{x}" y="{ty}" width="{tw_}" height="160" rx="16" fill="{fill}" stroke="{fill if hot else LINE}"/>
<text x="{x + 22}" y="{ty + 62}" class="s" font-size="54" font-weight="700" letter-spacing="-2" fill="{fg}">{num}</text>
<text x="{x + 22}" y="{ty + 94}" class="s" font-size="17" font-weight="600" fill="{fg}">{esc(what)}</text>
<text x="{x + 22}" y="{ty + 118}" class="m" font-size="12" fill="{sub}">{esc(how)}</text>
<rect x="{x + 22}" y="{ty + 134}" width="{tw_ - 44}" height="5" rx="2.5" fill="{bar_bg}"/>
<rect x="{x + 22}" y="{ty + 134}" width="{(tw_ - 44) * pct / 100:.0f}" height="5" rx="2.5" fill="{INK if hot else ACC}" class="bar" {d(.5 + i * .12)}/></g>''')
save('impact', head(W, H, 'Shipped impact: 60% shorter deploy cycle, 30% faster API responses, 40% fewer slow MongoDB queries, 98% less video production time.',
  '.bar{transform-box:fill-box;transform-origin:left;animation:bar 1.2s cubic-bezier(.2,.8,.2,1) both}@keyframes bar{from{transform:scaleX(0)}}') + card(W, H) + ''.join(parts) + '\n</svg>')

# ---------- agent run (terminal) ----------
L = [('cmd', '$', 'agent run "introduce zaeem"', ''),
     ('tool', '↳', 'read_resume()', 'ok · 41ms'),
     ('tool', '↳', 'fetch_github("Zaeem-Nadeem")', 'ok · 118ms'),
     ('tool', '↳', 'retrieve(query="what does he ship", top_k=4)', '4 chunks'),
     ('gap', '', '', ''),
     ('out', '→', 'Full stack developer at ForthLogic AI, building Chatley.ai (AI voice agents).', ''),
     ('out', '→', 'Ships platform, integrations and AI features end to end, Node to React.', ''),
     ('out', '→', 'Lately: white-label reseller system, Jobber + Zendesk integrations.', ''),
     ('out', '→', 'Looking for: a remote, full-time SaaS or AI role.', ''),
     ('gap', '', '', ''),
     ('done', '✓', 'done in 1.3s · 3 tool calls · ready to talk', '')]
W, y, rows = 1200, 112, []
step = 0
for kind, p, t, note in L:
    if kind == 'gap': y += 14; continue
    dl = .5 + step * .32; step += 1
    pc = {'cmd': ACC, 'tool': BLUE, 'out': MUT, 'done': ACC}[kind]
    tc = {'cmd': TXT, 'tool': '#c4d6ff', 'out': '#dfe4e8', 'done': ACC}[kind]
    fw = '700' if kind in ('cmd', 'done') else '400'
    xi = 84 if kind == 'tool' else 56
    row = f'<g class="ty" {d(dl)}><text x="{xi}" y="{y}" class="m" font-size="17" font-weight="700" fill="{pc}">{p}</text><text x="{xi + 26}" y="{y}" class="m" font-size="17" font-weight="{fw}" fill="{tc}">{esc(t)}</text>'
    if note: row += f'<text x="{W - 56}" y="{y}" class="m" font-size="14" fill="{DIM}" text-anchor="end">{esc(note)}</text>'
    rows.append(row + '</g>'); y += 34
rows.append(f'<g class="ty" {d(.5 + step * .32)}><text x="56" y="{y + 8}" class="m" font-size="17" font-weight="700" fill="{ACC}">$</text><rect x="82" y="{y - 7}" width="10" height="20" fill="{ACC}" class="blink"/></g>')
H = y + 46
save('agent', head(W, H, 'Agent run introducing Zaeem: full stack developer at ForthLogic AI shipping Chatley.ai; builds AI agents, tool calling and RAG pipelines on OpenAI and Gemini; lately a white-label multi-tenant reseller platform; looking for a remote full-time SaaS or AI role.',
  '.ty{animation:ty .45s steps(12) both}@keyframes ty{from{opacity:0;clip-path:inset(0 100% 0 0)}to{clip-path:inset(0 0 0 0)}}') + card(W, H, grid=False) + f'''
<rect x="1" y="1" width="{W-2}" height="50" rx="19" fill="#12161b"/><rect x="1" y="32" width="{W-2}" height="19" fill="#12161b"/><line x1="1" y1="51" x2="{W-1}" y2="51" stroke="{LINE}"/>
<circle cx="30" cy="26" r="6.5" fill="#ff6b6b"/><circle cx="52" cy="26" r="6.5" fill="#ffd166"/><circle cx="74" cy="26" r="6.5" fill="{ACC}"/>
<text x="{W/2:.0f}" y="31" class="m" font-size="13" fill="{DIM}" text-anchor="middle">zaeem@agent: ~/profile</text>
{''.join(rows)}
</svg>''')

# ---------- Chatley.ai (main work) ----------
WORK = [('PLATFORM', 'White-label reseller system', ['Agencies resell Chatley under their own brand,', 'domain and prices. Single-DB multi-tenant.'], ['multi-tenant', 'custom domains', 'MongoDB']),
        ('INTEGRATIONS', 'CRM + helpdesk integrations', ['Mid-call, agents look up callers and create', 'customers in Jobber. Calls become Zendesk tickets.'], ['OAuth 2.0', 'webhooks', 'Jobber', 'Zendesk']),
        ('AI', 'Call intelligence', ['OpenAI + Gemini features on every call:', 'summaries and insights used by live customers.'], ['OpenAI', 'Gemini', 'tool calling']),
        ('GROWTH', 'Affiliate + partner program', ['Referral tracking, a commission ledger and', 'admin tooling for the partner program.'], ['ledger', 'cron jobs', 'admin UI'])]
W, tw2, th, gap = 1200, 544, 178, 16
cta = 'chatley.ai ↗'; cw_ = tw(cta, 14, 'JB') + 32
parts = [f'<text x="48" y="54" class="m fade" font-size="12.5" letter-spacing="1.4" fill="{ACC}">NOW · FORTHLOGIC AI · FULL STACK DEVELOPER · 06/2025 – NOW</text>',
         f'<text x="48" y="100" class="s up" font-size="38" font-weight="700" letter-spacing="-1.2" fill="{TXT}" {d(.1)}>Building Chatley.ai</text>',
         f'<text x="48" y="134" class="s up" font-size="19" fill="#b8c0c8" {d(.2)}>AI voice agents that answer business calls 24/7, book the job and send urgent calls to the team.</text>',
         f'<g class="fade" {d(.5)}><rect x="{W - 48 - cw_:.0f}" y="64" width="{cw_:.0f}" height="38" rx="12" fill="{ACC}"/><text x="{W - 48 - cw_ + 16:.0f}" y="88" class="m" font-size="14" font-weight="700" fill="{INK}">{cta}</text></g>']
for i, (tag, title, desc, tags) in enumerate(WORK):
    x = 48 + (i % 2) * (tw2 + gap); y = 166 + (i // 2) * (th + gap)
    g = [f'<rect x="{x}" y="{y}" width="{tw2}" height="{th}" rx="16" fill="#121820" stroke="{LINE}"/>',
         f'<text x="{x + 24}" y="{y + 34}" class="m" font-size="11.5" letter-spacing="1.2" fill="{ACC}">{tag}</text>',
         f'<text x="{x + 24}" y="{y + 66}" class="s" font-size="23" font-weight="700" letter-spacing="-.5" fill="{TXT}">{esc(title)}</text>']
    for j, line in enumerate(desc):
        g.append(f'<text x="{x + 24}" y="{y + 96 + j * 22}" class="s" font-size="15.5" fill="#b8c0c8">{esc(line)}</text>')
    cx = x + 24
    for t in tags:
        w_ = tw(t, 12, 'JB') + 20
        g.append(f'<rect x="{cx:.0f}" y="{y + th - 44}" width="{w_:.0f}" height="26" rx="13" fill="#0f1419" stroke="#2a323c"/><text x="{cx + 10:.0f}" y="{y + th - 27}" class="m" font-size="12" fill="#c9d0d6">{esc(t)}</text>')
        cx += w_ + 6
    parts.append(f'<g class="up" {d(.25 + i * .1)}>' + ''.join(g) + '</g>')
y = 166 + 2 * (th + gap) + 18
parts.append(f'<text x="48" y="{y}" class="m fade" font-size="13.5" fill="{DIM}" {d(.8)}>also: CI/CD on GitHub Actions with Jest gates  ·  MongoDB Atlas tuning  ·  API performance</text>')
H = y + 34
save('chatley', head(W, H, 'Now at ForthLogic AI building Chatley.ai, AI voice agents for business calls: white-label reseller system, Jobber and Zendesk integrations, OpenAI and Gemini call intelligence, affiliate and partner program.') + card(W, H) + ''.join(parts) + '\n</svg>')

# ---------- founder builds (private repos, no links) ----------
FB = [('COMMERCE · AI VOICE + WHATSAPP', 'Zaamin', 'Every order, guaranteed to the door.',
       ['Multi-tenant SaaS for online stores. Rescues failed', 'cash-on-delivery orders over WhatsApp, AI voice', 'calls and SMS, books the fix with the courier and', 'shows the merchant every rupee it saved.'],
       ['TypeScript monorepo', 'Postgres', 'Redis queues', 'Python voice agent', 'AWS + Terraform']),
      ('SPORTS · PAKISTAN', 'Pakka', 'Your weekly game happens, and nobody fronts the money.',
       ['Sports app for Pakistan. Captains run a weekly', 'game, players tap IN or OUT from a WhatsApp link,', 'subs fill empty spots and venues get a booking', 'desk. Urdu and English.'],
       ['mobile + web', 'H3 geo matching', 'WhatsApp flows', 'Urdu RTL', '60-screen design system'])]
W, tw2, th, gap = 1200, 544, 300, 16
parts = [heading(48, 62, 'Founder builds', 'nights and weekends · private repos', .05)]
for i, (tag, title, line, desc, tags) in enumerate(FB):
    x, y = 48 + i * (tw2 + gap), 92
    pill = 'private · building'; pw_ = tw(pill, 11.5, 'JB') + 34
    g = [f'<rect x="{x}" y="{y}" width="{tw2}" height="{th}" rx="16" fill="#121820" stroke="{LINE}"/>',
         f'<text x="{x + 24}" y="{y + 36}" class="m" font-size="11.5" letter-spacing="1.2" fill="{ACC}">{tag}</text>',
         f'<rect x="{x + tw2 - 24 - pw_:.0f}" y="{y + 20}" width="{pw_:.0f}" height="24" rx="12" fill="#1a1f27" stroke="#2a323c"/><circle cx="{x + tw2 - 24 - pw_ + 14:.0f}" cy="{y + 32}" r="3.5" fill="#ffd166"/>'
         f'<text x="{x + tw2 - 24 - pw_ + 24:.0f}" y="{y + 36}" class="m" font-size="11.5" fill="{MUT}">{pill}</text>',
         f'<text x="{x + 24}" y="{y + 78}" class="s" font-size="32" font-weight="700" letter-spacing="-1" fill="{TXT}">{title}</text>',
         f'<text x="{x + 24}" y="{y + 106}" class="s" font-size="16" font-style="italic" fill="{ACC}">{esc(line)}</text>']
    for j, l in enumerate(desc):
        g.append(f'<text x="{x + 24}" y="{y + 140 + j * 23}" class="s" font-size="15.5" fill="#b8c0c8">{esc(l)}</text>')
    cx, cy = x + 24, y + th - 74
    for t in tags:
        w_ = tw(t, 12, 'JB') + 20
        if cx + w_ > x + tw2 - 24: cx, cy = x + 24, cy + 32
        g.append(f'<rect x="{cx:.0f}" y="{cy}" width="{w_:.0f}" height="26" rx="13" fill="#0f1419" stroke="#2a323c"/><text x="{cx + 10:.0f}" y="{cy + 17}" class="m" font-size="12" fill="#c9d0d6">{esc(t)}</text>')
        cx += w_ + 6
    parts.append(f'<g class="up" {d(.15 + i * .12)}>' + ''.join(g) + '</g>')
H = 92 + th + 40
save('founder', head(W, H, 'Founder builds, private: Zaamin, multi-tenant SaaS that rescues failed cash-on-delivery orders over WhatsApp, AI voice calls and SMS. Pakka, a sports app for Pakistan where captains run weekly games and players tap in from WhatsApp.') + card(W, H) + ''.join(parts) + '\n</svg>')

# ---------- stack ----------
STACK = [('frontend', ['React', 'Next.js', 'TypeScript', 'Redux Toolkit', 'Tailwind CSS', 'Three.js']),
         ('backend', ['Node.js', 'Express', 'MongoDB', 'PostgreSQL', 'Prisma', 'GraphQL', 'Socket.IO']),
         ('ai + agents', ['OpenAI Agents SDK', 'Gemini API', 'Vercel AI SDK', 'RAG', 'Tool calling', 'TensorFlow.js', 'MediaPipe']),
         ('cloud + ops', ['AWS', 'Azure', 'Docker', 'Kubernetes', 'GitHub Actions', 'Vercel', 'Render']),
         ('platforms', ['Stripe', 'Twilio', 'Firebase', 'Supabase', 'Auth0'])]
HOT = {'OpenAI Agents SDK', 'RAG', 'Tool calling', 'Next.js', 'Node.js', 'Azure'}
W, y, parts = 1200, 104, [heading(48, 62, 'Stack', 'what I reach for', .05)]
for i, (label, items) in enumerate(STACK):
    parts.append(f'<text x="48" y="{y + 22}" class="m fade" font-size="14" fill="{DIM}" {d(.1 + i * .08)}>{esc(label)}</text>')
    x = 210
    for j, t in enumerate(items):
        cw = tw(t, 14, 'JB') + 28
        if x + cw > W - 48: x = 210; y += 44
        s, cw = chip(x, y, t, t in HOT, delay=.15 + i * .08 + j * .02); parts.append(s); x += cw + 8
    y += 50
y += 6
parts.append(f'<line x1="48" y1="{y}" x2="{W - 48}" y2="{y}" stroke="{LINE}"/>')
y += 40
for j, (code, name, yr) in enumerate([('AZ-104', 'Microsoft Certified: Azure Administrator Associate', '2026'), ('AZ-900', 'Microsoft Certified: Azure Fundamentals', '2026')]):
    cy = y + j * 40
    parts.append(f'<g class="up" {d(.6 + j * .1)}><rect x="48" y="{cy - 22}" width="78" height="30" rx="8" fill="#0f2a20" stroke="#1f5a43"/>'
                 f'<text x="87" y="{cy - 2}" class="m" font-size="13" font-weight="700" fill="{ACC}" text-anchor="middle">{code}</text>'
                 f'<text x="142" y="{cy - 1}" class="s" font-size="17" fill="#d3d9de">{esc(name)}</text>'
                 f'<text x="{W - 48}" y="{cy - 1}" class="m" font-size="14" fill="{DIM}" text-anchor="end">{yr}</text></g>')
H = y + 64
save('stack', head(W, H, 'Stack: React, Next.js, TypeScript, Node.js, Express, MongoDB, PostgreSQL, OpenAI Agents SDK, Gemini, RAG, AWS, Azure, Docker, Kubernetes. Certified Azure Administrator Associate (AZ-104) and Azure Fundamentals (AZ-900).') + card(W, H) + ''.join(parts) + '\n</svg>')

# ---------- embed subset fonts and write ----------
def face(name, text):
    f = TTFont(FONTS[name])
    s = subset.Subsetter(subset.Options(flavor='woff2', layout_features=['kern']))
    s.populate(text=text); s.subset(f)
    b = io.BytesIO(); f.flavor = 'woff2'; f.save(b)
    return "@font-face{font-family:'%s';src:url(data:font/woff2;base64,%s) format('woff2');font-weight:100 900}" % (name, base64.b64encode(b.getvalue()).decode())

for name, svg in OUT.items():
    text = html.unescape(''.join(re.findall(r'>([^<>]+)<', re.sub(r'<style>.*?</style>', '', svg, flags=re.S)))) + ' '
    svg = svg.replace('/*FONTS*/', ''.join(face(n, text) for n in FONTS))  # subsets are tiny, embed both
    open(f'img/{name}.svg', 'w', encoding='utf-8').write(svg)
    print(f'img/{name}.svg', round(len(svg) / 1024), 'KB')
