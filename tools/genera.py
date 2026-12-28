"""Genera tutte le risorse del quadrante (immagini, animazioni, font, XML).
Uso: python3 tools/genera.py      (servono: numpy opencv-python-headless pillow cairocffi fonttools shapely)
Coordinate di progetto: schermo 450x450. Le immagini escono a 396x396, la risoluzione reale del Watch4 40 mm."""
import math, os, numpy as np, cv2, cairocffi as C
from PIL import Image
RES=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','app','src','main','res')
DRW=os.path.join(RES,'drawable-nodpi'); N=396; K=N/450; PI=math.pi; TOT=5.0; c=225
yy,xx=[(a.astype(np.float32)+.5)/K for a in np.mgrid[0:N,0:N]]
hx=lambda h: tuple(int(h[i:i+2],16)/255 for i in(0,2,4)); arr=lambda h:np.array(hx(h),np.float32)
RIM,GLOW=arr('ffa858'),arr('b04c18'); CREMA,ARAN='fff0d8','f5923e'
SX,HY,SR=328,225,68.2; P2,R2=(384.9,221.04),37.62          # sole e secondo pianeta
def ease(t,a,b):
    u=min(1,max(0,(t-a)/(b-a))); return u*u*(3-2*u)
def layer(fn,w=N,h=N,ox=0,oy=0,k=K):
    """disegna in coordinate di progetto; restituisce (rgb premoltiplicato, alfa)"""
    s=C.ImageSurface(C.FORMAT_ARGB32,w,h); x=C.Context(s); x.scale(k,k); x.translate(-ox,-oy); fn(x); s.flush()
    a=np.frombuffer(bytes(s.get_data()),np.uint8).reshape(h,s.get_stride(),-1).reshape(h,-1,4)[:,:w].astype(np.float32)/255
    return a[...,2::-1].copy(),a[...,3:].copy()
def blur(m,s): return cv2.GaussianBlur(m.astype(np.float32),(0,0),s*K)
def png(name,rgb,a):
    a=np.clip(a,0,1); q=np.where(a>0,rgb/np.maximum(a,1e-6),0)
    Image.fromarray((np.clip(np.concatenate([q,a],-1),0,1)*255+.5).astype(np.uint8),'RGBA').save(f'{DRW}/{name}.png')
def rgba(rgb,a):
    a=np.clip(a,0,1); q=np.where(a>0,rgb/np.maximum(a,1e-6),0); return Image.fromarray((np.clip(np.concatenate([q,a],-1),0,1)*255+.5).astype(np.uint8),'RGBA')
def webp(name,fr,dur,lossless=True,q=90):
    """dur unica per tutti i fotogrammi: il runtime ignora durate diverse. Un pixel quasi nero alternato evita che
    i fotogrammi uguali vengano fusi in uno solo piu' lungo."""
    for i,f in enumerate(fr):
        if i%2: v=f.getpixel((0,0)); f.putpixel((0,0),(max(v[0],2),*v[1:3],*((max(v[3],2),) if len(v)>3 else ())))
    fr[0].save(f'{DRW}/{name}.webp',save_all=True,append_images=fr[1:],duration=dur,loop=1,lossless=lossless,quality=q,method=4)
def black(alpha): return rgba(np.zeros(alpha.shape+(3,),np.float32),alpha[...,None])

# ---------------------------------------------------------------- cifre (altezza 100, tratto 14)
WID={'0':102,'1':32,'2':71,'3':64,'4':71,'5':64,'6':75,'7':86,'8':75,'9':75,'-':50}; TR=13
def shapes(ch):
    from shapely.geometry import LineString,Polygon,Point,box
    from shapely.ops import unary_union
    from shapely.affinity import rotate
    def arc(cx,cy,r,a,b,n=72): return [(cx+r*math.cos(a+(b-a)*i/n),cy+r*math.sin(a+(b-a)*i/n)) for i in range(n+1)]
    L=lambda *p:LineString(p).buffer(7,cap_style=2,join_style=2,mitre_limit=10); ring=lambda x,y,r:Point(x,y).buffer(r+7,96).difference(Point(x,y).buffer(r-7,96))
    P=PI; frame=box(0,0,75,40).difference(box(14,14,61,26))
    if ch=='1': r=[Polygon([(0,0),(32,0),(32,14),(0,14)]),Polygon([(0,21),(32,21),(32,100),(18,100),(18,35),(0,35)])]
    if ch=='2': r=[L((0,7),(64,7),(64,33),*arc(37,63,30,-P/2,-P),(7,93),(71,93))]
    if ch=='3': r=[L((0,7),(57,7),(57,40)),L((0,33),*arc(27,63,30,-P/2,P/2),(0,93)),L((27,33),(64,33))]
    if ch=='4': r=[L((7,0),(7,33),*arc(34,63,30,-P/2,0)),L((64,0),(64,100))]
    if ch=='5': r=[L((64,7),(7,7),(7,33),(64,33)),L(*arc(27,63,30,-P/2,P/2),(0,93))]
    if ch=='6': r=[Polygon([(-1,0),(66,0),(66,14),(25,14),(35,28),(20,33)]),ring(37.5,63,30)]
    if ch=='7': r=[Polygon([(10,0),(86,0),(16,100),(0,100),(60,14),(10,14)]),L(*arc(45,58,33,math.radians(142),2*P+.05))]
    if ch=='8': r=[frame,ring(37.5,63,30)]
    if ch=='9': r=[frame,L(*arc(38,63,30,-P/2,P/2),(15,93))]
    if ch=='0': r=[ring(51,50,44),Point(51,50).buffer(26,96).difference(rotate(box(11,43.5,91,56.5),-55,origin=(51,50)))]
    if ch=='-': r=[box(0,43,50,57)]
    return unary_union(r)
def polys(g): return list(g.geoms) if hasattr(g,'geoms') else [g]
SH={k:shapes(k) for k in WID}
def glyph(x,ch):
    for p in polys(SH[ch]):
        for rg in [p.exterior,*p.interiors]:
            q=list(rg.coords); x.move_to(*q[0]); [x.line_to(*v) for v in q[1:]]; x.close_path()
    x.set_fill_rule(C.FILL_RULE_EVEN_ODD); x.fill()
def digit(x,ch,cx,top,h,col,al=1.):
    x.save(); k=h/100; x.translate(cx-WID[ch]*k/2,top); x.scale(k,k); x.set_source_rgba(*hx(col),al); glyph(x,ch); x.restore()
def font():
    """font vettoriale: cifra alta 0.7 em e centrata nella riga, laterali simmetrici"""
    from fontTools.fontBuilder import FontBuilder
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    from shapely.geometry.polygon import orient
    names={k:('hyphen' if k=='-' else 'd'+k) for k in WID}; order=['.notdef','space',*names.values()]; g={}; adv={'.notdef':(500,0),'space':(300,0)}
    for n in('.notdef','space'): g[n]=TTGlyphPen(None).glyph()
    for k,n in names.items():
        pen=TTGlyphPen(None)
        for p in polys(SH[k]):
            p=orient(p.simplify(.02),1.)
            for rg in [p.exterior,*p.interiors]:
                q=[(round((x_+TR/2)*7),round((100-y_)*7)) for x_,y_ in rg.coords[:-1]]; pen.moveTo(q[0]); [pen.lineTo(v) for v in q[1:]]; pen.closePath()
        g[n]=pen.glyph(); adv[n]=(round((WID[k]+TR)*7),round(TR/2*7))
    fb=FontBuilder(1000,isTTF=True); fb.setupGlyphOrder(order); fb.setupCharacterMap({32:'space',**{ord(k):n for k,n in names.items()}})
    fb.setupGlyf(g); fb.setupHorizontalMetrics(adv); fb.setupHorizontalHeader(ascent=850,descent=-150); fb.setupNameTable({'familyName':'Cifre Alba','styleName':'Regular'})
    fb.setupOS2(sTypoAscender=850,sTypoDescender=-150,sTypoLineGap=0,usWinAscent=850,usWinDescent=150,sCapHeight=700); fb.setupPost(); fb.save(f'{RES}/font/cifre.ttf')

# ---------------------------------------------------------------- scena
D1=np.hypot(xx-SX,yy-HY); D2=np.hypot(xx-P2[0],yy-P2[1]); RC=np.hypot(xx-c,yy-c); UP=np.clip((HY-yy)*K+.5,0,1); px=lambda d:np.clip(d*K+.5,0,1)
def sky():
    im=(np.exp(-np.maximum(D1-SR,0)/62)*.42*UP*np.clip((224-RC)/60,0,1))[...,None]*GLOW
    ins=(px(SR-D1)*UP)[...,None]; v=np.clip((yy-HY+SR)/SR,0,1)[...,None]
    im=im*(1-ins)+ins*(.12+.70*v**1.6)*GLOW
    return im+(np.exp(-np.abs(yy-HY)/.9)*np.clip(1-np.abs(xx-SX)/420,0,1)**1.3)[...,None]*RIM*.95
def lit(a,b): return .34+.66*math.exp(-((a-SX)/(70+.55*(b-HY)))**2)
def dunes(x):
    i=-34.; x.set_line_width(1.7)
    while i<=34.01:
        s=math.copysign(abs(i/10)**1.35,i)
        p=[(SX+i*5.4*(1-z)**2+s*z*150+z*(26*math.sin(5.2*z+.35)+5*math.sin(13*z+i*.30))-z*z*70,HY+226*z) for z in np.linspace(.012,1.08,170)]
        for j in range(len(p)-2):
            x.set_source_rgba(.90,.47,.18,lit(*p[j])*(.60+.40*math.sin(j/15+i*.9))*min(1,.35+j/50))
            x.move_to(*p[j]); x.line_to(*p[j+1]); x.line_to(*[p[j+1][q]+(p[j+2][q]-p[j+1][q])*.25 for q in(0,1)]); x.stroke()
        i+=1.35
class Scene:
    def __init__(s):
        s.sky=sky(); th=np.arctan2(yy-HY,xx-SX); th=np.where(th>PI/2,th-2*PI,th); s.fr=np.clip((th+PI)/PI,0,1)
        s.lm=layer(lambda x:(x.set_line_width(2.5),x.arc(SX,HY,SR,PI,2*PI),x.stroke()))[1][...,0]
        out=px(D1-SR-.4)*UP; s.out=out; r=R2; X,Y=P2; s.disc=(px(r-D2)*out)[...,None]
        v=np.clip((yy-Y+r)/min(1.75*r,HY-Y+r),0,1); s.fill=s.disc*(.12+.70*v**1.6)[...,None]*GLOW
        s.aura=(np.exp(-np.maximum(D2-r,0)/30)*.30*out)[...,None]*GLOW*(1-s.disc)
        d=math.hypot(SX-X,HY-Y); to=math.degrees(math.atan2(HY-Y,SX-X)); ph=math.degrees(math.acos((r*r+d*d-SR**2)/(2*r*d))); hz=math.degrees(math.asin((HY-Y)/r))
        a0,a1=to+ph-360,min(to-ph,hz-360 if hz>to else hz); an=np.degrees(np.arctan2(yy-Y,xx-X)); an=np.where(an>to,an-360,an)
        s.pos=np.clip((an-a0)/(a1-a0),0,1); s.ring=np.clip(1.75-np.abs(D2-r+.6),0,1)*out
        box=np.zeros((N,N),np.float32); q=lambda x0,y0,x1,y1:box.__setitem__((slice(int(y0*K),int(y1*K)),slice(int(x0*K),int(x1*K))),1)
        q(91,249,190,362); q(72,254,93,384); q(44,254,65,354)          # zone lasciate libere per i numeri
        s.lines=layer(dunes)[0]*np.clip(yy-HY-1.5,0,1)[...,None]*(1-.95*np.clip(blur(box,8)*1.2,0,1))[...,None]
        s.L=s.sun(1,1)
    def sun(s,u,o):
        w=np.clip((u*1.3-s.fr)/.3,0,1); w=w*w*(3-2*w); m=s.lm*w
        return m[...,None]*np.array([1,.93,.8],np.float32)*o+(blur(m,5)*1.3+blur(m,18)*1.5)[...,None]*RIM*o**1.8
    def second(s,v):
        o=.34+.66*v**1.4; w=np.clip((v*1.3-s.pos)/.3,0,1); w=w*w*(3-2*w); m=s.ring*w
        return m[...,None]*np.array([1,.93,.8],np.float32)*o+((blur(m,5)*1.3+blur(m,18)*1.5)*s.out)[...,None]*RIM*o**1.8
    def at(s,p):
        """fotogramma al p (0..1) del caricamento"""
        v=min(1,p/.5); u=min(1,.13*(1-v)+v*(.75+.25*v)); o=.34+.66*v**1.4; L=s.sun(u,o) if v<1 else s.L
        im=s.sky*ease(p,.35,.65)*(1-s.disc)+L*(1-.6*s.disc*np.clip((D1-SR-1)/5,0,1)[...,None])
        v2=min(1,max(0,(p-.05)/.5))
        if v2>0: im=im+s.second(v2)
        im=im+(s.fill+s.aura)*ease(p,.35,.65)                             # il colore arriva insieme a quello del sole
        im=im+s.lines*np.clip((HY+ease(p,.45,.85)*310-yy)/85,0,1)[...,None]
        return np.clip(im,0,1)*np.clip((225-RC)*K+.5,0,1)[...,None]
rgb8=lambda im:Image.fromarray((im*255+.5).astype(np.uint8),'RGB')

# ---------------------------------------------------------------- pezzi piccoli
def steps_icon(x,cx,cy,h,col):
    k=h/28
    for sg,oy in((-1,3.2),(1,-3.2)):
        x.save(); x.translate(cx,cy); x.scale(k,k); x.translate(sg*6.6,oy); x.rotate(sg*.16); x.set_source_rgb(*hx(col))
        x.move_to(-3.4,3); x.curve_to(-3.6,-1,-5,-3,-4.8,-6.5); x.curve_to(-4.4,-12.6,4.4,-12.6,4.8,-6.5); x.curve_to(5,-3,3.6,-1,3.4,3); x.close_path(); x.fill()
        x.move_to(-3.5,5.4); x.line_to(3.5,5.4); x.line_to(3.5,7.4); x.arc(0,7.4,3.5,0,PI); x.close_path(); x.fill(); x.restore()
def battery(x,cx,cy,h,col,part):
    k=h/22; x.save(); x.translate(cx,cy); x.scale(k,k); x.set_source_rgb(*hx(col)); poly=lambda p:(x.move_to(*p[0]),[x.line_to(*q) for q in p[1:]],x.close_path())
    if part=='corpo':
        poly([(-2.6,-8.6),(-2.6,-10.2),(-1.8,-11),(1.8,-11),(2.6,-10.2),(2.6,-8.6)]); x.fill(); x.set_line_width(1.5)
        poly([(-3.4,-8),(3.4,-8),(6,-5.4),(6,-1.6),(5.2,-.8),(5.2,3.2),(6,4),(6,7.6),(3.4,10.2),(-3.4,10.2),(-6,7.6),(-6,5),(-5.2,4.2),(-5.2,.2),(-6,-.6),(-6,-5.4)]); x.stroke()
    else:
        y=7.4-part*4.6; poly([(-3.3,y),(2.3,y),(3.3,y-3),(-2.3,y-3)]); x.fill()
    x.restore()
def beater(x,cx,cy,h,col,part,p=0):
    k=h/26; x.save(); x.translate(cx,cy); x.scale(k,k); x.set_source_rgb(*hx(col)); poly=lambda *q:(x.move_to(*q[0]),[x.line_to(*v) for v in q[1:]],x.close_path(),x.fill())
    if part=='base': x.rectangle(-1.1,-6,2.2,10); x.fill(); poly((-6.5,4),(6.5,4),(6.5,6),(-6.5,6)); poly((-5,7.4),(5,7.4),(2.2,13),(-2.2,13))
    if part=='massa': poly((-4.8,2.6),(-4.8,-3),(-2.6,-5.4),(2.6,-5.4),(4.8,-3),(4.8,2.6))
    if part=='onda':
        x.set_source_rgba(*hx(col),.85*(1-p/.45)**1.3); x.set_line_width(1.3)
        for sg in(-1,1):
            for d in(0,3.4): x.save(); x.translate(0,13); x.scale(sg,1); x.new_path(); x.arc(0,0,5+5.5*p/.45+d,-.62,0); x.restore(); x.stroke()
    x.restore()
opac=lambda p:.2+.8*min(1,(p-.4)/.45) if p>=.4-1e-6 else 0

DH=18.15; HI=26*DH/15; BIG=96.8
SW,SHH=18,18            # casella di una cifra piccola, in pixel
HW,HHH=30,23            # casella delle cifre del battito: piu' larga, contiene il tremolio
FRAC=sorted({(i+1)/n for n in range(1,6) for i in range(n)})
def reels(SW=SW,SHH=SHH,pre='rullo',fracs=FRAC):
    """rulli: coprono la cifra vera con numeri che scorrono e si fermano a 1.75 s * frazione"""
    ow,oh=SW/K,SHH/K; name={}
    for f in fracs:
        for seed in range(3):
            rg=np.random.default_rng(int(f*1000)+seed*7919); st=[str(v) for v in rg.integers(0,10,80)]; stop=2.0+1.75*f; dt=1/30; fr=[black(np.ones((SHH,SW),np.float32)) for _ in range(60)]; t=2.0
            while t<4.25-1e-6:
                o=opac(t/TOT); al=np.ones((SHH,SW),np.float32)
                if t<stop-1e-6:
                    def R(x):
                        for z in range(2):
                            q=(t+z*.0035)*21; n0=int(q); fz=q-n0
                            for j in(-1,0,1): digit(x,st[(n0+j)%80],ow/2,(oh-DH)/2+(fz-j)*20*DH/15,DH,ARAN,.62*o)
                    a,b=layer(R,SW,SHH); fr.append(rgba(a,np.ones_like(b)))
                else: fr.append(black(al*(1-o)))
                t+=dt
            fr.append(black(np.zeros((SHH,SW),np.float32))); n=f'{pre}_{round(f*100):03d}_{"abc"[seed]}'; webp(n,fr,33); name[f,seed]=n
    return name
BAD={'d':('6957','7586'),'u':('8175','0629'),'c':('1111','1111')}          # 4 numeri sbagliati: decine, unita', centinaia
def shake():
    """la botta fa tremare il contatore: 8 fotogrammi di cifre sbagliate, 2 di assestamento, poi torna quella vera"""
    ow,oh=HW/K,HHH/K
    for kind,sets in BAD.items():
        for v,seq in enumerate(sets):
            fr=[]
            for i in range(8):
                am=(1-i/10)**1.1; dy=(-3.6,3.0,-2.8,2.4,-2.2,1.8,-1.4,1.0)[i]*am; dx=(1.6,-2.0,1.8,-1.4,1.6,-1.2,.8,-.6)[i]*am*(1 if kind!='u' else -1)
                def R(x): x.translate(ow/2+dx,oh/2+dy); x.rotate(dx*.075); digit(x,seq[i//2],0,-DH/2,DH,ARAN)
                a,b=layer(R,HW,HHH); fr.append(rgba(a,np.ones_like(b)))
            fr+=[black(np.zeros((HHH,HW),np.float32)) for _ in range(2)]; webp(f'trema_{kind}{v}',fr,33)
def veil(name,w,h,shape,op,fps=20):
    """velo nero che si dissolve; op(p)=opacita' raggiunta dal contenuto sotto"""
    n=int(TOT*fps); fr=[]
    for i in range(n+1):
        a=max(0,1-op(i/n)); fr.append(black(shape*a))
        if a<=0: break
    webp(name,fr,round(1000/fps))

def main():
    os.makedirs(DRW,exist_ok=True); font(); s=Scene(); fin=s.at(1); rgb8(fin).save(f'{DRW}/sfondo.png')
    H=199                                                                  # taglio tra cielo e deserto
    fps=20; fr=[rgb8(s.at(i/fps/TOT)[:H]) for i in range(int(.65*TOT*fps)+1)]; fr[-1]=rgb8(fin[:H]); webp('intro_cielo',fr,50)
    webp('intro_deserto',[rgb8(s.at(i/fps/TOT)[H:]) for i in range(int(.85*TOT*fps)+1)],50)
    # pianeta dei secondi: disco nero con bordo acceso verso destra (il quadrante lo orienta verso il sole)
    n=35; g=(np.mgrid[0:n,0:n].astype(np.float32)+.5-n/2)/K; dy,dx=g; r=np.hypot(dx,dy); R=18.7; ang=np.arctan2(dy,dx); disc=np.clip((R-r)*K+.5,0,1)[...,None]
    def ball(v,largo=1.3):                                                # largo: la copertura animata sborda di un pixel, senno' ruotando lascia passare il bordo
        w=np.clip((v*1.4-np.clip(ang/PI+.5,0,1))/.4,0,1); w=w*w*(3-2*w); f=np.clip(np.cos(ang),0,1)**1.1
        rim=np.clip(1-np.abs(r-(R-.935))/1.7,0,1)*f*w*(.25+.75*v) if v>0 else 0*r
        return rgba(rim[...,None]*(RIM*.75+.25)*.95,np.clip((R+largo-r)*K+.5,0,1)[...,None])
    ball(1,0).save(f'{DRW}/pianeta.png'); webp('pianeta_intro',[ball(ease(i/20,3.25,5)) for i in range(101)],50)
    # icone
    ic=lambda name,w,h,fn:png(name,*layer(fn,w,h))
    a=lambda v:v/K/2
    ic('ico_passi',22,18,lambda x:steps_icon(x,a(22),a(18),DH,ARAN))
    for p in('corpo',0,1,2): ic(f'ico_batteria_{p}',18,26,lambda x:battery(x,a(18),a(26),22*DH/15,ARAN,p))
    ic('batt_base',38,38,lambda x:beater(x,a(38),a(38),HI,ARAN,'base')); ic('batt_massa',38,38,lambda x:beater(x,a(38),a(38),HI,ARAN,'massa'))
    for i in range(5): ic(f'batt_onda_{i}',38,38,lambda x:beater(x,a(38),a(38),HI,ARAN,'onda',i*.09))
    # ombre che liberano le dune dietro ai minuti e al battito
    m=np.zeros((124,150),np.float32); m[14:-14,14:-14]=1; black(.95*np.clip(cv2.GaussianBlur(m,(0,0),7)*1.2,0,1)).save(f'{DRW}/ombra_minuti.png')
    m=np.zeros((120,50),np.float32); m[12:-12,12:-12]=1; black(.95*np.clip(cv2.GaussianBlur(m,(0,0),6)*1.2,0,1)).save(f'{DRW}/ombra_battito.png')
    # veli di dissolvenza
    big=lambda a_,b_:(lambda p:ease(p,a_,b_)**1.6)
    X0,Y0,W,Hh=48,78,214,106; sx,sy=xx[Y0:Y0+Hh,X0:X0+W],yy[Y0:Y0+Hh,X0:X0+W]
    for nm,right in(('s',216),('m',250),('l',281)):
        e=np.clip((sx-58)/7,0,1)*np.clip((right+7-sx)/7,0,1)*np.clip((sy-92)/6,0,1)*np.clip((203-sy)/6,0,1)*np.clip((np.hypot(sx-SX,sy-HY)-SR-2)/5,0,1); veil(f'velo_ore_{nm}',W,Hh,e,big(.15,.60))
    g=np.mgrid[0:98,0:212].astype(np.float32); e=np.clip((g[1]+.5)/5,0,1)*np.clip((211.5-g[1])/5,0,1)*np.clip((g[0]+.5)/5,0,1)*np.clip((97.5-g[0])/5,0,1); veil('velo_minuti',212,98,e,big(.20,.70))
    veil('velo_icona',24,28,np.ones((28,24),np.float32),opac); veil('velo_battitore',38,38,np.ones((38,38),np.float32),opac); reels(); reels(HW,HHH,'rullob',[1/3,1/2,2/3,1.]); shake()
    # schermo sempre attivo: solo i contorni sottili
    th=layer(lambda x:(x.set_line_width(1.3),x.arc(SX,HY,SR,PI,2*PI),x.stroke()))[1]*UP[...,None]; r2=(np.clip(1-np.abs(D2-R2+.6)*K,0,1)*s.out)[...,None]; hz=(np.exp(-np.abs(yy-HY)*1.6)*np.clip(1-np.abs(xx-SX)/420,0,1)**1.3*np.clip((222-RC)/20,0,1))[...,None]*.6
    m=np.clip(th+r2+hz,0,1); png('riposo',m*RIM*.62,m*.62)
    # anteprima per il selettore dei quadranti
    def T(x):
        def run(t,l,top,h,col):
            for ch in t: digit(x,ch,l+WID[ch]*h/200,top,h,col); l+=(WID[ch]+TR)*h/100
        run('10',66,99.2,BIG,CREMA); run('09',108,257,BIG,ARAN)
        for i,ch in enumerate('6240'): digit(x,ch,82.4,257+i*26.2,DH,ARAN)
        for i,ch in enumerate('84'): digit(x,ch,53.9,257+i*26.2,DH,ARAN)
        steps_icon(x,82.4,257+4*26.2+DH/2,DH,ARAN); [battery(x,53.9,257+52.4+.8*DH,22*DH/15,ARAN,q) for q in('corpo',0,1,2)]
        X3=108+190*.968+16.3+DH*.51
        for i,ch in enumerate('72'): digit(x,ch,X3,257+i*26.2,DH,ARAN)
        [beater(x,X3,257+52.4+HI/2+1,HI,ARAN,q) for q in('base','massa')]
    sh=np.zeros((N,N),np.float32); sh[int(249*K):int(362*K),int(180*K):int(345*K)]=1; im=fin*(1-.95*np.clip(blur(sh,8)*1.2,0,1)*(yy>HY+3))[...,None]; t_,ta=layer(T); rgb8(np.clip(im*(1-ta)+t_,0,1)).save(f'{DRW}/preview.png')
if __name__=='__main__':
    main(); import quadrante; quadrante.main()
