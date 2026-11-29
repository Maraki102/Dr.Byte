import random, math
random.seed(7)
def tools(ink,accent):
    s=[]
    sw='stroke="%s" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"'%ink
    thin='stroke="%s" stroke-width="2.5" fill="none" stroke-linecap="round"'%ink
    # bar spoon x=140
    s.append(f'<circle cx="140" cy="118" r="11" {sw}/>')
    s.append(f'<line x1="140" y1="130" x2="140" y2="440" {sw}/>')
    for y in range(150,420,14): s.append(f'<path d="M132 {y} Q140 {y+5} 148 {y+9}" {thin}/>')
    s.append(f'<path d="M140 440 C118 455 118 500 140 505 C162 500 162 455 140 440 Z" {sw} fill="{ink}" fill-opacity="0.25"/>')
    # martini x=320
    s.append(f'<path d="M240 140 L400 140 L320 250 Z" {sw}/>')
    s.append(f'<path d="M258 165 L382 165" {thin}/>')
    s.append(f'<path d="M262 168 L378 168 L320 245 Z" fill="{accent}" fill-opacity="0.35" stroke="none"/>')
    s.append(f'<line x1="320" y1="250" x2="320" y2="420" {sw}/>')
    s.append(f'<ellipse cx="320" cy="428" rx="62" ry="12" {sw}/>')
    s.append(f'<line x1="300" y1="120" x2="350" y2="205" {thin}/><circle cx="342" cy="190" r="12" {sw} fill="{accent}" fill-opacity="0.6"/>')
    # jigger x=510
    s.append(f'<path d="M455 150 L565 150 L522 300 L498 300 Z" {sw}/>')
    s.append(f'<path d="M498 300 L522 300 L555 435 L465 435 Z" {sw}/>')
    s.append(f'<line x1="462" y1="175" x2="558" y2="175" {thin}/><line x1="470" y1="410" x2="550" y2="410" {thin}/>')
    # hawthorne strainer x=700
    s.append(f'<circle cx="700" cy="235" r="72" {sw}/>')
    for k in range(10):
        a=k*2*math.pi/10; s.append(f'<circle cx="{700+40*math.cos(a):.1f}" cy="{235+40*math.sin(a):.1f}" r="6" {thin}/>')
    coil=' '.join(f'{"M" if i==0 else "L"}{700+84*math.cos(t):.1f} {235+84*math.sin(t)*0.98+6*math.sin(t*18):.1f}' for i,t in enumerate([j*math.pi*2/180 for j in range(0,181)]))
    s.append(f'<path d="{coil}" {thin}/>')
    s.append(f'<path d="M685 305 L680 470 Q700 482 720 470 L715 305" {sw}/>')
    # shaker tin x=900
    s.append(f'<path d="M820 140 L980 140 L955 440 L845 440 Z" {sw}/>')
    s.append(f'<line x1="826" y1="200" x2="974" y2="200" {thin}/><line x1="828" y1="212" x2="972" y2="212" {thin}/>')
    s.append(f'<path d="M832 230 L968 230 L956 420 L846 420 Z" fill="{accent}" fill-opacity="0.18" stroke="none"/>')
    # muddler x=1080
    s.append(f'<rect x="1066" y="120" width="28" height="70" rx="12" {sw}/>')
    s.append(f'<path d="M1070 190 L1062 455 Q1080 470 1098 455 L1090 190" {sw}/>')
    for y in range(440,462,7): s.append(f'<line x1="1064" y1="{y}" x2="1096" y2="{y}" {thin}/>')
    # ECG line through
    pts=[(40,300),(185,300),(200,270),(215,330),(230,300),(270,300),(380,300),(400,250),(415,345),(430,300),(450,300),(570,300),(590,240),(605,350),(620,300),(625,300),(780,300),(800,230),(815,360),(830,300),(860,300),(990,300),(1010,260),(1025,335),(1040,300),(1120,300),(1140,280),(1150,315),(1165,300),(1240,300)]
    d='M'+' L'.join(f'{x} {y}' for x,y in pts)
    s.append(f'<path d="{d}" stroke="{accent}" stroke-width="5" fill="none" stroke-linejoin="round" stroke-linecap="round"/>')
    # ink splatter
    for _ in range(45):
        x=random.uniform(60,1220); y=random.uniform(100,520); r=random.choice([1.5,2,2.5,3,4,6])
        s.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="{random.choice([ink,accent])}" fill-opacity="{random.uniform(.25,.7):.2f}"/>')
    return '\n'.join(s)
def page(bg,ink,accent,sub,name,w=1400,h=900,full=True):
    t=tools(ink,accent)
    txt=f'''<text x="640" y="680" text-anchor="middle" font-family="PF" font-style="italic" font-size="150" fill="{ink}">Clement's</text>
<line x1="290" y1="738" x2="440" y2="738" stroke="{accent}" stroke-width="3"/><line x1="840" y1="738" x2="990" y2="738" stroke="{accent}" stroke-width="3"/>
<text x="640" y="752" text-anchor="middle" font-family="Inter" font-weight="800" letter-spacing="14" font-size="38" fill="{sub}">BAR SHOP</text>
<text x="640" y="815" text-anchor="middle" font-family="PF" font-style="italic" font-size="30" fill="{sub}" fill-opacity="0.8">tools for the modern bartender</text>'''
    return f'''<html><head><style>
@font-face{{font-family:PF;font-style:italic;src:url(file:///tmp/claude-0/-home-user-Dr-Byte/32e71a36-67b6-5425-a9ff-cec95b20d5c6/scratchpad/ttf/playfair-display-latin-600-italic.ttf)}}
@font-face{{font-family:Inter;font-weight:800;src:url(file:///usr/share/fonts/opentype/inter/Inter-ExtraBold.otf)}}
body{{margin:0;background:{bg}}}</style></head><body>
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 1280 880" style="background:{bg}">
<g transform="translate(0,20)">{t}</g>{txt}</svg></body></html>'''
open('logo_dark.html','w').write(page('#13151c','#e9d8b4','#d99a3e','#c9b48c','dark'))
open('logo_light.html','w').write(page('#f3ece0','#1d2230','#b5651d','#3b4252','light'))
# icon
icon=f'''<html><head><style>body{{margin:0;background:#13151c}}
@font-face{{font-family:PF;font-style:italic;src:url(file:///tmp/claude-0/-home-user-Dr-Byte/32e71a36-67b6-5425-a9ff-cec95b20d5c6/scratchpad/ttf/playfair-display-latin-600-italic.ttf)}}</style></head><body>
<svg width="800" height="800" viewBox="0 0 800 800" style="background:#13151c">
<circle cx="400" cy="400" r="360" fill="#1b1e28" stroke="#d99a3e" stroke-width="6"/>
<circle cx="400" cy="400" r="335" fill="none" stroke="#e9d8b4" stroke-width="2" stroke-opacity=".5"/>
<g transform="translate(400,300) scale(1.45) translate(-320,-290)">
<path d="M240 140 L400 140 L320 250 Z" stroke="#e9d8b4" stroke-width="5" fill="none" stroke-linejoin="round"/>
<path d="M262 168 L378 168 L320 245 Z" fill="#d99a3e" fill-opacity="0.45"/>
<line x1="320" y1="250" x2="320" y2="420" stroke="#e9d8b4" stroke-width="5"/>
<ellipse cx="320" cy="428" rx="62" ry="12" stroke="#e9d8b4" stroke-width="5" fill="none"/>
<path d="M150 330 L270 330 L290 280 L305 380 L320 330 L335 330 L350 300 L362 350 L375 330 L490 330" stroke="#d99a3e" stroke-width="6" fill="none" stroke-linejoin="round" stroke-linecap="round"/></g>
<text x="400" y="690" text-anchor="middle" font-family="PF" font-style="italic" font-size="110" fill="#e9d8b4">C</text></svg></body></html>'''
open('icon.html','w').write(icon)
