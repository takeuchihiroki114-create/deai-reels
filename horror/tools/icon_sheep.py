import math, random
def wool(cx, cy, r, n, seed, fill="#f2efe6", stroke="#1a1a1a"):
    rnd = random.Random(seed); out = []
    for i in range(n):
        a = 2*math.pi*i/n; rr = r*0.38*rnd.uniform(0.9, 1.1)
        out.append(f'<circle cx="{cx+r*0.78*math.cos(a):.1f}" cy="{cy+r*0.78*math.sin(a):.1f}" r="{rr:.1f}"/>')
    return (f'<g fill="{fill}" stroke="{stroke}" stroke-width="22">' + "".join(out) +
            f'</g><circle cx="{cx}" cy="{cy}" r="{r*0.86:.1f}" fill="{fill}"/>' +
            f'<g fill="{fill}">' + "".join(o.replace('/>', ' stroke="none"/>') for o in out) + '</g>')
BG = '''<defs><radialGradient id="bg" cx="50%" cy="42%" r="70%"><stop offset="0" stop-color="#3a1f4d"/><stop offset="1" stop-color="#07040b"/></radialGradient>
<radialGradient id="glow" r="50%"><stop offset="0" stop-color="#ff2a2a" stop-opacity=".9"/><stop offset="1" stop-color="#ff0000" stop-opacity="0"/></radialGradient></defs>
<rect width="800" height="800" fill="url(#bg)"/><circle cx="630" cy="160" r="48" fill="#efe8c8"/><circle cx="612" cy="146" r="48" fill="#2b1838"/>'''
def face(eyes, mouth, extra=""):
    return f'''
<ellipse cx="400" cy="560" rx="250" ry="170" fill="#000" opacity=".35"/>
{wool(400, 400, 250, 14, 7)}
<path d="M245 330 q-95 -10 -120 40 q50 35 125 10z" fill="#2b2b33" stroke="#111" stroke-width="12"/>
<path d="M555 330 q95 -10 120 40 q-50 35 -125 10z" fill="#2b2b33" stroke="#111" stroke-width="12"/>
<ellipse cx="400" cy="440" rx="150" ry="175" fill="#2b2b33" stroke="#111" stroke-width="12"/>
{wool(400, 285, 105, 9, 3)}
{eyes}{mouth}{extra}'''
glow_eyes = '''<circle cx="345" cy="425" r="62" fill="url(#glow)"/><circle cx="455" cy="425" r="62" fill="url(#glow)"/>
<ellipse cx="345" cy="425" rx="34" ry="38" fill="#fff8e8"/><ellipse cx="455" cy="425" rx="34" ry="38" fill="#fff8e8"/>
<ellipse cx="350" cy="430" rx="9" ry="27" fill="#d01010"/><ellipse cx="450" cy="430" rx="9" ry="27" fill="#d01010"/>'''
button_eyes = '''<circle cx="345" cy="425" r="62" fill="url(#glow)"/>
<ellipse cx="345" cy="425" rx="34" ry="38" fill="#fff8e8"/><ellipse cx="350" cy="430" rx="9" ry="27" fill="#d01010"/>
<circle cx="455" cy="425" r="36" fill="#7a1414" stroke="#111" stroke-width="8"/><circle cx="443" cy="415" r="6" fill="#111"/><circle cx="467" cy="415" r="6" fill="#111"/><circle cx="443" cy="437" r="6" fill="#111"/><circle cx="467" cy="437" r="6" fill="#111"/>
<path d="M425 395 l60 60 M485 395 l-60 60" stroke="#e8e0d0" stroke-width="7" stroke-linecap="round"/>'''
stitch_smile = '''<path d="M330 525 q70 55 140 0" fill="none" stroke="#e8e0d0" stroke-width="7" stroke-linecap="round"/>
''' + "".join(f'<path d="M{330+i*20} {528+ (8 if 0<i<6 else 0)} l0 22" stroke="#e8e0d0" stroke-width="6" stroke-linecap="round"/>' for i in range(8)) + '''
<path d="M470 528 q6 30 0 52 q-6 10 -10 0 q-4 -24 4 -48z" fill="#c01010"/>'''
grin = '''<path d="M320 515 q80 70 160 0 q-80 40 -160 0z" fill="#120808" stroke="#111" stroke-width="6"/>
<path d="M340 525 l12 16 l12 -12 l12 16 l12 -14 l12 16 l12 -14 l12 16 l12 -14 l12 14 l12 -16" fill="#fff8e8" stroke="none"/>
<path d="M455 540 q6 26 0 46 q-6 10 -10 0 q-4 -22 4 -42z" fill="#c01010"/>'''
zzz = '<text x="585" y="300" font-family="Zen Antique" font-size="90" fill="#efe8c8" stroke="#111" stroke-width="5" paint-order="stroke">z<tspan font-size="52" dy="-30">z</tspan><tspan font-size="38" dy="-24">z</tspan></text>'
for name, body in [("A", face(glow_eyes, stitch_smile)), ("B", face(button_eyes, stitch_smile)), ("C", face(glow_eyes, grin)), ("D", face(button_eyes, grin, zzz))]:
    open(f"{name}.svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="800" height="800" viewBox="0 0 800 800">{BG}{body}</svg>')
