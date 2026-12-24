import random, math
INK,SOFT,WATER,LINE,TROUT,TEAL,OCH='#10343c','#47636a','#eaf2f3','#b9cfd2','#b3372b','#0b7d74','#d08a1d'
FONT="Carlito,Calibri,'Source Sans 3',sans-serif"
def T(x,y,t,s,c=INK,b=400,a='start',lh=1.15):
    ls=t.split('\n')
    return f'<text x="{x}" y="{y}" font-size="{s}" fill="{c}" font-weight="{b}" text-anchor="{a}">'+''.join(f'<tspan x="{x}" dy="{0 if i==0 else s*lh}">{l}</tspan>' for i,l in enumerate(ls))+'</text>'
def fish(kind,x,y,L,flip=False,ghost=False,rot=0,light=None):
    k=L/130; sx=-k if flip else k
    col={'g':TROUT,'p':TEAL,'s':OCH}[kind]; dark={'g':'#7f2219','p':'#075850','s':'#94600d'}[kind]
    if ghost: fill,st,dark='none',light or LINE,light or LINE
    else: fill,st=col,'none'
    A=f'fill="{fill}" stroke="{st}" stroke-width="{3 if ghost else 0}" stroke-linejoin="round" '+('stroke-dasharray="7 6"' if ghost else '')
    F=f'fill="{"none" if ghost else dark}" stroke="{st}" stroke-width="{3 if ghost else 0}" '+('stroke-dasharray="7 6"' if ghost else '')
    if kind=='g':   # stout body, large mouth, rounded tail, long spiny dorsal
        body='M-44,-7 C-30,-24 0,-36 24,-28 C42,-22 56,-10 64,2 C60,8 54,10 46,12 C30,27 -12,28 -44,9 Z'
        fins='<path d="M-42,-6 C-58,-20 -66,-14 -67,1 C-66,16 -58,21 -42,8 Z" %s/><path d="M20,-28 L14,-42 L8,-32 L0,-45 L-5,-32 L-12,-42 L-16,-29 C-28,-40 -40,-32 -38,-12 Z" %s/><path d="M-8,24 C-14,38 -30,36 -32,17 Z" %s/>'%(F,F,F)
        det='' if ghost else ''.join(f'<circle cx="{a}" cy="{b}" r="2.6" fill="#f0b9ad"/>' for a,b in [(-30,-6),(-18,-16),(-16,0),(-4,-22),(-3,-8),(-6,12),(8,2),(10,-16),(-22,11),(9,16)])+f'<path d="M64,2 C54,4 46,6 42,3" stroke="{dark}" stroke-width="3" fill="none"/><path d="M6,8 C-8,4 -14,14 -8,20 C0,20 6,16 6,8 Z" fill="{dark}"/><circle cx="38" cy="-9" r="5" fill="#fff"/><circle cx="39" cy="-9" r="2.8" fill="{INK}"/>'
    elif kind=='p': # deep oval, blunt head with beak, crescent tail
        body='M-42,-8 C-28,-30 4,-38 30,-30 C46,-24 55,-12 56,0 L60,3 L56,8 C48,24 20,33 -4,30 C-22,27 -34,18 -42,9 Z'
        fins='<path d="M-40,-7 L-68,-27 C-58,-8 -58,8 -68,28 L-40,8 Z" %s/><path d="M22,-33 C6,-47 -20,-42 -36,-16 C-18,-32 4,-37 22,-33 Z" %s/><path d="M2,30 C-8,42 -26,36 -32,20 Z" %s/>'%(F,F,F)
        det='' if ghost else ''.join(f'<path d="M{a},{b-7} q8,7 0,14" stroke="#7fc4bc" stroke-width="2.2" fill="none"/>' for a,b in [(-26,0),(-14,-12),(-14,8),(-2,-20),(-2,0),(-2,17),(10,-12),(10,10)])+f'<path d="M53,-3 L62,3 L53,11 Z" fill="#f3e9cf"/><path d="M18,4 C2,-4 -6,4 -4,14 C8,16 16,12 18,4 Z" fill="{dark}"/><circle cx="34" cy="-11" r="4.6" fill="#fff"/><circle cx="35" cy="-11" r="2.6" fill="{INK}"/>'
    else:           # tapered body, pointed snout, forked tail
        body='M-46,-5 C-26,-22 4,-32 26,-22 C42,-14 56,-2 64,8 C48,17 16,24 -10,19 C-28,15 -40,10 -46,6 Z'
        fins='<path d="M-44,-4 L-70,-25 L-60,1 L-70,25 L-44,6 Z" %s/><path d="M20,-25 C8,-44 -6,-38 -12,-25 C-24,-32 -34,-26 -36,-12 Z" %s/><path d="M-6,19 C-14,33 -26,28 -30,13 Z" %s/>'%(F,F,F)
        det='' if ghost else f'<path d="M-42,-1 C-16,-9 14,-9 34,-5 M-36,6 C-14,1 12,2 30,5" stroke="#f7dca6" stroke-width="3" fill="none"/><path d="M14,6 C0,2 -8,8 -8,15 C4,16 12,13 14,6 Z" fill="{dark}"/><circle cx="37" cy="-5" r="4.8" fill="#fff"/><circle cx="38" cy="-5" r="2.7" fill="{INK}"/>'
    return f'<g transform="translate({x},{y}) rotate({rot}) scale({sx:.3f},{k:.3f})">{fins}<path d="{body}" {A}/>{det}</g>'
def algae(x,y,h,seed=0,c='#5f8f3a'):
    r=random.Random(seed); o=''
    for i in range(6):
        a=x+(i-2.5)*h*.17; hh=h*(.6+.4*r.random()); s=r.choice([-1,1])*h*.14
        o+=f'<path d="M{a:.0f},{y} C{a+s:.0f},{y-hh*.35:.0f} {a-s:.0f},{y-hh*.65:.0f} {a+s*.6:.0f},{y-hh:.0f}" stroke="{c if i%2 else "#7fae4c"}" stroke-width="{h*.085:.1f}" stroke-linecap="round" fill="none"/>'
    return o
def coral(x,y,h,c='#e08a78'):
    o=''
    def br(x,y,a,l,w):
        nonlocal o
        if l<h*.13: return
        X,Y=x+l*math.cos(a),y-l*math.sin(a); o+=f'<path d="M{x:.0f},{y:.0f} L{X:.0f},{Y:.0f}" stroke="{c}" stroke-width="{w:.1f}" stroke-linecap="round"/>'
        br(X,Y,a+.5,l*.68,w*.8); br(X,Y,a-.45,l*.7,w*.8)
    br(x,y,math.pi/2,h*.4,h*.13); return o
def foot(y=1262,bg=INK,c='#fff'):
    return f'<rect y="{y}" width="1080" height="{1350-y}" fill="{bg}"/>'+T(60,y+38,'Colin Kuo-Chang Wen et al. (2026). Pacific Conservation Biology. doi.org/10.1071/pc25076',24,c)+T(60,y+70,'Groupers and Wrasses Specialist Group. Fish drawings are simplified.',22,'#cfe1e3')
def svg(b): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1350" width="1080" height="1350" font-family="{FONT}">{b}</svg>'
