"""SVG figures. Charts are plotted from model.py; diagrams are drawn by hand."""
from math import log10
from html import escape
import model as m

INK, SOFT, LINE = '#16222e', '#5b6874', '#d5dce2'
BLUE, ORANGE, AQUA, YELLOW = '#257de0', '#f47230', '#00b894', '#f2a600'


def txt(x, y, s, a='start', size=13, fill=INK, w=400, extra=''):
    lines = str(s).split('|')
    body = ''.join(f'<tspan x="{x}" dy="{0 if i == 0 else size * 1.3:.1f}">{escape(l)}</tspan>' for i, l in enumerate(lines))
    return f'<text x="{x}" y="{y}" text-anchor="{a}" font-size="{size}" fill="{fill}" font-weight="{w}" {extra}>{body}</text>'


def svg(w, h, body, title):
    return (f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)}" xmlns="http://www.w3.org/2000/svg">'
            '<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M0 0L10 5L0 10z" fill="{SOFT}"/></marker></defs>{body}</svg>')


def box(x, y, w, h, s, fill='#fff', stroke=INK, size=13, color=INK, bold=False):
    n = s.count('|')
    ty = y + h / 2 + size * .36 - n * size * .65
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="{fill}" stroke="{stroke}" stroke-width="1.3"/>'
            + txt(x + w / 2, round(ty, 1), s, 'middle', size, color, 600 if bold else 400))


def arrow(x1, y1, x2, y2, dash='', col=SOFT):
    return f'<path d="M{x1} {y1}L{x2} {y2}" fill="none" stroke="{col}" stroke-width="1.6" {"stroke-dasharray=" + chr(34) + dash + chr(34) if dash else ""} marker-end="url(#ar)"/>'


def fmt(v):
    if v == 0: return '0'
    if abs(v) >= 100: return f'{v:,.0f}'
    return f'{v:.3g}'


def chart(title, xlab, ylab, series, xt, yt, logx=False, logy=False, refs=(), band=None, xf=fmt, yf=fmt, h=400):
    """series: (name, colour, [(x, y)]) ; refs: (y value, label)."""
    W, L, Rr, Tt, B = 760, 74, 150, 44 if len(series) > 1 else 20, 56
    fx = (lambda v: log10(v)) if logx else (lambda v: v)
    fy = (lambda v: log10(v)) if logy else (lambda v: v)
    x0, x1, y0, y1 = fx(xt[0]), fx(xt[-1]), fy(yt[0]), fy(yt[-1])
    X = lambda v: L + (fx(v) - x0) / (x1 - x0) * (W - L - Rr)
    Y = lambda v: h - B - (fy(v) - y0) / (y1 - y0) * (h - B - Tt)
    o = ''
    for v in yt: o += f'<path d="M{L} {Y(v):.1f}H{W - Rr}" stroke="{LINE}"/>' + txt(L - 9, round(Y(v) + 4, 1), yf(v), 'end', 12, SOFT)
    for v in xt: o += txt(round(X(v), 1), h - B + 19, xf(v), 'middle', 12, SOFT)
    o += txt(L + (W - L - Rr) / 2, h - 12, xlab, 'middle', 12.5, SOFT)
    mid = Tt + (h - B - Tt) / 2
    o += txt(16, mid, ylab, 'middle', 12.5, SOFT, extra=f'transform="rotate(-90 16 {mid})"')
    if band:
        up, lo = band
        o += '<path d="M' + 'L'.join(f'{X(a):.1f} {Y(b):.1f}' for a, b in up + lo[::-1]) + f'z" fill="{BLUE}" opacity=".12"/>'
    for v, lab in refs:
        o += f'<path d="M{L} {Y(v):.1f}H{W - Rr}" stroke="{SOFT}" stroke-width="1.5" stroke-dasharray="6 4"/>' + txt(W - Rr + 8, round(Y(v) + 4, 1), lab, size=12, fill=SOFT)
    ends = []
    for name, col, pts in series:
        pts = [p for p in pts if yt[0] <= p[1] <= yt[-1] * 1.0001]
        o += f'<path d="M' + 'L'.join(f'{X(a):.1f} {Y(b):.1f}' for a, b in pts) + f'" fill="none" stroke="{col}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>'
        for a, b in pts[::max(1, len(pts) // 14)] + pts[-1:]:
            o += f'<circle class="hit" cx="{X(a):.1f}" cy="{Y(b):.1f}" r="11" fill="{col}" fill-opacity="0" data-tip="{escape(name)}: {xf(a)} → {yf(b)}"/>'
        a, b = pts[-1]
        o += f'<circle cx="{X(a):.1f}" cy="{Y(b):.1f}" r="4.5" fill="{col}" stroke="#fff" stroke-width="2"/>'
    if len(series) > 1:
        x = L
        for name, col, _ in series:
            o += f'<path d="M{x} 18h20" stroke="{col}" stroke-width="3"/>' + txt(x + 27, 22, name, size=12.5)
            x += 46 + len(name) * 6.7
    return svg(W, h, o, title)


def table(head, rows):
    return ('<details class="data"><summary>Show the numbers</summary><table><thead><tr>' + ''.join(f'<th>{c}</th>' for c in head) + '</tr></thead><tbody>'
            + ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows) + '</tbody></table></details>')


def span(a, b, n=40, log=False):
    if log: return [10 ** (log10(a) + (log10(b) - log10(a)) * i / n) for i in range(n + 1)]
    return [a + (b - a) * i / n for i in range(n + 1)]


# ------------------------------------------------------------------ diagrams

def kitchen():
    o = f'<rect x="20" y="20" width="720" height="350" fill="#f6f8fa" stroke="{INK}" stroke-width="1.5"/>'
    o += '<rect x="21" y="300" width="718" height="69" fill="#f47230" opacity=".13"/><rect x="21" y="334" width="718" height="35" fill="#f47230" opacity=".17"/>'
    o += f'<path d="M250 190H560V206H250z" fill="#dfe5ea" stroke="{INK}"/><path d="M262 206V369M548 206V369" stroke="{INK}"/>'
    o += f'<rect x="380" y="164" width="130" height="26" rx="3" fill="#fff" stroke="{INK}"/><path d="M400 164v-7h26v7M462 164v-7h26v7" fill="none" stroke="{INK}" stroke-width="2"/>'
    o += f'<path d="M294 272q-10 0-10 14v74q0 9 9 9h50q9 0 9-9v-74q0-14-10-14z" fill="#d63a3a" stroke="{INK}"/><rect x="308" y="257" width="20" height="15" fill="#9aa7b2" stroke="{INK}"/>'
    o += f'<rect x="302" y="243" width="34" height="14" rx="3" fill="#fff" stroke="{INK}"/><path d="M336 250C366 250 366 224 366 206V178H380" fill="none" stroke="{ORANGE}" stroke-width="5"/>'
    o += f'<g fill="none" stroke="{BLUE}" stroke-width="2.5"><circle cx="319" cy="255" r="21"/><circle cx="342" cy="250" r="0"/><circle cx="371" cy="180" r="15"/></g>'
    for x, y in ((296, 262), (280, 290), (262, 312)): o += f'<circle cx="{x}" cy="{y}" r="4" fill="{ORANGE}"/>'
    o += '<path d="M296 262C270 280 258 300 214 318" fill="none" stroke="#f47230" stroke-width="2" stroke-dasharray="3 5"/>'
    o += f'<path d="M299 249H150" stroke="{BLUE}"/>' + txt(144, 236, 'A  Indicator at the|valve and regulator', 'end', 13, INK, 600)
    o += f'<path d="M371 165V112" stroke="{BLUE}"/>' + txt(371, 84, 'B  Indicator where the hose|meets the stove', 'middle', 13, INK, 600)
    o += f'<rect x="640" y="66" width="44" height="58" rx="5" fill="#fff" stroke="{INK}"/><circle cx="662" cy="88" r="7" fill="none" stroke="{INK}"/>' + txt(662, 146, 'Electronic alarm|waits for gas to arrive', 'middle', 12, SOFT)
    o += txt(652, 326, 'LPG settles low', 'middle', 13, INK, 600) + txt(30, 356, 'Flammable layer grows from the floor', 'start', 12)
    return svg(760, 390, o, 'Side view of a kitchen: the tape sits at the joints where leaks begin; escaped LPG sinks and forms a layer at floor level')


def joints():
    o = f'<path d="M60 210q0-34 34-34h72q34 0 34 34v60H60z" fill="#d63a3a" stroke="{INK}"/><rect x="112" y="132" width="36" height="44" fill="#9aa7b2" stroke="{INK}"/><rect x="92" y="92" width="86" height="40" rx="5" fill="#fff" stroke="{INK}"/><circle cx="116" cy="112" r="9" fill="none" stroke="{INK}"/>'
    o += f'<path d="M178 112H218" stroke="{INK}" stroke-width="12"/><path d="M214 112C330 112 330 200 440 200H560" fill="none" stroke="{ORANGE}" stroke-width="13"/><path d="M556 200H604" stroke="{INK}" stroke-width="12"/><rect x="604" y="150" width="110" height="100" rx="5" fill="#fff" stroke="{INK}"/><circle cx="632" cy="180" r="10" fill="none" stroke="{INK}"/><circle cx="676" cy="180" r="10" fill="none" stroke="{INK}"/>'
    for n, x, y in ((1, 130, 156), (2, 130, 132), (3, 214, 112), (4, 350, 172), (5, 558, 200), (6, 654, 214)):
        o += f'<circle cx="{x}" cy="{y}" r="12" fill="{BLUE}" stroke="#fff" stroke-width="2"/>' + txt(x, y + 4.5, n, 'middle', 13, '#fff', 700)
    o += txt(130, 294, 'Cylinder', 'middle', 13, SOFT) + txt(136, 80, 'Regulator', 'middle', 13, SOFT) + txt(400, 240, 'Hose', 'middle', 13, SOFT) + txt(659, 272, 'Stove', 'middle', 13, SOFT)
    o += f'<path d="M20 28H196" stroke="{INK}" stroke-width="3"/><path d="M202 28H740" stroke="{SOFT}" stroke-width="3"/>' + txt(20, 19, 'Cylinder pressure, about 5 bar', size=12.5) + txt(470, 19, 'Regulator outlet, about 0.03 bar', 'middle', 12.5)
    return svg(760, 306, o, 'Six places a domestic LPG installation can leak, split into the high-pressure and low-pressure sides')


def section():
    o = ''
    for y, h, f, s, d in ((60, 34, '#eef4fb', 'Clear outer film', 'Keeps grease and water out. Lets the user see the colour.'),
                          (98, 46, '#cfe0f5', 'Active layer', 'Changes colour when it meets the target gas. Formula withheld.'),
                          (148, 26, '#f3ead2', 'Adhesive', 'Holds the tape on. Must let gas through to the active layer.')):
        o += f'<rect x="40" y="{y}" width="330" height="{h}" fill="{f}" stroke="{INK}"/>' + txt(392, y + h / 2 - 2, s, size=14, w=600) + txt(392, y + h / 2 + 15, d, size=12, fill=SOFT)
    o += f'<path d="M40 196H190M220 196H370" stroke="{INK}" stroke-width="16"/><path d="M190 190v14M220 190v14" stroke="{INK}"/>' + txt(392, 200, 'Joint or pipe wall, with a gap', size=14, w=600)
    for x in (197, 205, 213): o += f'<path d="M{x} 236V{152 if x == 205 else 176}" stroke="{ORANGE}" stroke-width="2"/>'
    for x, y in ((180, 160), (232, 161), (205, 122), (168, 122), (244, 122)): o += f'<circle cx="{x}" cy="{y}" r="4" fill="{ORANGE}"/>'
    o += txt(205, 256, 'Escaping gas', 'middle', 13, ORANGE, 600)
    o += txt(40, 38, 'Not to scale. A generic layout already used by hydrogen indicator tapes.', size=12.5, fill=SOFT)
    return svg(760, 272, o, 'Generic cross-section of an indicator tape: outer film, active layer and adhesive over a leaking joint')


def response():
    o = box(20, 80, 120, 56, 'Leak starts|at a joint', '#fdeee6', ORANGE)
    o += box(180, 80, 120, 56, 'Gas passes|under tape') + box(340, 80, 120, 56, 'Colour|changes') + box(500, 80, 120, 56, 'Someone|looks', '#e9f2fd', BLUE)
    for x in (140, 300, 460): o += arrow(x, 108, x + 38, 108)
    o += arrow(560, 136, 560, 182) + box(440, 184, 240, 66, 'Shut regulator, open windows,|no switches or flames, get out,|call 1906', '#e8f7f3', AQUA)
    for x, s in ((80, 'Q(d, p)|leak rate'), (240, 'capture|fraction'), (400, 'reaction time|and contrast'), (560, 'inspection|habit')): o += txt(x, 32, s, 'middle', 12.5, SOFT)
    o += txt(20, 200, 'Detection time is the sum of all four steps.|The last one is about people, not chemistry,|and it is often the longest.', size=13)
    return svg(700, 268, o, 'Chain from leak to action: leak, capture, colour change, someone looks, then safe action')


def rig():
    o = box(16, 40, 118, 50, 'Certified test|gas cylinder', '#fdeee6', ORANGE, 12.5) + box(16, 128, 118, 50, 'Clean, dry air', size=12.5) + box(16, 216, 118, 50, 'Humidified air', size=12.5)
    for y in (65, 153, 241): o += box(168, y - 19, 92, 38, 'Flow control', size=12) + arrow(134, y, 166, y)
    o += box(294, 128, 86, 50, 'Mixer', size=12.5) + f'<path d="M260 65H337V126M260 241H337V180" fill="none" stroke="{SOFT}" stroke-width="1.6" marker-end="url(#ar)"/>' + arrow(260, 153, 292, 153)
    o += box(416, 100, 146, 106, 'Test cell|sample + blank|20 to 45 °C', '#e9f2fd', BLUE, 13) + arrow(380, 153, 414, 153)
    o += box(416, 24, 146, 42, 'Fixed camera and light', size=12.5) + arrow(489, 66, 489, 98) + box(600, 128, 140, 50, 'Reference gas|analyser', size=12.5) + arrow(562, 153, 598, 153)
    o += box(600, 216, 140, 50, 'Safe extraction', '#e8f7f3', AQUA, 12.5) + arrow(670, 178, 670, 214) + txt(489, 236, 'Temperature and humidity|logged throughout', 'middle', 12, SOFT)
    o += f'<rect x="6" y="8" width="748" height="276" rx="6" fill="none" stroke="{SOFT}" stroke-dasharray="6 4"/>' + txt(380, 304, 'Only inside a qualified laboratory with trained staff, gas alarms and extraction', 'middle', 13, INK, 600)
    return svg(760, 316, o, 'Block diagram of a flow-through test rig operated by a qualified laboratory')


def fault():
    o = box(270, 14, 220, 42, 'Injury from an LPG fire', '#fdeee6', ORANGE, 14, bold=True)
    o += box(300, 82, 160, 32, 'AND', '#eef1f4', SOFT, 12.5) + arrow(380, 82, 380, 58)
    for x, s in ((40, 'Flammable gas|builds up'), (290, 'Ignition|source'), (540, 'Leak not noticed|or acted on')): o += box(x, 146, 180, 48, s) + f'<path d="M{x + 90} 146V130H380V114" fill="none" stroke="{SOFT}" stroke-width="1.4"/>'
    for x, s in ((478, 'Smell|missed'), (574, 'Tape did|not change'), (670, 'Change|not seen')): o += box(x, 250, 84, 48, s, '#e9f2fd' if x > 500 else '#fff', BLUE if x > 500 else INK, 12) + f'<path d="M{x + 42} 250V224H630V194" fill="none" stroke="{SOFT}" stroke-width="1.4"/>'
    for x, s in ((40, 'Hose, seal or|fitting fails'), (144, 'Poor|ventilation')): o += box(x, 250, 92, 48, s, size=12) + f'<path d="M{x + 46} 250V224H130V194" fill="none" stroke="{SOFT}" stroke-width="1.4"/>'
    o += txt(380, 236, 'Flame, switch,|appliance', 'middle', 12, SOFT) + txt(616, 322, 'AND: every layer has to miss it', 'middle', 12, SOFT) + txt(616, 340, 'Blue = the parts TS-GLDC adds', 'middle', 12, BLUE, 600)
    return svg(760, 350, o, 'Fault tree: injury needs a gas build-up, an ignition source and an unnoticed leak')


def roadmap():
    X = lambda mth: 176 + mth * 31
    o = ''
    names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec', 'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun']
    for i, n in enumerate(names): o += txt(X(i) + 15, 42, n, 'middle', 11.5, SOFT) + f'<path d="M{X(i)} 50V318" stroke="{LINE}"/>'
    o += txt(X(6), 20, '2027', 'middle', 13, INK, 700) + txt(X(15), 20, '2028', 'middle', 13, INK, 700)
    for r, (n, a, b, c) in enumerate((('Patent advice and search', 0, 3, BLUE), ('Material screening', 0, 4, BLUE), ('Independent gas testing', 2, 5, BLUE), ('Results published', 4, 5, ORANGE), ('Tape prototype', 5, 9, AQUA), ('Ageing and kitchen tests', 7, 12, AQUA), ('Standards discussions', 8, 14, YELLOW), ('Supervised home pilot', 12, 17, YELLOW))):
        y = 62 + r * 32
        o += txt(166, y + 14, n, 'end', 12.5) + f'<rect x="{X(a) + 1}" y="{y}" width="{(b - a) * 31 - 2}" height="19" rx="4" fill="{c}"/>'
    for g, mth in (('G1', 4), ('G2', 5), ('G3', 9), ('G4', 12)): o += f'<path d="M{X(mth)} 50V322" stroke="{INK}" stroke-width="1.5" stroke-dasharray="6 4"/>' + txt(X(mth), 338, g, 'middle', 13, INK, 700)
    return svg(760, 350, o, 'Eighteen-month roadmap with four decision gates')


def trl():
    o = ''
    for i, s in enumerate(('Principle|observed', 'Concept|formed', 'Lab|proof', 'Lab|prototype', 'Realistic|conditions', 'Pilot|model', 'Home|pilot', 'Certified|product', 'In regular|use')):
        on, h = i < 2, 26 + i * 15
        o += f'<rect x="{22 + i * 80}" y="{170 - h}" width="74" height="{h}" rx="3" fill="{BLUE if on else "#e3e9ee"}"/>' + txt(59 + i * 80, 164, i + 1, 'middle', 14, '#fff' if on else SOFT, 700) + txt(59 + i * 80, 190, s, 'middle', 12)
    o += txt(22, 24, 'TS-GLDC today: level 2, self-assessed', size=14, w=600) + txt(22, 44, 'Target for May 2027: level 3', size=13, fill=SOFT)
    return svg(760, 214, o, 'Technology readiness ladder: the project is at level 2 of 9')


# -------------------------------------------------------------------- charts

HOLES = (.1, .2, .3, .5, 1.0)

def c_leak():
    xs = span(.05, 1, 30, True)
    return chart('Leak rate against hole size', 'Hole diameter, mm', 'Gas escaping, litres per hour', [('Cylinder side', ORANGE, [(d, m.leak_high(d)) for d in xs]), ('After the regulator', BLUE, [(d, m.leak_low(d)) for d in xs])], [.05, .1, .2, .5, 1], [.1, 1, 10, 100, 1000, 10000], True, True) + table(['Hole, mm', 'After regulator, L/h', 'Cylinder side, L/h'], [[d, fmt(m.leak_low(d)), fmt(m.leak_high(d))] for d in HOLES])

def c_room():
    S = [(f'{q} L/h', c, [(t, m.concentration(q, t, 2.25, .5)) for t in span(0, 8, 32)]) for q, c in ((80, ORANGE), (40, BLUE), (15, AQUA))]
    return chart('Gas level in the floor layer over time', 'Hours since the leak began', 'LPG in the floor layer, % by volume', S, [0, 2, 4, 6, 8], [0, 1, 2, 3, 4, 5, 6, 7], refs=((1.8, 'LEL, 1.8%'), (.36, 'One fifth of LEL'))) + table(['Hours', '15 L/h', '40 L/h', '80 L/h'], [[t] + [f'{m.concentration(q, t, 2.25, .5):.2f}%' for q in (15, 40, 80)] for t in (1, 2, 4, 8)])

def c_odor():
    F = span(5, 100, 38)
    pts = lambda k: [(f, m.odorant_vapour(f / 100, k)) for f in F]
    return chart('Odorant in the vapour as the cylinder empties', 'LPG left in the cylinder, % of a full one', 'Ethyl mercaptan in the vapour, ppm', [('Vapour odorant', BLUE, pts(m.K_ETSH)[::-1])], [0, 20, 40, 60, 80, 100], [0, 10, 20, 30, 40, 50], band=(pts(m.K_LOW), pts(m.K_HIGH))) + table(['LPG left', 'K = 0.20', 'K = 0.25', 'K = 0.35'], [[f'{f}%'] + [f'{m.odorant_vapour(f / 100, k):.1f} ppm' for k in (.2, .25, .35)] for f in (100, 50, 25, 10, 5)])

def c_signal():
    xs = span(1, 200, 30, True)
    S = [(n, c, [(q, m.signal_hours(q, capture=e)) for q in xs]) for n, c, e in (('Catches 1%', ORANGE, .01), ('Catches 10%', BLUE, .1), ('Catches 50%', AQUA, .5))]
    return chart('Fastest possible time to a visible change', 'Leak rate, litres per hour', 'Hours until enough odorant is caught', S, [1, 10, 100, 200], [.001, .01, .1, 1, 10, 100], True, True, refs=((1, '1 hour'),)) + table(['Leak, L/h', '1% caught', '10% caught', '50% caught'], [[q] + [f'{m.signal_hours(q, capture=e):.2g} h' for e in (.01, .1, .5)] for q in (1, 5, 10, 50, 100)])

def c_ppv():
    xs = span(.001, 10, 40, True)
    S = [(n, c, [(f, 100 * m.ppv(p, .95, f / 100)) for f in xs]) for n, c, p in (('Leak in 1 of 100 homes', AQUA, .01), ('1 of 1,000', BLUE, .001), ('1 of 10,000', ORANGE, .0001))]
    return chart('How far a colour change can be trusted', 'False changes, % of tapes per replacement period', 'Changes that are real leaks, %', S, [.001, .01, .1, 1, 10], [0, 20, 40, 60, 80, 100], True) + table(['False rate', '1 in 100', '1 in 1,000', '1 in 10,000'], [[f'{f}%'] + [f'{100 * m.ppv(p, .95, f / 100):.1f}%' for p in (.01, .001, .0001)] for f in (.01, .1, 1, 5)])

def c_n():
    xs = [10, 15, 20, 30, 45, 59, 80, 120, 180, 299, 450, 700, 1000]
    return chart('What a run of perfect tests proves', 'Tests in a row with no miss', 'Miss rate that still cannot be ruled out, %', [('No misses', BLUE, [(n, 100 * m.upper_bound(n)) for n in xs])], [10, 30, 100, 300, 1000], [0, 5, 10, 15, 20, 25, 30], True, refs=((5, '5%'), (1, '1%'))) + table(['Tests, no misses', '95% upper bound'], [[n, f'{100 * m.upper_bound(n):.2f}%'] for n in (10, 30, 59, 100, 299, 1000)])

def c_age():
    xs = span(35, 60, 25)
    S = [(f'{e} kJ/mol', c, [(t, m.ageing_factor(e, t, 35)) for t in xs]) for e, c in ((100, ORANGE), (75, BLUE), (50, AQUA))]
    return chart('Speed-up from testing in a warm oven', 'Test temperature, °C', 'Times faster than a 35 °C kitchen', S, [35, 40, 45, 50, 55, 60], [0, 5, 10, 15, 20]) + table(['Test at', '50 kJ/mol', '75 kJ/mol', '100 kJ/mol'], [[f'{t} °C'] + [f'{m.ageing_factor(e, t, 35):.1f}×' for e in (50, 75, 100)] for t in (45, 50, 60)])
