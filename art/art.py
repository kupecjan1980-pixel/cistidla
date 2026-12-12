"""Draws everything the app shows: the two products (the buttons), the background and the icon -> ../img"""
import math, subprocess, os
from PIL import ImageFont
H=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(H,"..","img"); os.makedirs(OUT,exist_ok=True)
def t(x,y,s,size,fill,font="Oswald",w=500,extra="",anchor="middle"):
    return f'<text x="{x}" y="{y}" font-family="{font}" font-weight="{w}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" {extra}>{s}</text>'
def star(x,y,r,fill="#fff"):
    k=r*.16
    return f'<path d="M{x} {y-r} Q{x+k} {y-k} {x+r} {y} Q{x+k} {y+k} {x} {y+r} Q{x-k} {y+k} {x-r} {y} Q{x-k} {y-k} {x} {y-r}Z" fill="{fill}"/>'
def gear(x,y,r,n,fill,hole):
    p=[]
    for i in range(n):
        a=2*math.pi*i/n
        for da,rr in((-.30,.80),(-.20,1),(.20,1),(.30,.80)):
            b=a+da*2*math.pi/n*1.15; p.append(f"{x+r*rr*math.cos(b):.1f},{y+r*rr*math.sin(b):.1f}")
    return f'<polygon points="{" ".join(p)}" fill="{fill}"/><circle cx="{x}" cy="{y}" r="{r*.36}" fill="{hole}"/>'
DEFS='''<defs>
<linearGradient id="liq"><stop offset="0" stop-color="#8fae1c"/><stop offset=".16" stop-color="#d9e85a"/><stop offset=".5" stop-color="#c6dc3c"/><stop offset=".85" stop-color="#a3c028"/><stop offset="1" stop-color="#6d8a10"/></linearGradient>
<linearGradient id="cap"><stop offset="0" stop-color="#8d130f"/><stop offset=".3" stop-color="#e9493c"/><stop offset=".6" stop-color="#cf2a20"/><stop offset="1" stop-color="#7c0f0c"/></linearGradient>
<linearGradient id="tin"><stop offset="0" stop-color="#777"/><stop offset=".15" stop-color="#e8e8e4"/><stop offset=".35" stop-color="#b4b4ae"/><stop offset=".6" stop-color="#f4f4f0"/><stop offset="1" stop-color="#6d6d68"/></linearGradient>
<linearGradient id="round"><stop offset="0" stop-color="#000" stop-opacity=".42"/><stop offset=".16" stop-color="#000" stop-opacity="0"/><stop offset=".26" stop-color="#fff" stop-opacity=".28"/><stop offset=".38" stop-color="#fff" stop-opacity="0"/><stop offset=".8" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".45"/></linearGradient>
<radialGradient id="sh"><stop offset="0" stop-color="#000" stop-opacity=".5"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>
<filter id="grain" x="0" y="0" width="1" height="1"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="4"/><feColorMatrix values="0 0 0 0 .25  0 0 0 0 .18  0 0 0 0 .08  0 0 0 .55 -.22"/></filter>
<clipPath id="lj"><path d="M42 238 H338 V560 H42Z"/></clipPath>
<clipPath id="ls"><path d="M20 150 Q210 196 400 150 V520 Q210 566 20 520Z"/></clipPath>
</defs>'''
def jar():
    s='<ellipse cx="190" cy="640" rx="190" ry="26" fill="url(#sh)"/>'
    s+='<path d="M158 20 h64 l8 62 h-80Z" fill="url(#cap)"/><rect x="138" y="78" width="104" height="44" rx="6" fill="url(#cap)"/>'
    s+=''.join(f'<rect x="{146+i*11}" y="82" width="3" height="36" fill="#000" opacity=".18"/>' for i in range(9))
    s+='<path d="M146 120 h88 q2 44 48 62 q56 22 56 62 V600 q0 40 -40 40 H82 q-40 0 -40 -40 V244 q0 -40 56 -62 q46 -18 48 -62Z" fill="url(#liq)" stroke="#5c7410" stroke-width="2"/>'
    s+='<path d="M150 128 q-4 46 -50 66 q-40 18 -42 46" fill="none" stroke="#fff" stroke-width="9" stroke-linecap="round" opacity=".5"/>'
    s+='<g clip-path="url(#lj)"><rect x="42" y="238" width="296" height="322" fill="#f6edcf"/>'
    # rays from behind the plate
    s+=''.join(f'<path d="M190 470 L{190+420*math.cos(a):.0f} {470+420*math.sin(a):.0f} L{190+420*math.cos(a+.1):.0f} {470+420*math.sin(a+.1):.0f}Z" fill="#f2cf3a"/>' for a in [i*math.pi/15 for i in range(30)])
    s+='<rect x="42" y="238" width="296" height="22" fill="#1d6b3a"/>'+t(190,255,"ŠEDIVEC, n. p.",15,"#f6edcf",w=600,extra='letter-spacing="3"')
    s+=t(194,391,"JAR",142,"#7d1410","Anton",400,'transform="translate(67 0) skewX(-10)" letter-spacing="3"')+t(188,386,"JAR",142,"#d52b1e","Anton",400,'transform="translate(67 0) skewX(-10)" letter-spacing="3" stroke="#fff8e0" stroke-width="3"')
    s+='<ellipse cx="190" cy="452" rx="84" ry="40" fill="#1d4f8f"/><ellipse cx="190" cy="449" rx="80" ry="37" fill="#fffdf4"/><ellipse cx="190" cy="451" rx="54" ry="23" fill="#e7edf0" stroke="#1d4f8f" stroke-width="2"/>'
    s+=star(236,424,25,"#fff")+star(236,424,17,"#f2b70f")+star(150,440,13,"#1d4f8f")
    s+='<rect x="42" y="500" width="296" height="60" fill="#1d6b3a"/>'+t(190,524,"saponát na jemné umytí počítače",18.5,"#fff8e0",w=600)+t(190,547,"hesla a formuláře zůstanou  •  500 ml  •  Kčs 6,–",12.5,"#f2cf3a",w=500)
    s+='<rect x="42" y="238" width="296" height="322" filter="url(#grain)" opacity=".5"/><rect x="42" y="238" width="296" height="322" fill="url(#round)"/></g>'
    s+='<path d="M60 575 q130 14 260 0" stroke="#6d8a10" stroke-width="3" fill="none" opacity=".6"/>'
    return s
def solvina():
    s='<ellipse cx="210" cy="560" rx="215" ry="28" fill="url(#sh)"/>'
    s+='<path d="M14 120 V524 Q210 574 406 524 V120Z" fill="url(#tin)"/>'
    s+='<g clip-path="url(#ls)"><rect y="140" width="420" height="430" fill="#e8711c"/>'
    s+='<path d="M0 420 Q210 470 420 420 V580 H0Z" fill="#173a6b"/><path d="M0 412 Q210 462 420 412 V426 Q210 476 0 426Z" fill="#f6edcf"/>'
    s+=gear(96,252,62,12,"#173a6b","#e8711c")+gear(330,240,50,10,"#f6c23a","#e8711c")+gear(212,250,35,9,"#f6edcf","#e8711c")
    s+='<path d="M20 296 Q210 344 400 296 V392 Q210 440 20 392Z" fill="#f6edcf"/><path id="arc" d="M14 372 Q210 421 406 372" fill="none"/><path id="a2" d="M14 470 Q210 520 406 470" fill="none"/><path id="a3" d="M14 500 Q210 550 406 500" fill="none"/>'
    def arc(y0,txt,size,fill,font="Oswald",w=600,ls=0):
        # librsvg has no textPath: the letters set one by one on the tin's curve y = y0 + 2u(1-u)*dip
        f=ImageFont.truetype(os.path.join(H,{"Anton":"Anton-Regular.ttf"}.get(font,"Oswald.ttf")),200)
        if font=="Oswald": f.set_variation_by_axes([w])
        W=[f.getlength(c)*size/200+ls for c in txt]; x=210-(sum(W)-ls)/2; r=""
        for c,cw in zip(txt,W):
            m=x+(cw-ls)/2; u=(m-14)/392; y=y0+2*u*(1-u)*48; ang=math.degrees(math.atan(2*(1-2*u)*48/392))
            if c!=" ": r+=f'<g transform="translate({m:.1f} {y:.1f}) rotate({ang:.1f})">{t(0,0,c,size,fill,font,w)}</g>'
            x+=cw
        return r
    s+=arc(379,"SOLVINA",82,"#173a6b","Anton",400,6)+arc(466,"mycí pasta na silně zašpiněné počítače",19.5,"#fff8e0")+arc(495,"uvolní nejvíc místa  •  450 g  •  Kčs 4,50",14.5,"#f6c23a",w=500)+arc(180,"ŠEDIVEC, n. p.",13,"#fff8e0",ls=3)
    s+='<rect width="420" height="580" filter="url(#grain)" opacity=".5"/></g><path d="M14 120 V524 Q210 574 406 524 V120Z" fill="url(#round)"/>'
    s+='<path d="M6 92 V132 Q210 182 414 132 V92Z" fill="#173a6b"/><path d="M6 92 V132 Q210 182 414 132 V92Z" fill="url(#round)"/>'
    s+='<ellipse cx="210" cy="92" rx="204" ry="46" fill="#24508c"/><ellipse cx="210" cy="90" rx="184" ry="38" fill="none" stroke="#6f95c6" stroke-width="3"/>'
    s+=f'<g transform="translate(210 108) scale(1 .42)">{t(0,0,"SOLVINA",62,"#f6edcf","Anton",400)}</g>'
    return s
def svg(w,h,body): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">{DEFS}{body}</svg>'
def out(name,w,h,body,px):
    p=os.path.join(H,name+".svg"); open(p,"w").write(svg(w,h,body)); subprocess.run(["rsvg-convert","-w",str(px),p,"-o",os.path.join(OUT,name+".png")],check=True)
out("jar",380,670,jar(),760); out("solvina",420,600,solvina(),840)
# the background: a tiled kitchen wall, an enamel sign, a shelf and a card under each product (1100 x 880)
b='<rect width="1100" height="880" fill="#b9cfc4"/>'
for r in range(10):
    for c in range(12):
        x,y=c*92,r*92-14; v=(r*7+c*13)%5
        b+=f'<rect x="{x+2}" y="{y+2}" width="88" height="88" rx="4" fill="{["#dfe9df","#d8e5da","#e3ece2","#dbe7dd","#d5e2d8"][v]}"/><path d="M{x+7} {y+82} V{y+7} H{x+82}" stroke="#fff" stroke-width="3" fill="none" opacity=".65"/>'
b+='<rect x="300" y="18" width="500" height="92" rx="14" fill="#8d130f"/><rect x="304" y="18" width="492" height="86" rx="12" fill="#c9281d"/><rect x="313" y="26" width="474" height="70" rx="8" fill="none" stroke="#fff3d6" stroke-width="3"/>'
b+=t(550,84,"Čistidla",54,"#fff3d6","Lobster",400)+''.join(f'<circle cx="{x}" cy="61" r="5" fill="#e8d9b0" stroke="#6d0d0a"/>' for x in(328,772))
b+='<rect y="548" width="1100" height="24" fill="#a8713c"/><rect y="548" width="1100" height="6" fill="#d19a5e"/><rect y="572" width="1100" height="18" fill="#000" opacity=".16"/>'
def card(x,col,head,sub,lines):
    r=f'<rect x="{x+4}" y="601" width="500" height="196" rx="8" fill="#000" opacity=".22"/><rect x="{x}" y="596" width="500" height="196" rx="8" fill="#fbf4dd"/><rect x="{x+7}" y="603" width="486" height="182" rx="5" fill="none" stroke="{col}" stroke-width="2.5"/>'
    r+=t(x+24,638,head,30,col,"Anton",400,anchor="start")+t(x+476,637,sub,19,col,w=600,anchor="end")
    return r+''.join(t(x+24,670+k*28.5,l,21,"#2c2a24",w=400,anchor="start") for k,l in enumerate(lines))
b+=card(34,"#1d6b3a","JAR","lehké umytí, chvilka",["Smaže dočasné soubory, náhledy obrázků","a odložená data prohlížečů. Nic důležitého.","Zůstane: hesla, vyplňování formulářů,","přihlášení na weby, historie i koš."])
b+=card(566,"#173a6b","SOLVINA","důkladné drhnutí, několik minut",["Totéž co JAR a navíc vysype koš, smaže staré","aktualizace, záznamy a odložená data programů.","Uvolní nejvíc místa. Dokumenty, fotky, hesla","a přihlášení zůstanou. Chce heslo počítače."])
b+='<rect x="34" y="812" width="1032" height="52" rx="8" fill="#26302b"/>'
out("pozadi",1100,880,b,2200)
out("pozadi-win",1100,880,b.replace("Chce heslo počítače.","Potvrďte „Ano“."),2200)
i='<defs><linearGradient id="bg" x2="0" y2="1"><stop offset="0" stop-color="#fff6dc"/><stop offset="1" stop-color="#f0c84a"/></linearGradient><clipPath id="ic"><rect x="12" y="12" width="488" height="488" rx="104"/></clipPath></defs><g clip-path="url(#ic)"><rect width="512" height="512" fill="url(#bg)"/>'
i+=''.join(f'<path d="M256 300 L{256+500*math.cos(a):.0f} {300+500*math.sin(a):.0f} L{256+500*math.cos(a+.13):.0f} {300+500*math.sin(a+.13):.0f}Z" fill="#fff" opacity=".45"/>' for a in [k*math.pi/12 for k in range(24)])
i+='<rect y="440" width="512" height="80" fill="#a8713c"/><rect y="440" width="512" height="8" fill="#d19a5e"/></g>'
i+=f'<g transform="translate(40 48) scale(.6)">{jar()}</g><g transform="translate(222 206) scale(.53)">{solvina()}</g>'+star(440,92,44,"#fff")+star(440,92,30,"#d52b1e")
i+='<rect x="12" y="12" width="488" height="488" rx="104" fill="none" stroke="#8d130f" stroke-width="9"/>'
out("ikona",512,512,i,1024)
subprocess.run(["magick",f"{OUT}/ikona.png","-define","icon:auto-resize=256,128,64,48,32,16",f"{OUT}/cistidla.ico"],check=True)
