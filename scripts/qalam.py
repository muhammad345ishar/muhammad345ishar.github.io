"""Original Ishar Qalam display type for Muhammad Ishar.

Draw in a 1000-unit square with the baseline at zero and y increasing up.
The roman and signature letters are separate pen drawings. Build using
Python, fonttools[woff] and skia-pathops. No other typeface is required.
"""
from pathlib import Path
from fontTools.agl import UV2AGL
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.svgLib.path import parse_path
import pathops as sk


def curve(d):
    out = sk.Path()
    parse_path(d, out.getPen())
    return out


def join(*paths):
    p, *rest = [curve(p) if isinstance(p, str) else p for p in paths]
    for q in rest:
        p = sk.op(p, q, sk.PathOp.UNION)
    return p


def subtract(p, d):
    return sk.op(p, curve(d) if isinstance(d, str) else d, sk.PathOp.DIFFERENCE)


def at(p, x=0, y=0, sx=1, sy=1):
    return p.transform(sx, 0, 0, sy, x, y)


def oval(x, y, rx, ry):
    return curve(f'M{x-rx} {y}c0 {ry*.57} {rx*.43} {ry} {rx} {ry}'
                 f's{rx} {-ry*.43} {rx} {-ry} {-rx*.43} {-ry} {-rx} {-ry} {-rx} {ry*.43} {-rx} {ry}Z')


def foot(x, w=131, a=55, b=54):
    return curve(f'M{x-a} 0v19Q{x} 27 {x} 79H{x+w}Q{x+w} 27 {x+w+b} 19V0Z')


def quill(x, top=746, w=131):
    return curve(f'M{x} 60V{top-146} Q{x} {top-83} {x-59} {top-79}v19'
                 f'Q{x+38} {top-39} {x+w-12} {top}h12V60Z')


def draw():
    g = {}

    def add(c, width, *parts):
        g[c] = (join(*parts), width)

    # The left ascender starts with an ink swell. A second curved
    # downstroke returns to the baseline on the right.
    add('M',882,'''M4 0V20C68 33 91 90 98 197L122 581
        Q124 628 96 636C60 643 37 595 50 539
        C61 487 -6 481 -10 536C-16 629 59 703 163 703
        Q223 703 270 724C312 573 408 359 480 206
        L676 693Q784 688 851 728L859 710Q790 676 795 586
        L816 117Q820 35 881 20V0H566V20Q677 32 670 137L649 531
        L426 -6H401Q271 238 163 552L144 185Q133 33 246 20V0Z''')
    add('I',348,'''M6 0V20C88 31 109 93 109 193V573Q109 661 16 673V693
        H336V673Q250 660 250 570V109Q250 31 333 20V0Z''')

    # The repeated arches of Muhammad are drawn with rising shoulders.
    arch = curve('''M164 326 C201 443 278 504 369 504 C471 504 512 442 512 333
        V67H381V322 C381 400 362 439 309 439 C257 439 211 380 189 291Z''')
    left = join(foot(69,131,56,50), quill(69,503))
    add('n',578,left,arch,foot(381))
    add('h',578,quill(69),foot(69,131,56,50),arch,foot(381))
    ha = at(arch, 15, 0, .919)
    add('m', 842,left,ha,foot(365,121,48,46),at(ha,286),foot(651,121,48,51))
    add('u', 579,'''M5 477V495L195 499V175 C195 89 221 55 270 55 Q348 55 385 202
        L412 175 C378 57 310 -13 213 -13 C111 -13 64 50 64 160 V404
        Q64 463 5 477Z M308 476V495L505 499V122Q505 57 565 56V37
        Q473 21 384 -11H372V408Q372 466 308 476Z''')

    # The eye in the a opens into a tapering drop.
    a = curve('''M281 302V348C281 429 257 477 201 477 C161 477 139 459 139 436
        C139 412 172 397 172 359 C172 321 145 296 104 296 C63 296 35 325 35 365
        C35 445 129 505 239 505 C353 505 415 462 415 345 V115
        C415 73 426 53 448 53 Q468 53 483 78L500 67 C479 17 433 -11 383 -11
        C318 -11 287 16 282 79 C251 22 210 -13 136 -13 C57 -13 13 39 13 105
        C13 206 115 240 281 302Z''')
    add('a',501,subtract(a,'''M281 273 C183 232 151 195 151 126 C151 78 172 54 206 54
        C237 54 266 86 281 127Z'''))
    bowl = curve('''M400 483 C372 496 338 504 308 504 C130 504 24 389 24 218
        C24 75 103 -13 218 -13 C297 -13 357 27 400 110 Z''')
    hole = curve('''M373 324 C373 427 341 476 290 476 C214 476 168 390 168 236
        C168 116 208 48 270 48 C324 48 359 93 373 156Z''')
    add('d',575,subtract(join(bowl, quill(373),
        'M373 201H504V124Q504 59 564 57V37Q462 18 386 -11H373Z'),hole))
    add('r',429,left,'''M170 310 C210 455 278 505 337 505 C389 505 423 472 423 427
        C423 382 392 348 351 348 C292 348 297 408 266 408 C236 408 201 309 200 251Z''')
    add('s',431,'''M43 158C84 60 147 15 217 15 C277 15 312 45 312 92
        C312 143 254 164 178 195 C85 232 34 267 34 355 C34 444 114 505 221 505
        C284 505 341 492 378 474L383 356H362 C327 437 282 478 218 478
        C167 478 134 451 134 411 C134 363 192 340 266 312 C358 277 405 237 405 153
        C405 45 315 -13 209 -13 C134 -13 75 4 32 27L21 158Z''')
    add('l',270,quill(69),foot(69,131,58,58))
    dot=oval(132,668,78,76)
    add('i',270,left,dot)
    add('j',264,'''M7 443 Q130 470 207 504H217V85
        C217 -122 122 -243 -33 -243 C-94 -243 -135 -212 -135 -166
        C-135 -128 -106 -102 -70 -102 C-5 -102 -18 -214 22 -214
        C75 -214 86 -117 86 47 V362 Q86 415 7 424Z''',at(dot,14))
    right_bowl = curve("""M187 376Q244 505 365 505 C480 505 551 416 551 265
        C551 90 444 -13 287 -13 Q217 -13 158 14Z""")
    right_eye = curve("""M202 335V156C202 60 234 15 292 15 C365 15 408 101 408 253
        C408 379 373 444 312 444 C257 444 216 396 202 335Z""")
    add('b',575,subtract(join(right_bowl,quill(71),
        'M71 -6V195H202V64L258 -9Q173 4 143 24L84 -6Z'),right_eye))
    add('p',579,subtract(join(right_bowl,quill(71,503),
        'M71 -155V202H202V-155Z'),right_eye),at(foot(71,131,57,84),0,-226))
    add('q', 568,subtract(join(bowl, 'M373 -155V428L489 502H504V-155Z'),hole),
        at(foot(373,131,76,58),0,-226))
    add('g',555,subtract(join(bowl,'''M373 141V449Q416 458 494 503H506V40
        C506 -154 391 -241 229 -241 C118 -241 48 -203 48 -141
        C48 -99 80 -73 118 -73 C207 -73 181 -213 252 -213
        C336 -213 373 -166 373 -11Z'''),hole))

    ring=subtract(oval(276,246,252,259),'''M163 264C163 105 201 15 284 15
        C356 15 388 95 388 226 C388 388 350 477 268 477 C196 477 163 392 163 264Z''')
    add('o',552,ring)
    add('e',485,subtract(curve('''M163 266 C165 130 224 53 319 53 Q402 53 456 142L476 130
        C443 37 361 -13 257 -13 C116 -13 24 90 24 235 C24 391 129 505 267 505
        C397 505 462 420 462 286 Z'''),'''M163 296 L334 309
        C336 406 319 477 261 477 C199 477 171 392 163 296Z'''))
    add('c',476,'''M469 130 C440 40 358 -13 255 -13 C125 -13 24 81 24 229
        C24 381 135 505 287 505 C390 505 454 449 454 386 C454 346 426 317 386 317
        C340 317 320 348 320 396 C320 447 310 477 265 477 C203 477 162 390 162 275
        C162 133 225 54 317 54 Q400 54 448 142Z''')
    add('t',355,'''M3 452V477 Q126 527 186 652H207V492H334L328 452H207V138
        C207 80 222 52 262 52 Q299 52 329 92L347 79Q300 -13 205 -13
        Q76 -13 76 130V452Z''')
    add('f',357,'''M9 456V488L78 495V510C78 651 175 750 316 750
        C400 750 447 713 447 666 C447 630 420 600 380 600 C304 600 326 722 277 722
        C219 722 209 642 209 547V492H333L327 456H209V63H78V456Z''',foot(78,131,63,84))
    add('k',581,g['l'][0],'''M165 195 L355 396 Q407 449 309 474V493H543V474
        Q474 461 395 391L294 299L468 75Q503 29 565 18V0H370 L211 226L179 193Z''')
    add('v',516,'''M-6 493H268V474 Q194 466 220 397L309 151L390 375
        Q422 458 333 474V493H521V474 Q462 457 432 378L281 -5H236L60 410 Q37 465 -6 474Z''')
    add('w',766,'''M-5 493H248V474 Q185 462 204 400L276 157L362 374
        Q332 463 290 474V493H540V474 Q481 465 500 403L569 159L640 373
        Q665 454 599 474V493H774V474 Q712 458 682 378L545 -4H501L379 324
        L247 -4H204L50 409Q30 467 -7 474Z''')
    add('y',517,g['v'][0],'''M315 90L432 378H398L224 -51
        C184 -152 161 -156 133 -116 C89 -53 4 -83 4 -158
        C4 -207 42 -240 97 -240 C200 -240 232 -128 315 90Z''')
    add('x',550,'''M1 0V19Q57 27 109 91L227 236L111 403Q68 463 11 474V493H292V474
        Q226 465 261 411 L315 328L358 385Q411 456 335 474V493H505V474
        Q455 461 407 398L333 300L473 93Q510 34 548 19V0H280V19Q342 28 324 92L247 207
        L161 97 Q104 29 187 19V0Z''')
    add('z',467,'''M20 0V24L303 465H221C131 465 95 435 58 333H34L48 493H446V471
        L164 28H232 C338 28 380 59 421 174H444L426 0Z''')
    for c in 'vwxy':
        p, w = g[c]
        g[c]=at(p,17), w+36
    # Capitals. The stem and hairline constructions repeat in E F L B P R.
    stem = curve('M16 0V20Q93 28 93 97V596Q93 662 16 673V693H237V0Z')
    half = curve('M16 693H322V673Q237 665 237 596V97Q237 28 322 20V0H16V20Q93 28 93 97V596Q93 662 16 673Z')
    thin = curve('M13 0V20C81 33 102 66 102 188V620H142V184Q142 34 244 20V0Z')
    add('A',706,subtract(curve('''M-4 0V20C50 29 81 72 113 156L318 688L386 711
        L619 103 Q649 25 706 20V0H398V20Q496 25 468 104L422 226H171L142 151
        C113 76 123 34 220 20V0Z'''),'M184 259L296 563L410 259Z'))
    add('V',706,'''M-3 693H319V673 Q222 665 256 577L414 158L563 566
        C585 632 567 662 484 673V693H706V673Q643 663 602 554L388 -3H320L84 583Q54 663 -3 673Z''')
    add('W',957,'''M-8 693H283V673 Q211 665 235 585L364 157L474 451L429 589Q404 665 348 673V693
        H643V673Q558 664 582 588L713 159L831 548Q863 659 756 673V693H962V673Q903 664 870 558L687 -6H623
        L494 397L338 -6H280L75 585Q51 664 -8 673Z''')
    add('Y',685,'''M-5 693H319V673Q227 664 271 578L406 327L536 574Q579 657 478 673V693H689V673
        Q636 665 577 565L423 285V100Q423 28 511 20V0H184V20Q278 26 278 100V265
        L102 582Q57 661 -5 673Z''')
    add('X',723,'''M6 0V20Q71 32 139 118L306 334L145 582Q95 660 25 673V693H349V673Q263 662 306 595
        L408 433L523 593Q572 661 470 673V693H695V673Q630 660 556 576L428 402L617 107Q665 32 724 20V0H392V20
        Q496 29 450 106L326 300L179 102Q126 32 226 20V0Z''')
    add('N',755,thin,'''M16 673V693H237L604 226V500Q604 654 500 673V693H731V673
        Q644 660 644 504V-7H600L122 601Q72 667 16 673Z''')
    add('H',758,half,at(half,418),'M195 345V380H543V345Z')
    add('J',421,'''M-14 42C-14 91 22 123 64 123 C164 123 110 -39 179 -39
        C213 -39 226 -19 226 31 C226 97 180 211 180 359V591Q180 662 77 673V693H406V673
        Q327 662 327 598V200 C327 28 275 -70 133 -70 C48 -70 -14 -26 -14 42Z''')
    O=subtract(oval(388,347,354,360),'''M200 372 C200 128 260 17 399 17
        C517 17 576 124 576 320 C576 566 511 677 377 677 C258 677 200 568 200 372Z''')
    add('O',776,O)
    add('Q',775,O,'''M312 10 Q350 44 427 7C642 -107 736 -116 828 -36L841 -49
        C739 -233 552 -216 407 -58 Q362 -10 312 10Z''')
    add('C',677,'''M652 50Q527 -13 382 -13C156 -13 34 131 34 337C34 555 190 707 403 707
        Q543 707 652 660L657 462H634C590 601 521 677 408 677
        C263 677 201 527 201 352 C201 137 275 17 400 17C515 17 589 91 636 238H660Z''')
    add('G',745,'''M684 60Q561 -13 390 -13C149 -13 34 131 34 338C34 549 183 707 416 707
        Q558 707 664 658L669 465H647C604 603 532 677 422 677
        C266 677 201 530 201 352 C201 145 270 17 420 17Q490 17 542 58V211
        Q542 283 438 293V313H749V293Q684 287 684 213Z''')
    add('S',590,'''M56 228C110 79 192 18 301 18C391 18 450 60 450 137
        C450 216 380 243 246 300C112 358 51 404 51 511C51 627 153 707 299 707
        Q426 707 517 663L527 488H503C460 605 408 677 293 677 C213 677 158 636 158 569
        C158 503 211 471 355 411 C497 352 557 300 557 196 C557 61 453 -13 290 -13
        Q135 -13 41 42L31 228Z''')
    add('D',755,subtract(join(stem,'''M163 693H340C577 693 720 580 720 355
        C720 133 583 0 341 0H163Z'''),'''M237 663V117Q237 30 327 30
        C479 30 554 127 554 338C554 553 478 663 322 663Z'''))
    top = subtract(curve('''M174 693H338 C510 693 606 646 606 512
        C606 370 475 298 319 298H174Z'''),'''M237 662V330H297
        C408 330 453 383 453 510 C453 617 405 662 306 662Z''')
    add('P',623,stem,top,'M178 0V93H237Q237 29 342 20V0Z')
    add('R',698,stem,top,'''M196 0V85H237Q237 26 315 20V0Z
        M260 327H320 C525 327 546 256 596 138Q642 29 706 22V1
        C510 -34 475 34 429 172 Q386 300 296 302H260Z''')
    B=join(stem,'''M155 693H337 C517 693 600 633 600 530 C600 439 534 390 421 368
        C552 358 638 305 638 198 C638 70 541 0 346 0H155Z''')
    B=subtract(B,'M237 663V384H295C399 384 449 427 449 524Q449 663 302 663Z')
    add('B',668,subtract(B,'M237 352V114Q237 30 326 30Q478 30 478 189Q478 352 306 352Z'))
    bar=curve('''M188 360H311Q416 360 435 481H457V206H435Q416 327 311 327H188Z''')
    peak=curve('M193 693H574L586 503H565C521 616 481 661 371 661H193Z')
    base=curve('M177 0V103H237Q237 32 328 32H375Q534 32 594 224H616L597 0Z')
    add('E',652,stem,bar,peak,base)
    add('F',603,stem,bar,peak,'M180 0V95H237Q237 28 345 20V0Z')
    add('L',620,half,at(base,-12,0,.99,1))
    add('T',680,at(half,172),'''M35 693H645L666 478H642
        Q583 663 467 663H213Q97 663 38 478H14Z''')
    add('U',737,'''M6 693H313V673Q234 665 234 594V243C234 89 299 33 410 33
        C521 33 584 96 584 242V506Q584 664 484 673V693H721V673
        Q628 661 628 508V240C628 78 548 -13 373 -13C174 -13 87 68 87 244V594Q87 664 6 673Z''')
    add('K',733,half,'''M182 299L488 576 Q574 657 446 673V693H696V673
        Q635 661 532 574L359 418L642 90Q692 32 740 19V0H516L253 321L202 275Z''')
    add('Z',654,'''M23 0V28L459 661H308Q133 661 79 481H58L77 693H633V666L197 32H348
        C498 32 562 98 611 248H634L615 0Z''')
    for c in 'AVWXYK':
        p,w=g[c]
        g[c]=at(p,19), w+47
    # Lining figures
    add('0',606,at(O,-2,0,.786,1))
    add('1',416,'''M31 0V20Q154 27 154 104V497Q154 568 29 563V587
        Q196 620 271 704H295V104Q295 30 402 20V0Z''')
    add('2',536,'''M28 0V75C275 291 345 364 345 496C345 594 306 644 225 644
        C150 644 104 586 75 498L49 506Q97 707 289 707C425 707 493 628 493 527
        C493 387 381 323 119 124H368Q464 124 490 220H514L488 0Z''')
    add('3',516,'''M34 108C34 148 61 180 103 180C196 180 150 15 253 15
        C314 15 357 79 357 182Q357 341 196 341H155V378H177
        C289 378 342 445 342 544C342 629 308 676 247 676
        C167 676 195 548 115 548C76 548 52 574 52 608 C52 661 134 707 264 707
        C396 707 484 654 484 562Q484 438 305 369 Q502 346 502 201
        C502 72 390 -13 240 -13C111 -13 34 38 34 108Z''')
    add('4',591,subtract(curve('''M21 171V219L408 702H468V249H565V171H468V92
        Q468 30 543 21V0H227V21Q332 28 332 92V171Z'''),
        'M96 249H332V549Z'))
    add('5',514,'''M49 351L100 694H468L446 572H116L93 410 C363 493 489 365 489 223
        C489 76 370 -13 222 -13 C111 -13 31 43 31 109 C31 144 56 172 96 172
        C186 172 141 15 238 15C309 15 347 85 347 189C347 345 244 398 67 331Z''')
    six = curve('''M481 712V690Q214 612 184 340 Q245 428 358 428
        C465 428 551 351 551 225 C551 87 445 -13 297 -13 C132 -13 33 88 33 275
        C33 507 222 693 481 712Z''')
    six = subtract(six,'''M179 271 C178 113 212 16 296 16 C367 16 407 81 407 209
        C407 327 368 383 301 383 Q223 383 179 291Z''')
    add('6',579,six)
    add('9',579,at(six,584,694,-1,-1))
    add('7',523,'''M25 471L56 693H517V661C387 454 345 280 315 0H149
        C195 191 301 374 447 572H180Q79 572 47 471Z''')
    eight = curve('''M156 336Q55 395 55 516C55 624 161 707 301 707
        C437 707 516 645 516 556Q516 445 397 392Q543 332 543 201
        C543 75 430 -13 272 -13C112 -13 31 61 31 160Q31 278 156 336Z''')
    eight = subtract(eight,'''M201 573 C201 499 258 464 365 407Q420 468 420 561
        Q420 678 300 678 Q201 678 201 573Z''')
    add('8',575,subtract(eight,'''M189 318Q132 264 132 165 Q132 15 279 15
        C359 15 402 61 402 132C402 214 334 240 189 318Z'''))

    # Punctuation & symbols
    period=oval(122,71,81,81)
    comma=curve('''M43 -129 Q157 -75 159 8 C72 -34 28 40 38 88
        C44 126 75 154 122 154 C179 154 211 106 211 40 Q211 -82 53 -150Z''')
    quote=at(comma,0,550,.87,1)
    for c in "’'":
        add(c,208,quote)
    for c in '‘`':
        add(c,208,at(quote,209,1105,-1,-1))
    for c in '“”"':
        p=g['‘' if c=='“' else '’'][0]
        add(c,407,p,at(p,198))
    add('.',244,period)
    add(',',244,comma)
    add('…',728,period,at(period,242),at(period,484))
    add(':',261,period,at(period,0,352))
    add(';',261,comma,at(period,0,352))
    add('!',263,at(period,8),'''M114 217C97 357 53 506 53 618C53 672 81 707 130 707
        C179 707 208 672 208 618C208 506 163 357 146 217Z''')
    add('?',465,at(period,80),'''M185 215 C160 356 294 417 294 569 C294 631 273 678 221 678
        C142 678 194 544 102 544C65 544 37 571 37 607C37 663 118 707 229 707
        C362 707 434 654 434 568 C434 421 220 398 218 215Z''')
    add('-',351,'M34 204V289H320V204Z')
    g['‑']=g['-']
    add('–',539,'M35 221V272H504V221Z')
    add('—',875,'M40 221V272H835V221Z')
    add('/',360,'M-3 -125L307 746H365L55 -125Z')
    add(chr(92),360,at(g['/'][0],362,0,-1,1))
    add('|',227,'M85 -186V748H142V-186Z')
    add('_',524,'M0 -125V-70H524V-125Z')
    add('(',333,'''M319 -198 Q34 -43 34 267 Q34 577 319 732L332 715
        Q165 582 165 267 Q165 -48 332 -181Z''')
    add('[',343,'M78 -145V710H324V676H192V-111H324V-145Z')
    add('{',353,'''M335 -140 Q108 -137 108 22V146Q108 258 13 265V285Q108 291 108 408
        V530Q108 687 335 692V672Q218 665 218 529V442Q218 292 74 275
        Q218 259 218 117V21Q218 -112 335 -120Z''')
    for l,r in zip('([{',')]}'):
        p,w=g[l]
        add(r,w,at(p,w,0,-1,1))
    add('+',620,'M50 287V349H278V578H342V349H570V287H342V58H278V287Z')
    add('=',628,'M53 188V250H575V188Z M53 386V448H575V386Z')
    add('<',591,'M48 283V351L539 563V489L127 317L539 145V71Z')
    add('>',591,at(g['<'][0],591,0,-1,1))
    add('^',493,'M22 368L209 695H284L471 368H413L246 598L80 368Z')
    add('~',565,'''M32 236 Q96 449 298 332Q468 244 508 383L535 379
        Q489 160 267 284 Q122 362 59 230Z''')
    def rotate(p, degrees, x, y):
        from math import sin, cos, radians
        a,b = cos(radians(degrees)),sin(radians(degrees))
        return p.transform(a,b,-b,a,x-a*x+b*y,y-b*x-a*y)
    add('*',439,*[rotate(curve('M210 509L170 692Q220 715 270 692L230 509Z'),i*72,220,520)
                  for i in range(5)])
    stripe=curve('M95 0L231 693H285L149 0Z')
    add('#',624,stripe,at(stripe,201),'M38 200V261H553V200Z M85 432V493H599V432Z')
    add('$',591,g['S'][0],'M271 -80V767H310V-80Z')
    add('%',846,at(g['0'][0],2,362,.525,.5),at(g['0'][0],524,-5,.525,.5),
        'M135 -8L652 706H711L194 -8Z')
    add('&',758,subtract(subtract(curve('''M176 399 C12 615 186 707 307 707
        C425 707 493 643 493 560 Q493 450 332 397L514 169Q618 385 463 405V428H723V405
        C639 394 630 291 540 143Q660 9 735 101L750 85Q683 -10 576 -10
        Q506 -10 437 53Q361 -13 244 -13C111 -13 30 64 30 175Q30 314 176 399Z'''),
        'M312 422 Q403 488 403 580Q403 675 316 675 C213 675 208 564 312 422Z'),
        'M197 372 C118 262 182 41 313 41 Q378 41 413 78Z'))
    outer=curve('''M683 -80C358 -290 34 -102 34 235C34 503 238 703 505 703
        C754 703 879 557 879 353 C879 153 763 19 602 19 Q448 19 519 234
        L594 499H700L612 186 Q570 51 649 59 C756 70 840 200 840 353
        C840 531 721 666 512 666 C288 666 99 478 99 220
        C99 -89 390 -218 665 -49Z''')
    add('@',910,outer,subtract(curve('M636 425 C516 650 243 446 243 216 C243 -13 469 -70 599 246Z'),
        'M587 408 C526 553 346 392 346 185 C346 12 514 82 587 408Z'))
    g[chr(160)]=sk.Path(),204
    g[' ']=sk.Path(),204
    return g


def signature():
    # An optional ligature for the complete name. Single contours in the joins
    # keep the pen stroke continuous even at the largest sizes.
    outline=curve('''M-40 481 C-23 618 142 757 380 732
        C461 723 554 694 635 739 C587 671 518 643 445 650
        C383 554 361 322 252 162 C206 95 167 66 90 44
        C289 -17 395 55 576 398 C613 482 659 516 726 516
        C760 516 779 500 779 481 C779 451 746 434 681 428
        C654 375 750 236 723 132 Q709 75 665 46 Q732 82 815 163
        C916 438 1049 758 1172 758 C1210 758 1235 728 1215 666
        C1189 576 1112 459 1006 351 L973 246 Q1034 375 1131 460
        C1247 567 1366 485 1261 272 L1199 151
        C1136 28 1169 2 1303 140 C1315 231 1382 350 1456 420
        C1593 549 1705 502 1677 401 L1732 493 H1866L1727 184
        C1592 -110 1847 58 1967 370 C1926 444 1996 531 2055 512
        C2096 499 2080 439 2052 412 C2136 401 2212 446 2264 480L2285 455
        C2209 342 2084 114 2163 62 C2267 -3 2471 185 2700 282
        C2490 142 2192 -126 2046 1 C1973 65 2011 209 2184 390 Q2103 353 2009 364
        C1839 -25 1512 -146 1592 176 C1483 -26 1354 -62 1311 45 Q1301 70 1302 99
        C1115 -98 963 -29 1070 189 L1135 316 C1214 470 1126 449 1037 321
        C971 224 913 53 892 0H760L796 110 C657 -9 567 -24 490 -12
        C433 -4 398 15 385 53 C292 -23 200 -33 71 -8
        C-18 10 -60 -6 -105 -47 C-96 17 -44 67 24 59
        Q107 67 154 236L264 541Q291 623 393 656
        C159 677 29 554 83 495 C159 413 -59 359 -40 481Z''')
    for counter in ('''M430 98 Q459 99 478 61 C518 -11 586 26 593 122
            C598 185 573 237 592 372 Q511 191 430 98Z''',
            'M1028 419 C1076 570 1143 714 1172 714 C1216 714 1122 536 1028 419Z',
            '''M1665 367 C1656 325 1566 120 1485 78 C1367 16 1494 301 1576 393
            C1641 466 1682 445 1665 367Z'''):
        outline=subtract(outline,counter)
    return at(outline,120), 2835

def glyph_name(c):
    return UV2AGL.get(ord(c), 'uni%04X' % ord(c))


def outline(shape):
    pen=TTGlyphPen(None)
    if shape.points:
        sk.simplify(shape,clockwise=True).draw(Cu2QuPen(pen,.48,reverse_direction=False))
    return pen.glyph()


def compile_font():
    drawings=draw()
    assert set(map(chr, range(32,127))) <= drawings.keys()
    cmap={ord(c):glyph_name(c) for c in sorted(drawings)}
    shapes={'.notdef':(subtract(curve('M52 0V693H468V0Z'),'M108 56V637H412V56Z'),520)}
    shapes.update({glyph_name(c):data for c,data in drawings.items()})
    shapes['I_s_h_a_r']=signature()
    # The display alternates use a broader pen and a curved return.
    # Their advances match the text capitals so line lengths remain stable.
    shapes['M.ink']=(curve("""M-14 -17C55 0 75 81 88 216L123 584
        C140 732 42 609 4 515L-15 521Q11 672 162 708
        Q217 721 245 753C303 598 389 405 479 225L665 671
        Q760 686 832 746L848 734Q788 681 800 532
        C825 218 842 49 707 -44Q762 56 654 528L423 -4H400
        Q232 326 159 557L139 231Q119 15 236 13V0L-14 -31Z"""),882)
    # One lifted exit per pair of m's. The intervening stems carry the weight.
    shoulder=curve("""M162 306C205 434 286 506 363 506
        C455 506 491 443 491 323V119C491 55 494 38 541 15V0H329V14
        Q368 28 368 92V312Q368 435 301 435Q222 435 178 252Z""")
    exit_arch=curve("""M160 305C205 431 274 506 359 506
        C447 506 479 446 490 326 C505 143 505 4 314 -40
        C376 6 385 67 367 314Q358 435 301 435Q222 435 178 252Z""")
    mstart=join(foot(65,125,48,40),quill(65,507,125))
    pair=join(mstart,shoulder,at(exit_arch,281),at(mstart,846),
              at(shoulder,846),at(exit_arch,1127))
    shapes['m_m.ink']=(pair,1689)
    shapes['S.ink']=(curve("""M17 175C11 240 70 267 110 237C154 203 92 168 99 126
        C108 56 210 18 291 18C396 18 444 74 444 137C444 216 344 249 229 293
        C116 337 38 391 38 497C38 626 161 709 301 709Q435 709 502 655
        Q547 629 583 629L477 513Q456 685 298 679C194 677 141 624 141 567
        C141 499 210 475 351 414C507 347 558 299 558 195
        C558 60 444 -14 289 -14C144 -14 22 64 17 175Z"""),590)
    shapes['J.ink']=(curve("""M-60 -32C157 -50 240 124 178 477
        Q160 619 110 646L211 739Q264 680 410 643Q327 645 310 634
        C416 151 242 -118 -62 -49Z"""),421)
    shapes['A.ink']=(subtract(curve("""M-26 -10C59 33 64 65 127 207Q30 200 -19 159
        Q10 247 143 252L300 642Q352 673 386 729
        L614 144Q652 32 705 15V0H398V16Q490 33 465 106L413 242
        Q317 210 172 211Q87 26 208 16V0H52L-23 -26Z"""),
        """M191 251L294 538L398 276Q302 253 191 251Z"""),706)
    shapes['L.ink']=(curve("""M-6 -39C153 22 118 254 75 628L162 735
        Q214 677 336 659Q262 654 222 662C269 314 250 106 129 33
        Q258 132 443 89Q568 55 620 130Q594 -24 449 -14
        Q132 44 -4 -56Z"""),620)
    # Join the f hook with the dot of the following i.
    fi=join(curve('''M9 456V488L78 495V510 C78 659 191 750 346 750
        C483 750 553 715 553 651 C553 613 526 585 486 585
        C403 585 450 722 334 722 C243 722 209 655 209 549V492H342
        L336 456H209V63H78V456Z'''),foot(78,131,63,66),
        at(quill(69,503),353),at(foot(69),353))
    shapes['f_i']=(fi,626)
    shapes['f_l']=(join(at(drawings['l'][0],360),
        '''M9 456V488L78 495V510C78 657 195 750 355 750Q417 750 496 726L455 682
        Q408 722 347 722 C253 722 209 663 209 546V492H342L336 456H209V66H78V456Z''',
        foot(78,131,63,65)),630)
    order=list(shapes)
    builder=FontBuilder(1000, isTTF=True)
    builder.setupGlyphOrder(order)
    builder.setupCharacterMap(cmap)
    glyphs={g:outline(p) for g,(p,_) in shapes.items()}
    builder.setupGlyf(glyphs)
    builder.setupHorizontalMetrics({g:(w,getattr(glyphs[g],'xMin',0)) for g,(_,w) in shapes.items()})
    builder.setupHorizontalHeader(ascent=953,descent=-267,lineGap=0)
    builder.setupNameTable({
        'familyName':'Ishar Qalam', 'styleName':'Regular', 'fullName':'Ishar Qalam',
        'psName':'IsharQalam-Regular', 'version':'Version 3.000',
        'uniqueFontIdentifier':'3.000;ISHR;IsharQalam-Regular',
        'description':'A pen-drawn display serif for Muhammad Ishar. Use discretionary ligatures for the Ishar signature.'})
    builder.setupOS2(sTypoAscender=953,sTypoDescender=-267,sTypoLineGap=0,usWinAscent=953,
                     usWinDescent=267,sxHeight=493,sCapHeight=693,achVendID='ISHR',
                     fsType=0,usWeightClass=400,fsSelection=192,version=4)
    builder.setupPost()
    builder.setupMaxp()
    font=builder.font
    font.recalcTimestamp=False
    font['head'].fontRevision=3.0
    font['head'].created=font['head'].modified=3879964800

    kern={'AV':-105,'AW':-84,'AY':-88,'AT':-69,'Au':-20,'Av':-47,'Aw':-34,
          'Ay':-51,'Ao':-23,'Ae':-25,'AC':-33,'AO':-29,'Ab':-4,'Af':-6,'Ap':-8,
          'VA':-106,'WA':-78,'YA':-96,'TA':-70,'FA':-54,'PA':-64,
          'LT':-84,'LV':-96,'LW':-69,'LY':-94,'Le':-13,'Lo':-12,'Ly':-31,'Li':3,
          'Yo':-76,'Ya':-75,'Ye':-76,'Yu':-53,'Y.':-87,'Va':-63,'Vo':-67,'Ve':-66,
          'Vi':-12,'Vu':-36,'V.':-86,'Wa':-42,'We':-52,'Wo':-51,'Wu':-22,'W.':-45,
          'Wh':-7,'Te':-73,'To':-74,'Tu':-28,'Ty':-25,'Ta':-69,'Ts':-38,
          'Tw':-18,'Tr':-33,'T.':-62,'Fo':-36,'Fe':-30,'Fa':-35,'Fi':4,'Fu':-14,
          'Mu':4,'Is':-4,'Jo':-12,'Sh':1,'Se':-11,'st':2,'tu':5,
          'ta':-7,'r.':-36,'ra':-12,'re':-13,'ro':-11,'rd':-14,'rv':18,'rn':6,
          'rt':14,'ry':13,'rs':-3,'rk':7,'ff':38,'fb':72,'fh':72,'fl':72,
          'ft':27,'fj':60,'fy':11,'ko':-21,'ke':-16,'ka':-4,'ky':-15,'o-':-8,
          'O-':-6,'p.':-12,'o.':-16,'v.':-48,'y.':-49,'w.':-40,'-W':-41,'-R':11,
          '’s':-9,'t’':-7,'ey':-16,'ve':-16,'vo':-16,'we':-18,'wo':-17,
          'tw':-5,'ov':-16,'oy':-11,'ow':-11,'yo':-13,'ye':-12,'fa':-4,'of':-4,
          'lk':6,'ad':-4,'ma':2,'mm':5,'am':3,'ha':3,'uh':6,
          'fi':60,'Qe':-5,'b.':-15,'O.':-22,'1.':8}
    code='languagesystem DFLT dflt;\nlanguagesystem latn dflt;\n'
    code+='feature dlig { sub I s h a r by I_s_h_a_r; } dlig;\n'
    code+='feature ss01 { sub M by M.ink; sub m m by m_m.ink; sub S by S.ink; sub J by J.ink; sub A by A.ink; sub L by L.ink; } ss01;\n'
    code+='feature liga { sub f i by f_i; sub f l by f_l; } liga;\n'
    code+='feature kern {\n'+''.join(f'  pos {glyph_name(a)} {glyph_name(b)} {k};\n'
                                    for (a,b),k in kern.items() if k)+'} kern;'
    addOpenTypeFeaturesFromString(font,code)
    Path('tmp').mkdir(exist_ok=True)
    Path('assets/fonts').mkdir(parents=True,exist_ok=True)
    font.save('tmp/Ishar-Qalam.ttf')
    font.flavor='woff2'
    font.save('assets/fonts/ishar-qalam.woff2')
    print('Ishar Qalam', len(order),'glyphs,',len(kern),'kerning pairs')


if __name__ == '__main__':
    compile_font()
