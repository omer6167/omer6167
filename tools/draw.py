"""Render self-contained SVGs. No JavaScript or external image requests."""
from math import atan, cos, degrees, pi, sin, sqrt
from html import escape
from datetime import timedelta

def style(theme):
    if theme == "light":
        return ("#f7fbff","#14213c","#465975","#006d64","#d2ddea","#e6f0fb","#b2e2da","#36517f","#f9aa37")
    return ("#101929","#f4f7ff","#b4c4da","#68f7d6","#2e405c","#1d3050","#215261","#9ebcfe","#ffd081")


def start(w,h,title):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="Segoe UI,Arial,sans-serif" role="img"><title>{escape(title)}</title>']


def text(x,y,value,size,col,weight=500,align="start",extra=""):
    return f'<text x="{x}" y="{y}" fill="{col}" font-weight="{weight}" font-size="{size}" text-anchor="{align}" {extra}>{escape(str(value))}</text>'


def box(x,y,w,h,c,r=0,stroke="none"):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}" stroke="{stroke}"/>'


def typing(theme,still=False):
    bg,fg,muted,accent,*_=style(theme)
    sentences=["I'm a developer from Türkiye.", "I build web apps, mobile apps and games."]
    out=start(960,68,' '.join(sentences))
    # The backdrop also protects contrast in Markdown readers without theme support.
    out.append(box(0,0,960,68,"#ffffff" if theme=="light" else "#0d1117",10))
    out.append('<g font-family="Consolas,Liberation Mono,monospace">')
    for i,s in enumerate(sentences[:1] if still else sentences):
        width=len(s)*17.5
        x=(960-width)/2
        if still:
            out.append(text(480,44,s,29,fg,700,"middle"))
            break
        start_at=i*.5
        times=[0]
        values=[0]
        for j in range(1,len(s)+1):
            times.append(round(start_at+.21*j/len(s),6))
            values.append(j*17.5+1)
        for j in range(1,len(s)+1):
            times.append(round(start_at+.435+.055*j/len(s),6))
            values.append((len(s)-j)*17.5)
        times.append(1)
        values.append(0)
        coords=[x+v for v in values]
        anim='dur="11s" calcMode="discrete" keyTimes="'+';'.join(str(v) for v in times)+'" repeatCount="indefinite"'
        out.append(f'<clipPath id="reveal{i}"><rect x="{x-1}" y="0" width="{width+3 if not i else 0}" height="64"><animate attributeName="width" values="'+
                   ';'.join(str(v) for v in values)+f'" {anim}/></rect></clipPath>')
        out.append(text(x,44,s,29,fg,700,"start",f'textLength="{width}" lengthAdjust="spacingAndGlyphs" clip-path="url(#reveal{i})"'))
        out.append(f'<rect x="{x+width+3}" y="17" width="4" height="34" fill="{accent}" opacity="0"><animate attributeName="x" values="'+
                   ';'.join(str(v+3) for v in coords)+f'" {anim}/><animate attributeName="opacity" values="'+
                   ('1;1;0;0' if not i else '0;0;1;1')+'" keyTimes="0;0.499;0.5;1" calcMode="discrete" dur="11s" repeatCount="indefinite"/></rect>')
    return ''.join(out)+'</g></svg>'


def trajectory(weeks):
    # Interpolate a smooth road through the weekly samples, retaining flat peaks.
    samples=[0]+weeks
    peak=max(1,max(weeks))
    heights=[239-92*sqrt(v/peak) for v in samples]
    frames=[]
    time=0
    dist=0
    for i,n in enumerate(weeks):
        dt=1.28-.66*sqrt(n/peak)
        for j in range(20):
            q=j/20
            delta=heights[i+1]-heights[i]
            x=54+(i+q)*70
            y=heights[i]+delta*q*q*(3-2*q)
            angle=degrees(atan(delta*6*q*(1-q)/70))
            if frames:
                dist+=((x-frames[-1][0])**2+(y-frames[-1][1])**2)**.5
            frames.append((x,y,angle,time+dt*q,dist))
        time+=dt
    dist+=((964-frames[-1][0])**2+(heights[-1]-frames[-1][1])**2)**.5
    frames.append((964,heights[-1],0,time,dist))
    return frames


def rider(frames,still):
    # The spokes, crank and articulated knees follow distance travelled.
    end=frames[-1][3]
    times=';'.join(f'{t/end:.6f}' for x,y,a,t,s in frames)
    attrs=f'dur="{end:.3f}s" keyTimes="{times}" repeatCount="indefinite" calcMode="linear"'
    def motion(kind,vals):
        if still:return ""
        return f'<animateTransform attributeName="transform" type="{kind}" values="{";".join(vals)}" {attrs}/>'
    x,y=frames[-1][:2]
    out=[f'<g transform="translate({x} {y})">']
    out.append(motion("translate",[f'{x:.1f} {y:.1f}' for x,y,*_ in frames]))
    out.append('<g>'+motion("rotate",[f'{a:.1f}' for x,y,a,t,s in frames]))
    out.append('<g transform="translate(0 -16)" stroke-linejoin="round" stroke-linecap="round">')
    for w in [-21,21]:
        out.append(f'<g transform="translate({w} 0)"><circle r="15" fill="#93dbee" fill-opacity=".25" stroke="#081b3b" stroke-width="4"/><circle r="12.8" stroke="#fff7e5" stroke-width="1.6" fill="none"/><g>')
        out.append(motion("rotate",[f'{degrees(s/16):.1f}' for *_,s in frames]))
        out.append('<path d="M0 -12V12M-12 0H12M-8 -8L8 8M-8 8L8 -8" stroke="#49658c" stroke-width="1.3"/></g></g>')
    def leg(sign,col):
        poses=[]
        for *_,s in frames:
            a=s/31
            px=-1+sign*6*cos(a)
            py=sign*6*sin(a)
            # Two 16-unit segments from hip to crank
            dx=px+10
            dy=py+22
            length=(dx*dx+dy*dy)**.5
            bend=sqrt(max(0,16*16-(length/2)**2))
            kx=-10+dx/2+dy*bend/length
            ky=-22+dy/2-dx*bend/length
            poses.append(f'M-10 -22L{kx:.1f} {ky:.1f}L{px:.1f} {py:.1f}h5')
        change='' if still else f'<animate attributeName="d" values="{";".join(poses)}" {attrs}/>'
        out.append(f'<path d="{poses[-1]}" stroke="{col}" stroke-width="6" fill="none">{change}</path>')
    leg(-1,"#365887")
    path='M-21 0L-11 -18H12L-1 0H-21M-1 0L-12 -23M21 0L10 -25H16'
    out.append(f'<path d="{path}" stroke="#19213e" stroke-width="5" fill="none"/><path d="{path}" stroke="#ff824e" stroke-width="2.4" fill="none"/>')
    leg(1,"#101b3a")
    out.append('<path d="M-14 -26L-4 -43L5 -41L-5 -21Z" fill="#ff6636" stroke="#882e25" stroke-width="2"/><path d="M-10 -32L0 -42" stroke="#ffbd53" stroke-width="4"/><path d="M2 -39L9 -29L16 -25" stroke="#111e3d" stroke-width="5" fill="none"/><circle cx="7" cy="-49" r="7.5" fill="#13213b"/><path d="M-2 -49Q3 -65 16 -52L11 -52Z" fill="#ff632b" stroke="#983c1f" stroke-width="1.5"/><path d="M-4 -41L-17 -44L-31 -41" fill="none" stroke="#ff6636" stroke-width="3"/></g></g></g>')
    return ''.join(out)


def route(theme,counts,end,still=False):
    bg,fg,muted,accent,border,far,near,line,sun=style(theme)
    weeks=[sum(counts[-91:][i:i+7]) for i in range(0,91,7)]
    frames=trajectory(weeks)
    first=end-timedelta(days=90)
    out=start(1024,325,f'{sum(weeks)} contributions in 13 weeks, by week: {weeks}')
    out.append(box(1,1,1022,323,bg,20,border))
    out.append(text(33,44,'Contribution ride',28,fg,700))
    out.append(text(990,43,f'{sum(weeks):,} contributions  ·  13 weeks',21,accent,650,'end'))
    out.append(f'<circle cx="796" cy="125" r="39" fill="{sun}" opacity=".84"/>')
    out.append(f'<path fill="{far}" d="M2 187L125 103L160 131L205 88L333 170L410 111L495 169L540 133L638 170L720 110L845 176L900 116L1022 180V258H2Z"/>')
    out.append(f'<path fill="{near}" d="M2 151L105 199L172 154L274 195L372 157L468 197L560 176L651 198L748 153L866 189L1022 131V258H2Z"/>')
    for x,h in [(21,42),(40,31),(229,41),(247,30),(500,35),(671,38)]:
        y=229-h
        out.append(f'<path d="M{x} {y}l-11 24h5l-10 19h12v14h7v-14h12l-10-19h5Z" fill="{line}" opacity=".55"/>')
    road='M2 239H54'+' '.join(f'L{x:.1f} {y:.1f}' for x,y,*_ in frames[1:])+'H1022'
    out.append(f'<path d="{road}V285H2Z" fill="{bg}"/>')
    out.append(f'<path d="{road}" fill="none" stroke="{fg}" stroke-width="8"/><path d="{road}" fill="none" stroke="{accent}" stroke-width="3"/>')
    out.append(f'<path d="M984 {frames[-1][1]}v-59" stroke="{fg}" stroke-width="3"/>')
    for j in range(3):
        for i in range(4):
            out.append(box(984+i*7,frames[-1][1]-59+j*7,7,7,'#fff' if (i+j)%2 else '#10213b'))
    for i,count in enumerate(weeks):
        x=124+70*i
        y=frames[20*(i+1)][1]
        out.append(f'<path d="M{x} {y+5}V261" stroke="{border}" stroke-width="2" stroke-dasharray="3 4"/><circle cx="{x}" cy="{y}" r="5" fill="{accent}" stroke="{bg}" stroke-width="2"/>')
        out.append(text(x,279,count,20,accent if count else muted,700,'middle'))
        out.append(text(x,305,(first+timedelta(days=i*7+6)).strftime('%d %b'),14,muted,500,'middle'))
    out.append(rider(frames,still))
    return ''.join(out)+'</svg>'


def dashboard(theme,s):
    bg,fg,muted,accent,border,far,near,line,sun=style(theme)
    out=start(1024,522,"Public GitHub statistics, language distribution, streaks and achievements")
    out.append(box(1,1,1022,520,bg,20,border))
    out.append(text(30,44,"GitHub stats",27,fg,700))
    out.append(text(992,43,s['end'],18,muted,500,'end'))
    items=[('Stars',s['stars']),('Commits · year',s['commits']),('Pull requests',s['prs']),('Issues',s['issues']),('Public repos',s['repos']),('Followers',s['followers'])]
    for i,(title,value) in enumerate(items):
        x=92+i*168
        out.append(text(x,98,f'{value:,}',33,fg,700,'middle'))
        out.append(text(x,126,title,18,muted,500,'middle'))
    out.append(box(30,150,964,1,border))
    out.append(text(30,189,"Top languages",23,fg,700))
    out.append(text(992,187,"By code size in public repositories",17,muted,500,'end'))
    langs=s['langs'][:5]
    if len(s['langs'])>5:langs=langs+[('Other',sum(n for _,n in s['langs'][5:]))]
    colors=['#259995','#e98452','#558af5','#d6af37','#a677df','#8092af']
    total=sum(n for _,n in langs)
    x=30
    for i,(lang,n) in enumerate(langs):
        w=964*n/total
        out.append(box(round(x,2),208,round(w,2),13,colors[i]))
        x+=w
    x=31
    for i,(lang,n) in enumerate(langs):
        out.append(box(x,242,11,11,colors[i],6))
        out.append(text(x+17,253,f'{lang} {n/total:.1%}',17,muted,600))
        x+=165 if lang!='TypeScript' else 198
    out.append(box(30,275,964,1,border))
    for i,(label,value) in enumerate([('Total contributions',s['total']),('Current streak',s['current']),('Longest streak',s['best'])]):
        x=174+i*338
        out.append(text(x,331,f'{value:,}'+(' day' if i and value==1 else ' days' if i else ''),34,accent if i==1 else fg,700,'middle'))
        out.append(text(x,362,label,19,muted,550,'middle'))
    out.append(box(30,389,964,1,border))
    out.append(text(30,429,'Milestones',22,fg,700))
    for i,(title,count) in enumerate([('Active days · year',s['active']),('Languages',len(s['langs'])),('Contributions · year',s['year'])]):
        x=38+324*i
        out.append(f'<g transform="translate({x} 450)"><path d="M7 9H0Q0 27 16 27M35 9H43Q43 27 28 27M21 26V42M9 43H33" stroke="{sun}" stroke-width="4" fill="none"/><path d="M6 3H36L34 19Q31 32 21 32Q11 32 8 19Z" fill="{sun}"/><path d="M21 8L24 14L30 14L25 18L26 24L21 20L16 24L17 18L12 14H18Z" fill="#9c5a0c"/></g>')
        out.append(text(x+61,469,count,24,fg,700))
        out.append(text(x+61,494,title,17,muted,500))
    return ''.join(out)+'</svg>'


def compact(theme,s):
    bg,fg,muted,accent,border,far,near,line,sun=style(theme)
    out=start(400,575,'GitHub activity and top languages')
    out.append(box(1,1,398,573,bg,12,border))
    out.append(text(18,34,'GitHub stats',20,fg,700))
    out.append(text(381,34,s['end'],14,muted,500,'end'))
    items=[('Stars',s['stars']),('Commits · year',s['commits']),('Pull requests',s['prs']),('Issues',s['issues']),('Public repos',s['repos']),('Followers',s['followers'])]
    for i,(title,n) in enumerate(items):
        x=70+i%3*130
        y=74+i//3*64
        out.append(text(x,y,n,23,fg,700,'middle'))
        out.append(text(x,y+20,title,14,muted,500,'middle'))
    out.append(box(18,177,364,1,border))
    out.append(text(18,207,'Top languages by code size',17,fg,700))
    langs=s['langs'][:5]
    if len(s['langs'])>5:langs=langs+[('Other',sum(n for _,n in s['langs'][5:]))]
    for i,(lang,n) in enumerate(langs):
        x=19+(i%2)*190
        y=236+i//2*27
        color=['#259995','#e98452','#558af5','#d6af37','#a677df','#8092af'][i]
        out.append(box(x,y-10,10,10,color,5))
        out.append(text(x+16,y,f'{lang} {n/sum(t for _,t in langs):.1%}',14,muted,600))
    out.append(box(18,311,364,1,border))
    for i,(title,value) in enumerate([('Total contributions',s['total']),('Current streak',s['current']),('Longest streak',s['best']),('Active days · year',s['active']),('Languages',len(s['langs'])),('Contributions · year',s['year'])]):
        x=19
        y=344+i*32+(25 if i>=3 else 0)
        out.append(text(x,y,title,16,muted,550))
        out.append(text(380,y,str(value)+(' days' if i in [1,2] and value!=1 else ' day' if i in [1,2] else ''),18,accent,700,'end'))
    out.append(box(18,433,364,1,border))
    return ''.join(out)+'</svg>'
