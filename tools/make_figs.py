import math, sys
out = sys.argv[1]
INK, MUTED, RULE = "#2b2d31", "#8a8d93", "#cfcbc4"
RED, RED_SOFT, BLUE = "#a3171f", "#f4dede", "#2f6db5"
FONT = 'font-family="Helvetica Neue, Arial, sans-serif"'

def svg(body, w=420, h=300, title=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{title}">'
            f'<title>{title}</title><rect width="{w}" height="{h}" fill="#ffffff"/>{body}</svg>\n')

arrow_defs = f'''<marker id="ah" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,1 L9,5 L0,9 z" fill="{INK}"/></marker>
<marker id="ahr" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,1 L9,5 L0,9 z" fill="{RED}"/></marker>
<marker id="ahb" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,1 L9,5 L0,9 z" fill="{BLUE}"/></marker>'''

# ---------------- Figure 1: Fermi surface in a field, quantized orbits, Berry curvature
fs = "M 155 68 C 212 66, 238 104, 236 150 C 234 198, 206 232, 152 232 C 100 232, 72 196, 74 148 C 76 102, 104 70, 155 68 Z"
def scaled(s):
    return f'transform="translate(155 150) scale({s}) translate(-155 -150)"'
b = [f'<defs>{arrow_defs}'
     f'<radialGradient id="op"><stop offset="0" stop-color="{RED}" stop-opacity="0.45"/><stop offset="1" stop-color="{RED}" stop-opacity="0"/></radialGradient>'
     f'<radialGradient id="om"><stop offset="0" stop-color="{BLUE}" stop-opacity="0.40"/><stop offset="1" stop-color="{BLUE}" stop-opacity="0"/></radialGradient></defs>',
     f'<rect x="30" y="25" width="250" height="250" rx="12" fill="#fbfaf8" stroke="{RULE}" stroke-width="1.2"/>',
     f'<circle cx="112" cy="100" r="62" fill="url(#op)"/><circle cx="200" cy="202" r="62" fill="url(#om)"/>',
     f'<path d="{fs}" fill="{RED}" fill-opacity="0.05" stroke="none"/>']
for s in (0.62, 1.2):
    b.append(f'<path d="{fs}" {scaled(s)} fill="none" stroke="{MUTED}" stroke-width="{1.2/s:.2f}" stroke-dasharray="{4/s:.1f} {4/s:.1f}"/>')
b.append(f'<path d="{fs}" fill="none" stroke="{INK}" stroke-width="2.6" marker-mid="url(#ah)"/>')
# k axes
b.append(f'<line x1="44" y1="262" x2="74" y2="262" stroke="{MUTED}" stroke-width="1.2" marker-end="url(#ah)"/>'
         f'<line x1="44" y1="262" x2="44" y2="232" stroke="{MUTED}" stroke-width="1.2" marker-end="url(#ah)"/>'
         f'<text x="80" y="266" font-size="12" fill="{MUTED}" {FONT} font-style="italic">k<tspan font-size="9" dy="3">x</tspan></text>'
         f'<text x="36" y="226" font-size="12" fill="{MUTED}" {FONT} font-style="italic">k<tspan font-size="9" dy="3">y</tspan></text>')
# B field (out of page)
for x in (318, 350, 382):
    for y in (48, 80, 112):
        b.append(f'<circle cx="{x}" cy="{y}" r="9" fill="none" stroke="{INK}" stroke-width="1.4"/><circle cx="{x}" cy="{y}" r="2.4" fill="{INK}"/>')
b.append(f'<text x="350" y="148" font-size="17" fill="{INK}" {FONT} font-style="italic" font-weight="600" text-anchor="middle">B</text>')
# legend
ly = 182
b.append(f'<line x1="300" y1="{ly}" x2="326" y2="{ly}" stroke="{INK}" stroke-width="2.6"/>'
         f'<text x="334" y="{ly+4}" font-size="11.5" fill="{INK}" {FONT}>Fermi surface</text>'
         f'<line x1="300" y1="{ly+24}" x2="326" y2="{ly+24}" stroke="{MUTED}" stroke-width="1.2" stroke-dasharray="4 4"/>'
         f'<text x="334" y="{ly+28}" font-size="11.5" fill="{INK}" {FONT}>quantized orbits</text>'
         f'<circle cx="306" cy="{ly+48}" r="6" fill="{RED}" fill-opacity="0.45"/><circle cx="320" cy="{ly+48}" r="6" fill="{BLUE}" fill-opacity="0.4"/>'
         f'<text x="334" y="{ly+52}" font-size="11.5" fill="{INK}" {FONT}>Berry curvature Ω(<tspan font-weight="700">k</tspan>)</text>')
open(f"{out}/quantum-geometric-metals.svg", "w").write(svg("".join(b), w=455, title="Fermi surface in a magnetic field with quantized orbits and Berry curvature"))

# ---------------- Figure 2: quantum critical fan
b = [f'<defs>{arrow_defs}<linearGradient id="fan" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{RED}" stop-opacity="0.30"/><stop offset="1" stop-color="{RED}" stop-opacity="0.06"/></linearGradient></defs>',
     f'<path d="M 50 118 C 120 124, 186 182, 215 255 L 50 255 Z" fill="{BLUE}" fill-opacity="0.12" stroke="none"/>',
     f'<path d="M 50 118 C 120 124, 186 182, 215 255" fill="none" stroke="{BLUE}" stroke-width="1.8"/>',
     f'<path d="M 215 255 L 128 28 L 302 28 Z" fill="url(#fan)"/>',
     f'<line x1="215" y1="255" x2="128" y2="28" stroke="{RED}" stroke-width="1.3" stroke-dasharray="5 4"/>',
     f'<line x1="215" y1="255" x2="302" y2="28" stroke="{RED}" stroke-width="1.3" stroke-dasharray="5 4"/>',
     f'<line x1="50" y1="255" x2="398" y2="255" stroke="{INK}" stroke-width="1.6" marker-end="url(#ah)"/>',
     f'<line x1="50" y1="255" x2="50" y2="22" stroke="{INK}" stroke-width="1.6" marker-end="url(#ah)"/>',
     f'<text x="30" y="34" font-size="15" fill="{INK}" {FONT} font-style="italic">T</text>',
     f'<text x="224" y="286" font-size="12" fill="{MUTED}" {FONT} text-anchor="middle">tuning parameter (doping, pressure, field)</text>',
     f'<circle cx="215" cy="255" r="5.5" fill="{RED}"/>',
     f'<text x="226" y="247" font-size="11.5" fill="{RED}" {FONT} font-weight="600">QCP</text>',
     f'<text x="215" y="78" font-size="13" fill="{RED}" {FONT} font-weight="600" text-anchor="middle">quantum critical</text>',
     f'<text x="215" y="96" font-size="12" fill="{INK}" {FONT} text-anchor="middle">non-Fermi liquid</text>',
     f'<text x="215" y="112" font-size="11" fill="{MUTED}" {FONT} text-anchor="middle">no quasiparticles</text>',
     f'<text x="98" y="212" font-size="12" fill="{BLUE}" {FONT} text-anchor="middle">ordered or</text>',
     f'<text x="98" y="227" font-size="12" fill="{BLUE}" {FONT} text-anchor="middle">insulating</text>',
     f'<text x="335" y="222" font-size="12" fill="{INK}" {FONT} text-anchor="middle">Fermi liquid</text>']
open(f"{out}/non-fermi-liquids.svg", "w").write(svg("".join(b), title="Phase diagram with a quantum critical point and quantum critical region"))

# ---------------- Figure 3: light pulse driving a layered magnet, probe pulse
ox, oy = 112, 266
a, bv = (46, 0), (22, -22)
def P(i, j):
    return (ox + i*a[0] + j*bv[0], oy + i*a[1] + j*bv[1])
NI, NJ = 5, 4
c = [P(-0.45, -0.6), P(NI-1+0.45, -0.6), P(NI-1+0.45, NJ-1+0.6), P(-0.45, NJ-1+0.6)]
b = [f'<defs>{arrow_defs}</defs>',
     '<polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in c) + f'" fill="#f4f2ee" stroke="{RULE}" stroke-width="1.2"/>']
for j in range(NJ):
    for i in range(NI):
        x, y = P(i, j)
        if i < NI-1:
            x2, y2 = P(i+1, j); b.append(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{RULE}" stroke-width="1.2"/>')
        if j < NJ-1:
            x2, y2 = P(i, j+1); b.append(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{RULE}" stroke-width="1.2"/>')
spins = []
for j in reversed(range(NJ)):          # back rows first
    for i in range(NI):
        x, y = P(i, j)
        up = (i + j) % 2 == 0
        if up:
            spins.append(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x:.1f}" y2="{y-20:.1f}" stroke="{RED}" stroke-width="2.2" marker-end="url(#ahr)"/>')
        else:
            spins.append(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x:.1f}" y2="{y+12:.1f}" stroke="{BLUE}" stroke-width="2.2" marker-end="url(#ahb)"/>')
        spins.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.6" fill="{INK}"/>')
b += spins
# precession cone on one up spin
px, py = P(2, 2)
b.append(f'<ellipse cx="{px:.1f}" cy="{py-21:.1f}" rx="10" ry="3.6" fill="none" stroke="{RED}" stroke-width="1.2" stroke-dasharray="3 2.5"/>')
# pump: wave packet along a tilted line
pts = []
for k in range(0, 161):
    x = k
    env = math.exp(-((x - 80) / 36) ** 2)
    y = 15 * env * math.sin(2 * math.pi * x / 15)
    pts.append(f"{x:.1f},{y:.2f}")
b.append(f'<g transform="translate(34 58) rotate(38)">'
         f'<polyline points="{" ".join(pts)}" fill="none" stroke="{RED}" stroke-width="2"/>'
         f'<line x1="150" y1="0" x2="178" y2="0" stroke="{RED}" stroke-width="2" marker-end="url(#ahr)"/></g>')
b.append(f'<text x="30" y="132" font-size="13" fill="{RED}" {FONT} font-weight="600">pump</text>'
         f'<text x="30" y="149" font-size="13" fill="{RED}" {FONT} font-style="italic">ħω</text>')
# probe: incoming and reflected beam
b.append(f'<line x1="318" y1="40" x2="286" y2="194" stroke="{BLUE}" stroke-width="1.6" stroke-dasharray="6 4" marker-end="url(#ahb)"/>'
         f'<line x1="296" y1="196" x2="392" y2="64" stroke="{BLUE}" stroke-width="1.6" stroke-dasharray="6 4" marker-end="url(#ahb)"/>'
         f'<text x="326" y="40" font-size="13" fill="{BLUE}" {FONT} font-weight="600">probe</text>')
open(f"{out}/ultrafast-control.svg", "w").write(svg("".join(b), title="A light pulse drives a layered magnet and a second pulse probes it"))
print("ok")
