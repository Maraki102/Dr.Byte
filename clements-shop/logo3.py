import random, math, re
src=open('logo.py').read(); exec(src.split("def page(")[0])
def split_tools(svg):
    # group primitives by x-range into tools
    return svg
def build(bg,ink,acc,paper=True,name='x'):
    random.seed(5)
    raw=tools(ink,acc)
    lines=[l for l in raw.split('\n') if 'M40 300' not in l and (not l.startswith('<circle cx') or 'r="11"' in l or 'r="6"' in l or 'r="12"' in l)]
    # assign each line to a tool by first x coordinate
    groups={k:[] for k in range(6)}
    xs=[140,320,510,700,900,1080]
    for l in lines:
        m=re.search(r'(?:cx|x1|x)="([\d.]+)"|M\s*([\d.]+)',l)
        if not m: continue
        x=float(m.group(1) or m.group(2)); k=min(range(6),key=lambda i:abs(xs[i]-x)); groups[k].append(l)
    rot=[-7,4,-3,6,-12,8]; dy=[10,-6,4,-10,-4,8]
    body=''
    for k in range(6):
        g='\n'.join(groups[k]).replace(f'fill="{acc}" fill-opacity="0.35" stroke="none"','fill="url(#liq1)" stroke="none"').replace(f'fill="{acc}" fill-opacity="0.18" stroke="none"','fill="url(#liq2)" stroke="none"').replace(f'{acc}" fill-opacity="0.6"','#6f9a2e" fill-opacity="1"')
        cx=xs[k]; tr=f'rotate({rot[k]} {cx} 300) translate(0 {dy[k]})'
        shadow=f'<g transform="translate(14 18) {tr}" filter="url(#shadow)" opacity="{0.45 if paper else 0.8}">{g.replace(ink,"#000")}</g>'
        hatch=f'<g transform="{tr}"><rect x="{cx+8}" y="110" width="70" height="420" fill="url(#hatch)" clip-path="url(#c{k})" opacity=".55"/></g>'
        body+=shadow+f'<g transform="{tr}" filter="url(#sketch1)">{g}</g><g transform="{tr} translate(1.5 1)" filter="url(#sketch2)" opacity=".6">{g}</g>'
    # splash from shaker
    drops=''.join(f'<path d="M{x} {y} c-6 10 -6 16 0 18 c6 -2 6 -8 0 -18z" fill="url(#liq2)" stroke="{ink}" stroke-width="2" transform="rotate({a} {x} {y})" filter="url(#sketch1)"/>' for x,y,a in [(850,95,-30),(880,70,-10),(915,80,15),(948,100,30),(830,120,-45),(900,50,0)])
    arc=f'<path d="M870 135 C 880 90, 930 80, 960 120" stroke="url(#liq2)" stroke-width="7" fill="none" stroke-linecap="round" filter="url(#sketch1)"/>'
    washes=''.join(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{c}" opacity="{o}" filter="url(#wash)"/>' for x,y,rx,ry,c,o in
      [(330,230,110,90,'#e39a3b',.45),(560,330,90,110,'#2a9d8f',.35),(720,250,120,100,'#c0392b',.30),(910,290,120,130,'#e39a3b',.45),(150,380,70,110,'#2a9d8f',.30),(1080,300,70,120,'#c0392b',.28)])
    ecg='M40 300 L185 300 L200 270 L215 330 L230 300 L270 300 L380 300 L400 250 L415 345 L430 300 L450 300 L570 300 L590 240 L605 350 L620 300 L625 300 L780 300 L800 230 L815 360 L830 300 L860 300 L990 300 L1010 260 L1025 335 L1040 300 L1120 300 L1140 280 L1150 315 L1165 300 L1240 300'
    splat=''.join(f'<circle cx="{random.uniform(60,1220):.0f}" cy="{random.uniform(80,540):.0f}" r="{random.choice([1.5,2,3,4,5,7])}" fill="{random.choice([ink,"#e39a3b","#c0392b","#2a9d8f"])}" opacity="{random.uniform(.3,.8):.2f}" filter="url(#sketch1)"/>' for _ in range(60))
    clips=''.join(f'<clipPath id="c{k}"><rect x="{xs[k]-90}" y="100" width="180" height="440"/></clipPath>' for k in range(6))
    defs=f'''<defs>{clips}
<filter id="sketch1"><feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="2" seed="3"/><feDisplacementMap in="SourceGraphic" scale="5"/></filter>
<filter id="sketch2"><feTurbulence type="fractalNoise" baseFrequency="0.05" numOctaves="2" seed="9"/><feDisplacementMap in="SourceGraphic" scale="7"/></filter>
<filter id="shadow" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="9"/></filter>
<filter id="wash" x="-60%" y="-60%" width="220%" height="220%"><feTurbulence type="fractalNoise" baseFrequency="0.02" numOctaves="3" seed="4" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="60" result="d"/><feGaussianBlur in="d" stdDeviation="10"/></filter>
<filter id="brush"><feTurbulence type="fractalNoise" baseFrequency="0.08" numOctaves="2" seed="2"/><feDisplacementMap in="SourceGraphic" scale="4"/></filter>
<filter id="paper"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="1"/><feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 .07 0"/></filter>
<pattern id="hatch" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(40)"><line x1="0" y1="0" x2="0" y2="8" stroke="{ink}" stroke-width="1.6"/></pattern>
<linearGradient id="liq1" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffc56b"/><stop offset="1" stop-color="#d0601f"/></linearGradient>
<linearGradient id="liq2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f6b453"/><stop offset="1" stop-color="#9c4614"/></linearGradient>
<linearGradient id="ecgc" gradientUnits="userSpaceOnUse" x1="40" x2="1240" y1="0" y2="0"><stop offset="0" stop-color="#2a9d8f"/><stop offset=".5" stop-color="#e39a3b"/><stop offset="1" stop-color="#c0392b"/></linearGradient></defs>'''
    sub="#3b3226" if paper else "#e2cfa3"
    return f'''<html><head><style>
@font-face{{font-family:PF;font-style:italic;src:url(file:///tmp/claude-0/-home-user-Dr-Byte/32e71a36-67b6-5425-a9ff-cec95b20d5c6/scratchpad/ttf/playfair-display-latin-600-italic.ttf)}}
@font-face{{font-family:Inter;font-weight:800;src:url(file:///usr/share/fonts/opentype/inter/Inter-ExtraBold.otf)}}
body{{margin:0;background:{bg}}}</style></head><body>
<svg xmlns="http://www.w3.org/2000/svg" width="1400" height="900" viewBox="0 0 1280 880" style="background:{bg}">{defs}
<rect width="1280" height="880" filter="url(#paper)"/>
<g transform="translate(0,30)">{washes}{body}
<path d="{ecg}" stroke="url(#ecgc)" stroke-width="7" fill="none" stroke-linejoin="round" stroke-linecap="round" filter="url(#brush)"/>
{arc}{drops}{splat}</g>
<text x="640" y="705" text-anchor="middle" font-family="PF" font-style="italic" font-size="158" fill="{ink}" filter="url(#sketch1)">Clement's</text>
<path d="M285 760 Q365 752 440 762" stroke="url(#ecgc)" stroke-width="5" fill="none" filter="url(#brush)"/><path d="M840 762 Q915 752 995 760" stroke="url(#ecgc)" stroke-width="5" fill="none" filter="url(#brush)"/>
<text x="640" y="775" text-anchor="middle" font-family="Inter" font-weight="800" letter-spacing="14" font-size="38" fill="{sub}">BAR SHOP</text>
<text x="640" y="835" text-anchor="middle" font-family="PF" font-style="italic" font-size="30" fill="{sub}" fill-opacity="0.85">shaken with soul</text></svg></body></html>'''
open('logo_light.html','w').write(build('#f2e9d8','#2b241c','#e39a3b',True))
open('logo_dark.html','w').write(build('#15130f','#f0e2c4','#e39a3b',False))
