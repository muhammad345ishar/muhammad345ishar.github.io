"""Build Ishar's original lettering. No input fonts or imported outlines.

Run from the repository root with Python, fonttools[woff] and skia-pathops.
All coordinates are in a 1000 unit em, positive y up. The visual system uses
a narrow waist, an asymmetric shoulder and angled terminal cuts. The cuts
and the side bearings vary with weight to keep the small text open.
"""

from pathlib import Path
from fontTools.agl import UV2AGL
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.svgLib.path import parse_path
import pathops as sk

DEST = Path('assets/fonts')
WEIGHTS = {'Regular': (400, 76), 'Medium': (500, 96),
           'Bold': (650, 126), 'Black': (800, 170)}


def path(d):
    p = sk.Path()
    parse_path(d, p.getPen())
    return p


def polygon(*points):
    p = sk.Path()
    p.moveTo(*points[0])
    for pt in points[1:]:
        p.lineTo(*pt)
    p.close()
    return p


def rect(x, y, a, b):
    return polygon((x, y), (a, y), (a, b), (x, b))


def combine(*parts):
    out = parts[0]
    for p in parts[1:]:
        out = sk.op(out, p, sk.PathOp.UNION)
    return out


def cut(p, hole):
    return sk.op(p, hole, sk.PathOp.DIFFERENCE)


def clip(p, x, y, a, b):
    return sk.op(p, rect(x, y, a, b), sk.PathOp.INTERSECTION)


def stroke(d, width):
    p = path(d)
    p.stroke(width, sk.LineCap.BUTT_CAP, sk.LineJoin.MITER_JOIN, 4)
    p.convertConicsToQuads(.28)
    return p


def shift(p, x=0, y=0):
    return p.transform(1, 0, 0, 1, x, y)


def rotate(p, w, h):
    return p.transform(-1, 0, 0, -1, w, h)


def reflect(p, w):
    return p.transform(-1, 0, 0, 1, w, 0)


def oval(x, y, a, b, k=.56):
    rx, ry = (a-x)/2, (b-y)/2
    cx, cy = x+rx, y+ry
    u, v = k*rx, k*ry
    return path(f'M{cx} {y} C{cx+u} {y} {a} {cy-v} {a} {cy} '
                f'C{a} {cy+v} {cx+u} {b} {cx} {b} '
                f'C{cx-u} {b} {x} {cy+v} {x} {cy} '
                f'C{x} {cy-v} {cx-u} {y} {cx} {y}Z')


def design(t):
    # Ink thickness, horizontal optical compensation, bevel and side bearing.
    q = (t-76)/94
    h = t*(.935-.102*q)
    bevel = 15+57*q
    pad = 64-36*q
    H, X, T = 710, 516, 733
    glyphs = {}
    def put(c, shape, left=0, right=0, fixed=None):
        lo, _, hi, _ = shape.bounds
        a = round(pad+left)
        width = fixed or round(a+hi-lo+pad+right)
        if fixed:
            a = round((fixed-hi+lo)/2)
        glyphs[c] = (shift(shape, a-lo), width)

    def stem(x, low, top, slash=0):
        return polygon((x, low), (x+t, low), (x+t, top), (x, top-slash))

    # An ink trap where each arch meets the stem, and a flatter inner curve.
    def arch(w, height=X, cap=0, offset=0):
        r = w-t
        apex = w*.596
        b = height + 11
        top = b-h
        join = 361-33*q
        shoulder = 313+34*q
        inner = 282+6*q
        start = stem(0, 0, cap or height, bevel if cap else 0)
        arc = path(f'M{t-8} {join} '
                   f'C{t+6} {b-69} {apex-85} {b} {apex} {b} '
                   f'C{w-62} {b} {w} {b-76} {w} {shoulder} V0 H{r} V{inner} '
                   f'C{r} {top-28} {r-(w-2*t)*.16} {top} {w*.51} {top} '
                   f'C{t+(w-2*t)*.18} {top} {t} {top-54} {t} {inner-30} '
                   f'H{t-8}Z')
        return shift(combine(start, arc), offset)
    nwidth = 440+61*q
    put('h', arch(nwidth, cap=T))
    put('n', arch(nwidth))
    put('u', rotate(arch(nwidth), nwidth, X))
    mw = 392+71*q
    m = combine(arch(mw), shift(clip(arch(mw), t-10, 0, mw+1, 540), mw-t))
    put('m', m)
    # The d, b, p, q family shares one asymmetric bowl.
    dw = 470+54*q
    def bowl(w, cap=X, desc=0):
        a, b = w-t, X+11
        m = w*.443
        outer = path(f'M{a+10} 356 C{a-6} 471 {m+92} {b} {m} {b} '
                     f'C{m*.33} {b} 0 422 0 258 C0 91 {m*.33} -11 {m} -11 '
                     f'C{m+84} -11 {a-5} 51 {a+10} 139Z')
        inner = oval(t, h-11, a+4, b-h, .64+.04*q)
        wall = stem(a, desc, cap, bevel if cap>X else 0)
        return cut(combine(outer, wall), inner)

    put('d', bowl(dw, T), -16)
    put('b', reflect(bowl(dw,T),dw), 0,-16)
    put('p', reflect(bowl(dw, X, -206),dw), 0,-16)
    put('q', bowl(dw,X,-206), -16)
    put('a', bowl(dw), -16)
    gbase = bowl(dw)
    gr = dw-t
    gy = -214+h
    tail = path(f'M{dw} 54 V11 C{dw} -135 {dw-77} -214 {dw*.46} -214 '
                f'C102 -214 32 -160 14 -79 L{t+13} -60 '
                f'Q{t+35} {gy} {dw*.475} {gy} Q{gr} {gy} {gr} 14 V54Z')
    put('g', combine(gbase, tail), -16)
    put('l', stem(0, 0, T, bevel), 5,5)
    dot = max(99, t*1.025)
    tittle = polygon(((t-dot)/2,608),((t+dot)/2,608),((t+dot)/2,608+dot*.92),
                     ((t-dot)/2+bevel*.62,608+dot*.92),((t-dot)/2,608+dot*.92-bevel*.62))
    put('i', combine(stem(0,0,X),tittle), 5,5)
    jbase = path(f'M0 {X} H{t} V{-51} Q{t} -206 {t-155} -206 H-100 V{-206+h} H-78 Q0 {-206+h} 0 -49 Z')
    put('j', combine(jbase,tittle), -89,5)
    # The open r carries a clipped terminal that repeats on f and t.
    rw = 284+57*q
    r = path(f'M{t-8} 305 Q{t+16} 525 {rw} 525 L{rw-7-18*q} {525-h-9} '
             f'C{t+60} {525-h-9} {t} 323 {t} {218-22*q} H{t-8}Z')
    put('r', combine(r,stem(0,0,X)), 0,-34+21*q)
    tw = 300+76*q
    def bar(width, base):
        return polygon((0,base),(width-bevel*.37,base),(width,base+h),(0,base+h))
    tb = path(f'M78 {658-bevel} L{78+t} 664 V{h+71} Q{78+t} {h} {78+t+66} {h} '
              f'H{tw} L{tw-bevel*.36} -1 H{tw*.65} Q78 -1 78 {129+30*q}Z')
    put('t',combine(tb,bar(tw, X-h)),-32+14*q,-21+9*q)
    f = path(f'M80 0 V{554+q*26} Q80 738 {269+q*25} 738 H{tw+8} V{738-h} H{tw-29} '
             f'Q{80+t} {738-h} {80+t} {572-13*q} V0Z')
    put('f',combine(f,bar(tw, X-h)), -32,-31)
    def ring(w, low, top, k=.601):
        return cut(oval(0,low,w,top,k),oval(t,low+h,w-t,top-h,k+.046))

    ow = 476+64*q
    put('o',ring(ow,-11,X+11),-18,-18)
    def opened(w, y, high, gap):
        return cut(ring(w,-11,high+11), rect(w*.51,y-gap/2,w+10,y+gap/2))
    put('c', opened(ow-11,258,X,111+15*q),-18,-17+9*q)

    ew = ow-3
    eh = h*.78
    mid = 257+q*4
    # An open aperture with a raked lower terminal, echoing the ascenders.
    e_outer = oval(0,-11,ew,X+11,.602)
    e_counter = oval(t,h*.92-11,ew-t,X+11-h*.94,.643)
    low = 140-25*q
    slot = polygon((ew*.49, h*.92-9),(ew*.56, h*.92-9),(ew*.70, low+26),
                   (ew+5,low),(ew+5,mid-eh/2),(ew*.48,mid-eh/2))
    e = cut(cut(e_outer,e_counter),slot)
    e = combine(e,rect(t*.52,mid-eh/2,ew,mid+eh/2))
    put('e', e, -18,-13+4*q)
    # Continuous inflected spine. Higher contrast at heavy weights keeps
    # the two apertures distinct even below headline sizes.
    def ess(w, height, thickness):
        z = thickness/2
        l = z+11
        b = z-10
        top = height-b
        m = height/2
        s = (f'M{w-z-8} {height*.724} '
             f'C{w-z-12} {top-43} {w*.71} {top} {w*.49} {top} '
             f'C{w*.23} {top} {l} {top-46} {l} {height*.741-z*.30} '
             f'C{l} {m-17} {w-z} {m+22} {w-z} {height*.25+z*.29} '
             f'C{w-z} {b+45} {w*.77} {b} {w*.51} {b} '
             f'C{w*.26} {b} {z+6} {b+47} {z} {height*.292}')
        return stroke(s,thickness)
    put('s',ess(417+48*q,X,h*(.964-.117*q)),-15+4*q,-15+4*q)
    kw = 443+93*q
    k = polygon((t-8,280),(kw-t*1.28,X),(kw,X),(kw*.564,299),
                (kw+6,0),(kw-t*1.17,0),(kw*.37,216),(t-8,148))
    put('k',combine(stem(0,0,T,bevel),k),0,-34+13*q)
    vw = 482+70*q
    def vee(w, height, thick):
        return polygon((0,height),(thick,height),(w/2,thick*1.05),(w-thick,height),
                       (w,height),(w/2+thick*.64,0),(w/2-thick*.64,0))
    def double_v(w,height,thick):
        return polygon((0,height),(thick,height),(w*.276,thick*1.10),(w/2-thick*.57,height),
                       (w/2+thick*.57,height),(w*.724,thick*1.10),(w-thick,height),(w,height),
                       (w*.743+thick*.64,0),(w*.743-thick*.64,0),(w/2,height-thick*1.15),
                       (w*.257+thick*.64,0),(w*.257-thick*.64,0))
    put('v',vee(vw,X,t*1.04),-38+23*q,-38+23*q)
    put('w',double_v(690+124*q,X,t*.94),-38+23*q,-38+23*q)
    def cross(w, height, thick):
        diagonal = polygon((0,height),(thick,height),(w,0),(w-thick,0))
        return combine(diagonal,reflect(diagonal,w))
    put('x',cross(453+87*q,X,t*1.22),-38+15*q,-38+15*q)
    y = polygon((0,X),(t*1.07,X),(vw*.51,119+q*51),(vw-t*1.05,X),
                (vw,X),(vw*.45,-206),(vw*.45-t*1.09,-206),(vw*.51-t*.54,-1))
    put('y',y,-38+15*q,-38+15*q)
    def zee(w,height):
        return polygon((5,height),(w,height),(w,height-h),(t*1.18,h),(w,h),
                       (w,0),(0,0),(0,h),(w-t*1.18,height-h),(5,height-h))
    put('z',zee(412+54*q,X),-22,-22)

    # Capitals. The M has a low central spine and follows the MI monogram.
    a = 693+97*q
    j = t*.975
    mcut = polygon((0,0),(0,H-bevel*.88),(bevel*.98,H),
                   (t*1.36,H),(a/2,186+82*q),(a-t*1.36,H),(a,H),
                   (a,0),(a-j,0),(a-j,H-t*1.53),(a/2+t*.51,0),
                   (a/2-t*.51,0),(j,H-t*1.53),(j,0))
    put('M',mcut, 4,4)
    iw = 254+q*49
    put('I', combine(stem((iw-t)/2,0,H),bar(iw,H-h),rotate(bar(iw,H-h),iw,H)), -20+16*q,-19+21*q)
    aw = 634+104*q
    def cap_a(w, thick):
        return combine(
            polygon((0,0),(w*.5-thick*.67,H),(w*.5+thick*.67,H),(w,0),
                    (w-thick*1.065,0),(w/2,H-thick*1.02),(thick*1.065,0)),
            rect(w*.21, 148-22*q, w*.79, 148-22*q+h*.99))
    put('A',cap_a(aw,t),-38+20*q,-38+20*q)
    def lobed(w, bottom, top, back, bulk=.3):
        mid = (bottom+top)/2
        a = top-bottom
        shoulder = w-a*bulk
        return path(f'M{back} {top} H{shoulder} C{w-a*.09} {top} {w} {mid+a*.25} {w} {mid} '
                    f'C{w} {mid-a*.29} {w-a*.10} {bottom} {shoulder} {bottom} H{back}Z')
    def loop(w, b, end):
        return cut(lobed(w,b,end,0,.495),lobed(w-t,b+h,end-h,t,.46))
    capw=532+64*q
    put('B', combine(loop(capw-23,324-27*q,H),loop(capw,0,392+20*q)),0,-11)
    cw = 621+70*q
    put('C',opened(cw,355,H,132+41*q),-19,-18)
    put('D',cut(lobed(592+76*q,0,H,0,.49),lobed(592+76*q-t,h,H-h,t,.49)),0,-14)
    ew = 474+69*q
    topbar=bar(ew,H-h)
    crossbar=bar(ew-39,301+21*(1-q))
    lowerbar=rect(0,0,ew,h)
    put('E',combine(stem(0,0,H),topbar,crossbar,lowerbar),0,-12)
    put('F',combine(stem(0,0,H),topbar,shift(crossbar,0,-15)),0,-22)
    gw = cw+17
    guide = opened(gw,399,H,176+30*q)
    guide = combine(guide,rect(gw-t,0,gw,H*.53),rect(gw*.505,H*.53-h*.915,gw,H*.53))
    put('G',guide,-17,-3)
    hw = 540+77*q
    put('H', combine(stem(0,0,H),stem(hw-t,0,H),rect(t*.72,355-h/2,hw-t*.72,355+h/2)))
    jw = 461+84*q
    J = path(f'M{jw-t} {H} H{jw} V231 Q{jw} -10 {jw/2} -10 Q0 -10 0 222 V258 H{t} '
             f'V224 Q{t} {h-10} {jw/2} {h-10} Q{jw-t} {h-10} {jw-t} 226Z')
    put('J',J,-23)
    kw = 553+104*q
    k = polygon((0,261-t*.15),(kw-t*1.285,H),(kw,H),(kw*.518,410),
                (kw+8,0),(kw-t*1.22,0),(kw*.35,307),(0,36))
    put('K',combine(stem(0,0,H),k),0,-34+10*q)
    put('L', combine(stem(0,0,H),bar(435+80*q,0)),0,-23)
    nw = hw+22
    put('N',polygon((0,0),(0,H),(t*1.15,H),(nw-t,H*.22+t*.36),(nw-t,H),
                    (nw,H),(nw,0),(nw-t*1.12,0),(t,H*.78-t*.36),(t,0)))
    put('O',ring(cw+19,-11,H+11,.604),-18,-18)
    pw = 538+79*q
    p = combine(stem(0,0,H),loop(pw,256-25*q,H))
    put('P',p,0,-19)
    Q = combine(ring(cw+19,-11,H+11,.604),
                polygon((cw*.515,213),(cw*.515+t*1.27,213),(cw+37,-67),(cw+37-t*1.28,-67)))
    put('Q',Q,-18,-23)
    R = combine(p,polygon((pw*.415,280),(pw*.415+t*1.27,280),
                         (pw+30,0),(pw+30-t*1.20,0)))
    put('R',R,0,-22)
    put('S',ess(523+71*q,H,h*1.025),-14,-14)
    tw=538+99*q
    put('T',combine(bar(tw,H-h),stem((tw-t)/2,0,H)),-39+17*q,-39+17*q)
    uw=549+86*q
    U=path(f'M0 {H} H{t} V280 Q{t} {h-11} {uw/2} {h-11} Q{uw-t} {h-11} {uw-t} 280 V{H} H{uw} '
           f'V274 Q{uw} -11 {uw/2} -11 Q0 -11 0 274Z')
    put('U',U)
    put('V',vee(aw,H,t*1.07),-38+12*q,-38+12*q)
    put('W',double_v(846+153*q,H,t),-38+12*q,-38+12*q)
    put('X',cross(590+111*q,H,t*1.26),-37+16*q,-37+16*q)
    Y = polygon((0,H),(t*1.19,H),(aw*.5,351+t*.36),(aw-t*1.19,H),(aw,H),
                (aw/2+t/2,269-q*50),(aw/2+t/2,0),(aw/2-t/2,0),(aw/2-t/2,269-q*50))
    put('Y',Y,-38+10*q,-38+10*q)
    put('Z',zee(526+60*q,H),-16,-16)

    # Tabular figures keep the clock, byte counts and controls steady.
    cell = 586+44*q
    digitw = 482+76*q
    w = digitw
    def digit(n,p):
        put(str(n),p,fixed=cell)
    digit(0,ring(w,-10,720,.738))
    digit(1,combine(polygon((0,555),(206,710),(206+t,710),(206+t,0),(206,0),
                            (206,603-q*98),(0,450-q*113)),rect(21,0,436,h*.93)))
    z = t*.492
    m = w/2
    def ds(d):
        return stroke(d,2*z)
    seg = ds(f'M{z+6} 489 C{z+10} {665-z} {m-95} {720-z} {m} {720-z} '
             f'Q{w-z-9} {720-z} {w-z-9} 503 C{w-z-9} 333 {z+68} 240 {z} {h*.83} V{h*.44}')
    digit(2,combine(seg,rect(0,0,w,h)))
    def three():
        k=z*.91
        return stroke(f'M{k+6} 514 Q{k+18} {720-k} {m} {720-k} Q{w-k-14} {720-k} {w-k-14} 528 '
                      f'Q{w-k-14} 369 {m} 369 H{m-78} M{m} 369 Q{w-k} 369 {w-k} 188 '
                      f'Q{w-k} {k-11} {m} {k-11} Q{k+15} {k-11} {k} 207',2*k)
    digit(3,three())
    y4=159-21*q
    four=polygon((0,y4),(0,y4+h),(310-54*q,710),(426+55*q,710),(426+55*q,y4+h),
                 (w+43,y4+h),(w+43,y4),(426+55*q,y4),(426+55*q,0),
                 (426+55*q-t,0),(426+55*q-t,y4))
    digit(4,cut(four,polygon((t*1.1-28*q,y4+h),(426+55*q-t,y4+h),(426+55*q-t,610-q*78))))
    seg=ds(f'M{z} 195 C{z+8} {60+z} {m-104} {z-10} {m} {z-10} '
           f'C{m+95} {z-10} {w-z} 99 {w-z} 230 Q{w-z} 410 {m} 410 Q{m-76} 410 {z+6} 325')
    digit(5,combine(seg,polygon((9,302),(39,710),(w-10,710),(w-10,710-h),(35+t,710-h),(6+t,291))))
    lower=cut(oval(0,-10,w,447+12*q,.618),oval(t,h-10,w-t,447+12*q-h,.61))
    upper=path(f'M0 210 V397 Q0 720 {m+12} 720 Q{w-35} 720 {w-13} 522 '
               f'H{w-t-14} Q{w-t-20} {720-h} {m+10} {720-h} Q{t} {720-h} {t} 408 V210Z')
    digit(6,combine(lower,upper))
    digit(7,polygon((0,710),(w,710),(w,710-h),(208+64*q,0),(208+64*q-t*1.125,0),
                    (w-t*1.17,710-h),(0,710-h)))
    digit(8,combine(ring(w, -10, 402+31*q),shift(ring(w-51,323-43*q,720),25.5)))
    digit(9,rotate(combine(lower,upper),w,710))


    # Typesetting, maths, programming and the units used on the workbench.
    e = min(t,99)
    size = 92+51*q
    def punctuation(c,p):
        put(c,p,fixed=256+26*q)

    stop = oval(0,0,size,size,.66)
    comma = polygon((0,size),(size,size),(size,0),(size*.38,-122),(0,-122),
                    (size*.27,0),(0,0))
    punctuation('.',stop)
    punctuation(',',comma)
    punctuation(':',combine(shift(stop,y=18),shift(stop,y=387)))
    punctuation(';',combine(comma,shift(stop,y=387)))
    punctuation('·',shift(stop,y=300-size/2))
    put('…',combine(stop,shift(stop,222),shift(stop,444)))
    speech = shift(comma,y=680-size)
    for ch,part in [('’',speech),('‘',rotate(speech,0,1160))]:
        punctuation(ch,part)
    quote = polygon((0,H),(e+10,H),(e-2,503),(9,503))
    punctuation("'",quote)
    put('"',combine(quote,shift(quote,155)),-6,-6)
    put('“',combine(rotate(speech,0,1160),rotate(speech,167,1160)),-15,-31)
    put('”',combine(speech,shift(speech,167)),-31,-15)
    for a,b,width in [('-',0,300),('–',0,502),('—',0,858),('−',39,460),('_',-376,523)]:
        put(a,rect(0,266+b,width,266+b+e*.92))
    dx=414
    plus=combine(rect(0,300-e/2,dx,300+e/2),rect((dx-e)/2,93,(dx+e)/2,507))
    put('+',plus)
    put('±',combine(shift(plus,y=83),rect(0,0,dx,e)))
    put('=',combine(rect(0,166,dx,166+e),rect(0,363,dx,363+e)))
    mult=plus.transform(.707,.707,-.707,.707,220,-44)
    put('×',mult)
    put('/',polygon((0,-133),(315,750),(315+e,750),(e,-133)), -22,-22)
    put(chr(92),reflect(glyphs['/'][0],400),-22,-22)
    put('|',rect(0,-150,e*.86,750))
    put('!', combine(stop,polygon((size*.18,202),(0,H),(size,H),(size*.82,202))))
    ask = stroke(f'M{z} 499 C{z} 633 102 {720-z} 242 {720-z} Q{496-z} {720-z} {496-z} 527 '
                 f'C{496-z} 359 237 405 237 227 V207',2*z)
    put('?',combine(ask,shift(stop,237-size/2)), -12,-6)
    bracket=polygon((0,-143),(0,750),(211,750),(211,750-e),(e,750-e),
                    (e,-143+e),(211,-143+e),(211,-143))
    parenthesis=stroke('M239 779 C-12 564 -12 42 239 -173',e)
    chevron=stroke('M359 539 L53 317 L359 95',e)
    brace=stroke('M245 752 Q110 752 110 629 V418 Q110 302 0 302 Q110 302 110 192 V-8 Q110 -137 245 -137',e)
    for pair,p in [('()',parenthesis),('[]',bracket),('<>',chevron),('{}',brace)]:
        put(pair[0],p,-10,-15)
        put(pair[1],reflect(p,384),-15,-10)
    put('^',stroke('M38 379 L200 655 L362 379',e))
    put('`', polygon((0,731),(e+30,731),(176,593),(88,593)))
    put('~',stroke('M0 295 C144 523 254 98 428 326',e))
    put('°',cut(oval(0,425,300,725),oval(55,480,245,670)))
    put('*',stroke('M170 366V730 M12 451L329 642 M12 642L329 451',e*.78))
    cutline=stroke('M125 0L250 710 M343 0L468 710 M35 230H524 M74 473H563',e*.88)
    put('#',cutline)
    ring_for_percent=cut(oval(0,0,286,328),oval(e*.8,e*.8,286-e*.8,328-e*.8))
    percent=combine(shift(ring_for_percent,y=390),
                    shift(ring_for_percent,x=393,y=-8),polygon((85,-8),(521,718),(593,718),(157,-8)))
    put('%',percent)
    put('$',combine(glyphs['S'][0],rect(glyphs['S'][1]/2-26,-83,glyphs['S'][1]/2+26,795)))
    put('µ',combine(rotate(arch(nwidth),nwidth,X),stem(0,-206,212)),0,0)
    put('μ',glyphs['µ'][0])
    omega = cut(ring(630+72*q,22,720),rect(92,-10,570+75*q,137))
    omega = combine(omega,rect(0,0,257+32*q,h),rect(373+40*q,0,630+72*q,h),
                    rect(257+32*q-t,0,257+32*q,147),rect(373+40*q,0,373+40*q+t,147))
    put('Ω',omega,-7,-7)
    put('Ω',omega,-7,-7)
    circled=cut(oval(0,-9,729,720),oval(48,39,681,672))
    put('©',combine(circled,shift(glyphs['C'][0].transform(.53,0,0,.53),176,170)),-10,-10)
    at = cut(oval(0,-145,868,724),oval(66,-78,802,658))
    at = cut(at,rect(615,-14,872,218))
    at = combine(at,shift(bowl(dw).transform(.743,0,0,.743),225,102),
                 stroke(f'M{225+.743*(dw-t*.5)} 209 C{225+.743*(dw-t*.5)} 69 834 85 834 257',69))
    put('@',at,-8,-9)
    amp = stroke('M626 9 L221 395 C47 554 175 680 297 680 C467 680 535 504 324 416 '
                 'L211 354 C-71 235 66 33 255 33 Q503 33 558 357',t*.855)
    put('&',amp,-10,-10)
    put('→',stroke('M0 312H635 M411 559L666 312L411 61',e))
    put('←', reflect(glyphs['→'][0],700))
    put('↗',stroke('M28 89L522 583 M129 581H519V187',e))
    put('↓',stroke('M290 696V46 M58 283L290 37L522 283',e))
    put('↑',rotate(glyphs['↓'][0],620,715))
    put('•',oval(0,228,180,408))
    glyphs[' '] = (sk.Path(),247)
    glyphs[chr(160)] = glyphs[' ']
    return glyphs


def glyph_name(ch):
    return UV2AGL.get(ord(ch), f'uni{ord(ch):04X}')


def tt_glyph(shape):
    outline = sk.simplify(shape, clockwise=True)
    pen = TTGlyphPen(None)
    outline.draw(Cu2QuPen(pen, .65, reverse_direction=False))
    return pen.glyph()


def build(style, weight, thickness):
    outlines = design(thickness)
    cmap = {ord(c): glyph_name(c) for c in outlines}
    order = ['.notdef'] + list(dict.fromkeys(cmap[n] for n in sorted(cmap)))
    f = FontBuilder(1000, isTTF=True)
    f.setupGlyphOrder(order)
    f.setupCharacterMap(cmap)
    blank = cut(rect(55,0,448,710),rect(105,50,398,660))
    glyphs = {'.notdef':tt_glyph(blank)}
    metrics = {'.notdef':(503,55)}
    for c, (shape, advance) in outlines.items():
        gid = glyph_name(c)
        glyphs[gid] = tt_glyph(shape)
        metrics[gid] = (advance, round(shape.bounds[0]) if shape.points else 0)
    f.setupGlyf(glyphs)
    f.setupHorizontalMetrics(metrics)
    f.setupHorizontalHeader(ascent=962,descent=-278,lineGap=0)
    family = 'Ishar Cut'
    label = family+' '+style
    names = {'familyName': family if style in ('Regular','Bold') else label,
             'styleName': 'Bold' if style == 'Bold' else 'Regular',
             'typographicFamily': family, 'typographicSubfamily': style,
             'uniqueFontIdentifier':'1.000;ISHR;IsharCut-'+style,
             'fullName':label, 'psName':'IsharCut-'+style, 'version':'Version 1.000',
             'description':'Original lettering drawn for Muhammad Ishar’s portfolio.'}
    f.setupNameTable(names)
    f.setupOS2(sTypoAscender=962,sTypoDescender=-278,sTypoLineGap=0,
               usWinAscent=962,usWinDescent=278,sxHeight=516,sCapHeight=710,
               fsType=0,usWeightClass=weight,usWidthClass=5,achVendID='ISHR',
               fsSelection=(32 if style=='Bold' else 64) | 128,version=4)
    f.setupPost()
    f.setupMaxp()
    font=f.font
    font['head'].macStyle = int(style=='Bold')
    # Keep the binary stable when the same outlines are rebuilt.
    font.recalcTimestamp=False
    font['head'].created = font['head'].modified = 3879964800
    kern = { 'AV':-43,'Aw':-10,'Ay':-14,'AT':-34,'AW':-32,'AY':-44,
             'Ta':-44, 'Te':-46,'To':-46,'Tu':-32,'Tr':-32,'Ty':-29,'Tw':-24,
             'Va':-25,'Ve':-27,'Vo':-29,'Vu':-16,'Wa':-16,'Wo':-19,'We':-19,
             'Ya':-36,'Ye':-40,'Yo':-42,'LA':-6,'LT':-40,'LV':-41,
             'LY':-57,'PA':-24,'PE':0,'Fo':-12,'FA':-28,'So':-4,'Ch':-4,
             'rv':10,'ry':12,'rt':12,'rs':4,'rn':6,'Is':6,'Il':6,'fi':12,
             'tt':10,'ff':14,'lt':4,'kt':7,'sk':4,'Me':2,'yo':-6,'Th':-2,
             'ty':5,'yp':-2,'Ap':-2,'O-':-6,'T-':-38,'e.':-12,'s.':-7,
             'r.':-25,'y.':-28,'w.':-26,'o.':-16,'a.':-4,'v,':-24,'y,':-24 }
    code='feature kern {\n'+''.join(f'pos {glyph_name(a)} {glyph_name(b)} {value};\n'
                                    for (a,b),value in kern.items())+'} kern;'
    addOpenTypeFeaturesFromString(font,code)
    # Side bearings are tied to the final grid-fitted extrema.
    for name in order:
        glyph=font['glyf'][name]
        if glyph.numberOfContours:
            font['hmtx'][name]=(metrics[name][0],glyph.xMin)
    ttf = Path('tmp/IsharCut-'+style+'.ttf')
    ttf.parent.mkdir(exist_ok=True)
    font.save(ttf)
    font.flavor = 'woff2'
    font.save(DEST/('ishar-cut-'+style.lower()+'.woff2'))
    print(label, len(order), 'glyphs')


if __name__=='__main__':
    DEST.mkdir(parents=True,exist_ok=True)
    for style, (weight, thickness) in WEIGHTS.items():
        build(style,weight,thickness)
