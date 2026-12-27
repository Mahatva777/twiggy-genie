"""Draws the dish pictures in web/public/dishes. Each one is a plate seen from above.

Run `python3 web/art/draw.py <folder>` to write the SVG files, then export them as 400 px WebP.
The file name is the dish name without its size, for example "Idli Sambar (Large)" -> idli-sambar.
"""
import math, os, random, sys
O=sys.argv[1].rstrip('/')+'/'; os.makedirs(O,exist_ok=True)
C=200
def P(r,a,cx=C,cy=C): return cx+r*math.cos(a), cy+r*math.sin(a)
def rp(R,rnd,cx=C,cy=C):
    return P(R*math.sqrt(rnd.random()),rnd.random()*6.283,cx,cy)
class A:
    def __init__(s,seed): s.r=random.Random(seed); s.d='';s.b='';s.n=0
    def lin(s,*st,x1=0,y1=0,x2=0,y2=1):
        s.n+=1;i=f'g{s.n}'
        s.d+=f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">'+''.join(f'<stop offset="{o}" stop-color="{c}"/>' for o,c in st)+'</linearGradient>';return f'url(#{i})'
    def rad(s,*st,cx=.5,cy=.5,r=.5):
        s.n+=1;i=f'g{s.n}'
        s.d+=f'<radialGradient id="{i}" cx="{cx}" cy="{cy}" r="{r}">'+''.join(f'<stop offset="{o}" stop-color="{c}"/>' for o,c in st)+'</radialGradient>';return f'url(#{i})'
    def clip(s,r,cx=C,cy=C):
        s.n+=1;i=f'c{s.n}';s.d+=f'<clipPath id="{i}"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>';return f'clip-path="url(#{i})"'
    def c(s,x,y,r,f,e=''): s.b+=f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{f}" {e}/>'
    def path(s,d,f='none',e=''): s.b+=f'<path d="{d}" fill="{f}" {e}/>'
    def shadow(s,r=186): 
        for k,o in((8,.05),(4,.07),(0,.10)): s.c(C,C+9,r+k,'#1a0f08',f'opacity="{o}"')
    def steel(s,r=186,cx=C,cy=C,inner=.84):
        s.c(cx,cy,r,s.lin((0,'#fbfcfd'),(.35,'#c3c9ce'),(.6,'#eef1f3'),(1,'#a3abb2'),x2=1))
        s.c(cx,cy,r*.955,s.lin((0,'#b4bbc1'),(.5,'#f1f3f5'),(1,'#cfd5d9'),x2=1))
        s.c(cx,cy,r*inner,s.lin((0,'#d5dadd'),(.45,'#f7f8f9'),(1,'#bcc4c9'),x2=1))
        s.c(cx,cy,r*inner,'none','stroke="#8f989f" stroke-opacity=".45" stroke-width="2"')
    def bowl(s,rim,rim2,ins,r=186,inner=.84):
        s.c(C,C,r,s.lin((0,rim),(1,rim2),x2=1)); s.c(C,C,r*.965,'none','stroke="#fff" stroke-opacity=".35" stroke-width="3"')
        s.c(C,C,r*inner+3,ins,'opacity=".55"')
    def leaf(s,x,y,z=1,rot=0,col='#2f8f3e',dk='#1c6a2b'):
        s.b+=f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot:.0f}) scale({z})"><path d="M0 14C-3 6-14 7-15-2-15-9-8-10-6-8-8-16 0-20 0-20S8-16 6-8C8-10 15-9 15-2 14 7 3 6 0 14Z" fill="{col}"/><path d="M0 24V-12M0 4L-8-2M0 4L8-2" stroke="{dk}" stroke-width="1.800" fill="none" stroke-linecap="round"/></g>'
    def curry(s,x,y,z=1,rot=0):
        s.b+=f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot:.0f}) scale({z})"><path d="M-22 0C-10-12 10-12 24 0 10 12-10 12-22 0Z" fill="#2c7a35"/><path d="M-20 0H20" stroke="#8fce7e" stroke-width="1.600"/></g>'
    def grains(s,n,R,cols,cx=C,cy=C,L=11,w=5.500,extra=''):
        o={}
        for _ in range(n):
            x,y=rp(R,s.r,cx,cy);a=s.r.random()*3.14;l=L*(.75+.5*s.r.random())/2
            dx,dy=l*math.cos(a),l*math.sin(a)
            s.b+=f'<path d="M{x-dx:.1f} {y-dy:.1f}L{x+dx:.1f} {y+dy:.1f}" stroke="{s.r.choice(cols)}"/>'
    def ringo(s,x,y,r=8):
        s.c(x,y,r,'#e3f3b9','stroke="#5aa63a" stroke-width="3.500"');s.c(x,y,r*.35,'#b9dd86')
    def save(s,n):
        open(O+n+'.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400" width="400" height="400"><defs>{s.d}</defs>{s.b}</svg>')
def rot(a,ang,f):
    a.b+=f'<g transform="rotate({ang} 200 200)">';f();a.b+='</g>'

# dosa
a=A(3);a.shadow();a.steel()
def katori(x,y,r,f1,f2):
    a.c(x+3,y+6,r+2,'#000','opacity=".18"');a.steel(r,x,y,.86);a.c(x,y,r*.84,a.rad((0,f1),(1,f2)))
katori(138,122,47,'#fffef6','#e9ead2')
for _ in range(16): x,y=rp(32,a.r,138,122);a.c(x,y,1.900,'#33241a')
a.curry(140,118,.72,30);a.curry(126,132,.5,-40)
katori(246,104,47,'#e8801e','#b64a0c')
for _ in range(12): x,y=rp(32,a.r,246,104);a.c(x,y,a.r.uniform(2,4.500),'#f7b24d','opacity=".8"')
a.b+='<g transform="rotate(-24 240 208)"><rect x="244" y="86" width="26" height="12" rx="5" fill="#e4572e"/></g>';a.leaf(238,108,.6,20)
def d():
    a.b+='<rect x="26" y="214" width="348" height="84" rx="40" fill="#3a1c07" opacity=".22"/>'
    g=a.lin((0,'#f3c063'),(.22,'#ffdf98'),(.5,'#e29a35'),(.8,'#b9661a'),(1,'#8a430d'))
    a.path('M34 206C120 190 290 190 366 204 378 226 378 262 366 284 280 298 120 298 34 284 22 262 22 228 34 206Z',g)
    a.path('M34 206C24 228 24 262 34 284 48 280 52 262 52 245S48 210 34 206Z','#8a430d');a.path('M37 216C31 232 31 258 37 274 44 268 46 256 46 245S44 222 37 216Z','#f6cf7b')
    for _ in range(120):
        x=a.r.uniform(60,360);y=a.r.uniform(204,284);a.b+=f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{a.r.uniform(2,11):.1f}" ry="{a.r.uniform(1,3):.1f}" fill="#8d4310" opacity="{a.r.uniform(.12,.42):.2f}"/>'
    a.path('M60 214C150 201 280 201 358 213','none','stroke="#fff3cf" stroke-width="5" stroke-linecap="round" opacity=".65"')
    a.path('M56 258C160 268 280 266 368 252','none','stroke="#7c3a0a" stroke-width="3" opacity=".45"')
rot(a,-9,d);a.save('mysore-masala-dosa')

# noodles
a=A(5);a.shadow();a.bowl('#263a4f','#0f1c2a','#0a121b');R=156
a.b+=f'<g {a.clip(R)}>';a.c(C,C,R,'#a8590f')
for i in range(150):
    x,y=rp(R,a.r);t=a.r.random()*6.28;b=a.r.uniform(40,95);t2=t+a.r.uniform(.6,2)
    x1,y1=P(b,t,x,y);x2,y2=P(b,t2,x,y)
    col=a.r.choice(['#f2b84b','#e79f2f','#f7ca6b','#d98a20','#ffd987']);w=a.r.uniform(6,8)
    dd=f'M{x1:.0f} {y1:.0f}Q{x:.0f} {y:.0f} {x2:.0f} {y2:.0f}'
    a.path(dd,'none',f'stroke="#8a4a0c" stroke-width="{w+2.500:.1f}" stroke-linecap="round" opacity=".55"');a.path(dd,'none',f'stroke="{col}" stroke-width="{w:.1f}" stroke-linecap="round"')
a.b+='</g>'
for col,n in(('#ef6a26',13),('#3f9c3c',11),('#d8322c',8),('#efe3f3',8)):
    for _ in range(n):
        x,y=rp(125,a.r);t=a.r.random()*180;l=a.r.uniform(24,40)
        a.b+=f'<g transform="translate({x:.0f} {y:.0f}) rotate({t:.0f})"><path d="M{-l/2:.0f} 3Q0 -7 {l/2:.0f} 3" stroke="#000" stroke-opacity=".2" stroke-width="8" fill="none" stroke-linecap="round" transform="translate(1 3)"/><path d="M{-l/2:.0f} 3Q0 -7 {l/2:.0f} 3" stroke="{col}" stroke-width="7" fill="none" stroke-linecap="round"/></g>'
for _ in range(16): a.ringo(*rp(110,a.r),a.r.uniform(6,9))
for _ in range(40): x,y=rp(130,a.r);a.b+=f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="3" ry="2" fill="#fff6dc"/>'
a.save('veg-hakka-noodles')

# rices
def rice(name,seed,bowl,base,cols,extras):
    a=A(seed);a.shadow();
    if bowl: a.bowl(*bowl)
    else: a.steel()
    a.c(C,C,152,base);a.b+='<g stroke-width="6.500" stroke-linecap="round">';a.grains(560,146,cols,L=13);a.b+='</g>'
    a.c(C,C,152,a.rad((0,'#fff'),(1,'#000'),cx=.4,cy=.35,r=.75),'opacity=".10"')
    extras(a);a.save(name)
def fr(a):
    for col,n in(('#ef7427',26),('#e9c53a',14)):
        for _ in range(n):
            x,y=rp(134,a.r);a.b+=f'<rect x="{x-6:.0f}" y="{y-6:.0f}" width="12" height="12" rx="3" fill="{col}" transform="rotate({a.r.random()*90:.0f} {x:.0f} {y:.0f})"/>'
    for _ in range(26):
        x,y=rp(134,a.r);a.c(x,y,7.500,'#4fae3d');a.c(x-2,y-2.500,2.500,'#a6dc7d')
    for _ in range(16): a.ringo(*rp(120,a.r),7.500)
    for x,y,t in((168,176,-35),(226,210,20),(196,236,-12)):
        a.b+=f'<g transform="translate({x} {y}) rotate({t})"><path d="M-46 6C-20-16 22-16 48-4 24 10-14 18-46 6Z" fill="#000" opacity=".2" transform="translate(2 5)"/><path d="M-46 6C-20-16 22-16 48-4 24 10-14 18-46 6Z" fill="#d3221c"/><path d="M-34 1C-12-10 14-11 32-6" stroke="#ff8d77" stroke-width="3" fill="none" stroke-linecap="round"/><path d="M-46 6L-60 12" stroke="#3f8a35" stroke-width="6" stroke-linecap="round"/></g>'
rice('schezwan-fried-rice',11,('#f3efe7','#cfc7b8','#6b4a2b'),'#a63b10',['#ea7a34','#f29a4c','#d95d22','#f6b469','#c84a18'],fr)
def bi(a):
    for x,y in((150,150),(245,170),(180,245),(252,248),(205,195)):
        s=a.r.uniform(30,38);t=a.r.random()*60
        a.b+=f'<g transform="translate({x} {y}) rotate({t:.0f})"><rect x="{-s/2:.0f}" y="{-s/2+5:.0f}" width="{s:.0f}" height="{s:.0f}" rx="7" fill="#000" opacity=".22"/><rect x="{-s/2:.0f}" y="{-s/2:.0f}" width="{s:.0f}" height="{s:.0f}" rx="7" fill="#fbe3b0"/><path d="M{-s/2+5:.0f} -4H{s/2-5:.0f}M{-s/2+5:.0f} 6H{s/2-5:.0f}" stroke="#c4681b" stroke-width="4" stroke-linecap="round"/></g>'
    for _ in range(34):
        x,y=rp(120,a.r);a.path(f'M{x:.0f} {y:.0f}q{a.r.uniform(-16,16):.0f} {a.r.uniform(-16,16):.0f} {a.r.uniform(-26,26):.0f} {a.r.uniform(-18,18):.0f}','none','stroke="#7a3810" stroke-width="4" stroke-linecap="round"')
    for x,y,z,t in((200,140,1.300,10),(150,205,1.100,-50),(240,214,1.200,70),(212,262,1,170),(280,190,.9,30)): a.leaf(x,y,z,t)
    for _ in range(9):
        x,y=rp(125,a.r);a.path(f'M{x-9:.0f} {y:.0f}q9-14 18 0q-3 7-9 4q-6 3-9-4Z','#f4d79a','stroke="#c99a50" stroke-width="1.500"')
rice('paneer-biryani',21,('#b86a34','#7c3d17','#40200c'),'#d99b2f',['#fff6dd','#ffeeb9','#ffd45c','#f7b52c','#fffaf0','#f08a24'],bi)

# curries
def curry(name,seed,bowl,c1,c2,f):
    a=A(seed);a.shadow();a.bowl(*bowl) if bowl else a.steel()
    a.c(C,C,154,a.rad((0,c1),(.75,c1),(1,c2)));f(a);a.save(name)
def swirl(a,turn=2.300,R=95,w=9,op=.95):
    pts=[P(R*i/90,turn*6.283*i/90,200,196) for i in range(4,91)]
    d='M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in pts)
    a.path(d,'none',f'stroke="#fff4df" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" opacity="{op}"')
def dal(a):
    for _ in range(330):
        x,y=rp(146,a.r);t=a.r.random()*180;col=a.r.choice(['#2f150b','#4a2112','#6f3418','#8a441e','#3a1a0e'])
        a.b+=f'<g transform="translate({x:.0f} {y:.0f}) rotate({t:.0f})"><ellipse rx="8" ry="5" fill="{col}"/><path d="M-4-2H2" stroke="#d99a68" stroke-width="1.600" stroke-linecap="round" opacity=".7"/></g>'
    swirl(a);a.b+='<g transform="rotate(14 200 196)"><rect x="180" y="182" width="40" height="36" rx="6" fill="#000" opacity=".25"/><rect x="180" y="176" width="40" height="36" rx="6" fill="#ffd94f"/><rect x="185" y="180" width="30" height="11" rx="4" fill="#fff2a8"/></g>'
    a.leaf(142,150,1.200,-30);a.leaf(262,240,1.300,60);a.leaf(252,142,.9,20)
curry('dal-makhani',31,('#d9863d','#8c4715','#341506'),'#7a3517','#4a1c0b',dal)
def pan(a):
    for _ in range(50): x,y=rp(140,a.r);a.c(x,y,a.r.uniform(2,7),'#ffa24a','opacity=".45"')
    swirl(a,1.600,124,8,.8)
    for x,y in((132,140),(196,118),(262,146),(118,208),(184,186),(250,212),(284,196),(150,268),(214,258),(262,270)):
        s=a.r.uniform(42,50);t=a.r.uniform(-28,28)
        a.b+=f'<g transform="translate({x} {y}) rotate({t:.0f})"><rect x="{-s/2:.0f}" y="{-s/2+6:.0f}" width="{s:.0f}" height="{s:.0f}" rx="9" fill="#7c1d04" opacity=".5"/><rect x="{-s/2:.0f}" y="{-s/2:.0f}" width="{s:.0f}" height="{s:.0f}" rx="9" fill="#f6cf98"/><rect x="{-s/2+3:.0f}" y="{-s/2+2:.0f}" width="{s-6:.0f}" height="{s-10:.0f}" rx="7" fill="#fff3dd"/><path d="M{-s/2+4:.0f} {s/2-12:.0f}Q0 {s/2-22:.0f} {s/2-4:.0f} {s/2-14:.0f}V{s/2-6:.0f}Q0 {s/2+2:.0f} {-s/2+4:.0f} {s/2-6:.0f}Z" fill="#ee7a28" opacity=".85"/></g>'
    for x,y,z,t in((166,150,1.200,10),(228,176,1.300,-40),(140,238,1,60),(240,244,1.100,140)): a.leaf(x,y,z,t)
curry('paneer-butter-masala',41,None,'#e5551b','#b5330a',pan)
def gj(a):
    for x,y in((148,146),(248,140),(120,226),(206,206),(284,222),(200,284)):
        a.c(x+3,y+8,46,'#4d1d02','opacity=".45"');a.c(x,y,45,a.rad((0,'#c4652a'),(.55,'#8b3610'),(1,'#511a05'),cx=.38,cy=.32,r=.75))
        a.b+=f'<ellipse cx="{x-14}" cy="{y-18}" rx="13" ry="8" fill="#ffe3bf" opacity=".75" transform="rotate(-32 {x-14} {y-18})"/>'
        for _ in range(7):
            u,v=rp(24,a.r,x+4,y+4);a.b+=f'<rect x="{u-5:.0f}" y="{v-2:.0f}" width="11" height="4" rx="2" fill="{a.r.choice(["#8fbf4d","#b8d975","#6da23a"])}" transform="rotate({a.r.random()*180:.0f} {u:.0f} {v:.0f})"/>'
    for _ in range(14):
        x,y=rp(140,a.r);a.path(f'M{x:.0f} {y:.0f}q10-8 18 0q-8 10-18 0Z','#e0527a')
curry('gulab-jamun',51,('#ffffff','#cfd8e6','#7a4212'),'#f0a637','#c4701a',gj)

# pav bhaji
a=A(61);a.shadow();a.steel()
def bun(x,y,t):
    g=a.rad((0,'#f6b85c'),(.6,'#d9822c'),(1,'#9d4d12'),cx=.42,cy=.35,r=.72)
    a.b+=f'<g transform="translate({x} {y}) rotate({t})"><rect x="-58" y="-46" width="116" height="100" rx="34" fill="#000" opacity=".2"/><rect x="-58" y="-54" width="116" height="100" rx="34" fill="{g}"/><path d="M-34-34C-14-44 16-44 34-34" stroke="#ffe6b5" stroke-width="8" fill="none" stroke-linecap="round" opacity=".75"/></g>'
bun(250,112,14);bun(296,206,28)
a.c(155,226,100,'#000','opacity=".18"');a.steel(98,152,218,.88);a.c(152,218,84,a.rad((0,'#e4521a'),(1,'#a82c08')))
for _ in range(130):
    x,y=rp(78,a.r,152,218);a.c(x,y,a.r.uniform(2,6),a.r.choice(['#f07a34','#c43c0e','#f59a4a','#7fae3a','#d9481a']),'opacity=".85"')
a.b+='<g transform="rotate(-12 152 212)"><rect x="132" y="200" width="40" height="34" rx="6" fill="#000" opacity=".25"/><rect x="132" y="194" width="40" height="34" rx="6" fill="#ffdc58"/><rect x="137" y="198" width="30" height="10" rx="4" fill="#fff4b3"/></g>'
for _ in range(16): x,y=rp(66,a.r,152,218);a.b+=f'<rect x="{x:.0f}" y="{y:.0f}" width="9" height="9" rx="2.500" fill="#f3dced" stroke="#b85c93" stroke-width="1.500"/>'
a.leaf(114,190,1,-20);a.leaf(190,252,1.100,50)
a.b+='<g transform="translate(262 300) rotate(-28)"><path d="M-34 0A34 34 0 0 1 34 0Z" fill="#7fb52c"/><path d="M-28 0A28 28 0 0 1 28 0Z" fill="#eef7a8"/><path d="M0 0V-26M0 0L-20-16M0 0L20-16" stroke="#b9d455" stroke-width="3"/></g>'
a.save('pav-bhaji')

# idli
a=A(71);a.shadow()
a.c(C,C,186,a.lin((0,'#58a848'),(1,'#1f6b31'),x2=1));a.path('M16 214C120 190 280 206 384 186','none','stroke="#a8db85" stroke-width="7"')
a.b+=f'<g {a.clip(184)}>'
for i in range(9):
    x=46+i*38;a.path(f'M{x} {206}Q{x+16} 130 {x+44} {70 if 1<i<7 else 120}M{x} 208Q{x+14} 280 {x+38} {330 if 1<i<7 else 280}','none','stroke="#2b7d38" stroke-width="2.500" opacity=".7"')
a.b+='</g>'
def idli(x,y):
    a.c(x+3,y+9,63,'#0b2b12','opacity=".35"');a.c(x,y,62,a.rad((0,'#ffffff'),(.7,'#f6f3ea'),(1,'#d3cdbd'),cx=.42,cy=.38,r=.65))
    for _ in range(26): u,v=rp(48,a.r,x,y);a.c(u,v,a.r.uniform(1,2.200),'#d8d1c0')
idli(134,142);idli(118,262);idli(222,212)
a.c(293,113,48,'#0b2b12','opacity=".3"');a.steel(46,290,106,.86);a.c(290,106,39,a.rad((0,'#ea8722'),(1,'#b4470b')))
for _ in range(14): x,y=rp(30,a.r,290,106);a.c(x,y,a.r.uniform(2,4),'#f9bd5c')
a.leaf(290,106,.7,20)
a.c(305,293,46,'#0b2b12','opacity=".3"');a.steel(44,302,286,.86);a.c(302,286,37,'#fdfcef')
for _ in range(12): x,y=rp(27,a.r,302,286);a.c(x,y,2,'#33241a')
a.curry(302,286,.7,-30);a.save('idli-sambar')

# ---- pieces shared by the dishes below ----
def g(a,x,y,t,body,z=1): a.b+=f'<g transform="translate({x:.0f} {y:.0f}) rotate({t:.0f}) scale({z})">{body}</g>'
def many(a,n,R,f,cx=C,cy=C):
    for _ in range(n): f(*rp(R,a.r,cx,cy))
def dots(a,n,R,cols,lo=2,hi=5,cx=C,cy=C,op=1): many(a,n,R,lambda x,y:a.c(x,y,a.r.uniform(lo,hi),a.r.choice(cols),f'opacity="{op}"'),cx,cy)
def dice(a,n,R,cols,s=12,cx=C,cy=C): many(a,n,R,lambda x,y:g(a,x,y,a.r.random()*90,f'<rect x="{-s/2}" y="{-s/2+2}" width="{s}" height="{s}" rx="3" fill="#000" opacity=".18"/><rect x="{-s/2}" y="{-s/2}" width="{s}" height="{s}" rx="3" fill="{a.r.choice(cols)}"/>'),cx,cy)
def peas(a,n,R,cx=C,cy=C):
    def f(x,y): a.c(x,y,7.5,'#4fae3d');a.c(x-2,y-2.5,2.5,'#a6dc7d')
    many(a,n,R,f,cx,cy)
def herbs(a,pts):
    for i,(x,y) in enumerate(pts): a.leaf(x,y,a.r.uniform(.95,1.3),a.r.random()*360)
def scallion(a,n,R,cx=C,cy=C): many(a,n,R,lambda x,y:a.ringo(x,y,a.r.uniform(6,8.5)),cx,cy)
def cube(a,x,y,s=46,top='#fff3dd',side='#f0c58c',mark='#ee7a28',t=None):
    t=a.r.uniform(-30,30) if t is None else t
    g(a,x,y,t,f'<rect x="{-s/2}" y="{-s/2+6}" width="{s}" height="{s}" rx="9" fill="#2a0a00" opacity=".4"/><rect x="{-s/2}" y="{-s/2}" width="{s}" height="{s}" rx="9" fill="{side}"/><rect x="{-s/2+3}" y="{-s/2+2}" width="{s-6}" height="{s-10}" rx="7" fill="{top}"/><path d="M{-s/2+8} {-s/2+12}H{s/2-10}M{-s/2+8} 2H{s/2-8}" stroke="{mark}" stroke-width="5" stroke-linecap="round" opacity=".75"/>')
def pepper(a,x,y,col): g(a,x,y,a.r.random()*360,f'<path d="M-20-10Q0-24 20-8Q22 8 12 14Q0 2-14 12Q-24 4-20-10Z" fill="#000" opacity=".25" transform="translate(2 5)"/><path d="M-20-10Q0-24 20-8Q22 8 12 14Q0 2-14 12Q-24 4-20-10Z" fill="{col}"/><path d="M-13-8Q0-17 13-7" stroke="#fff" stroke-width="3" fill="none" stroke-linecap="round" opacity=".45"/>')
def chunk(a,x,y,z,c1,c2,c3):
    f=a.rad((0,c1),(.6,c2),(1,c3),cx=.4,cy=.32,r=.75)
    p='M-30-8C-28-26-6-30 10-25 30-22 36-4 30 10 24 26 4 28-12 24-28 22-34 8-30-8Z'
    g(a,x,y,a.r.random()*360,f'<path d="{p}" fill="#1c0700" opacity=".4" transform="translate(3 7)"/><path d="{p}" fill="{f}"/><path d="M-16-14Q0-20 14-14M-18 2Q-4-4 10 2" stroke="#fff" stroke-width="4" fill="none" stroke-linecap="round" opacity=".28"/>',z)
def drum(a,x,y,t,z,c1,c2,c3):
    f=a.rad((0,c1),(.6,c2),(1,c3),cx=.4,cy=.32,r=.75)
    g(a,x,y,t,f'<path d="M20-7H58V7H20Z" fill="#f6ead2"/><circle cx="60" cy="-6" r="8" fill="#fff8e8"/><circle cx="60" cy="6" r="8" fill="#f1e2c4"/><path d="M-44 0C-44-28-14-36 8-24 24-16 32-10 34 0 32 10 24 16 8 24-14 36-44 28-44 0Z" fill="{f}"/><path d="M-26-14Q-10-24 8-14" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round" opacity=".35"/><path d="M-22 8l20 8M-26-2l24 8" stroke="{c3}" stroke-width="4" stroke-linecap="round" opacity=".6"/>',z)
def egg(a,x,y,t,z=1): g(a,x,y,t,'<ellipse cx="3" cy="7" rx="33" ry="25" fill="#000" opacity=".22"/><ellipse rx="33" ry="25" fill="#fffdf7"/><ellipse rx="33" ry="25" fill="none" stroke="#e6dcc8" stroke-width="2"/><circle cx="2" r="14.500" fill="#f6a81c"/><circle cx="-2" cy="-4" r="6" fill="#ffd35c"/>',z)
def onion(a,x,y,r=15):
    a.c(x,y,r,'none','stroke="#b85c93" stroke-width="5"');a.c(x,y,r-1,'none','stroke="#f8e4f1" stroke-width="3"')
def tomato(a,x,y,r=20):
    a.c(x+2,y+4,r,'#000','opacity=".2"');a.c(x,y,r,'#d92f1f');a.c(x,y,r*.8,'#f4614a')
    for i in range(5): u,v=P(r*.45,i*1.257,x,y);a.c(u,v,r*.2,'#ffd08a')
def cucumber(a,x,y,r=22):
    a.c(x+2,y+4,r,'#000','opacity=".2"');a.c(x,y,r,'#3f8f3a');a.c(x,y,r*.86,'#dff2b8')
    for i in range(8): u,v=P(r*.42,i*.785,x,y);a.b+=f'<ellipse cx="{u:.1f}" cy="{v:.1f}" rx="2.500" ry="1.500" fill="#a9cf7a"/>'
def lemon(a,x,y,t,z=1): g(a,x,y,t,'<path d="M-34 0A34 34 0 0 1 34 0Z" fill="#e5b80c"/><path d="M-28 0A28 28 0 0 1 28 0Z" fill="#fff3a6"/><path d="M0 0V-26M0 0L-20-16M0 0L20-16" stroke="#f0cf3f" stroke-width="3"/>',z)
def peanut(a,x,y): g(a,x,y,a.r.random()*180,'<ellipse cx="1" cy="4" rx="11" ry="7" fill="#000" opacity=".2"/><ellipse rx="11" ry="7" fill="#e8bd78"/><path d="M-9 0H9" stroke="#b9833d" stroke-width="1.500"/><ellipse cx="-3" cy="-3" rx="4" ry="1.800" fill="#fff0cf"/>')
def redchilli(a,x,y,t,z=1): g(a,x,y,t,'<path d="M-40 4C-18-12 18-12 42-2 20 9-12 14-40 4Z" fill="#000" opacity=".22" transform="translate(2 5)"/><path d="M-40 4C-18-12 18-12 42-2 20 9-12 14-40 4Z" fill="#b51d16"/><path d="M-26 0C-10-7 12-8 28-4" stroke="#f0705a" stroke-width="3" fill="none" stroke-linecap="round"/>',z)
def cashew(a,x,y): g(a,x,y,a.r.random()*360,'<path d="M-12 4C-12-12 12-12 12 4 12 10 5 10 4 4 2-2-3-2-4 4-5 10-12 10-12 4Z" fill="#f4d79a" stroke="#c99a50" stroke-width="1.500"/>')
def lettuce(a,x,y,z,t,col='#6fb544',dk='#3f8a2f'): g(a,x,y,t,f'<path d="M0 44C-30 44-46 24-42 4-52-10-36-30-24-28-18-46 8-48 14-34 32-42 46-22 38-8 50 8 36 38 0 44Z" fill="{col}"/><path d="M0 42V-26M0 20L-24 2M0 20L24 2M0-2L-16-16M0-2L16-16" stroke="{dk}" stroke-width="2.500" fill="none" stroke-linecap="round" opacity=".7"/>',z)
def small(a,x,y,r,f1,f2,seeds=None,n=14,lo=2,hi=4):
    a.c(x+3,y+7,r+2,'#000','opacity=".2"');a.steel(r,x,y,.86);a.c(x,y,r*.84,a.rad((0,f1),(1,f2)))
    if seeds: dots(a,n,r*.66,seeds,lo,hi,x,y,.9)
def chutney(a,x,y,r=42): small(a,x,y,r,'#fffef6','#e9ead2',['#33241a'],12,1.5,2.2);a.curry(x,y,.6,30)
def sambar(a,x,y,r=42): small(a,x,y,r,'#e8801e','#b64a0c',['#f7b24d','#ffcf7a']);a.leaf(x,y,.6,20)
def green(a,x,y,r=42): small(a,x,y,r,'#63a83a','#3c7a22',['#86c95a','#2f6418'])
def friedonion(a,n,R): many(a,n,R,lambda x,y:a.path(f'M{x:.0f} {y:.0f}q{a.r.uniform(-16,16):.0f} {a.r.uniform(-16,16):.0f} {a.r.uniform(-26,26):.0f} {a.r.uniform(-18,18):.0f}','none','stroke="#7a3810" stroke-width="4" stroke-linecap="round"'))
def bun2(a,x,y,t,z=1):
    f=a.rad((0,'#f6b85c'),(.6,'#d9822c'),(1,'#9d4d12'),cx=.42,cy=.35,r=.72)
    g(a,x,y,t,f'<rect x="-58" y="-46" width="116" height="100" rx="38" fill="#000" opacity=".2"/><rect x="-58" y="-54" width="116" height="100" rx="38" fill="{f}"/><path d="M-34-34C-14-44 16-44 34-34" stroke="#ffe6b5" stroke-width="8" fill="none" stroke-linecap="round" opacity=".75"/>',z)
def bread(a,x,y,r,c1='#f2cf8d',c2='#d79a4a',spot='#8d4a16',n=34):
    a.c(x+3,y+8,r,'#000','opacity=".22"');a.c(x,y,r,a.rad((0,c1),(.8,c1),(1,c2)))
    many(a,n,r*.82,lambda u,v:a.b.__class__ and g(a,u,v,a.r.random()*180,f'<ellipse rx="{a.r.uniform(4,13):.1f}" ry="{a.r.uniform(3,7):.1f}" fill="{spot}" opacity="{a.r.uniform(.2,.55):.2f}"/>'),x,y)

WH=('#f3efe7','#cfc7b8','#6b4a2b');CL=('#b86a34','#7c3d17','#40200c');CO=('#d9863d','#8c4715','#341506');NV=('#263a4f','#0f1c2a','#0a121b');PO=('#ffffff','#cfd8e6','#8a94a6');GR=('#2f6b52','#123b29','#0a2018')

# ---- rice ----
def f(a):
    many(a,26,130,lambda x,y:g(a,x,y,a.r.random()*360,'<path d="M-14 0C-12-12 4-14 12-6 20 2 8 12-4 10-12 10-15 6-14 0Z" fill="#000" opacity=".15" transform="translate(1 4)"/><path d="M-14 0C-12-12 4-14 12-6 20 2 8 12-4 10-12 10-15 6-14 0Z" fill="#ffd23f"/><path d="M-6-4Q2-8 8-3" stroke="#fff3b0" stroke-width="3" fill="none" stroke-linecap="round"/>'))
    dice(a,16,130,['#ef7427'],11);peas(a,20,132);scallion(a,16,120)
rice('egg-fried-rice',101,NV,'#d9a95a',['#fbe8bd','#f4d798','#fff3d6','#e9c37c'],f)
def f(a):
    many(a,12,125,lambda x,y:peanut(a,x,y));dots(a,46,135,['#33241a'],2,3)
    for x,y,t in((150,150,20),(250,170,-40),(180,256,70),(262,250,10)): a.curry(x,y,.95,t)
    redchilli(a,214,206,-25,.95);redchilli(a,150,214,40,.8)
rice('lemon-rice',102,None,'#e0b01e',['#ffe25a','#ffd52e','#fff0a0','#f5c518'],f)
def f(a):
    many(a,70,138,lambda x,y:g(a,x,y,a.r.random()*180,'<path d="M-8 0Q0-4 8 0Q0 4-8 0Z" fill="#6b3f17"/>'));herbs(a,[(200,190),(160,240),(252,150)])
rice('jeera-rice',103,CL,'#d9cfb8',['#ffffff','#fffaf0','#f1e9d6','#fff6e2'],f)
def f(a):
    a.c(C,C,152,'#e9b848','opacity=".45"');dots(a,150,142,['#f7d777','#d99a26','#ffe69a','#c98620'],3,6);dice(a,12,125,['#ef7427'],11);peas(a,14,125)
    a.c(206,192,30,'#ffd95c','opacity=".8"');a.c(198,184,10,'#fff6c4');a.curry(160,150,.9,40);herbs(a,[(250,232),(162,240)])
rice('millet-khichdi',104,GR,'#d9a336',['#f1cc6a','#e3b045','#f9df96'],f)
def f(a):
    dice(a,24,130,['#ef7427','#f08a34'],14);peas(a,22,130)
    many(a,14,125,lambda x,y:g(a,x,y,a.r.random()*180,'<rect x="-15" y="-4" width="30" height="8" rx="4" fill="#3f9c3c"/><path d="M-10-1H10" stroke="#9ad97e" stroke-width="2"/>'))
    friedonion(a,24,120);herbs(a,[(200,140),(150,210),(246,220),(204,264)]);many(a,6,120,lambda x,y:cashew(a,x,y))
rice('veg-dum-biryani',105,CO,'#d99b2f',['#fff6dd','#ffeeb9','#ffd45c','#f7b52c','#fffaf0'],f)
def f(a):
    friedonion(a,26,125);egg(a,150,160,-20,1.25);egg(a,252,180,35,1.25);egg(a,190,258,5,1.25);herbs(a,[(206,140),(250,252),(140,226)])
rice('egg-biryani',106,CL,'#d08a2a',['#fff1cf','#ffd45c','#f3a63a','#fffaf0','#e9842a'],f)
def f(a):
    friedonion(a,26,125)
    for x,y in((150,150),(240,148),(196,206),(268,226),(150,254),(222,280)): chunk(a,x,y,1.02,'#a85a2e','#6f3014','#3a1405')
    herbs(a,[(196,146),(142,206),(236,262),(272,178)])
rice('mutton-biryani',107,CO,'#c98326',['#fff1cf','#f7c552','#eda23a','#fff8e8','#d97a22'],f)
def f(a):
    friedonion(a,24,125);K=('#f0a04a','#c9601c','#7f2f08')
    drum(a,168,164,-28,1.15,*K);drum(a,244,218,150,1.15,*K);drum(a,168,268,12,.95,*K);herbs(a,[(232,142),(150,216),(262,268)])
    many(a,5,120,lambda x,y:cashew(a,x,y))
rice('hyderabadi-chicken-biryani',108,CL,'#cf8a24',['#fff1cf','#ffd45c','#f39a30','#fffaf0','#ea7a26'],f)

# ---- curries and bowls ----
def f(a):
    dots(a,70,145,['#d9531d','#8e2408','#e87a3a'],2,6,op=.7)
    for x,y,c in((150,120,'#3f9c3c'),(262,176,'#d8322c'),(120,190,'#d8322c'),(212,252,'#3f9c3c'),(270,254,'#3f9c3c'),(214,146,'#efc9dc'),(150,266,'#efc9dc')): pepper(a,x,y,c)
    for x,y in((190,112),(252,132),(160,170),(222,196),(172,226),(256,220),(222,290)): cube(a,x,y,42)
    herbs(a,[(200,168),(136,232),(284,206)])
curry('kadai-paneer',201,CO,'#a93a10','#6a1d06',f)
def f(a):
    swirl(a,1.7,124,9,.85)
    for x,y in((146,146),(232,130),(268,204),(190,206),(130,232),(226,274)): chunk(a,x,y,1.1,'#ffb066','#e0661f','#a83a08')
    herbs(a,[(188,150),(246,238),(160,268)])
curry('butter-chicken',202,CO,'#f07a2c','#c94e10',f)
def f(a):
    dots(a,60,145,['#e2431b','#ff8a4a'],2,7,op=.55)
    for x,y in((150,140),(238,134),(276,204),(194,200),(130,224),(214,272)): chunk(a,x,y,1.12,'#a5502c','#6d240f','#380c03')
    many(a,16,110,lambda x,y:g(a,x,y,a.r.random()*180,'<rect x="-14" y="-2" width="28" height="4" rx="2" fill="#f6dc8e"/>'));herbs(a,[(196,142),(256,250)])
curry('rogan-josh',203,None,'#a81f0c','#650d04',f)
def f(a):
    dots(a,130,145,['#2a1208','#8a4a1e','#c98a4a','#3c1a0a'],2,5)
    for x,y in((150,146),(236,136),(272,212),(190,208),(134,232),(216,276)): chunk(a,x,y,1.08,'#b8672a','#7a3812','#3d1604')
    for x,y,t in((196,146,20),(250,176,-50),(160,262,70),(232,240,10)): a.curry(x,y,1,t)
    redchilli(a,150,196,-30,.8)
curry('chettinad-chicken',204,CL,'#6b3212','#3a1605',f)
def f(a):
    dots(a,110,146,['#f7a04a','#b8400e','#ffc27a'],2,6,op=.8)
    sh=a.rad((0,'#ff8a4a'),(.6,'#e2481a'),(1,'#a32407'),cx=.4,cy=.32,r=.75);L=''
    for s in(-1,1):
        for i,(u,v) in enumerate(((104,-6),(108,26),(96,58))): L+=f'<path d="M{s*52} {8+i*14}Q{s*84} {v-26} {s*u} {v+6}" stroke="#d9421a" stroke-width="13" fill="none" stroke-linecap="round"/><path d="M{s*52} {5+i*14}Q{s*84} {v-29} {s*u} {v+3}" stroke="#ff9a62" stroke-width="3.500" fill="none" stroke-linecap="round" opacity=".7"/>'
        L+=f'<path d="M{s*44}-22Q{s*92}-36 {s*78}-70" stroke="#d9421a" stroke-width="17" fill="none" stroke-linecap="round"/><path d="M{s*80}-62C{s*110}-70 {s*106}-110 {s*70}-116 {s*82}-100 {s*76}-92 {s*62}-98 {s*46}-84 {s*58}-62 {s*80}-62Z" fill="{sh}"/>'
    g(a,200,214,-14,f'<g opacity=".3" transform="translate(3 9)"><ellipse rx="66" ry="50" fill="#200"/></g>{L}<path d="M-66-4C-64-40-30-50 0-50S64-40 66-4C62 34 34 50 0 50S-62 34-66-4Z" fill="{sh}"/><path d="M-36-26Q0-42 36-26" stroke="#ffd0a8" stroke-width="7" fill="none" stroke-linecap="round" opacity=".6"/><path d="M-26 6Q0 18 26 6M-14 24Q0 30 14 24" stroke="#8c1f06" stroke-width="4" fill="none" stroke-linecap="round" opacity=".6"/><circle cx="-14" cy="-52" r="6" fill="#1c0a05"/><circle cx="14" cy="-52" r="6" fill="#1c0a05"/>')
    herbs(a,[(118,268),(286,270)]);a.curry(200,300,1,10)
curry('crab-masala',205,NV,'#d9641e','#9c3408',f)
def prawn(a,x,y,t,z=1):
    s=''.join(f'<path d="M{30*math.cos(q):.1f} {30*math.sin(q):.1f}L{52*math.cos(q):.1f} {52*math.sin(q):.1f}" stroke="#d4471a" stroke-width="3.500" stroke-linecap="round" opacity=".75"/>' for q in(3.3,3.85,4.4,4.95,5.5))
    ar='M-41 8A41 41 0 1 1 36 20'
    g(a,x,y,t,f'<path d="{ar}" stroke="#5a1a00" stroke-width="28" fill="none" stroke-linecap="round" opacity=".3" transform="translate(3 7)"/><path d="{ar}" stroke="#f47a3e" stroke-width="27" fill="none" stroke-linecap="round"/><path d="{ar}" stroke="#ffb98c" stroke-width="10" fill="none" stroke-linecap="round" opacity=".9"/>{s}<path d="M36 20L20 46L38 40L50 52L54 26Z" fill="#d4471a"/>',z)
def f(a):
    dots(a,50,145,['#ffd98a','#e88a1c'],2,6,op=.7);swirl(a,1.3,130,6,.6)
    for x,y,t in((148,150,-20),(252,152,60),(140,254,-80),(246,256,140)): prawn(a,x,y,t,.92)
    for x,y,t in((200,120,20),(200,204,-40),(196,292,10)): a.curry(x,y,1,t)
curry('prawn-curry',206,CL,'#f3ab3c','#cf7414',f)
def f(a):
    for x,y in((140,150),(214,128),(272,180),(196,200),(128,226),(256,250),(186,276)): chunk(a,x,y,.98,'#d9803a','#9c4a16','#4e1c04')
    many(a,16,125,lambda x,y:peanut(a,x,y));redchilli(a,170,168,-30,.9);redchilli(a,240,214,35,.9);redchilli(a,164,244,10,.8);scallion(a,18,125)
    many(a,30,135,lambda x,y:g(a,x,y,a.r.random()*180,'<ellipse rx="3" ry="2" fill="#fff6dc"/>'))
curry('kung-pao-chicken',207,NV,'#6b2a0c','#3a1202',f)
def f(a):
    for x,y,c in((140,130,'#3f9c3c'),(262,150,'#d8322c'),(120,206,'#3f9c3c'),(226,258,'#3f9c3c'),(280,232,'#efc9dc'),(160,282,'#d8322c')): pepper(a,x,y,c)
    for x,y in((192,124),(156,168),(238,186),(188,220),(142,250),(262,276),(286,190)): cube(a,x,y,42,'#f3b26a','#c96a22','#8f2c08')
    scallion(a,20,128);redchilli(a,214,154,-20,.7)
curry('chilli-paneer',208,WH,'#8f1f0c','#5a0e04',f)
def f(a):
    for x,y in((142,142),(222,126),(280,184),(200,202),(126,220),(262,256),(176,276)):
        a.c(x+3,y+8,39,'#1a0800','opacity=".45"');a.c(x,y,38,a.rad((0,'#b0602a'),(.6,'#74340f'),(1,'#381202'),cx=.38,cy=.32,r=.75))
        dice(a,6,26,['#3f8f3a','#ef7427','#5a2208'],7,x,y);a.b+=f'<ellipse cx="{x-12}" cy="{y-16}" rx="11" ry="6" fill="#ffe0bd" opacity=".6" transform="rotate(-30 {x-12} {y-16})"/>'
    scallion(a,26,132)
curry('veg-manchurian',209,GR,'#5c260c','#341002',f)
def f(a):
    for x,y in((146,146),(254,150),(200,226),(120,244),(280,250)):
        a.c(x+3,y+7,45,'#a8781c','opacity=".4"');a.c(x,y,44,a.rad((0,'#fffbe6'),(.7,'#fbeab0'),(1,'#e9c869'),cx=.42,cy=.36,r=.7))
        many(a,6,24,lambda u,v:g(a,u,v,a.r.random()*180,f'<rect x="-6" y="-2.500" width="12" height="5" rx="2.500" fill="{a.r.choice(["#8fbf4d","#6da23a","#b8d975"])}"/>'),x,y)
    many(a,30,140,lambda x,y:a.path(f'M{x:.0f} {y:.0f}q{a.r.uniform(-8,8):.0f} {a.r.uniform(-8,8):.0f} {a.r.uniform(-14,14):.0f} {a.r.uniform(-12,12):.0f}','none','stroke="#e2650e" stroke-width="2" stroke-linecap="round"'))
curry('rasmalai',210,CL,'#fff0b8','#f2d272',f)
def f(a):
    dice(a,12,125,['#fdf3d8','#f3dba0'],24);many(a,9,120,lambda x,y:(a.c(x+2,y+4,15,'#8a6a10','opacity=".3"'),a.c(x,y,15,a.r.choice(['#7fb83a','#5d2a5e'])),a.c(x-5,y-5,4,'#fff','opacity=".6"')))
    many(a,7,115,lambda x,y:(a.c(x+2,y+4,19,'#8a6a10','opacity=".25"'),a.c(x,y,19,'#fff2c2','stroke="#e5c86a" stroke-width="3"'),dots(a,3,5,['#8a6a30'],1.5,2,x,y)))
    many(a,34,135,lambda x,y:(a.c(x,y,5.5,'#c2183c'),a.c(x-1.5,y-1.5,1.8,'#ff9db0')))
curry('fruit-custard',211,PO,'#ffe48a','#f3c24a',f)
def f(a):
    many(a,120,140,lambda x,y:g(a,x,y,a.r.random()*360,f'<path d="M0 0Q12-12 22-2" stroke="#f3f6dc" stroke-width="4" fill="none" stroke-linecap="round"/><ellipse rx="8.500" ry="6.500" fill="{a.r.choice(["#7fae3f","#97c255","#6a9a30"])}"/><ellipse cx="-2" cy="-2" rx="3" ry="1.800" fill="#d6ecA6"/>'))
    dice(a,18,130,['#e23c25','#f0563c'],15);dice(a,14,130,['#f3dced','#d99cc4'],10);many(a,16,130,lambda x,y:a.c(x,y,5,'#b3123a'));herbs(a,[(170,150),(244,210),(180,262)]);lemon(a,262,284,-30,.9)
curry('sprouts-chaat',212,CL,'#5f8a2c','#3c6218',f)
def greens(a,n=16):
    for i in range(n): x,y=P(a.r.uniform(60,118),i*6.283/n);lettuce(a,x,y,a.r.uniform(.8,1.05),a.r.random()*360,a.r.choice(['#7cc04c','#5fa63c','#93cf5e','#4c9434']))
    lettuce(a,200,200,1.2,20,'#8bca58')
def f(a):
    greens(a)
    for x,y in((134,160),(262,250),(238,122)): cucumber(a,x,y)
    for x,y in((276,176),(150,268)): tomato(a,x,y,22)
    onion(a,196,132);onion(a,124,216);onion(a,214,286)
    for x,y in((190,170),(246,196),(178,226),(230,250)): cube(a,x,y,48,'#ffc47a','#d9701e','#7a2604')
    lemon(a,292,222,-60,.8)
curry('paneer-tikka-salad',213,WH,'#3f7a2a','#2c5a1c',f)
def f(a):
    dots(a,520,146,['#f6e3b4','#ead19a','#fff4d8','#d9b56e','#b5502e'],3,5.5);dice(a,22,132,['#7fbf57','#a8d97a'],14);dice(a,18,132,['#e23c25'],14);many(a,14,130,lambda x,y:a.c(x,y,5.5,'#b3123a'))
    for x,y in((150,160),(250,236)): cucumber(a,x,y,20)
    herbs(a,[(200,150),(160,236),(266,166),(216,262),(204,206)]);lemon(a,128,270,30,.9)
curry('quinoa-salad',214,GR,'#d9b878','#b8904a',f)
def f(a):
    greens(a,12);a.b+='<g stroke-width="6" stroke-linecap="round">';a.grains(170,62,['#fffaf0','#f1e4c8','#fff'],140,250,12);a.b+='</g>'
    many(a,26,34,lambda x,y:a.c(x,y,6,'#ffcf33','stroke="#e0a010" stroke-width="1"'),134,146)
    for x,y in((260,262),(286,234),(236,282)): a.c(x+2,y+5,20,'#0b2b12','opacity=".3"');dots(a,26,18,['#2f8a34','#49a945','#1f6d28'],5,8,x,y)
    many(a,9,30,lambda x,y:tomato(a,x,y,11),280,166)
    fl=a.lin((0,'#f3c07a'),(1,'#c9782e'))
    for i in range(5): g(a,166+i*21,150+i*18,-38,f'<rect x="-50" y="-9" width="100" height="26" rx="13" fill="#000" opacity=".25"/><rect x="-50" y="-14" width="100" height="26" rx="13" fill="{fl}"/><path d="M-30-12l-6 22M-8-13l-6 24M14-13l-6 24M36-12l-6 22" stroke="#6b2c08" stroke-width="5" stroke-linecap="round" opacity=".8"/>')
curry('grilled-chicken-bowl',215,NV,'#3f7a2a','#2c5a1c',f)
def f(a):
    a.b+='<g stroke-width="10" stroke-linecap="round">';a.grains(300,142,['#fff6e0','#f5e3bd','#fffaf0','#ecd2a0'],L=11);a.b+='</g>'
    dice(a,22,130,['#e23c25'],12);dice(a,20,130,['#f3dced','#d99cc4'],10);dots(a,16,120,['#5a1c0a'],5,9,op=.8);dots(a,12,120,['#4f8f2a'],5,8,op=.85)
    many(a,120,112,lambda x,y:a.path(f'M{x:.0f} {y:.0f}q{a.r.uniform(-12,12):.0f} {a.r.uniform(-12,12):.0f} {a.r.uniform(-20,20):.0f} {a.r.uniform(-20,20):.0f}','none',f'stroke="{a.r.choice(["#f5b52a","#ffcf4d","#e39a14"])}" stroke-width="3" stroke-linecap="round"'))
    herbs(a,[(170,160),(240,190),(190,250),(262,254)])
curry('bhel-puri',216,GR,'#c98a3a','#9c5f1c',f)

# ---- plates ----
def plate(name,seed,f,leaf=False):
    a=A(seed);a.shadow()
    if leaf:
        a.c(C,C,186,a.lin((0,'#58a848'),(1,'#1f6b31'),x2=1));a.b+=f'<g {a.clip(184)}>';a.path('M10 214C120 190 280 206 392 186','none','stroke="#a8db85" stroke-width="7"')
        for i in range(9): x=46+i*38;a.path(f'M{x} 206Q{x+16} 130 {x+44} 40M{x} 208Q{x+14} 280 {x+38} 360','none','stroke="#2b7d38" stroke-width="2.500" opacity=".7"')
        a.b+='</g>'
    else: a.steel()
    f(a);a.save(name)
def f(a):
    chutney(a,116,122,42);sambar(a,206,92,42);fl=a.lin((0,'#ffdf98'),(.5,'#e8a440'),(1,'#a8560f'))
    a.path('M36 262C70 150 190 120 330 146 376 160 380 220 356 262 300 330 110 340 36 262Z','#3a1c07','opacity=".25" transform="translate(4 10)"')
    a.path('M60 236C120 170 220 150 330 158 350 190 330 230 290 246 210 262 120 262 60 236Z','#f3cf4e');many(a,26,60,lambda x,y:a.c(x+30,y-6,a.r.uniform(4,10),a.r.choice(['#ffe07a','#e9b52c','#d99a1c'])),200,200);dots(a,12,50,['#33241a'],2,3,230,186);dots(a,10,55,['#3f8f3a'],3,5,230,186)
    a.path('M36 262C60 210 150 190 236 196 316 200 366 176 372 186 386 220 372 250 356 262 300 330 110 340 36 262Z',fl)
    many(a,70,90,lambda x,y:a.b.__class__ and g(a,x*1.35-70,y*.5+148,-4,f'<ellipse rx="{a.r.uniform(3,12):.1f}" ry="{a.r.uniform(1.5,3.5):.1f}" fill="#8d4310" opacity="{a.r.uniform(.15,.45):.2f}"/>'),200,210)
    a.path('M60 252C110 214 200 208 260 210','none','stroke="#fff3cf" stroke-width="6" stroke-linecap="round" opacity=".6"')
plate('masala-dosa',301,f)
def f(a):
    chutney(a,292,120,46);sambar(a,300,282,46)
    for x,y in((132,128),(120,262),(214,204)):
        a.c(x+3,y+9,60,'#0b2b12','opacity=".35"');a.c(x,y,59,a.rad((0,'#e9a850'),(.55,'#cf7f2a'),(1,'#8a430d'),cx=.42,cy=.36,r=.68));many(a,40,52,lambda u,v:a.c(u,v,a.r.uniform(1.5,4),a.r.choice(['#f6c67a','#9a5216','#b8691f']),'opacity=".6"'),x,y)
        a.c(x,y,17,'#5a2a08');a.c(x+1,y+3,14,'#2f7d3c')
plate('medu-vada',302,f,True)
def f(a):
    a.c(203,212,122,'#000','opacity=".18"');a.c(200,204,120,a.rad((0,'#fff1c4'),(.7,'#f3d78e'),(1,'#d3a94e'),cx=.42,cy=.36,r=.65));dots(a,420,114,['#fff8e0','#f0cf82','#e3b85c','#fffdf2'],2,4.5,200,204)
    dice(a,14,96,['#ef7427'],11,200,204);peas(a,16,96,200,204);many(a,8,90,lambda x,y:cashew(a,x,y),200,204);dots(a,26,100,['#33241a'],2,2.8,200,204)
    a.curry(168,166,1,20);a.curry(236,232,1,-50);a.curry(206,196,.9,80);redchilli(a,160,240,-20,.6)
plate('rava-upma',303,f,True)
def f(a):
    for x,y,t in((144,150,-14),(246,234,10)):
        g(a,x,y,t,'<rect x="-66" y="-40" width="132" height="112" rx="44" fill="#000" opacity=".22"/><rect x="-66" y="-46" width="132" height="112" rx="44" fill="#fbe6bd"/>')
        a.c(x+4,y+16,54,a.rad((0,'#f0b04a'),(.6,'#cf7f22'),(1,'#8a4308'),cx=.42,cy=.36,r=.7));many(a,26,46,lambda u,v:a.c(u,v,a.r.uniform(2,5),a.r.choice(['#f9cf7a','#a85a14']),'opacity=".6"'),x+4,y+16)
        a.path(f'M{x-50} {y+44}q16 14 30 4t30 6t34-8','none','stroke="#4f9a30" stroke-width="10" stroke-linecap="round"');bun2(a,x-6,y-14,t,1.02)
    green(a,290,112,38);small(a,112,282,38,'#d9431c','#9c2408',['#f07a4a','#7a1604']);g(a,196,322,8,'<path d="M-34 0C-14-14 16-12 36 0 14 12-14 12-34 0Z" fill="#4c8a2c"/><path d="M-20-2Q0-8 18-3" stroke="#b5dd84" stroke-width="3" fill="none"/>')
plate('vada-pav',304,f)
def f(a):
    for x,y,t in((150,148,-16),(250,244,12)):
        g(a,x,y,t,'<rect x="-66" y="-38" width="132" height="112" rx="44" fill="#000" opacity=".22"/><rect x="-66" y="-44" width="132" height="112" rx="44" fill="#fbe6bd"/>')
        a.c(x+4,y+18,52,'#a8481a');dots(a,60,50,['#c9602a','#8a3410','#e08a4a'],3,7,x+4,y+18);bun2(a,x-4,y-14,t,1.02)
        for i in range(9): u=x-46+i*12;v=y+52+a.r.uniform(-6,10)-abs(i-4)*3;(a.c(u,v,6,'#c2183c'),a.c(u-2,v-2,2,'#ff9db0')) if i%2 else peanut(a,u,v)
    many(a,46,34,lambda x,y:a.path(f'M{x:.0f} {y:.0f}q{a.r.uniform(-12,12):.0f} {a.r.uniform(-12,12):.0f} {a.r.uniform(-18,18):.0f} {a.r.uniform(-14,14):.0f}','none','stroke="#f5b52a" stroke-width="3.500" stroke-linecap="round"'),288,120)
    small(a,116,284,38,'#8a3a14','#5a1c06',['#b5602a']);herbs(a,[(290,118)])
plate('dabeli',305,f)
def f(a):
    a.c(203,208,60,'#000','opacity=".2"');a.steel(58,200,200,.88);a.c(200,200,49,a.rad((0,'#8bb83c'),(1,'#557d18')));dots(a,24,42,['#3d6a14','#b8dc6a'],2,4);herbs(a,[(200,200)])
    for i in range(7):
        x,y=P(118,i*.8976-1.57);a.c(x+3,y+8,42,'#000','opacity=".22"');a.c(x,y,41,a.rad((0,'#f9cf7c'),(.6,'#e3a03c'),(1,'#a8631a'),cx=.4,cy=.34,r=.7));dots(a,10,36,['#fbe0a4','#b8742a'],1.5,3.5,x,y,.7)
        a.c(x,y,20,'#7a4410');dots(a,16,16,['#f3dc9a','#d9b45c','#6a9a30','#8a5a1c'],4,6,x,y);a.c(x+4,y+2,6,'#5a1c0a')
plate('pani-puri',306,f)
def f(a):
    fl=a.lin((0,'#f6d9a0'),(.5,'#e3ab58'),(1,'#a8641c'))
    for x,y,t in((162,166,-40),(238,238,-40)):
        g(a,x,y,t,f'<rect x="-128" y="-26" width="256" height="72" rx="30" fill="#000" opacity=".22"/><rect x="-128" y="-38" width="256" height="74" rx="32" fill="{fl}"/><path d="M-104-22H60" stroke="#fff1cf" stroke-width="6" stroke-linecap="round" opacity=".6"/>'+''.join(f'<ellipse cx="{a.r.uniform(-20,90):.0f}" cy="{a.r.uniform(-24,26):.0f}" rx="{a.r.uniform(4,11):.0f}" ry="{a.r.uniform(3,6):.0f}" fill="#8d4a16" opacity=".4"/>' for _ in range(18))+'<path d="M-128 6V4Q-128-38-96-38H-26L-44 36H-96Q-128 36-128 6Z" fill="#fff"/><path d="M-26-38L-44 36" stroke="#d9d2c4" stroke-width="3"/><path d="M-100-10H-60M-104 6H-66" stroke="#2f7d3c" stroke-width="5" stroke-linecap="round"/>')
        u,v=x+122*math.cos(math.radians(t)),y+122*math.sin(math.radians(t));dots(a,34,27,['#c9601c','#a8431a','#e08a3a'],6,10,u,v);many(a,8,24,lambda p,q:a.b.__class__ and a.c(p,q,5,a.r.choice(['#5aa63a','#e6a0cc','#d8322c'])),u,v)
    green(a,110,276,36);onion(a,300,290,18);onion(a,276,308,14);lemon(a,128,102,-140,.8)
plate('chicken-kathi-roll',307,f)
def f(a):
    for x,y,t in((144,138,-12),(248,132,9),(134,244,8),(240,240,-6),(196,300,20)):
        fl=a.lin((0,'#e8a03c'),(1,'#a8560f'),x2=1);g(a,x,y,t,f'<rect x="-46" y="-38" width="92" height="92" rx="9" fill="#000" opacity=".25"/><rect x="-46" y="-46" width="92" height="92" rx="9" fill="#7a3a08"/><rect x="-46" y="-48" width="92" height="88" rx="9" fill="{fl}"/><path d="M-36-40H20" stroke="#ffe0a0" stroke-width="5" stroke-linecap="round" opacity=".6"/>')
        for i in range(4):
            for j in range(4): peanut(a,x-30+i*20+a.r.uniform(-4,4),y-32+j*20+a.r.uniform(-4,4))
plate('peanut-chikki',308,f)
def f(a):
    for x,y,t in((150,146,-10),(250,196,14),(150,262,6)):
        fl=a.lin((0,'#7a4426'),(1,'#3d1a0a'),x2=1);g(a,x,y,t,f'<rect x="-52" y="-38" width="104" height="104" rx="12" fill="#000" opacity=".28"/><rect x="-52" y="-46" width="104" height="104" rx="12" fill="#2a1006"/><rect x="-52" y="-54" width="104" height="100" rx="12" fill="{fl}"/><path d="M-40-20Q-20-30-6-14T30-10M-30 20Q-6 10 10 26T44 14M-44 2Q-30 6-20-2" stroke="#2a1006" stroke-width="3" fill="none" opacity=".7"/><path d="M-44-36L-20 30L-4-40L16 34L32-38L46 26" stroke="#f7e4cc" stroke-width="5" fill="none" stroke-linejoin="round" stroke-linecap="round"/>')
        many(a,4,30,lambda u,v:g(a,u,v,a.r.random()*360,'<path d="M-9 0C-9-9 9-9 9 0 9 8-9 8-9 0Z" fill="#c98f4e"/><path d="M-5 0H5M0-4V4" stroke="#7a4a1c" stroke-width="2"/>'),x,y-4)
    a.c(262,300,30,a.rad((0,'#fffdf5'),(1,'#f0e2c4'),cx=.4,cy=.35,r=.7));g(a,268,290,20,'<path d="M0 12C-14 2-10-10 0-8 10-10 14 2 0 12Z" fill="#d8263c"/>')
plate('chocolate-brownie',309,f)
def f(a):
    for x,y,r in((262,136,84),(276,262,72)):
        a.c(x+3,y+9,r,'#000','opacity=".22"');a.c(x,y,r,a.rad((0,'#ffe3a0'),(.6,'#efb452'),(1,'#b8701c'),cx=.4,cy=.34,r=.7));many(a,22,r*.8,lambda u,v:a.c(u,v,a.r.uniform(4,12),a.r.choice(['#fff0c4','#c9832c']),'opacity=".45"'),x,y);a.b+=f'<ellipse cx="{x-r*.35:.0f}" cy="{y-r*.42:.0f}" rx="{r*.28:.0f}" ry="{r*.14:.0f}" fill="#fff" opacity=".5" transform="rotate(-35 {x-r*.35:.0f} {y-r*.42:.0f})"/>'
    a.c(135,218,92,'#000','opacity=".18"');a.steel(90,132,210,.88);a.c(132,210,77,'#7a3410')
    many(a,64,68,lambda x,y:(a.c(x+1,y+3,10,'#3a1404','opacity=".5"'),a.c(x,y,10,a.r.choice(['#d99a4a','#c47f30','#e8b468'])),a.c(x-3,y-3,3,'#fff0cf','opacity=".7"')),132,210)
    onion(a,120,196,13);herbs(a,[(150,226),(110,240)]);redchilli(a,146,186,-20,.5);lemon(a,150,88,190,.85)
plate('chole-bhature',310,f)
def f(a):
    bread(a,176,186,122);bread(a,196,214,122);g(a,200,204,-14,'<rect x="-22" y="-14" width="44" height="38" rx="6" fill="#000" opacity=".22"/><rect x="-22" y="-20" width="44" height="38" rx="6" fill="#ffdc58"/><rect x="-17" y="-16" width="34" height="11" rx="4" fill="#fff4b3"/>')
    dots(a,30,95,['#4f9a30'],2,4,196,214);small(a,308,118,40,'#ffffff','#eceade',['#6b3f17'],8,1.5,2.5);small(a,318,284,34,'#c9481a','#8a2406',['#f0a04a','#5a7a1c'])
plate('aloo-paratha',311,f)
def f(a):
    a.c(202,226,70,'#000','opacity=".15"');a.b+='<g stroke-width="6" stroke-linecap="round">';a.c(200,220,68,'#e6dcc4');a.grains(230,64,['#fff','#fffaf0','#f1e9d6'],200,220,12);a.b+='</g>'
    sambar(a,92,184,40);small(a,134,102,40,'#f3c23a','#d08a14',['#ffe48a','#a8640c'],16);green(a,222,76,38);chutney(a,302,126,40)
    small(a,322,222,38,'#d9481a','#a02a08',['#f7a04a','#7fae3a'],18);small(a,262,310,36,'#fff0b8','#f2d272',['#8fbf4d','#e2650e'],10);bread(a,130,300,48,'#f7dc9c','#d9a24a','#b8701c',18);herbs(a,[(200,214)]);lemon(a,204,332,0,.55)
plate('veg-thali-coastal',312,f,True)
def f(a):
    fl=a.lin((0,'#f08a3a'),(.5,'#cf5316'),(1,'#7f2604'))
    for x,y,t in((190,150,-14),(206,248,-8)):
        b='M-128 0C-96-50-10-56 60-30 84-20 96-10 104-4L140-36Q134 0 140 38L104 8C92 20 70 32 40 38-30 52-100 40-128 0Z'
        g(a,x,y,t,f'<path d="{b}" fill="#000" opacity=".25" transform="translate(4 10)"/><path d="{b}" fill="{fl}"/><path d="M-84-26Q-70 0-84 28" stroke="#7f2604" stroke-width="4" fill="none" opacity=".7"/><circle cx="-104" cy="-6" r="6" fill="#fff"/><circle cx="-104" cy="-6" r="3" fill="#1c0a05"/><path d="M-50-30L-30 30M-16-36L4 34M20-32L38 26" stroke="#6b1e02" stroke-width="6" stroke-linecap="round" opacity=".75"/><path d="M-70-32Q-10-50 50-26" stroke="#ffd09a" stroke-width="6" fill="none" stroke-linecap="round" opacity=".6"/>')
    dots(a,50,110,['#2a1208','#ffc27a'],1.5,3,200,200,.8);onion(a,302,112,20);onion(a,320,140,15);onion(a,96,304,17);lemon(a,150,324,10,.9);herbs(a,[(292,304),(268,318),(110,96)]);a.curry(200,196,1.1,20)
plate('fish-fry',313,f,True)
plate('plate',314,lambda a:None)
