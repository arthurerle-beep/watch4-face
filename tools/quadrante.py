"""Scrive res/raw/watchface.xml (Watch Face Format 2). Coordinate di progetto 450, uscita 396."""
import os
from genera import K,RES,DH,HI,BIG,FRAC,CREMA,ARAN,WID,TR
P=lambda v:round(v*K); Q='&quot;'
TOP,ST,X1,X2,MX=257,26.2,82.4,53.9,108
AMB0='<Variant mode="AMBIENT" target="alpha" value="0"/>'
tr=lambda t,v:f'<Transform target="{t}" value="{v}"/>'
esc=lambda e:e.replace('&','&amp;').replace('<','&lt;').replace('"',Q)
def img(res,x,y,w,h,extra='',attr=''): return f'<PartImage x="{x}" y="{y}" width="{w}" height="{h}" {attr}>{extra}<Image resource="{res}"/></PartImage>'
def anim(res,x,y,w,h,extra='',attr=''):
    return (f'<PartAnimatedImage x="{x}" y="{y}" width="{w}" height="{h}" {attr}>{extra}'
            f'<AnimationController play="ON_VISIBLE" repeat="FALSE" loopCount="1" resumePlayBack="FALSE" beforePlaying="FIRST_FRAME" afterPlaying="HIDE"/><AnimatedImage resource="{res}" format="WEBP"/></PartAnimatedImage>')
def text(expr,x,y,w,h,size,col,align='CENTER',extra=''):
    return (f'<PartText x="{x}" y="{y}" width="{w}" height="{h}">{extra}<Text align="{align}" ellipsis="FALSE" maxLines="1"><Font family="cifre" size="{size:.2f}" color="#ff{col}">'
            f'<Template>%s<Parameter expression="{esc(expr)}"/></Template></Font></Text></PartText>')
def small(expr,cx,top,extra=''):
    return text(expr,P(cx)-20,P(top+DH/2)-15,40,30,DH*K/.7,ARAN,extra=extra)
SEED=[0]
def reel(f,cx,top):
    SEED[0]=(SEED[0]+1)%3; return anim(f'rullo_{round(f*100):03d}_{"abc"[SEED[0]]}',P(cx)-9,P(top+DH/2)-9,18,18)
def cond(cases,default=None):
    e=''.join(f'<Expression name="c{i}">{esc(x)}</Expression>' for i,(x,_) in enumerate(cases))
    b=''.join(f'<Compare expression="c{i}">{y}</Compare>' for i,(_,y) in enumerate(cases))
    return f'<Condition><Expressions>{e}</Expressions>{b}{f"<Default>{default}</Default>" if default else ""}</Condition>'
def group(name,body,x=0,y=0,w=396,h=396,extra='',attr=''): return f'<Group name="{name}" x="{x}" y="{y}" width="{w}" height="{h}" {attr}>{extra}{body}</Group>'
wid=lambda d:'('+''.join(f'{d} == {i} ? {WID[str(i)]} : (' for i in range(9))+f'{WID["9"]}'+')'*9+')'

def main():
    s='numberFormat("0", clamp([STEP_COUNT], 0, 99999))'; HR='clamp([HEART_RATE], 0, 240)'; h=f'numberFormat("0", round({HR}))';   # clamp converte anche il testo in numero
    b='numberFormat("0", [BATTERY_PERCENT])'
    # --- passi: da 1 a 5 cifre, icona sotto
    def steps(n):
        st=ST if n<5 else 104.8/n; y=''.join(small(f'subText({s}, {i}, {i+1})',X1,TOP+i*st) for i in range(n))
        r=''.join(reel((i+1)/n,X1,TOP+i*st) for i in range(n)); cy=P(TOP+n*st+DH/2)
        return group(f'passi{n}',y+img('ico_passi',P(X1)-11,cy-9,22,18)+anim('velo_icona',P(X1)-12,cy-14,24,28)+r)
    def batt(n):
        st=ST if n<3 else 22.3; cy=P(TOP+n*st+.8*DH); y=''.join(small(f'subText({b}, {i}, {i+1})',X2,TOP+i*st) for i in range(n))
        ic=img('ico_batteria_corpo',P(X2)-9,cy-13,18,26)+''.join(img(f'ico_batteria_{q}',P(X2)-9,cy-13,18,26,tr('alpha',esc(f'[BATTERY_PERCENT] > {q*33} ? 255 : 64'))) for q in range(3))
        return group(f'batteria{n}',y+ic+anim('velo_icona',P(X2)-12,cy-14,24,28)+''.join(reel((i+1)/n,X2,TOP+i*st) for i in range(n)))
    # --- battito: ogni 2 secondi il colpo fa tremare il contatore per 0,3 s
    shake='([SECOND] % 2 == 0 && [MILLISECOND] < 300)'; amp='(1 - [MILLISECOND] / 300)'; wrong='([SECOND] % 2 == 0 && [MILLISECOND] < 240)'
    def heart(n):
        y=''
        for i in range(n):
            e=1 if i%2==0 else -1; real=f'subText({h}, {i}, {i+1})' if n!=9 else '"-"'
            base=5 if i==n-2 else 0; mod=5 if i==n-2 else 10
            k=f'({base} + ([SECOND] * 3 + floor([MILLISECOND] / 60) * {7 if i==n-1 else 2} + {i*3+1}) % {mod})'
            ex=f'{wrong} ? numberFormat("0", {k}) : {real}' if i>=n-2 else real
            t=tr('y',esc(f'{shake} ? {-3.2:.1f} * {amp} * cos([MILLISECOND] / 60 * 3.14159) : 0'))+tr('x',esc(f'{shake} ? {1.8*e:.1f} * {amp} * cos([MILLISECOND] / 60 * 3.14159 + 0.6) : 0'))+tr('angle',esc(f'{shake} ? {8*e} * {amp} * cos([MILLISECOND] / 60 * 3.14159 + 0.6) : 0'))
            cy=P(TOP+i*ST+DH/2)-P(TOP)+20
            y+=group(f'cifra_battito{n}_{i}',group(f'trema{n}_{i}',text(ex,0,0,40,30,DH*K/.7,ARAN),0,0,40,30,t,'pivotX="0.5" pivotY="0.5"'),5,cy-15,40,30)
        by=P(TOP+n*ST+HI/2+1)-P(TOP)+20-19; p='([MILLISECOND] / 1000)'; q=f'clamp(({p} - 0.45) / 0.25, 0, 1)'; d=f'(({p} - 0.9) / 0.1)'
        up=f'({p} < 0.9 ? {q} * {q} * (3 - 2 * {q}) : 1 - {d} * {d})'
        y+=img('batt_base',6,by,38,38)+group(f'massa{n}',img('batt_massa',0,0,38,38),6,by,38,38,tr('y',esc(f'{by} - {7.5*HI/26*K:.2f} * {up}')))
        for w in range(5): y+=img(f'batt_onda_{w}',6,by,38,38,tr('alpha',esc(f'[MILLISECOND] >= {w*90} && [MILLISECOND] < {w*90+90} ? 255 : 0')))
        return y+anim('velo_battitore',6,by,38,38)+''.join(anim(f'rullo_{round((i+1)/n*100):03d}_{"cab"[i%3]}',16,P(TOP+i*ST+DH/2)-P(TOP)+20-9,18,18) for i in range(n))
    dash=''.join(text('"-"',5,P(TOP+i*ST+DH/2)-P(TOP)+5,40,30,DH*K/.7,ARAN) for i in range(2))
    hx_=f'{(MX+TR*BIG/100+16.3+DH*.51)*K-25:.2f} + ({wid("[MINUTE_TENS_DIGIT]")} + {wid("[MINUTE_UNITS_DIGIT]")}) * {BIG/100*K:.4f}'
    hr=group('battito',img('ombra_battito',0,0,50,120)+cond([(f'round({HR}) >= 100','%3%'),(f'round({HR}) >= 10','%2%')],'%0%').replace('%3%',group('hr3',heart(3),0,0,50,150)).replace('%2%',group('hr2',heart(2),0,0,50,150)).replace('%0%',group('hr0',heart(2).replace(esc(f'subText({h}, 0, 1)'),esc('"-"')).replace(esc(f'subText({h}, 1, 2)'),esc('"-"')).replace('2_','0_').replace('massa2','massa0'),0,0,50,150)),0,P(TOP)-20,50,150,tr('x',esc(hx_)))
    # --- pianeta dei secondi, con il bordo sempre rivolto al sole
    th='([SECOND_MILLISECOND] * 6)'; rd=f'({th} * 0.0174532925)'; dx=f'(103 - 203 * sin({rd}))'; dy=f'(203 * cos({rd}))'
    ang=esc(f'atan({dy} / {dx}) * 57.29578 + ({dx} < 0 ? 180 : 0) - {th}')
    pl=group('orbita',img('pianeta',180,2,35,35,tr('angle',ang),'pivotX="0.5" pivotY="0.5"')+anim('pianeta_intro',180,2,35,35,tr('angle',ang),'pivotX="0.5" pivotY="0.5"'),extra=tr('angle',esc(th)),attr='pivotX="0.5" pivotY="0.5"')
    # --- ore e minuti
    side=TR/2*BIG/100; fs=BIG*K/.7; hh=round(fs)+4
    ore=lambda col,ex='':text('[HOUR_0_23_Z]',P(66-side),P(196-BIG/2)-hh//2,230,hh,fs,col,'START',ex); minu=lambda col,ex='':text('[MINUTE_Z]',P(MX-side),P(TOP+BIG/2)-hh//2,230,hh,fs,col,'START',ex)
    hw=f'({wid("[HOUR_TENS_DIGIT]")} + {wid("[HOUR_UNITS_DIGIT]")})'; mr=esc(f'{(MX+TR*BIG/100+8)*K+14-150:.2f} + ({wid("[MINUTE_TENS_DIGIT]")} + {wid("[MINUTE_UNITS_DIGIT]")}) * {BIG/100*K:.4f}')
    veli=cond([(f'{hw} <= {int((216-66)/.968)-TR}',anim('velo_ore_s',48,78,214,106)),(f'{hw} <= {int((250-66)/.968)-TR}',anim('velo_ore_m',48,78,214,106))],anim('velo_ore_l',48,78,214,106))
    # con PROVA=1 si usano valori finti e si mostrano i valori grezzi (solo per il collaudo)
    dbg=os.environ.get('PROVA'); spia=[f'<PartText x="110" y="{20+i*17}" width="180" height="17"><Text align="CENTER"><Font family="SYNC_TO_DEVICE" size="13" color="#ffffffff"><Template>%s<Parameter expression="{esc(e)}"/></Template></Font></Text></PartText>' for i,e in enumerate(['[HEART_RATE]','numberFormat("0", round(clamp([HEART_RATE], 0, 240)))','textLength([HEART_RATE])','[STEP_COUNT]'])] if dbg=='spia' else []
    vivo=''.join([img('sfondo',0,0,396,396),anim('intro_cielo',0,0,396,199),anim('intro_deserto',0,199,396,197),
        img('ombra_minuti',0,P(TOP-8)-14,150,124,tr('x',mr)), pl, ore(CREMA),minu(ARAN),veli, anim('velo_minuti',P(MX)-4,P(TOP)-6,204,98),
        cond([('[STEP_COUNT] >= 10000',steps(5)),('[STEP_COUNT] >= 1000',steps(4)),('[STEP_COUNT] >= 100',steps(3)),('[STEP_COUNT] >= 10',steps(2))],steps(1)),
        cond([('[BATTERY_PERCENT] >= 100',batt(3)),('[BATTERY_PERCENT] >= 10',batt(2))],batt(1)), hr, *spia])
    riposo=img('riposo',0,0,396,396)+ore('b8ad9c')+minu('b0692d')
    xml=f'''<?xml version="1.0" encoding="utf-8"?>
<!-- File generato da tools/quadrante.py: modificare lo script, non questo file. -->
<WatchFace width="396" height="396" clipShape="CIRCLE"><Metadata key="CLOCK_TYPE" value="DIGITAL"/><Metadata key="PREVIEW_TIME" value="10:09:20"/>
<Scene backgroundColor="#ff000000">
{group('attivo',vivo,extra=AMB0,attr='alpha="255"')}
{group('riposo',riposo,extra='<Variant mode="AMBIENT" target="alpha" value="255"/>',attr='alpha="0"')}
</Scene></WatchFace>'''
    if dbg=='finti':
        for k_,v_ in {'[STEP_COUNT]':'10890','[BATTERY_PERCENT]':'84','[HEART_RATE]':'"128"'}.items(): xml=xml.replace(k_,esc(v_))
    open(f'{RES}/raw/watchface.xml','w').write(xml.replace('><','>\n<'))
if __name__=='__main__': main()
