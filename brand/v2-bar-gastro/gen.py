import json,subprocess,segno,io,re
I=json.loads(subprocess.check_output(['node','-e','process.stdout.write(JSON.stringify(require("./icons.js")))']))
GOLD='url(#gold)'
DEFS='''<defs><linearGradient id="gold" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f3d38f"/><stop offset=".5" stop-color="#d9a957"/><stop offset="1" stop-color="#a8752f"/></linearGradient><linearGradient id="goldI" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="64" y2="64"><stop offset="0" stop-color="#f3d38f"/><stop offset=".5" stop-color="#d9a957"/><stop offset="1" stop-color="#b07c34"/></linearGradient></defs>'''
def icon(k,x,y,s,sw=2.2):
    return f'<g transform="translate({x},{y}) scale({s/64})" fill="none" stroke="url(#goldI)" stroke-width="{sw*64/s}" stroke-linecap="round" stroke-linejoin="round">{I[k]}</g>'
def qr_svg(x,y,size,color='#14110d'):
    q=segno.make('https://bit.ly/3VANtsy',error='m')
    m=q.matrix; n=len(m); qz=2; N=n+2*qz; u=size/N
    r=[f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="{u*1.6}" fill="url(#gold)"/>']
    for j,row in enumerate(m):
        for i,v in enumerate(row):
            if v: r.append(f'<rect x="{x+(i+qz)*u:.2f}" y="{y+(j+qz)*u:.2f}" width="{u+.3:.2f}" height="{u+.3:.2f}" fill="{color}"/>')
    return ''.join(r)
def heartbeat(x0,x1,y,gaps,amp=14):
    # gaps: list of x centers between icons where a spike happens
    d=f'M{x0} {y}'
    for g in gaps:
        d+=f' H{g-9} L{g-5} {y-amp} L{g} {y+amp*0.8} L{g+4} {y-amp*0.35} L{g+7} {y}'
    d+=f' H{x1}'
    return f'<path d="{d}" fill="none" stroke="#d9a957" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'
FONT='<link href="https://fonts.googleapis.com/css2?family=Sora:wght@300;400;600&display=block" rel="stylesheet">'
def page(svg,w,h,bg='#14110d'):
    return f'<!doctype html><html><head><meta charset="utf-8">{FONT}<style>body{{margin:0;background:{bg}}}svg{{display:block}}</style></head><body><svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{DEFS}{svg}</svg></body></html>'
TXT='#f3e7cf'
def word(x,y,size,anchor='middle',col=TXT):
    return f'<text x="{x}" y="{y}" font-family="Sora" font-weight="600" font-size="{size}" fill="{col}" text-anchor="{anchor}" letter-spacing="-0.5">Clement’s</text>'
def sub(x,y,size,anchor='middle',txt='BAR &amp; GASTRO',ls=None,col=None):
    return f'<text x="{x}" y="{y}" font-family="Sora" font-weight="400" font-size="{size}" fill="{col or GOLD}" text-anchor="{anchor}" letter-spacing="{ls or size*0.42}">{txt}</text>'

# Concept A: row of icons on heartbeat + wordmark
def conceptA(qr=False,bg='#14110d',txt=TXT):
    W,H=(1000,1000) if not qr else (1000,1100)
    keys=['wine','whisk','shaker','knife','cup','toque']
    s=104;gap=36;tot=len(keys)*s+(len(keys)-1)*gap;x0=(W-tot)/2;y=230 if not qr else 120
    out=[f'<rect width="{W}" height="{H}" fill="{bg}"/>']
    out.append(heartbeat(110,W-110,y+s*0.62,[x0+s*(i+1)+gap*i+gap/2 for i in range(len(keys)-1)],amp=16))
    for i,k in enumerate(keys):
        cx=x0+i*(s+gap)
        out.append(f'<rect x="{cx-4}" y="{y-6}" width="{s+8}" height="{s+12}" fill="{bg}"/>')
        out.append(icon(k,cx,y,s))
    dy=0 if not qr else -110
    out.append(word(W/2,520+dy,138,col=txt))
    out.append(f'')
    out.append(sub(W/2+8,600+dy,30,col=('#9a6a26' if bg!='#14110d' else None)))
    out.append(f'<text x="{W/2}" y="{665+dy}" font-family="Sora" font-weight="300" font-size="22" fill="#a8977a" text-anchor="middle" letter-spacing="3">shaken with soul</text>')
    if qr:
        out.append(f'<rect x="{W/2-160}" y="680" width="320" height="320" rx="28" fill="none" stroke="#d9a957" stroke-width="2"/>')
        out.append(qr_svg(W/2-140,700,280))
        out.append(f'<text x="{W/2}" y="1060" font-family="Sora" font-weight="400" font-size="20" fill="{GOLD}" text-anchor="middle" letter-spacing="8">SCAN · SHOP</text>')
    return page(''.join(out),W,H,bg),W,H

# Concept B: circular emblem
def conceptB(qr=False):
    W=H=1000;cx=cy=500;R=400
    o=[f'<rect width="{W}" height="{H}" fill="#14110d"/>']
    o.append(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="{GOLD}" stroke-width="3"/>')
    o.append(f'<circle cx="{cx}" cy="{cy}" r="{R-56}" fill="none" stroke="{GOLD}" stroke-width="1.4"/>')
    o.append(f'<path id="top" d="M{cx-R+28} {cy} A{R-28} {R-28} 0 0 1 {cx+R-28} {cy}" fill="none"/><path id="bot" d="M{cx-R+28+6} {cy} A{R-28-6} {R-28-6} 0 0 0 {cx+R-28-6} {cy}" fill="none"/>')
    o.append(f'<text font-family="Sora" font-weight="400" font-size="26" fill="{GOLD}" letter-spacing="9"><textPath href="#top" startOffset="50%" text-anchor="middle">BAR · GASTRO · HOSPITALITY</textPath></text>')
    o.append(f'<text font-family="Sora" font-weight="400" font-size="26" fill="{GOLD}" letter-spacing="9" dominant-baseline="hanging"><textPath href="#bot" startOffset="50%" text-anchor="middle">SCHWEIZ · SUISSE · SVIZZERA</textPath></text>')
    o.append(f'<circle cx="{cx-R+28}" cy="{cy}" r="5" fill="{GOLD}"/><circle cx="{cx+R-28}" cy="{cy}" r="5" fill="{GOLD}"/>')
    keys=['shaker','knife','whisk'];s=110;gap=34;tot=3*s+2*gap;x0=cx-tot/2;y=250
    o.append(heartbeat(cx-300,cx+300,y+s*0.62,[x0+s+gap/2,x0+2*s+gap*1.5],amp=16))
    for i,k in enumerate(keys):
        x=x0+i*(s+gap);o.append(f'<rect x="{x-4}" y="{y-6}" width="{s+8}" height="{s+12}" fill="#14110d"/>');o.append(icon(k,x,y,s))
    if qr:
        o.append(word(cx,505,104));o.append(sub(cx+6,560,24))
        o.append(qr_svg(cx-92,592,184))
    else:
        o.append(word(cx,560,112));o.append(sub(cx+6,622,26))
    if qr: pass
    else:
        o.append(f'<path d="M{cx-40} 680H{cx+40}" stroke="#d9a957" stroke-width="2"/>')
    return page(''.join(o),W,H),W,H

# Concept C: monogram mark + horizontal lockup
def mark(x,y,S):
    # rounded square, C arc that turns into heartbeat, mini shaker+fork? -> C + heartbeat
    o=[f'<rect x="{x}" y="{y}" width="{S}" height="{S}" rx="{S*0.26}" fill="#1d1812" stroke="{GOLD}" stroke-width="{S*0.012}"/>']
    cx=x+S/2;cy=y+S/2;r=S*0.30
    import math
    a0=math.radians(40);a1=math.radians(320)
    sx=cx+r*math.cos(a0);sy=cy-r*math.sin(a0);ex=cx+r*math.cos(a1);ey=cy-r*math.sin(a1)
    o.append(f'<path d="M{sx:.1f} {sy:.1f} A{r} {r} 0 1 0 {ex:.1f} {ey:.1f}" fill="none" stroke="{GOLD}" stroke-width="{S*0.07}" stroke-linecap="round"/>')
    u=S/100
    o.append(f'<path d="M{cx-22*u} {cy} H{cx-8*u} L{cx-3*u} {cy-14*u} L{cx+3*u} {cy+12*u} L{cx+8*u} {cy-5*u} L{cx+11*u} {cy} H{cx+30*u}" fill="none" stroke="{GOLD}" stroke-width="{S*0.035}" stroke-linecap="round" stroke-linejoin="round"/>')
    return ''.join(o)
def conceptC(qr=False):
    W,H=(1400,560) if not qr else (1720,560)
    o=[f'<rect width="{W}" height="{H}" fill="#14110d"/>',mark(110,130,300)]
    o.append(word(470,300,150,anchor='start'))
    o.append(sub(476,372,34,anchor='start'))
    keys=['wine','whisk','shaker','knife','cup','toque','fork','martini'];s=58
    for i,k in enumerate(keys): o.append(icon(k,470+i*92,405,s,sw=2.4))
    if qr:
        o.append(f'<path d="M1400 120V440" stroke="#3a3024" stroke-width="2"/>');o.append(qr_svg(1450,150,230))
    return page(''.join(o),W,H),W,H
import sys
for name,fn in [('A',lambda:conceptA()),('A_qr',lambda:conceptA(True)),('A_light',lambda:conceptA(bg='#f6efe2',txt='#1b1611')),('B',lambda:conceptB()),('B_qr',lambda:conceptB(True)),('C',lambda:conceptC()),('C_qr',lambda:conceptC(True))]:
    html,W,H=fn();open(f'{name}.html','w').write(html);print(name,W,H)
