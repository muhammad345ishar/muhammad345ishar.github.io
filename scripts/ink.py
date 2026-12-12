"""Ishar Ink. Original pressure-pen Latin family, drawn in a 1000-unit em.

Build with Python, fonttools[woff] and skia-pathops. Draw the four
corners of the design space with corresponding curves, then convert the
cubics to matching quadratic splines before building TrueType variations.
"""
from pathlib import Path
from math import hypot
import unicodedata as ud

from fontTools.agl import UV2AGL
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.areaPen import AreaPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.cu2quPen import Cu2QuMultiPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.svgLib.path import parse_path
from fontTools.designspaceLib import DesignSpaceDocument
from fontTools import varLib
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.ttLib import TTFont
from fontTools.otlLib.builder import buildStatTable

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / 'tmp' / 'ink'
FONTS = ROOT / 'assets' / 'fonts'
FAMILY = 'Ishar Ink'


def glyph(c):
    return UV2AGL.get(ord(c), 'uni%04X' % ord(c)) if len(c) == 1 else c


def replay(ops, pen):
    for verb, args in ops:
        getattr(pen, verb)(*args)
    return pen


def path(d, counter=False):
    pen = RecordingPen()
    parse_path(d, pen)
    area = replay(pen.value, AreaPen(None)).value
    if (area > 0) != counter:
        new = RecordingPen()
        replay(pen.value, ReverseContourPen(new))
        return new.value
    return pen.value


def combine(*bits):
    return [op for b in bits for op in (path(b) if isinstance(b, str) else b)]


def shift(shape, x=0, y=0, sx=1, sy=1, slant=0):
    ops = [(verb, tuple((a*sx + x + b*slant, b*sy + y) for a,b in pts))
           for verb, pts in combine(shape)]
    if sx * sy < 0:
        rev = RecordingPen()
        replay(ops, ReverseContourPen(rev))
        ops = rev.value
    return ops


def bounds(ops):
    return replay(ops, BoundsPen(None)).bounds or (0, 0, 0, 0)


def dot(x,y,rx,ry=None,hole=False,tilt=0):
    ry = rx if ry is None else ry
    return path(f"""M{x-tilt} {y+ry}
      C{x+.59*rx-tilt} {y+ry} {x+rx} {y+.55*ry} {x+rx} {y}
      C{x+rx} {y-.57*ry} {x+.55*rx+tilt} {y-ry} {x+tilt} {y-ry}
      C{x-.59*rx+tilt} {y-ry} {x-rx} {y-.55*ry} {x-rx} {y}
      C{x-rx} {y+.57*ry} {x-.55*rx-tilt} {y+ry} {x-tilt} {y+ry}Z""", hole)


def bar(x,y,u,v,width):
    d = max(.01,2*hypot(v-y,u-x))
    a,b = (v-y)*width/d, (x-u)*width/d
    return path(f'M{x+a} {y+b}L{u+a} {v+b}L{u-a} {v-b}L{x-a} {y-b}Z')


def master(weight, optical):
    # At reading sizes the joins retain more ink. Large letters have long
    # curved exits and narrow hairlines like the edge of a tilted marker.
    t=(weight-400)/300
    o=(optical-14)/70
    w=82+49*t+37*o-4*t*o
    h=53+27*t-30*o-6*t*o
    point=8+25*o
    gap=50-22*o-3*t
    roundgap=37-20*o-3*t
    tilt=15+18*o
    g={}
    def add(c,*parts,l=None,r=None,advance=None):
        data=combine(*parts)
        x0,_,x1,_=bounds(data)
        left=gap if l is None else l
        right=left if r is None else r
        wd=round(advance if advance is not None else x1-x0+left+right)
        if advance is not None:
            left=(wd-x1+x0)/2
        g[c]=(shift(data,left-x0),wd)
    def get(c):
        return g[c][0]
    def copy(c,src,**kwargs):
        add(c,shift(get(src),**kwargs))
    def oval(x,y,rx,ry,thick=w,thin=h):
        return combine(dot(x,y,rx,ry,tilt=tilt),
                       dot(x,y,rx-thick,ry-thin,True,tilt*.8))
    def seed(x,y,size):
        a=size
        return path(f"""M{x-a} {y+2}Q{x-.8*a} {y+.86*a} {x+.18*a} {y+a}
          Q{x+1.11*a} {y+.65*a} {x+a} {y-.06*a}
          Q{x+.72*a} {y-.92*a} {x-.15*a} {y-a}
          Q{x-1.04*a} {y-.67*a} {x-a} {y+2}Z""")
    def upright(x=0,top=514,base=0,thick=w,hook=1,fin=1):
        # The pointed head, bowed right edge and gathering foot echo one
        # of the five strongly pressured strokes of the portfolio mark.
        a=thick
        bend=hook*(12+o*42)
        tip=fin*(point+8)
        end=x-bend*.37
        return path(f"""M{x} {top-tip}L{x+a*.69} {top+fin*6}
          Q{x+a*.93} {top-tip*.35} {x+a+tip} {top-tip*.89}
          L{x+a} {top-tip*.74}
          C{x+a+3} {top-114} {x+a+8+o*13} {base+238} {x+a+5} {base+144}
          Q{x+a+3} {base+29} {end} {base-8*hook-9*o*hook}
          C{x+5+bend*.3} {base+51} {x+7} {base+121} {x+6} {base+184}
          Q{x+4} {top-100} {x} {top-tip}Z""")
    def vertical(x=0,top=700,base=0,thick=w):
        return path(f"""M{x} {base}Q{x+9+13*o} {base+(top-base)*.6} {x} {top-9-point}
            L{x+.7*thick} {top+6} L{x+thick+point} {top-point*.7}
            L{x+thick} {top-point*.52} Q{x+thick+13+16*o} {(base+top)*.46} {x+thick} {base}Z""")
    def ribbon(x,y,length,thick=h,up=1):
        slope=up*(6+o*13)
        return path(f"""M{x} {y-thick*.58}
          Q{x+length*.35} {y+thick*.64} {x+length} {y+thick*.53+slope}
          L{x+length-point*.47} {y-thick*.39+slope}
          Q{x+length*.36} {y-thick*.46} {x} {y-thick*.58}Z""")

    # Lowercase. Arches go from a fine rising join to a bowed exit.
    def shoulder(x,span,thick=w):
        u=x+span
        k=thick
        t0=20+o*37
        return path(f"""M{x} 319C{x+34} 462 {x+span*.4} 514 {x+span*.66} 514
          C{u+k*.58} 514 {u+k} 445 {u+k} 292
          Q{u+k+22} {16+39*o} {u-t0} {-4-13*o}
          C{u+3} 62 {u+2} 122 {u+1} 262
          C{u} 390 {u-7} {514-h-3} {u-77+7*t} {514-h-3}
          C{x+93} {514-h-3} {x+h*.49} 373 {x+13} 200Z""")
    nspan=268-18*t-14*o
    mspan=203-12*t-10*o
    def archs(n=1,tall=False):
        parts=[vertical(top=744 if tall else 511)]
        span=nspan if n==1 else mspan
        for i in range(n):
            parts.append(shoulder(w*.78+i*(span+w*.76),span,w*(.945 if n>1 else 1)))
        return combine(*parts)
    add('n',archs(),r=gap-5)
    add('m',archs(2),r=gap-5)
    add('h',archs(1,True),r=gap-5)
    def raised_u(x,w,t,o):
        return f'M{x} 213H{x+w}Q{x+w-2} 61 {x+w+62} {22+24*o}L{x+w+47} 0Q{x} -46 {x} 109Z'
    x=w*.78+nspan
    add('u',shift(shoulder(w*.78,nspan),x+w,502,-1,-1),vertical(x,505,134),raised_u(x,w,t,o),l=gap-6,r=roundgap-5)
    add('l',upright(top=744),l=gap,r=gap-10)
    seedsize=53+16*t+5*o
    add('i',upright(top=499),seed(w*.49,654,seedsize),l=gap-5,r=gap-9)
    jay=f"""M0 {493-point}L{w*.65} 507L{w+point} {497-point*.6}
      L{w} {493-point*.3}C{w} 246 {w+12} 189 {w+3} 66
      C{w-3} -135 -19 -210 -159 -230L-166 {-230+h*.62}
      C-34 {-164+o*2} 8 -107 6 65Z"""
    add('j',jay,seed(w*.49,654,seedsize),l=gap-161,r=gap-7)
    ox=234+14*t+5*o
    add('o',oval(ox,251,ox,264),l=roundgap)
    # The same asymmetric bowl prints at a, d, b, p and q. Its counter
    # narrows as it meets the upright. Keep a generous inside radius.
    stempos=350+13*t
    def bowl():
        s=stempos
        return path(f"""M{s+26} 406C{s-21} 468 {s-56} {514-h} {s-113} {514-h}
          C{w+58} {514-h} {w} 390 {w} 232
          C{w} 113 {w+45} {-13+h+7} {s-127} {-13+h+7}
          Q{s-31} {-13+h+7} {s+18} 231L{s+32} 170
          Q{s-13} -13 {s-164} -13C65 -13 0 100 0 226
          C0 400 101 514 {s-97} 514Q{s} 514 {s+28} 461Z""")
    bs=bowl()
    def raised(x):
        return path(f"""M{x} 235L{x+w} 293Q{x+w+1} 27 {x+w+60-10*t} {12+o*33}
          L{x+w+68-9*t} {-2+o*26}Q{x+w+33} -12 {x+w*.72} -12
          Q{x} -12 {x} 92Z""")
    add('a',bs,vertical(stempos,506,127),raised(stempos),l=roundgap,r=roundgap-10)
    add('d',bs,vertical(stempos,743,102),raised(stempos),l=roundgap,r=roundgap-10)
    add('q',bs,vertical(stempos,511,-211),l=roundgap,r=gap)
    bsleft=shift(bs,stempos+w,503,-1,-1)
    add('p',bsleft,vertical(0,505,-211),l=gap,r=roundgap)
    add('b',bsleft,vertical(0,744,0),l=gap,r=roundgap)
    x=stempos
    add('g',bs,f"""M{x} {493-point}L{x+w} 512L{x+w+5} 117
        C{x+w+12} -129 306 -223 148 -223Q59 -223 1 -185L{22+9*o} {-185+h+9}
        Q67 {-223+h} 155 {-223+h}C289 {-223+h} {x+7} -89 {x+6} 75Z""",l=roundgap,r=gap)
    add('c',f"""M{413+11*t} 456L{371-10*t} {361-15*t}
        C350 {465-h*.31} 305 {514-h} 247 {514-h}
        C{w+38} {514-h} {w} 355 {w} 258
        C{w} 97 {w+78} {-13+h} 262 {-13+h}
        Q352 {-13+h} 424 {91+h*.7}L{434+4*t} {78-h*.33}
        Q369 -13 219 -13C79 -13 0 99 0 243C0 427 118 514 259 514
        Q356 514 {413+11*t} 456Z""",l=roundgap,r=roundgap*.67)
    x=427+28*t
    add('e',f"""M{x} 270Q{x-4} 249 {x-16} 238L{w-10} 204
        C{w} 111 {w+62} {-13+h+7} 263 {-13+h+7}
        Q356 {-13+h+7} {x-6} {90+h*.73}L{x} {75-h*.23}
        Q{x-80} -13 213 -13C88 -13 0 92 0 242
        C0 413 105 514 236 514C{373+t*20} 514 {x} 421 {x} 270Z""",
        path(f"""M{w-6} {211+h} L{x-w*.91} {244+h}
        C{x-w*.91} 399 {x-w-35} {514-h} 223 {514-h}
        Q{w+10} {514-h} {w-6} {211+h}Z""",True),l=roundgap,r=roundgap*.84)
    add('r',vertical(0,506),f"""M{w*.72} 308C{w+18} 485 224 539 319 501L{295-14*t} {393-t*11}
        Q{w+28} {482-h} {w-2} 208Z""",l=gap,r=8)
    def snake(width,high,thick,thin):
        # Continuously varying diagonal spine. Scale the two open counters
        # independently from the width of the ink at the middle.
        x=width
        y=high
        k=thick
        b=thin
        return path(f"""M{x*.92} {y*.906} L{x*.855} {y*.724}
          Q{x*.71} {y+12-b} {x*.51} {y+12-b}
          C{x*.29} {y+12-b} {k*.87} {y*.80} {k*.87} {y*.77-b*.33}
          C{k*.87} {y*.66} {x*.39} {y*.55+k*.48} {x*.59} {y*.51+k*.46}
          C{x*.87} {y*.43+k*.5} {x} {y*.40} {x} {y*.29}
          C{x} {y*.09} {x*.79} -13 {x*.46} -13Q{x*.17} -13 0 {y*.10}
          L{x*.052} {y*.30}Q{x*.185} {-13+b} {x*.47} {-13+b}
          C{x*.71} {-13+b} {x-k*.84} {y*.19} {x-k*.84} {y*.23}
          C{x-k*.84} {y*.34} {x*.69} {y*.436-k*.44} {x*.41} {y*.514-k*.47}
          C{x*.14} {y*.59-k*.52} {x*.046} {y*.596} {x*.046} {y*.73}
          C{x*.046} {y*.927} {x*.27} {y+12} {x*.56} {y+12}
          Q{x*.79} {y+12} {x*.92} {y*.906}Z""")
    add('s',snake(374+24*t,502,w,h),l=roundgap,r=roundgap)
    add('t',f"""M60 402Q58 550 60 {603-8*t}L{60+w} 655
        Q{60+w-5} 469 {60+w} 203C{60+w+2} 92 {62+w} {h-10} {162+32*t} {h-10}
        Q{224+25*t} {h-10} {269+20*t} {80+h*.26}L{281+20*t} 58
        Q{231+30*t} -13 145 -13Q60 -13 60 131Z""",ribbon(-12,461,281+22*t,h*1.04),l=14,r=19)
    add('f',f"""M48 0L44 474Q41 748 236 748Q300 748 343 725L316 {648-11*t}
        Q282 {748-h} 226 {748-h}C{44+w+12} {748-h} {44+w} 590 {44+w} 494
        Q{44+w+18} 107 {44+w-4} 0Z""",ribbon(-19,461,282+12*t,h*1.02),l=26,r=-27)
    for key,top in [('k',744),('ĸ',506)]:
        add(key,vertical(top=top),bar(w*.69,194,328+18*t,488,h*1.11),
        f"""M{111+18*t} 211L{177+31*t} 317Q{379+47*t} {24+o*21} {449+43*t} 3
        Q{288+41*t} -56 {111+18*t} 211Z""",l=gap,r=7)
    def valley(x,d,height=503,k=w,j=h):
        m=x+d*.53
        return path(f"""M{x} {height-point*.52}L{x+k*.64} {height+8}
          L{x+k+point*.76} {height-8-point*.42}L{x+k} {height-point*.55}
          Q{x+k+27} {height*.62} {m+9} {height*.195+11*t}
          L{x+d-j} {height-5}L{x+d} {height+6}L{m+5} 5L{m-k*.42} -12
          Q{m-k-68} {height*.52} {x} {height-point*.52}Z""")
    d=438+40*t
    add('v',valley(0,d),l=18,r=18)
    add('w',valley(0,385+29*t,k=w*.92),valley(316+19*t,385+32*t,k=w*.91),l=10,r=9)
    add('x',bar(27,9,370+48*t,494,h*1.04),
        f"""M0 489L{w*.66} 513L{w+8} 495Q270 181 {422+66*t} 0
        Q{324+43*t} -34 {263+19*t} 46Z""",l=18,r=10)
    add('y',valley(0,d),f"""M{d*.53-20} 70L{d*.53+39} 79C{d*.47} -88 130 -215 -1 -226
        L-22 {-140-9*t}Q112 -174 {d*.53-20} 70Z""",l=6,r=14)
    z=408+36*t
    add('z',f"""M16 500H{z-6}V{500-h*.64}L{w+24} {h-5}Q{z-64} {h} {z} {h+37+o*23}
         L{z-14} 0H0V{h*.68}L{z-w-25} {508-h}
         Q98 {500-h} 5 {474-h-24*o}Z""",l=roundgap,r=roundgap)

    # Capitals. The pointed entries and the curves at the baseline work
    # independently of the discretionary ligature used on the home page.
    cap=w*1.054
    capgap=gap+7
    cround=roundgap+7
    def spire(x,y,width):
        return f'M{x} {y}Q{x+width*.5} {y-39} {x+width} {y-43}L{x} {y-31}Z'
    a=603+36*t
    apex=a*.48
    add('A',f"""M0 0L{apex-35} 668L{apex+28} 716
       Q{a-71} 113 {a+14} 4L{a+12} -3
       Q{a-cap*.87} -6 {a-cap-36} 122L{apex-36} {700-cap*1.29}
       L{h*1.1} 0Z""",ribbon(72,222,a-201,h*1.08),l=12,r=8)
    def round_arm(y0,y1,reach,thick=cap,thin=h):
        cy=(y0+y1)/2
        k=thick
        return combine(f"""M{cap*.55} {y1}H{reach*.506}
          C{reach*.827} {y1} {reach} {y1-(y1-y0)*.179} {reach} {cy+5}
          C{reach} {y0+(y1-y0)*.17} {reach*.74} {y0} {reach*.337} {y0}
          H{cap*.55}V{y0+thin}
          L{cap+37} {y0+thin}C{reach-k*1.47} {y0+thin} {reach-k} {cy-(cy-y0)*.46} {reach-k} {cy}
          Q{reach-k} {y1-thin} {reach*.44} {y1-thin}H{cap*.55}Z""")
    # Avoid a double seam at the joint of the two curved arms.
    x=509+36*t
    add('B',vertical(0,700,0,cap),round_arm(343-h*.3,700,x-24),round_arm(0,343+h*.7,x),l=capgap,r=cround)
    add('P',vertical(0,700,0,cap),round_arm(262,700,x+15),l=capgap,r=cround-3)
    add('R',vertical(0,700,0,cap),round_arm(297,700,x+3),
        f"""M{cap+48} {304+h*.31}L{cap+132} {313+h*.67}
        C{cap+252} 315 {x-132} 80 {x+83} 3
        Q{x-41} -39 {x-108} 40
        C{x-173} 120 {x-182} 257 {cap+48} {304+h*.31}Z""",l=capgap,r=6)
    add('D',vertical(0,700,0,cap),round_arm(0,700,593+37*t,cap*1.04),l=capgap,r=cround)
    def open_cap():
        u=568+16*t
        return f"""M{u} 647L{u-49} {524+8*o}Q{u-105} {713-h} 332 {713-h}
          C{cap+72} {713-h} {cap} 530 {cap} 364
          C{cap} 160 {cap+105} {h-14} 355 {h-14}Q491 {h-14} {u+12} {161+12*t}
          L{u+15} {111-h*.43}Q510 -14 322 -14C123 -14 0 132 0 342
          C0 578 140 713 352 713Q472 713 {u} 647Z"""
    add('C',open_cap(),l=cround,r=cround*.79)
    add('G',f'''M583 648L529 522Q468 {713-h} 339 {713-h}
        C{cap+76} {713-h} {cap} 518 {cap} 363
        C{cap} 162 {cap+108} {h-14} 347 {h-14}
        Q{464-28*t} {h-14} {585-cap} {h+26}
        L{585-cap} {310-h*.5}
        Q355 {310-h*.45} 302 {266-h*.44}
        L317 {310+h*.51}H582Q600 134 580 46
        Q456 -14 329 -14C131 -14 0 128 0 342
        C0 583 150 713 354 713Q472 713 583 648Z''',l=cround,r=gap)
    rx=315+15*t
    add('O',oval(rx,350,rx,364,cap,h),l=cround)
    add('Q',get('O'),f"""M{rx-104} 128C{rx+92} 150 {rx+145} -114 {2*rx+111} -63
        C{2*rx-34} -190 {rx+120} -137 {rx+8} 14Q{rx-34} 93 {rx-104} 128Z""",l=cround,r=-17)
    def topbar(x,z,y):
        return f"""M{x} {y}H{z-12}L{z} {y-h-41-o*33}
        Q{z-42} {y-h} {z-140} {y-h}H{x}Z"""
    def lowbar(x,z):
        return f"""M{x} 0V{h}H{z-166}Q{z-37} {h} {z} {h+54+o*40}
        L{z-21} 0Z"""
    xx=435+30*t
    add('E',vertical(0,700,0,cap),topbar(cap*.68,xx,700),lowbar(cap*.67,xx+13),
        ribbon(cap*.47,350,xx-90,h*1.07),l=capgap,r=roundgap)
    add('F',vertical(0,700,0,cap),topbar(cap*.68,xx,700),
        ribbon(cap*.47,348,xx-90,h*1.07),l=capgap,r=roundgap)
    add('L',vertical(0,700,0,cap),lowbar(cap*.55,xx+6),
        f"""M2 156H{cap-5}Q{cap*.7} 12 {-37-28*o} -20Q12 55 2 156Z""",l=roundgap-7-20*o,r=20)
    u=454+18*t
    add('H',vertical(0,700,0,cap),upright(u,701,0,cap),
        ribbon(cap*.4,343,u,h*1.18),l=capgap,r=gap-3)
    add('I',upright(0,700,0,cap),ribbon(-34,658,cap+88,h*.78),l=gap*.78,r=gap*.75)
    add('J',f"""M-1 31Q{222-cap+15} {h-83} {225-cap} 177
        Q{238-cap} 547 {199-cap} 675L195 715Q224 683 269 680L219 674
        C262 260 275 11 95 -12Q24 -26 -16 -5Z""",l=21,r=capgap)
    add('K',vertical(0,700,0,cap),bar(cap*.74,232,466+34*t,691,h*1.14),
        f"""M{142+t*19} 337L{220+31*t} 429
        C{302+46*t} 305 {403+43*t} 60 {563+45*t} 8
        C{366+17*t} -39 {343+33*t} 8 {142+t*19} 337Z""",l=capgap,r=10)
    # M and N rise at a different angle from the upright. Their lower
    # hairline is drawn outward, following the motion of the tip.
    xx=670+46*t
    add('M',f"""M-5 0Q17 244 23 644L{cap*.79} 714
        Q{cap*.97} 628 {xx*.5+17} {136+40*t}
        L{xx-cap*.69} 679L{xx-12} 723Q{xx+10} 635 {xx+50} 626L{xx+5} 640
        C{xx+10} 344 {xx+63} 56 {xx-cap-24} {-16-18*o}
        Q{xx-cap+28} 80 {xx-cap-6} {565-20*t}
        L{xx*.5-10} -4H{xx*.5-45}
        Q{cap+66} 295 {h+19} {540-40*t}
        L{h} 0Z""",l=gap,r=roundgap-4)
    xx=529+57*t
    add('N',f"""M0 0L7 662L{cap*.76} 714
        L{xx-h} {136+40*t}L{xx-h*1.14} 683L{xx} 710Q{xx+12} 360 {xx-3} 1
        L{xx-h*.9} -12L{h+5} {536-40*t}L{h*1.02} 0Z""",l=capgap,r=capgap)
    xx=537+23*t
    add('U',f"""M0 680L{cap*.7} 712Q{cap} 687 {cap+point} 678L{cap} 680
        C{cap+1} 525 {cap} 349 {cap+3} 268Q{cap+2} {h-14} {xx*.55} {h-14}
        Q{xx-h} {h-14} {xx-h} 238V681L{xx} 703V242
        Q{xx} -14 {xx*.48} -14Q6 -14 6 241Z""",l=capgap,r=capgap)
    add('V',valley(0,570+54*t,700,cap,h*1.12),l=9,r=9)
    d=464+37*t
    add('W',valley(0,d,700,w,h*1.08),valley(d-62-13*t,d,700,w,h*1.08),l=10,r=8)
    add('X',bar(39,14,515+43*t,684,1.12*h),
        f"""M1 684L{cap*.74} 713Q408 225 {578+55*t} 4
        Q{551+25*t} -13 {445+19*t} 3Z""",l=16,r=12)
    xx=570+55*t
    add('Y',f"""M0 686L{cap*.76} 711L{xx*.55} {354+t*21}L{xx-h} 695L{xx} 708
        L{xx*.5+cap*.54} 285Q{xx*.5+cap*.67} 38 {xx*.5-cap*.59} -15
        Q{xx*.5-cap*.31} 68 {xx*.5-cap*.42} 269Z""",l=9,r=9)
    xx=545+41*t
    add('Z',f"""M26 700H{xx-7}V{700-h*.61}L{cap+30} {h-1}
       Q{xx-74} {h} {xx} {h+62+41*o}L{xx-23} 0H0V{h*.63}
       L{xx-cap-30} {700-h}H188Q47 {700-h} 4 {661-h}Z""",l=roundgap,r=roundgap)
    add('S',snake(484+37*t,699,cap*1.035,h),l=roundgap+6,r=roundgap+6)
    x=563+30*t
    add('T',upright((x-cap)/2,689,0,cap),
        f"""M10 700H{x-9}L{x} {700-h-48-17*o}
        Q{x-57} {700-h} {x-171} {700-h}H158
        Q49 {700-h} 0 {699-h-50-28*o}Z""",l=17,r=17)

    # Lining figures. The engineering readouts use their tabular forms.
    k=w*.98
    rx=247+15*t
    add('0',oval(rx,348,rx,358,k,h),l=cround)
    add('1',f"""M0 {580-h*.3}Q112 630 174 705H{143+k*.7}
        C{141+k*.87} 327 {154+k*.85} 59 {124+k*.7} 0H{115-k*.12}
        Q{138-k*.26} 177 {137-k*.22} {620-h*.45}
        L13 {570-h}Z""",l=gap-8,r=gap+25)
    x=438+30*t
    add('2',f"""M6 568Q93 709 234 709
        C{388+17*t} 709 {x} 619 {x} 522
        C{x} 380 {x*.65} 250 {94+23*t} {h-1}
        H{x-145}Q{x-46} {h} {x+9} {h+53+30*o}
        L{x-16} 0H0V{h*.72}
        C114 {h+152} {x-w} 361 {x-w} 518
        Q{x-w} {709-h} 194 {709-h}Q105 {709-h} {27+16*t} {531-h*.44}Z""",l=roundgap+7,r=roundgap+7)
    add('3',f"""M18 625Q97 709 234 709C362 709 {x-20} 626 {x-20} 555
        Q{x-20} 424 {245+25*t} 382C{x-60} 382 {x+6} 301 {x+6} 208
        C{x+6} 57 333 -13 172 -13Q60 -13 -10 57L{1+17*t} {57+h}
        Q84 {h-13} 175 {h-13}C272 {h-13} {x-w} 94 {x-w} 204
        Q{x-w} {366-h*.5} 167 {366-h*.5}H115L129 {366+h*.55}
        C251 {366+h*.55} {x-w-21} 468 {x-w-21} 547
        Q{x-w-21} {709-h} 200 {709-h}Q116 {709-h} {33+6*t} {608-h}Z""",l=roundgap+4,r=cround)
    x=313+14*t
    add('4',f"""M0 224L{x+36} 702H{x+w}V225H{x+w+78}V{225-h}
        H{x+w}Q{x+w} 14 {x-9} -10L{x} {225-h}H0Z""",
        path(f'M{h+12} 225L{x} {610-40*t}V225Z',True),l=25,r=25)
    x=436+30*t
    add('5',f"""M44 697H{x-4}L{x-15} {697-h*1.29}H{43+h}
        L{28+h} 433C{x-94} 477 {x} 365 {x} 232
        C{x} 82 326 -13 170 -13Q55 -13 -4 47L10 {54+h}
        Q82 {h-13} 165 {h-13}C278 {h-13} {x-w} 121 {x-w} 219
        C{x-w} 345 232 {477-h} 13 {403-h}Z""",l=cround,r=cround)
    x=227+13*t
    six=combine(oval(x,211,x,224,k,h),f"""M0 196C-16 486 157 705 {x+178} 715
        L{x+182} {715-h*.82}C216 {680-h} {w*1.04} 510 {w*.94} 218Z""")
    add('6',six,l=cround,r=cround)
    add('9',shift(six,0,700,-1,-1),l=cround,r=cround)
    add('7',f"""M15 696H{473+28*t}V{690-h*.58}
        Q{238+27*t} 228 {188+26*t} -11L{159-w*.77} 1
        Q167 263 {395-21*t} {700-h*1.34}
        H134Q55 {700-h*1.34} 0 {700-h*1.34-52}Z""",l=24,r=22)
    # Both bowls of the 8 share a waist, with a distinct bend in the spine.
    x=220+18*t
    add('8',f"""M{x} 712C{2*x-63} 712 {2*x-21} 625 {2*x-21} 546
        Q{2*x-21} 438 {x+92} 372C{2*x-42} 329 {2*x} 268 {2*x} 186
        Q{2*x} -13 {x} -13Q0 -13 0 176Q0 302 {x-93} 361
        Q19 422 19 532C19 639 112 712 {x} 712Z""",
        path(f"""M{x+41} {390+h*.42}C{x+90} {425+h*.42} {2*x-k} 492 {2*x-k} 542
        Q{2*x-k} {712-h} {x} {712-h}Q{k+17} {712-h} {k+17} 554
        C{k+17} 486 {x-56} {429+h*.34} {x+41} {390+h*.42}Z""",True),
        path(f"""M{x-35} {347-h*.41}C{x-77} {320-h*.41} {k*.87} 249 {k*.87} 183
        Q{k*.87} {h-13} {x} {h-13}Q{2*x-k*.92} {h-13} {2*x-k*.92} 174
        C{2*x-k*.92} 238 {x+68} {299-h*.48} {x-35} {347-h*.41}Z""",True),
        l=cround,r=cround)
    for num in '0123456789':
        add(glyph(num)+'.tab',get(num),advance=593)

    # Small marks keep the oblique seed shape of i, even at UI sizes.
    g[' ']=([], round(245-38*o))
    g['\u00a0']=g[' ']
    g['\u2009']=([], 143)
    g['\u202f']=([], 143)
    size=seedsize
    stop=seed(0,size-4,size)
    tail=f'M{-size} {size*.65}Q{size*.7} 75 -56 -98L-42 -118Q{size+26} -42 {size} {size}Z'
    add('.',stop,l=54-16*o)
    add(',',stop,tail,l=49-14*o)
    add(':',stop,shift(stop,0,318),l=62-17*o)
    add(';',stop,tail,shift(stop,0,318),l=62-17*o)
    add('…',stop,shift(stop,203),shift(stop,406),l=46)
    add('’',shift(get(','),0,621),l=37)
    add('‘',shift(get('’'),0,1170,-1,-1),l=37)
    add('“',get('‘'),shift(get('‘'),154),l=37)
    add('”',get('’'),shift(get('’'),154),l=37)
    add('‚',get(','),l=42)
    add('„',get(','),shift(get(','),154),l=42)
    tick=f'M0 697L{w} 715L{w*.67} 469H{w*.31}Z'
    add("'",tick,l=54)
    add('"',tick,shift(tick,147),l=54)
    add('!',f'M{-w*.5} 674L{w*.46} 716L{h*.45} 188H{-h*.41}Z',stop,l=67-10*o)
    add('?',f"""M-194 596Q-99 710 32 710
         C179 710 233 631 233 552C233 449 165 414 92 348
         Q{h*.39} 293 {h*.39} 185H{-h*.48}
         C{-h*.57} 357 {233-w} 420 {233-w} 547Q{233-w} {711-h} 3 {711-h}
         Q-99 {711-h} -162 {560-h*.42}Z""",stop,l=34,r=42)
    for a,b in zip('¡¿','!?'):
        add(a,shift(get(b),0,489,-1,-1),l=52)
    add('·',shift(stop,0,255-size),l=60)
    add('•',dot(0,297,99+16*t),l=78)
    for c,wid in [('-',294),('–',482),('—',905)]:
        add(c,bar(0,252,wid,252,h*.91),l=51-18*o)
    g['\u00ad']=g['-']
    add('_',bar(0,-119,488,-119,h),l=0)
    thick=54+22*t-8*o
    slash=bar(0,-77,338,761,thick*.89)
    add('/',slash,l=26)
    add('\\',shift(slash,0,684,1,-1),l=26)
    add('|',bar(0,-187,0,755,thick),l=96)
    add('¦',bar(0,-187,0,204,thick),bar(0,379,0,755,thick),l=96)
    add('(',f"""M214 759L230 731C{w*.94} 562 {w*.94} 440 {w*.94} 276
        C{w*.94} 104 126 -37 231 -165L210 -190
        Q0 -20 0 276Q0 581 214 759Z""",l=49,r=29)
    add('[',f'M0 752H211V{752-h}H{w*.84}V{-168+h}H211V-168H0Z',l=62,r=37)
    add('{',f"""M245 749V{752-h}Q{105+w} {745-h} {105+w} 566V425
      Q{105+w} 298 {61+h*.39} 280Q{105+w} 265 {105+w} 129V11
      Q{105+w} {-177+h} 245 {-177+h}V-177Q99 -177 99 -13V99
      Q99 {281-h*.5} 0 {281-h*.5}V{281+h*.5}Q99 {281+h*.5} 99 448V569
      Q99 749 245 749Z""",l=39,r=26)
    add('<',f'M0 314L425 519V{519-thick}L{thick*1.4} 293L425 {71+thick}V71L0 271Z',l=48)
    add('‹',f'M0 276L147 439L178 419L{w*.79} 255L178 93L147 68L0 232Z',l=44)
    add('«',get('‹'),shift(get('‹'),177),l=39)
    for c,src in zip(')]}>›»','([{<‹«'):
        add(c,shift(get(src),0,0,-1,1),l=34,r=44)
    add('^',bar(0,397,184,697,thick),bar(179,697,365,397,thick),l=39)
    wave=f"""M0 247Q54 399 227 321Q375 253 432 353L444 {321-thick*.37}
        Q369 171 211 {321-thick}Q82 {375-thick} 14 {247-thick*.6}Z"""
    add('~',wave,l=48)
    half=207
    minus=bar(-half,277,half,277,thick)
    plus=combine(minus,bar(0,70,0,484,thick))
    add('+',plus,advance=570)
    add('−',minus,advance=570)
    add('=',shift(minus,0,80),shift(minus,0,-80),advance=570)
    add('±',shift(plus,0,73),shift(minus,0,-245),advance=570)
    add('×',bar(-163,114,163,440,thick),bar(163,114,-163,440,thick),advance=570)
    add('÷',minus,seed(0,111,size*.86),seed(0,443,size*.86),advance=570)
    add('≠',get('='),bar(130,34,441,517,thick*.78),advance=570)
    add('≈',shift(wave,0,65),shift(wave,0,-87),advance=570)
    for c,src in zip('≤≥','<>'):
        add(c,shift(get(src),0,100),bar(40,42,469,42,thick),advance=570)
    add('*',bar(0,401,0,723,thick),bar(-137,482,137,642,thick),bar(-137,642,137,482,thick),l=50)
    add('#',bar(54,0,176,686,thick),bar(287,0,411,686,thick),
        bar(-6,221,489,221,thick),bar(9,458,509,458,thick),l=30)
    add('%',oval(131,535,131,161,thick,thick*.67),oval(533,149,131,161,thick,thick*.67),
        bar(118,6,550,685,thick*.82),l=39)
    add('‰',get('%'),shift(oval(533,149,131,161,thick,thick*.67),345),l=39)
    # A script ampersand, drawn as a looping stroke and a cross stroke.
    add('&',f"""M207 361Q{w} 291 {w} 183C{w} 100 {w+43} {h-11} 223 {h-11}
       Q440 {h-11} {563-h} 344L563 322Q471 -13 201 -13
       C92 -13 0 38 0 156Q0 296 188 {361+h*.5}Z""",
       f"""M190 347C331 443 {382-h} 518 {382-h} 583
       Q{382-h} {715-h} 222 {715-h}Q{46+w*.78} {715-h} {46+w*.78} 583
       Q{46+w*.78} 518 {100+w} 437L{464+0.68*w} 87Q555 25 618 63
       L626 40Q555 -33 463 27L111 421C-36 582 57 715 223 715
       Q382 715 382 581Q382 468 208 {347-h*.49}Z""",l=roundgap,r=19)
    add('@',f"""M654 178Q729 201 729 355C729 558 585 {695-h*.76} 412 {695-h*.76}
       C220 {695-h*.76} {thick} 498 {thick} 261
       C{thick} 27 209 {-118+h*.73} 398 {-118+h*.73}
       Q524 {-118+h*.73} 609 -19L627 {-19-h*.64}
       Q548 -118 393 -118C144 -118 0 39 0 265C0 544 193 695 418 695
       C636 695 {729+thick} 543 {729+thick} 351Q{729+thick} 159 596 128
       Q507 107 486 180L{512+thick*.54} 472L{512+thick*1.6} 486
       L{488+thick*1.7} 242Q{493+thick*1.7} 160 654 178Z""",
       oval(372,307,179,189,thick*1.28,thick*.82),l=50)
    add('$',shift(get('S'),0,0,.88,1),bar(249,-105,249,792,thick*.68),l=52)
    add('€',shift(get('C'),35,0,.92,1),bar(0,402,432,402,h*.87),bar(0,261,400,261,h*.87),l=44,r=35)
    add('¢',shift(get('c'),0,92),bar(243,-19,243,716,thick*.74),l=50)
    add('£',f"""M55 9Q135 129 97 369C66 622 205 707 326 707Q418 707 474 667
       L459 {595-12*t}Q409 {707-h} 333 {707-h}C{86+w} {707-h} {88+w} 539 {98+w} 379
       Q{126+w} 156 {132+h} {h}H354Q452 {h} 521 {h+54}L502 0H58Z""",
       bar(9,340,366,340,h),l=33)
    add('¥',get('Y'),bar(70,207,510,207,h*.83),bar(70,311,510,311,h*.83),l=34)
    add('¤',oval(220,322,184,185,thick,thick),*[bar(220+a*145,322+b*145,220+a*219,322+b*219,thick) for a in (-1,1) for b in (-1,1)],l=38)
    add('¬',bar(0,370,417,370,thick),bar(416,370+thick/2,416,173,thick),l=55)
    for c,src in [('©','C'),('®','R')]:
        piece=shift(get(src),0,0,.555,.57)
        left,bot,right,top=bounds(piece)
        add(c,oval(352,353,352,355,thick*.84,thick*.84),shift(piece,352-(left+right)/2,353-(bot+top)/2),l=43)
    add('™',shift(get('T'),0,407,.41,.42),shift(get('M'),275,407,.41,.42),l=30)
    add('°',oval(110,584,110,115,thick*.85,thick*.84),l=42)
    add('¶',dot(178,513,175,183),bar(315,-71,315,696,w),bar(463,-71,463,696,thick),
        bar(175,696-thick*.5,528,696-thick*.5,thick),l=54)
    add('§',shift(get('s'),0,193,1,.95),shift(get('s'),0,-135,1,.95),l=49)
    add('†',bar(170,-80,170,728,thick),bar(0,497,340,497,thick),l=42)
    add('‡',get('†'),bar(45,142,382,142,thick),l=42)

    # Symbols used at the electronics bench.
    add('Ω',f"""M23 0L12 {h+30}H144Q0 198 0 371C0 566 126 708 327 708
        C538 708 659 567 659 367Q659 189 517 {h+30}H647L632 0H400V{h}
        Q{653-w} 176 {653-w} 358C{653-w} 536 479 {708-h} 326 {708-h}
        C190 {708-h} {w+6} 512 {w+6} 359Q{w+6} 180 258 {h}V0Z""",l=43)
    g['Ω']=g['Ω']
    add('µ',get('u'),vertical(bounds(get('u'))[0],325,-209,w*.85),l=gap,r=roundgap)
    g['μ']=g['µ']
    add('π',ribbon(0,460,506,h*1.08),upright(74,472),upright(344,472),l=20)
    add('Δ',f'M0 0L290 691H339L639 0Z',path(f'M{h*1.41} {h}H{640-cap*1.47}L290 {670-cap*1.31}Z',True),l=20)
    add('∞',f"""M0 290Q0 456 161 456Q260 456 338 333Q408 456 510 456
         Q672 456 672 290Q672 127 510 127Q412 127 337 238Q251 127 160 127Q0 127 0 290Z""",
        path(f"""M{thick} 290Q{thick} {127+thick} 158 {127+thick}
          Q230 {127+thick} 294 289Q222 {456-thick} 158 {456-thick}Q{thick} {456-thick} {thick} 290Z""",True),
        path(f"""M{672-thick} 290Q{672-thick} {127+thick} 512 {127+thick}
          Q447 {127+thick} 376 290Q446 {456-thick} 512 {456-thick}Q{672-thick} {456-thick} {672-thick} 290Z""",True),l=44)
    add('√',bar(0,296,83,296,thick),bar(72,306,195,0,thick),bar(175,7,488,761,thick),l=33)
    add('→',bar(0,300,605,300,thick),bar(395,512,619,288,thick),bar(395,88,619,312,thick),l=52)
    add('↑',bar(200,0,200,600,thick),bar(0,413,215,628,thick),bar(186,628,401,413,thick),l=70)
    add('↗',bar(0,52,484,536,thick),bar(121,544,516,544,thick),bar(494,556,494,170,thick),l=55)
    for c,src,xx,yy in [('←','→',-1,1),('↓','↑',1,-1),('↖','↗',-1,1),('↘','↗',1,-1),('↙','↗',-1,-1)]:
        add(c,shift(get(src),0,0 if yy>0 else 610,xx,yy),l=55)

    # A continuous cross stroke for the two common f ligatures.
    for c in 'il':
        second=324+13*t
        rise=750 if c=='l' else 477
        arch=f"""M51 0L47 474Q42 748 236 748Q{second+w*.89} 748 {second+w*.89} 629
          L{second+7} 605Q{second+7} {748-h} 236 {748-h}
          C{53+w} {748-h} {47+w} 590 {47+w} 493Q{65+w} 107 {43+w} 0Z"""
        add('f_'+c,arch,ribbon(-11,461,second+w,h*1.02),upright(second,rise),
            *([seed(second+w*.42,641,seedsize)] if c=='i' else []),l=26,r=gap-6)
    g['ﬁ']=g['f_i']
    g['ﬂ']=g['f_l']
    add('ı',upright(top=499),advance=g['i'][1])
    add('ȷ',jay,l=gap-161,r=gap-7)
    add('ß',f"""M0 0V502Q0 747 225 747C411 747 490 588 296 408
       Q{465+17*t} 326 {465+17*t} 163Q{465+17*t} -12 232 -12L{w+54} 0L{w+62} {h+12}
       C{433-w} -34 {480-w} 210 215 365L215 417
       Q{569-w} {747-h} 229 {747-h}Q{w} {747-h} {w} 497V0Z""",l=gap,r=roundgap)
    for c,base in zip('Øø','Oo'):
        width=g[base][1]
        add(c,get(base),bar(width*.13,-37,width*.87,737 if c=='Ø' else 552,thick*.84),advance=width)
    for c,base in zip('ÐĐđŁłĦħŦŧ','DDdLlHhTt'):
        mid={'Ł':353,'ł':344,'Ð':340,'Đ':340,'đ':592,'Ħ':563,'ħ':578,'Ŧ':405,'ŧ':334}[c]
        rise=197 if c in 'Łł' else 0
        start=239 if c=='đ' else 123 if c=='Ŧ' else -21
        reach={'Ħ':705,'Ł':402,'Ŧ':374,'đ':341}.get(c,305)
        add(c,get(base),bar(start,mid-rise*.5,start+reach,mid+rise*.5,h),l=24,r=roundgap)
    add('ð',get('o'),f"""M62 695L104 746Q{ox*2+20} 601 {ox*2+roundgap} 257
      L{ox*2+roundgap-w} 248Q{ox*2-w} 524 62 695Z""",bar(129,545,365,747,thick*.83),l=roundgap)
    add('Þ',vertical(0,700,0,cap),shift(get('P'),-capgap,14,.95,.766),l=capgap,r=roundgap)
    add('þ',get('p'),vertical(gap,745,222),l=gap,r=roundgap)
    add('Æ',f'M0 0L371 700H{394+h}L{379+h} 607L{h*1.29} 0Z',
        ribbon(102,232,336,h),shift(get('E'),348-capgap),l=13,r=roundgap)
    # Merge two bowls on a shared upright.
    add('æ',shift(bs,0,0,.94,1),vertical(stempos*.94,498,0,w*.86),
        shift(get('e'),stempos*.94-roundgap,0,.94,1),l=roundgap,r=roundgap)
    for c,a,b in [('Œ','O','E'),('œ','o','e')]:
        first=shift(get(a),0,0,.91,1)
        add(c,first,shift(get(b),bounds(first)[2]-bounds(get(b))[0]-w*.74),l=roundgap,r=roundgap)
    for c,base in zip('ªº','ao'):
        add(c,shift(get(base),0,393,.58,.59),l=47)
    for c,base in zip('¹²³','123'):
        add(c,shift(get(base),0,325,.585,.566),l=42)
    for c,a,b in [('½','1','2'),('¼','1','4'),('¾','3','4')]:
        add(c,shift(get(a),0,337,.53,.524),bar(143,0,545,700,thick*.77),
            shift(get(b),399,0,.525,.524),l=40)
    acute=bar(-75,13,69,142,thick)
    hat=combine(bar(-132,13,12,127,thick*.82),bar(-11,127,133,13,thick*.82))
    cedilla=path(f"""M-31 17H21L3 -51Q94 -44 94 -120Q94 -223 -104 -189L-99 -149
        Q{94-w*.59} -172 {94-w*.59} -119Q{94-w*.59} -75 -65 -96Z""")
    ogonek=path(f"""M1 24H61Q-94 -141 46 -141Q82 -141 109 -114L118 -157
        Q77 -190 17 -190Q-81 -190 -81 -99Q-81 -52 1 24Z""")
    marks={'\u0300':shift(acute,sx=-1),'\u0301':acute,'\u0302':hat,
           '\u0303':shift(wave,-141,-124,.64,.75),'\u0304':bar(-138,69,138,69,thick*.87),
           '\u0306':path(f'M-139 131H{-139+thick}Q0 {-39+thick} {139-thick} 131H139Q0 -111 -139 131Z'),
           '\u0307':seed(0,72,seedsize*.86),
           '\u0308':combine(seed(-94,72,seedsize*.86),seed(94,72,seedsize*.86)),
           '\u030a':oval(0,93,102,100,thick*.72,thick*.72),
           '\u030b':combine(shift(acute,-88,0,.76),shift(acute,82,0,.76)),
           '\u030c':shift(hat,0,139,1,-1),'\u0327':cedilla,'\u0328':ogonek}
    for key,code in zip('`´¨¯¸˘˙˚˛˜˝ˇ','\u0300\u0301\u0308\u0304\u0327\u0306\u0307\u030a\u0328\u0303\u030b\u030c'):
        add(key,shift(marks[code],0,0 if code in '\u0327\u0328' else 557),l=42)
    for number in range(192,384):
        ch=chr(number)
        decomp=ud.normalize('NFD',ch)
        if len(decomp)!=2 or decomp[1] not in marks or decomp[0] not in g:
            continue
        base,mark=decomp
        bottom=mark in '\u0327\u0328'
        if not bottom:
            base={'i':'ı','j':'ȷ'}.get(base,base)
        x=g[base][1]*(.72 if mark=='\u0328' else .5)
        y=0 if bottom else max(551,bounds(get(base))[3]+39)
        accent=shift(marks[mark],x,y)
        if ch in 'ďľťĽ':
            accent=shift(get('’'),g[base][1]-25,19,.8,.96)
        g[ch]=(combine(get(base),accent),g[base][1]+(112 if ch in 'ďľťĽ' else 0))
    for c,src in [('Ĳ','IJ'),('ĳ','ij'),('Ŀ','L·'),('ŀ','l·'),('ŉ','’n')]:
        a,b=src
        g[c]=(combine(get(a),shift(get(b),g[a][1])),g[a][1]+g[b][1])
    add('ŋ',get('n'),shift(jay,g['n'][1]-gap-w,-2),l=gap,r=gap)
    add('Ŋ',get('N'),shift(jay,g['N'][1]-capgap-cap,-2),l=capgap,r=capgap)
    add('ſ',get('f'),l=gap,r=gap)
    # Carry over only the optional Latin wordmark drawn for the earlier site.
    import pathops
    from qalam import signature
    outline,advance=signature()
    pen=RecordingPen()
    pathops.simplify(outline,clockwise=True).draw(pen)
    g['I_s_h_a_r']=(pen.value,advance)
    add('.notdef','M0 0V700H430V0Z',path('M54 54H376V646H54Z',True),
        bar(54,54,376,646,42),l=55)
    assert all(chr(i) in g for i in (*range(32,127),*range(160,384)))
    assert len(set(map(glyph,g)))==len(g)
    return g

# BUILD MASTERS

CORNERS = [(400,14),(700,14),(400,84),(700,84)]
STYLES = [
    ('Regular',400,14), ('Medium',500,14), ('Semibold',600,14), ('Bold',700,14),
    ('Display',400,84), ('Display Medium',500,84), ('Display Bold',700,84),
]


def features():
    pairs = {}
    def kern(first,second,value):
        for a in first:
            for b in second:
                pairs[(a,b)]=value
    kern('A','V',-66)
    kern('A','WY',-50)
    kern('A','T',-42)
    kern('A','OCGQU',-11)
    kern('A','vwy',-19)
    kern('AVWLTY','’”',-14)
    kern('LT','AVWY',-45)
    kern('L','T',-43)
    kern('LW','o',-9)
    kern('F','A',-41)
    kern('FP','.,',-56)
    kern('FP','aeo',-24)
    kern('P','A',-53)
    kern('RT','o',-15)
    kern('T','acegmnopqrsuvwyz',-40)
    kern('T','.:,;',-44)
    kern('T','OQCG',-19)
    kern('VWY','ecoqs',-37)
    kern('VWY','au',-30)
    kern('VWY','.,',-57)
    kern('VWY','AG',-35)
    kern('VY','A',-58)
    kern('WY','OCQ',-20)
    kern('f','fhkbl',34)
    kern('f','’”',43)
    kern('vwy','.,',-30)
    kern('r','.,',-33)
    kern('‘“','A',-40)
    kern('KX','OQCG',-19)
    digits='0123456789'
    return '\n'.join([
        'languagesystem DFLT dflt;', 'languagesystem latn dflt;',
        'feature liga { sub f i by f_i; sub f l by f_l; } liga;',
        'feature dlig { sub I s h a r by I_s_h_a_r; } dlig;',
        'feature tnum {',
        *(f'  sub {glyph(c)} by {glyph(c)}.tab;' for c in digits),
        '} tnum;',
        'feature kern {',
        *(f'  pos {glyph(a)} {glyph(b)} {n};' for (a,b),n in pairs.items()),
        '} kern;',
    ])


def drawing_to_ttf(sets,chars):
    contours=[{} for _ in sets]
    for char in chars:
        pens=[TTGlyphPen(None) for _ in sets]
        multi=Cu2QuMultiPen(pens,.68)
        for group in zip(*(m[char][0] for m in sets),strict=True):
            verb=group[0][0]
            assert all(v==verb for v,_ in group), char
            if verb in ('closePath','endPath'):
                getattr(multi,verb)()
            else:
                getattr(multi,verb)([pts for _,pts in group])
        for pen,output in zip(pens,contours):
            shape=pen.glyph()
            if shape.numberOfContours:
                shape.flags[0]|=0x40  # OVERLAP_SIMPLE for the intersecting strokes
            output[glyph(char)]=shape
        ref=contours[0][glyph(char)]
        for result in contours[1:]:
            cmp=result[glyph(char)]
            assert cmp.endPtsOfContours==ref.endPtsOfContours and cmp.flags==ref.flags, char
    return contours


def source_font(chars,drawing,contours,weight,style):
    fb=FontBuilder(1000,isTTF=True)
    fb.setupGlyphOrder(list(map(glyph,chars)))
    fb.setupCharacterMap({ord(c):glyph(c) for c in chars if len(c)==1})
    fb.setupGlyf(contours)
    fb.setupHorizontalMetrics({glyph(c):(drawing[c][1],getattr(contours[glyph(c)],'xMin',0)) for c in chars})
    fb.setupHorizontalHeader(ascent=953,descent=-267,lineGap=0)
    fb.setupNameTable(dict(familyName=FAMILY,styleName=style,fullName=FAMILY+' '+style,
        psName='IsharInk-'+style.replace(' ',''),version='Version 1.000',
        uniqueFontIdentifier='1.000;ISHR;IsharInk-'+style.replace(' ',''),
        description='An original Latin typeface for Muhammad Ishar, drawn with a pressure pen in mind.'))
    fb.setupOS2(version=4,sTypoAscender=953,sTypoDescender=-267,sTypoLineGap=0,
        usWinAscent=1010,usWinDescent=280,sxHeight=500,sCapHeight=700,
        usWeightClass=weight,fsType=0,fsSelection=128+(32 if weight==700 else 64),achVendID='ISHR')
    fb.setupPost()
    fb.setupMaxp()
    font=fb.font
    font['head'].macStyle=1 if weight==700 else 0
    font.recalcTimestamp=False
    font['head'].created=font['head'].modified=3879964800
    addOpenTypeFeaturesFromString(font,features())
    return font


def make_family():
    doc=DesignSpaceDocument()
    doc.addAxisDescriptor(name='Weight',tag='wght',minimum=400,default=400,maximum=700)
    doc.addAxisDescriptor(name='Optical Size',tag='opsz',minimum=14,default=14,maximum=84)
    def location(w,o):
        return {'Weight':w,'Optical Size':o}
    drawings=[master(*corner) for corner in CORNERS]
    chars=['.notdef']+sorted(set(drawings[0])-{'.notdef'},key=lambda c:(len(c)>1,c))
    glyphs=drawing_to_ttf(drawings,chars)
    for (w,o),drawing,contours in zip(CORNERS,drawings,glyphs):
        style=next(s for s,a,b in STYLES if (a,b)==(w,o))
        src=doc.addSourceDescriptor(name=style,familyName=FAMILY,styleName=style,location=location(w,o))
        src.font=source_font(chars,drawing,contours,w,style)
    for style,w,o in STYLES:
        doc.addInstanceDescriptor(name=style, familyName=FAMILY, styleName=style,
                                  postScriptFontName='IsharInk-'+style.replace(' ',''),location=location(w,o))
    vf,_,_=varLib.build(doc,optimize=True)
    buildStatTable(vf,[
        dict(tag='wght',name='Weight',values=[
            dict(value=400,name='Regular',flags=2,linkedValue=700),
            dict(value=500,name='Medium'),dict(value=600,name='Semibold'),dict(value=700,name='Bold')]),
        dict(tag='opsz',name='Optical Size',values=[
            dict(value=14,name='Text',flags=2),dict(value=84,name='Display')])])
    vf.recalcTimestamp=False
    return vf


def build():
    BUILD.mkdir(parents=True,exist_ok=True)
    FONTS.mkdir(parents=True,exist_ok=True)
    vf=make_family()
    file=BUILD/'IsharInk-Variable.ttf'
    vf.save(file)
    web=TTFont(file,recalcTimestamp=False)
    web.flavor='woff2'
    web.save(FONTS/'ishar-ink.woff2')
    # Legacy applications can install individual instances instead.
    for style,w,o in STYLES:
        static=instantiateVariableFont(vf,{'wght':w,'opsz':o},inplace=False,updateFontNames=True)
        static.recalcTimestamp=False
        static.save(BUILD/('IsharInk-'+style.replace(' ','')+'.ttf'))
    print(f'{FAMILY} | {len(vf.getGlyphOrder())} glyphs | {len(vf.getBestCmap())} encoded characters')


if __name__=='__main__':
    build()
