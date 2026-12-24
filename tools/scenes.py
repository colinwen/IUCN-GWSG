from art import *
def dusky(*a,**k): return fish('g',*a,**k).replace(TROUT,'#7a5539').replace('#7f2219','#4a3020').replace('#f0b9ad','#dcc7a0')
def hkg(*a,**k): return fish('g',*a,**k).replace(TROUT,'#d9a679').replace('#7f2219','#a96a3e').replace('#f0b9ad','#c9401f')
def foot2(c,y=1262): return f'<rect y="{y}" width="1080" height="{1350-y}" fill="{INK}"/>'+T(60,y+38,c.split(' doi.org')[0],24,'#fff')+T(60,y+70,'doi.org'+c.split(' doi.org')[1]+'. Illustration only: fish and places are simplified.',22,'#cfe1e3')
def sea(y0,y1,i=0): return f'<defs><linearGradient id="s{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#bfe3e6"/><stop offset="1" stop-color="#4f9fab"/></linearGradient></defs><path d="M0,{y0} q45,-16 90,0 '+'t90,0 '*11+f'V{y1} H0 Z" fill="url(#s{i})"/>'
def card(x,y,w,h,t,l,s=30): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="#fff"/>'+T(x+24,y+46,t,35,INK,700)+T(x+24,y+88,l,s,INK,lh=1.2)
def rocks(L,c='#4b4a4f'): return ''.join(f'<path d="M{x-w},{y} C{x-w*.95:.0f},{y-h*.7:.0f} {x-w*.4:.0f},{y-h*1.05:.0f} {x:.0f},{y-h} C{x+w*.5:.0f},{y-h*.95:.0f} {x+w*.95:.0f},{y-h*.5:.0f} {x+w},{y} Z" fill="{k or c}"/>' for x,y,w,h,k in L)
BG='<rect width="1080" height="1350" fill="#f6fafa"/>'
def advice(t): return T(60,1228,t,31,TEAL,700)
S={}
# --- Penghu
b='<defs><linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#bfe3e6"/><stop offset="1" stop-color="#4f9fab"/></linearGradient></defs><rect width="1080" height="1350" fill="#f6fafa"/>'
b+=T(60,104,'Penghu’s fish nurseries reach\nbeyond the no-take zone',68,INK,700,lh=1.06)
b+='<path d="M640,300 C700,252 760,262 800,236 C850,206 905,250 960,262 C1000,270 1040,290 1080,296 L1080,330 L620,330 Z" fill="#8aa06a"/><path d="M0,312 q45,-16 90,0 t90,0 t90,0 t90,0 t90,0 t90,0 t90,0 t90,0 t90,0 t90,0 t90,0 t90,0 V950 H0 Z" fill="url(#s)"/>'
b+='<path d="M0,858 C200,836 420,872 600,846 C760,824 900,760 1080,730 V950 H0 Z" fill="#d9c79c"/>'
b+=f'<rect x="560" y="322" width="490" height="604" rx="18" fill="#fff" fill-opacity=".2" stroke="#fff" stroke-width="6" stroke-dasharray="18 14"/>'
b+='<rect x="588" y="346" width="250" height="56" rx="28" fill="#fff"/>'+T(713,384,'No-take zone',32,INK,700,'middle')
for x,y,h,c in [(860,800,120,'#e08a78'),(965,766,135,'#d9695a'),(770,826,90,'#edb06f'),(1030,745,90,'#edb06f')]: b+=coral(x,y,h,c)
for i,(x,y,h) in enumerate([(70,862,130),(150,858,155),(235,858,125),(320,862,160),(405,866,135),(485,866,120),(610,850,120),(685,842,100)]): b+=algae(x,y,h,i)
b+=fish('g',880,505,215,True)+fish('p',715,600,165)+fish('s',930,640,150,True)
for k,x,y,L,f in [('g',110,735,62,0),('p',205,672,56,0),('s',300,722,58,1),('g',395,668,58,0),('p',455,742,60,1),('s',165,775,52,0),('g',345,782,54,1),('p',610,735,54,0),('s',670,765,50,1)]: b+=fish(k,x,y,L,bool(f))
b+='<rect x="40" y="396" width="440" height="190" rx="14" fill="#fff"/>'+T(66,444,'Key nursery areas',36,INK,700)+T(66,486,'Young fish mostly live among\nalgae. Many of these areas\nare outside no-take zones.',31,INK,lh=1.2)
b+='<path d="M250,588 V640" stroke="#fff" stroke-width="6"/><path d="M236,630 L250,652 L264,630 Z" fill="#fff"/>'
b+=T(60,1012,'Average fish density halved in two years',40,INK,700)+T(1020,1012,'Outline = lost since 2013',27,SOFT,400,'end')
b+=T(60,1078,'2013',34,SOFT,700)+T(60,1158,'2015',34,SOFT,700)
for i in range(10):
    k='gps'[i%3]; b+=fish(k,195+i*88,1066,72)+fish(k,195+i*88,1146,72,ghost=i>4,light='#8fb0b5')
b+=T(60,1228,'What the authors suggest: extend no-take areas and protect nursery habitat.',31,TEAL,700)+foot()

S['penghu']=b.replace(foot(),foot2('Colin Kuo-Chang Wen et al. (2026). Pacific Conservation Biology. doi.org/10.1071/pc25076'))
# --- Azores
b=BG+T(60,104,'A bay in the Azores may be a\nnursery for young dusky groupers',66,INK,700,lh=1.06)
b+='<path d="M0,316 V262 C60,232 120,250 170,214 C230,180 300,214 350,262 C400,286 440,300 470,316 Z" fill="#6f8f5a"/>'
b+=''.join(f'<rect x="{x}" y="{y}" width="36" height="28" fill="#fff"/><path d="M{x-5},{y} L{x+18},{y-17} L{x+41},{y} Z" fill="#c8613f"/>' for x,y in [(60,262),(112,254),(235,232),(290,258)])
b+=sea(316,950,1)+'<path d="M0,872 C240,850 460,880 700,856 C860,842 960,868 1080,880 V950 H0 Z" fill="#cbbf9f"/>'
b+='<rect x="70" y="292" width="390" height="34" rx="6" fill="#a9825a"/>'+''.join(f'<path d="M{x},292 V326" stroke="#7f5d3b" stroke-width="4"/>' for x in range(110,460,50))+''.join(f'<rect x="{x}" y="326" width="76" height="26" rx="10" fill="#6b7f85"/>' for x in(90,226,362))+''.join(f'<path d="M{x},350 C{x-14},520 {x+16},700 {x},866" stroke="#e8eef0" stroke-width="5" fill="none"/>' for x in(128,400))
b+=rocks([(610,882,95,150,None),(760,874,120,235,'#5c5a60'),(690,884,80,95,'#39383d'),(850,884,85,120,None)])
b+=algae(560,880,60,3)+algae(815,880,62,5)
for x,y,L,f in [(190,470,92,0),(320,520,86,1),(205,620,84,0),(330,680,90,1),(215,775,82,0)]: b+=dusky(x,y,L,bool(f))
for x,y,L,f in [(600,665,88,1),(735,585,86,0)]: b+=dusky(x,y,L,bool(f))
b+=f'<rect x="478" y="372" width="190" height="150" rx="14" fill="#fff"/>'+T(573,440,'5.1',72,TROUT,700,'middle')+T(573,476,'per survey, near',25,INK,400,'middle')+T(573,504,'the pontoon',25,INK,400,'middle')
b+=f'<rect x="684" y="372" width="190" height="150" rx="14" fill="#fff"/>'+T(779,440,'2.1',72,TROUT,700,'middle')+T(779,476,'per survey, on',25,INK,400,'middle')+T(779,504,'natural reef',25,INK,400,'middle')
b+='<rect x="916" y="352" width="200" height="560" rx="18" fill="#fff" fill-opacity=".22" stroke="#fff" stroke-width="6" stroke-dasharray="18 14"/>'+T(1062,410,'Marine\nprotected\nareas:\noffshore\nonly',30,'#fff',700,'end').replace('fill="#fff"','fill="#10343c"')
b+=T(60,1012,'What the surveys recorded',40,INK,700)
for x,n,t in [(60,'192','young groupers'),(400,'29 days','May to July 2025'),(730,'1 bay','so these are early results')]: b+=T(x,1092,n,66,TROUT,700)+T(x,1132,t,28,INK)
b+=advice('What the authors suggest: also protect coastal areas used by young fish.')+foot2('Federica Tornatore and João Pedro Barreiros (2027). Regional Studies in Marine Science. doi.org/10.1016/j.rsma.2026.105781')
S['azores']=b
# --- Management
b=BG+T(60,104,'Fishery management rarely\nprotects groupers effectively',68,INK,700,lh=1.06)+sea(312,950,2)
def boat(x,y,c,k=1): return f'<g transform="translate({x},{y}) scale({k})"><path d="M-95,-14 H95 L68,30 H-72 Z" fill="{c}"/><rect x="-40" y="-58" width="62" height="44" fill="#fff" stroke="{INK}" stroke-width="4"/><rect x="-28" y="-46" width="20" height="16" fill="#8fc7d0"/><path d="M48,-14 V-92 M48,-92 L92,-28" stroke="{INK}" stroke-width="5" fill="none"/></g>'
b+=boat(210,300,'#c8613f')+boat(545,304,INK,.85)+boat(860,300,'#d08a1d')
b+='<path d="M302,276 C330,340 322,380 322,420 M330,408 q-2,22 -16,16" stroke="#10343c" stroke-width="4" fill="none"/><path d="M952,276 C985,330 975,370 975,410 M983,398 q-2,22 -16,16" stroke="#10343c" stroke-width="4" fill="none"/>'
n=0
for row in range(10):
    for c in range(10):
        x=92+c*88+(34 if row%2 else 0); y=462+row*49
        good=(row,c) in((4,8),(5,8))
        g=fish('g',x,y,64)
        b+=g if good else g.replace(TROUT,'#2f6f7b').replace('#7f2219','#24596a').replace('#f0b9ad','#5f9aa5')
        n+=1
b+='<ellipse cx="814" cy="683" rx="66" ry="50" transform="rotate(52 814 683)" fill="none" stroke="#fff" stroke-width="7" stroke-dasharray="16 11"/>'
b+='<rect x="430" y="352" width="420" height="80" rx="14" fill="#fff"/>'+T(640,386,'Each fish = 1 in 100 scores',29,INK,700,'middle')+T(640,418,'given by grouper specialists',27,INK,400,'middle')
b+=T(60,1012,'Only about 2 in 100 scores were “highly” or “very effective”',38,INK,700)+T(60,1054,'They cover 50 grouper species, including almost all threatened ones.',29,INK)
def ic(x,t): return f'<circle cx="{x}" cy="1126" r="42" fill="{WATER}"/>'+T(x+56,1119,t,28,INK,700,lh=1.12)
b+=ic(104,'Less fishing\neffort')+f'<g transform="translate(104,1136) scale(.34)">{boat(0,0,"#c8613f")[boat(0,0,"#c8613f").index(">")+1:-4]}</g>'
b+=ic(420,'Regular\nmonitoring')+f'<rect x="399" y="1100" width="42" height="54" rx="5" fill="{INK}"/><path d="M408,1117 H432 M408,1129 H432 M408,1141 H424" stroke="#fff" stroke-width="4"/>'
b+=ic(716,'Protect groupers\nthat gather to spawn')+fish('g',705,1112,40)+fish('g',728,1126,40)+fish('g',704,1143,40)
b+=advice('What the authors call for: stronger fishery management.')+foot2('Sean T. Fennessy et al. (2026). Ocean and Coastal Management. doi.org/10.1016/j.ocecoaman.2025.108065')
S['management']=b
# --- Hong Kong
b=BG+T(60,104,'Water samples can hold traces of\nthe endangered Hong Kong grouper',64,INK,700,lh=1.06)
b+='<path d="M0,316 V270 C120,236 180,196 290,214 C390,228 440,270 560,250 C700,226 800,186 920,216 C1000,236 1040,262 1080,262 V316 Z" fill="#8aa06a"/>'
for x,h in [(60,60),(104,96),(150,74),(620,70),(664,112),(712,86),(756,58),(960,72),(1004,100)]: b+=f'<rect x="{x}" y="{312-h}" width="34" height="{h}" fill="#5d7f88"/>'+''.join(f'<rect x="{x+7}" y="{312-h+10+j*16}" width="20" height="6" fill="#cfe9ec"/>' for j in range(int((h-14)/16)))
b+='<rect y="306" width="1080" height="30" fill="#bfe3e6"/>'+sea(316,950,3)+'<path d="M0,880 C240,856 460,884 700,862 C860,846 960,868 1080,876 V950 H0 Z" fill="#cbbf9f"/>'
b+=rocks([(130,890,140,150,None),(330,890,95,90,'#5c5a60'),(930,886,130,130,'#5c5a60')])
def dna(x,y,L,rot=0,c='#fff'):
    p=lambda s:'M'+' L'.join(f'{-L/2+L*i/24:.1f},{s*9*math.sin(i/24*4*math.pi):.1f}' for i in range(25))
    r=''.join(f'<path d="M{-L/2+L*i/24:.1f},{9*math.sin(i/24*4*math.pi):.1f} V{-9*math.sin(i/24*4*math.pi):.1f}" stroke="{c}" stroke-width="2.5"/>' for i in(1,3,5,7,9,11,13,15,17,19,21,23))
    return f'<g transform="translate({x},{y}) rotate({rot})"><path d="{p(1)}" stroke="{c}" stroke-width="4" fill="none"/><path d="{p(-1)}" stroke="{c}" stroke-width="4" fill="none"/>{r}</g>'
b+=hkg(250,690,300)
for x,y,L,r in [(455,650,58,-20),(530,585,54,15),(470,560,46,-40),(600,520,52,-15),(560,660,44,30),(660,590,48,-35)]: b+=dna(x,y,L,r)
b+=boat(800,302,'#c8613f')
b+=f'<path d="M800,330 V470" stroke="{INK}" stroke-width="4"/><g transform="translate(800,560)"><rect x="-22" y="-92" width="44" height="26" rx="5" fill="{INK}"/><path d="M-18,-66 H18 V-46 C52,-34 54,-14 54,10 V74 C54,92 44,100 28,100 H-28 C-44,100 -54,92 -54,74 V10 C-54,-14 -52,-34 -18,-46 Z" fill="#fff" fill-opacity=".85" stroke="{INK}" stroke-width="5"/><path d="M-50,18 H50 V74 C50,88 42,96 28,96 H-28 C-42,96 -50,88 -50,74 Z" fill="#9bd0d8"/>{dna(0,54,60,-12,TROUT)}</g>'
b+=card(40,372,376,138,'Fish leave DNA behind','A new test looks for this\ngrouper’s DNA in seawater.',28)
b+=card(596,706,444,146,'Six weak signals','All were below the test’s detection\nlimit, so treat them with care.',27)
b+=T(60,1004,'Where the test gave a positive result',38,INK,700)
b+=T(60,1062,'4 of 11 sites',31,TROUT,700)+T(60,1130,'6 of 88 filters',31,TROUT,700)
for i in range(11): b+=f'<path d="M{330+i*64},1050 m0,-32 c20,24 24,32 24,42 a24,24 0 0 1 -48,0 c0,-10 4,-18 24,-42 Z" transform="translate(0,-4)" fill="{TROUT if i<4 else LINE}"/>'
for i in range(88): b+=f'<circle cx="{318+(i%30)*24}" cy="{1112+(i//30)*26}" r="8" fill="{TROUT if i<6 else LINE}"/>'
b+=advice('Why it matters: it could help fill gaps in what we know about this fish.')+foot2('Arthur Chung, Yan Chit Kam and Celia Schunter (2026). Environmental DNA. doi.org/10.1002/edn3.70264')
S['hongkong']=b
if __name__=='__main__':
    from playwright.sync_api import sync_playwright
    from PIL import Image
    with sync_playwright() as p:
        g=p.chromium.launch().new_page(viewport={'width':1080,'height':1350})
        for k,v in S.items():
            g.set_content('<style>body{margin:0}</style>'+svg(v)); g.screenshot(path=k+'.png')
            print(k,g.evaluate("[...document.querySelectorAll('text')].filter(t=>{const r=t.getBoundingClientRect();return r.right>1064||r.left<20}).map(t=>t.textContent.slice(0,30)+' '+Math.round(t.getBoundingClientRect().right))"))
    im=[Image.open(k+'.png').convert('RGB') for k in S]
    s=Image.new('RGB',(2*1000+20,2*1250+20),'white'); [s.paste(i.resize((1000,1250)),((n%2)*1020,(n//2)*1270)) for n,i in enumerate(im)]; s.save('four.png')
