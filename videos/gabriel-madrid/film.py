"""JJ Gabriel to Real Madrid: the edit. usage: film.py board|still|cues|render ... (see videos/_shared/doc.py). Photos and clips live in the scratch folder; credits are in photo_credits.json."""
import json, math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../_shared'))
from doc import *
import doc
S = os.environ.get('MEDIA', '/tmp/claude-0/s/184413811886/scratchpad/gf/'); HERE = os.path.dirname(os.path.abspath(__file__))
RED, INK, PAPER, GREY, GOLD = '#e8402a', '#101214', '#e9ebea', '#8b9196', '#f0c24b'
init(S + 'ph', S + 'st', S + 'f', HERE + '/timing.json', RED); C['tail'] = 3.2
CL = {int(k): v[0] for k, v in C['T']['clips'].items()}; LS = lambda l: C['T']['lines'][l]['s']; LE = lambda l: C['T']['lines'][l]['e']
# ---------- layouts
def full(k, z=(1.02, 1.1), a=(.5, .5), b=None, g='film', tg=None, dark=0, wob=2.2, more=None):
    def f(im, u, d, t):
        q = u / d; c = b or a; put(im, photo(k, g=g), 0, 0, W, H, lerp(*z, q), lerp(a[0], c[0], q), lerp(a[1], c[1], q), t, wob); dark and dim(im, dark)
        if tg: tag(im, tg[0], tg[1] if len(tg) > 1 else '', (u - .25))
        if more: more(im, u, d, t)
    return f
def vid(k, s0=0., sp=1., z=(1., 1.04), g='film', tg=None, dark=0, more=None, a=(.5, .5)):
    def f(im, u, d, t):
        put(im, clip(k, s0 + u * sp, g), 0, 0, W, H, lerp(*z, u / d), *a); dark and dim(im, dark)
        if tg: tag(im, tg[0], tg[1] if len(tg) > 1 else '', (u - .25))
        if more: more(im, u, d, t)
    return f
def boxed(im, a, x, y, w, h, u, d, t, z=(1.03, 1.1), c=(.5, .5), sh_=.5):
    q = out(u / .45); y = y + (1 - q) * 46; shadow(im, x, y, w, h, sh_ * q); put(im, a, x, y, w, h, lerp(*z, u / d), *c, t, 1.4)
def framed(k, x, y, w, h, bg=INK, c=(.5, .5), more=None, g='film', z=(1.03, 1.11), video=None, s0=0., sp=1.):
    def f(im, u, d, t):
        im[:] = ground(bg, 14 if bg == INK else 8); boxed(im, clip(video, s0 + u * sp, g) if video else photo(k, max(1100, int(w * 1.2)), g), x, y, w, h, u, d, t, z, c, .55 if bg == INK else .28)
        if more: more(im, u, d, t)
    return f
def big(n, sub, bg=INK, px=560, col='#ffffff', sub2='', hot=None):
    def f(im, u, d, t):
        im[:] = ground(bg); q = out(u / .5); p = int(px); text(im, n, W / 2, H / 2 - p * .66 + (1 - q) * 60 - 6 * u, p, 'head', hot or col, q, 'c'); rise(im, sub, W / 2, H / 2 + p * .42, 54, u - .25, f='text', col=GREY if bg == INK else '#5a6065', an='c'); sub2 and rise(im, sub2, W / 2, H / 2 + p * .42 + 68, 38, u - .55, f='body', col=GREY, an='c')
    return f
def dots(im, x, y, n, on, per, r, gap, u, step, col=RED, off='#33383d'):
    for i in range(n):
        a = out((u - i * step) / .2)
        if a > 0: cx, cy = x + (i % per) * gap, y + (i // per) * gap; dot(im, cx, cy, r * a, col if i < on else off)
def table(im, x, y, w, rows, hot, u, rh=36, zone=None, name='Real Madrid Castilla'):
    for i in range(rows):
        q = out((u - i * .025) / .3)
        if q <= 0: continue
        yy = y + i * rh; h_ = i + 1 == hot; col = RED if h_ else '#1c2024' if not (zone and i >= rows - zone) else '#3a1713'
        rect(im, x, yy, w * q, rh - 5, col); text(im, str(i + 1), x + 46, yy - 1, 24, 'text', '#ffffff' if h_ else GREY, q, 'r')
        if h_: text(im, name, x + 70, yy - 1, 24, 'text', '#ffffff', q)
        else: rect(im, x + 70, yy + 11, 150 + (i * 67) % 130, 9, '#3a4046', q)
        for j in range(3): rect(im, x + w - 170 + j * 52, yy + 11, 26, 9, '#ffffff' if h_ else '#3a4046', q)
def lines2(im, L, x, y, px, u, gap=.35, col='#ffffff', hot=(), f='head', an='l', lh=1.06):
    for i, s in enumerate(L): rise(im, s, x, y + i * px * lh, px, u - i * gap, f=f, col=RED if i in hot else col, an=an)
def cutman(im, k, h, x, y, u, d, g='film', sx=40):
    q = out(u / .5); a = cutout(k, h, g); over(im, a, x + (1 - q) * sx + (u / d - .5) * -14 - a.shape[1] / 2, y, out(u / .2))
EU = json.load(open(S + 'europe.json')); EUN = set('Austria Belgium Bulgaria Croatia Cyprus Czechia Denmark Estonia Finland France Germany Greece Hungary Ireland Italy Latvia Lithuania Luxembourg Malta Netherlands Poland Portugal Romania Slovakia Slovenia Spain Sweden'.split()) | {'Czech Rep.'}
def mapim(eu='#2d4a5e', land='#23282d', sea='#121518', uk='#23282d', lon0=-13, lat0=60.5, k=48, w=2700, h=1900):
    key = (eu, uk, lon0, lat0, k)
    if key not in doc._bg:
        a = np.full((h, w, 3), bgr(sea), np.uint8)
        for n, R in EU.items():
            for r in R:
                p = np.array([mp(x, y, lon0, lat0, k) for x, y in r]) * 16; cv2.fillPoly(a, [p.astype(np.int32)], bgr(uk if n == 'United Kingdom' else eu if n in EUN else land), cv2.LINE_AA, 4); cv2.polylines(a, [p.astype(np.int32)], True, bgr(sea), 2, cv2.LINE_AA, 4)
        doc._bg[key] = a
    return doc._bg[key]
def mp(lon, lat, lon0=-13, lat0=60.5, k=48): m = lambda b: math.log(math.tan(math.pi / 4 + math.radians(b) / 2)) * 57.2958; return (lon - lon0) * k, (m(lat0) - m(lat)) * k
MAD, HEE, ARN, SSE, LYO, FLO = (-3.70, 40.42), (5.92, 52.96), (5.9, 51.98), (-1.98, 43.31), (4.83, 45.76), (11.26, 43.77)
def route(im, A, B, u, name, sc, ox, oy, dy=-20, dx=20, col=RED, an='l'):
    if u <= 0: return
    (x0, y0), (x1, y1) = [(x * sc + ox, y * sc + oy) for x, y in (mp(*A), mp(*B))]; q = io(u / .55); n = 40; mx, my = (x0 + x1) / 2 - (y0 - y1) * .16, (y0 + y1) / 2 - (x1 - x0) * .16; P = [((1 - s) ** 2 * x0 + 2 * s * (1 - s) * mx + s * s * x1, (1 - s) ** 2 * y0 + 2 * s * (1 - s) * my + s * s * y1) for s in np.linspace(0, q, n)]
    for a, b in zip(P, P[1:]): line(im, *a, *b, col, 6)
    dot(im, x0, y0, 12, '#ffffff')
    if q > .95: dot(im, x1, y1, 13, col); text(im, name, x1 + dx, y1 + dy, 46, 'text', '#ffffff', out((u - .5) / .3), an, 0, 6)
def scene_map(im, sc, ox, oy): a = mapim(); cv2.warpAffine(a, np.float32([[sc, 0, ox], [0, sc, oy]]), (W, H), im, cv2.INTER_LINEAR, cv2.BORDER_CONSTANT, bgr('#121518'))
def split(L, R, tl, tr, gl='film', gr='film', cl=(.5, .5), cr=(.5, .5), when=0., more=None):
    def f(im, u, d, t):
        put(im, photo(L, 1900, gl), 0, 0, W, H, lerp(1.02, 1.07, u / d), *cl, t, 1.5); r = np.zeros((H, W, 3), np.uint8); put(r, photo(R, 1900, gr), 0, 0, W, H, lerp(1.07, 1.02, u / d), *cr, t, 1.5)
        q = io((u - when) / .4); e = int(lerp(W, W / 2, q)); im[:, e:] = r[:, e:]; q > 0 and rect(im, e - 4, 0, 8, H, '#ffffff'); text(im, tl, 96, 856, 58, 'head', '#ffffff', out(u / .3), glow=8); q > .7 and text(im, tr, W / 2 + 60, 856, 58, 'head', '#ffffff', out((q - .7) / .3), glow=8)
        if more: more(im, u, d, t)
    return f
T_ = lambda f: (lambda im, u, d, t: f(im, u, d, t))
# ---------- 1. the hook
sh(0.0, None, lambda im, u, d, t: put(im, clip('u6', .3 + u * .45), 0, 0, W, H, 1.03 + .03 * u, .5, .30), name='jj1')
sh(1.45, None, lambda im, u, d, t: put(im, clip('u7', min(.28 + u * .4, 1.2)), 0, 0, W, H, 1.03 + .03 * u, .6, .3), name='jj2')
sh(0, 'Manchester', full('ot_n1', (1.9, 1.8), (.575, .47), (.58, .45)))
sh(1, None, big('15', 'years old'))
sh(2, None, vid('2912', .2, .8, g='cold'))
sh(2, 'debut', vid('43495', 1.2, .7, g='cold'))
sh(3, None, full('be_air', (1.02, 1.16), (.4, .5), (.42, .46), g='warm', tg=('Madrid', 'Santiago Bernabéu stadium')))
sh(4, None, full('be_rs', (1.16, 1.04), (.5, .4), g='film'))
sh(5, None, full('ds_night', (1.03, 1.1), (.5, .5), (.42, .5), tg=('Estadio Alfredo Di Stéfano', 'Home of the reserves, Real Madrid Castilla')))
def grp(im, u, d, t): im[:] = ground(); table(im, 760, 120, 1050, 20, 8, u, 40); lines2(im, ['8th'], 110, 250, 260, u - .2, hot=(0,)); rise(im, 'Primera Federación, Group 2', 116, 560, 40, u - .5, f='text'); rise(im, "Spain's third division, after 17 games", 116, 614, 32, u - .7, f='body', col=GREY)
sh(6, None, grp)
sh(7, None, split('ot_dec', 'be_ext', 'Manchester United', 'Real Madrid', cl=(.28, .5), cr=(.8, .5), when=LS(8) - LS(7) - .5))
sh(8, 'back', full('be_bench', (1.04, 1.14), (.45, .5), (.62, .5)))
sh(9, None, lambda im, u, d, t: (im.__setitem__(slice(None), ground()), say(im, 'And here is the strangest part.', W / 2, 440, 118, (t - u + .05, .2), wmax=1500, t=t, an='c', hot=('strangest',)))[0])
sh(10, None, full('mou', (1.0, 1.12), (.5, .37), (.5, .35), tg=('José Mourinho', 'Real Madrid manager')))
def c1(im, u, d, t): im[:] = ground(); z = 1.0 if u < 4.95 else 1.16; boxed(im, clip('u1', u), 230, 92, 1460, 776, u, d, t, (z, z + .02), (.5, .55)); tag(im, 'José Mourinho', 'Press conference, November 2026 · translated from Spanish', u - .3, 230, 776)
sh(CL[1] - .12, None, c1, name='clip1')
sh(11, None, split('ot_26', 'be_ref', 'Stay?', 'Go?', cl=(.5, .55), when=.0))
Q3 = ['Why did he really leave?', 'What happens to teenagers\nwho go to Madrid?', 'What needs to go right?']
def qs(im, u, d, t):
    im[:] = ground(PAPER, 6); a = [LS(13), LS(14), LS(15)]; k = sum(t >= x for x in a) - 1; pics = ['mc_r', 'ds_stat', None]; rise(im, 'Three questions', 120, 96, 58, u, f='serif-italic', col='#5a6065')
    for i, s in enumerate(Q3):
        v = t - a[i] + .05; y = 220 + i * 222
        if v > 0: q = out(v / .35); on = i == k or t > LS(16); text(im, str(i + 1), 120, y - 12, 120, 'head', RED if on else '#c3c7c8', q); text(im, s, 232, y + (0 if '\n' in s else 26), 58, 'text', INK if on else '#9aa0a3', q)
    if k >= 0: v = t - a[k]; boxed(im, photo(pics[k], 1500, 'film') if pics[k] else clip('17399', v * .8, 'film'), 1130, 110, 680, 790, v, 4, t, (1.02, 1.1), (.55, .35), .25)
sh(12, None, qs)
# ---------- 2. the hype
def chap(n, s): return lambda im, u, d, t: (text(im, n, 110, 150, 420, 'head', '#ffffff', .92 * out(u / .3), glow=10), rise(im, s, 124, 640, 96, u - .15, f='serif-italic', glow=8))
sh(17, None, vid('9585', .3, .8, dark=.38, more=chap('1', 'The hype')))
sh(18, None, vid('42530', .4, .8))
def g28(im, u, d, t):
    im[:] = ground(); n = int(28 * out(u / 1.1)); text(im, str(n), 170, 200, 520, 'head', '#ffffff'); rise(im, 'goals', 186, 760, 72, u - .3, f='text', col=RED); dots(im, 1010, 250, 35, 28, 7, 30, 104, u - .5, .045)
    rise(im, '35 games, under-18s, 2025/26', 980, 800, 40, u - 1.6, f='body', col=GREY)
sh(19, None, g28)
sh(20, None, vid('738', .5, .7, more=lambda im, u, d, t: (rise(im, '15', 170, 180, 300, u - .1, f='head', glow=10), rise(im, 'against up to 18', 190, 520, 66, u - 1.6, f='text', glow=8))))
def awd(im, u, d, t):
    im[:] = ground(PAPER, 6); v = t - LS(22); rise(im, 'Premier League', W / 2, 220, 44, u, f='body', col='#5a6065', an='c'); lines2(im, ['Under-18 Player', 'of the Season'], W / 2, 300, 170, u - .1, .18, INK, an='c'); rise(im, 'JJ Gabriel, 2025/26', W / 2, 690, 60, u - .7, f='serif-italic', col=INK, an='c')
    if v > 0: q = out(v / .25); w = tw('THE FIRST EVER WINNER', 54, 'head') + 60; rect(im, W / 2 - w / 2 * q, 800, w * q, 84, RED); text(im, 'THE FIRST EVER WINNER', W / 2, 808, 54, 'head', '#ffffff', q, 'c')
sh(21, None, awd)
sh(23, None, full('carr1', (1.0, 1.1), (.5, .32), (.5, .3), tg=('Michael Carrick', 'Manchester United manager (photo: 2025)')))
def c2(im, u, d, t):
    im[:] = ground(); cutman(im, 'carr2', 900, 1420, 190, u, d, 'cold'); say(im, "“He's not allowed. He's too young.”", 120, 260, 132, (t - u + .25, .3), wmax=960, t=t, hot=('allowed',)); rise(im, 'Michael Carrick, March 2026', 126, 740, 40, u - 2.4, f='text'); rise(im, 'as reported by ESPN', 126, 794, 32, u - 2.6, f='body', col=GREY)
sh(CL[2] - .15, None, c2, name='clip2')
def notr(im, u, d, t):
    im[:] = ground(); q = out((u - .9) / .3); w = text(im, 'Not ready', W / 2, 270, 150, 'head', '#6c7278', out(u / .3), 'c'); q > 0 and rect(im, W / 2 - w / 2 - 20, 362, (w + 40) * q, 10, RED); rise(im, 'Not allowed', W / 2, 500, 210, t - LS(25) + .05, f='head', an='c')
sh(24, None, notr)
sh(26, None, vid('47602', 1., .8, g='cold', more=lambda im, u, d, t: lines2(im, ['Too young', 'for senior football'], 110, 330, 110, u - .5, .3)))
sh(27, None, vid('17412', .2, .7, dark=.1))
sh(28, None, vid('42355', .3, .8, tg=('UEFA Youth League', 'Manchester United v Sabah')))
def hat(im, u, d, t):
    im[:] = ground(); a = LS(29) - .1
    for i, (k, s) in enumerate((('43493', 1.), ('43497', .8), ('43509', 1.5))):
        v = t - a + .2 - i * .28
        if v > 0: q = out(v / .25); r = clip(k, s + v * .9, 'film'); put(im, r, 60 + i * 610, 110 + (1 - q) * 60, 580, 770, 1.04, .5 if i < 2 else .45, .5); text(im, str(i + 1), 90 + i * 610, 120, 200, 'head', '#ffffff', q, glow=8)
sh(29, None, hat)
sh(30, None, full('mc_t', (1.03, 1.1), (.5, .5), g='cold'))
sh(31, None, vid('2846', .5, .8, dark=.2))
sh(32, None, vid('41192', .4, .8, g='bw', dark=.15, tg=('Reported by ESPN', 'citing sources close to the case')))
def m20(im, u, d, t):
    im[:] = ground(); no = t - LS(37); rise(im, 'At least 20 minutes, in three matches', 120, 96, 60, u - .3, f='text')
    for i, (n, l) in enumerate((('Sabah', 34), ('Brighton', 35), ('Bournemouth', 36))):
        x = 130 + i * 580; q = out((u - .9 - i * .15) / .4); rect(im, x, 330, 500 * q, 300, '#1b1f23'); v = t - LS(l) + .05
        if q > .6: rect(im, x + 30, 520, 440, 30, '#34393e'); text(im, "90'", x + 470, 560, 28, 'body', GREY, 1, 'r')
        if u > 2.2: rect(im, x + 30, 520, 98 * out((u - 2.2 - i * .2) / .4), 30, RED); text(im, "20'", x + 30, 560, 28, 'text', '#ffffff', out((u - 2.3 - i * .2) / .3))
        if v > 0: text(im, n, x + 28, 368, 76, 'head', '#ffffff', out(v / .2))
    if no > -.05: dim(im, .72 * out((no + .05) / .15)); text(im, 'NO.', W / 2, 180, int(520), 'head', RED, out((no + .05) / .15), 'c')
sh(33, None, m20)
def squad(im, u, d, t):
    im[:] = ground(PAPER, 6); rise(im, 'Champions League squad', 120, 90, 66, u, f='head', col=INK)
    for i in range(24):
        q = out((u - .1 - i * .018) / .25); x, y = 120 + (i % 3) * 570, 220 + (i // 3) * 84; rect(im, x, y, 530 * q, 66, '#d5d9d9'); rect(im, x + 24, y + 28, (190 + (i * 53) % 150) * q, 11, '#a9b0b2')
    v = u - 1.0; v > 0 and (rect(im, 1260, 808, 530, 66, PAPER), rect(im, 1260, 808, 530 * out(v / .25), 66, RED), text(im, 'JJ Gabriel: left out', 1284, 814, 42, 'text', '#ffffff', out((v - .1) / .2)))
sh(38, None, squad)
sh(39, None, lambda im, u, d, t: (im.__setitem__(slice(None), ground()), lines2(im, ['16'], W / 2, 130, 560, u, an='c'), rise(im, 'September 2026', W / 2, 760, 70, u - .25, f='serif-italic', an='c', col=GREY))[0])
sh(40, None, full('bri', (1.04, 1.14), (.55, .5), (.66, .5), tg=('Brighton', 'League Cup, 16 September 2026')))
sh(41, None, full('efl', (1.02, 1.14), (.42, .5), (.42, .46), dark=.12, tg=('The League Cup', ''), more=lambda im, u, d, t: rise(im, 'His debut', 1000, 400, 170, t - LS(42) + .05, f='head', glow=10)))
sh(43, None, full('ot_air', (1.02, 1.12), (.5, .5), dark=.28, more=lambda im, u, d, t: lines2(im, ['The youngest player', 'in the history', 'of Manchester United'], 110, 300, 130, t - Wt(43, 'youngest') + .1, .45)))
sh(44, None, full('mc_r2', (1.02, 1.1), (.4, .5), (.6, .5), g='cold'))
sh(45, None, vid('9660', .2, .7, g='cold', dark=.2))
def think(im, u, d, t):
    im[:] = ground(); v = t - LS(47); rise(im, 'The argument:', 140, 250, 64, v, f='serif-italic', col=GREY); rise(im, 'minutes', 140, 330, 230, t - Wt(47, 'minutes') + .1, f='head'); v < 0 and say(im, 'Think about that.', W / 2, 440, 130, (t - u + .05, .22), t=t, an='c')
sh(46, None, think)
sh(48, None, vid('39834', .3, 1., g='cold', dark=.5, more=lambda im, u, d, t: rise(im, 'hours away', 110, 690, 130, t - Wt(48, 'hours') + .1, f='head', glow=10)))
sh(49, None, full('carr4', (1.02, 1.12), (.5, .36), (.5, .35), g='dark'))
def c3(im, u, d, t): im[:] = ground(); boxed(im, clip('u3', u + .05), 120, 150, 1200, 676, u, d, t, (1.3, 1.33), (.5, .36)); tag(im, 'Michael Carrick', 'Press conference, September 2026', u - .2, 120, 734); say(im, '“Really careful”', 1375, 330, 118, (t - u + 1.0, .4), wmax=480, t=t, hot=('careful',))
sh(CL[3] - .15, None, c3, name='clip3')
sh(51, None, framed('nev', 560, 110, 1180, 780, PAPER, (.5, .4), lambda im, u, d, t: (lines2(im, ['Gary', 'Neville'], 110, 300, 130, u, .12, INK), rise(im, 'former Manchester\nUnited captain', 116, 600, 38, u - .3, f='body', col='#5a6065'))))
def c4(im, u, d, t):
    im[:] = ground(); boxed(im, clip('u4', u + .02), 250, 0, 610, 1084, 9, 10, t, (1., 1.), (.5, .3)); say(im, '“How are you looking after that kid?”', 1000, 300, 116, (t - u + 7.3, .19), wmax=800, t=t, hot=('kid',)); u < 7.2 and lines2(im, ['Duty', 'of care'], 1000, 320, 190, u - 1.4, .2); tag(im, 'Gary Neville speaking', 'Stick to Football podcast, September 2026', u - .3, 1000, 800)
sh(CL[4] - .12, None, c4, name='clip4')
sh(52, None, vid('27365', .3, .8, z=(1.02, 1.1)))
# ---------- 3. the passport and the price
sh(54, None, vid('19326', .2, .8))
sh(55, None, full('eu', (1.02, 1.1), (.3, .6), (.6, .5)))
sh(55, 'English', full('bben', (1.05, 1.12), (.5, .28), (.5, .25), g='film'))
def w18(im, u, d, t): im[:] = ground(); n = 16 + min(2, int(max(0, u - .2) / .3)); text(im, str(n), W / 2, 130, 560, 'head', '#ffffff', 1, 'c'); rise(im, 'the normal rule for an English player', W / 2, 770, 48, u - .1, f='body', col=GREY, an='c')
sh(56, None, w18)
sh(57, None, full('avi', (1.03, 1.12), (.5, .5), (.45, .55), tg=('Dublin', 'His father played for the Republic of Ireland')))
sh(58, None, vid('27691', .3, .8, more=lambda im, u, d, t: rise(im, 'Irish passport = EU', 110, 700, 110, u - .4, f='head', glow=10)))
def eumap(im, u, d, t):
    s = .60 + .012 * u; a = mapim('#d8472f' if t > Wt(59, 'door') else '#2d4a5e', uk='#5a6167'); cv2.warpAffine(a, np.float32([[s, 0, 460], [0, s, -10]]), (W, H), im, cv2.INTER_LINEAR, cv2.BORDER_CONSTANT, bgr('#121518')); x, y = mp(4.2, 45.6); text(im, '16', x * s + 460, y * s - 110, 190, 'head', '#ffffff', out((t - Wt(59, 'sixteen')) / .2), 'c', glow=8); x, y = mp(-1.6, 53.0); text(im, '18', x * s + 460, y * s - 80, 110, 'head', '#ffffff', out((u - .2) / .3), 'c', glow=6); lines2(im, ['Moving', 'from', 'where?'], 90, 250, 110, u - .1, .12)
sh(59, None, eumap)
sh(60, None, big('16', 'in October 2026', PAPER, col=INK))
sh(61, None, full('mc_n', (1.1, 1.02), (.45, .4)))
sh(CL[5] - .12, None, lambda im, u, d, t: (put(im, clip('u5', u + .02), 0, 0, W, H, 1.02, .5, .24), tag(im, 'JJ Gabriel', 'Farewell message, November 2026', u - .3))[0], name='clip5')
sh(62, None, vid('17416', .4, .8))
def yrs(im, u, d, t):
    im[:] = ground(PAPER, 6); rise(im, 'The longest contract allowed at 16', 120, 150, 60, u, f='text', col=INK)
    for i in range(5): q = out((u - .15 - i * .12) / .35); on = i < 3; rect(im, 120 + i * 340, 360, 315 * q, 330, RED if on else '#d5d9d9'); text(im, f'Year {i + 1}', 148 + i * 340, 580, 60, 'head', '#ffffff' if on else '#a9b0b2', q)
sh(63, None, yrs)
sh(64, None, full('ot_se', (1.03, 1.08), (.5, .5)))
sh(65, None, big('£300,000', 'roughly, under the standard rules', px=360))
sh(66, None, vid('43490', 1., .8, g='cold'))
sh(67, None, vid('20867', .3, .7))
def fig(im, u, d, t):
    im[:] = ground(); rise(im, 'Reported fee', W / 2, 190, 54, u, f='body', col=GREY, an='c'); x = 185
    for i in range(7):
        q = out((u - .3 - i * .13) / .3); h = 300 * q
        if q > 0: rect(im, x, 380 + (1 - q) * 40, 196, 290, '#1f2429', q); text(im, '?' if u > .5 + i * .13 else '', x + 98, 390, 220, 'head', RED if i == 0 else '#ffffff', q, 'c')
        x += 212 + (42 if i in (0, 3) else 0)
    rise(im, 'seven figures; the exact amount has not been published', W / 2, 750, 40, u - 1.2, f='body', col=GREY, an='c')
sh(68, None, fig)
sh(69, None, vid('14894', .2, .7, dark=.05))
sh(70, None, lambda im, u, d, t: (im.__setitem__(slice(None), ground()), say(im, 'A share, if Madrid ever sell him.', W / 2, 380, 130, [Wt(71, 'A'), Wt(71, 'share'), Wt(71, 'if'), Wt(71, 'Madrid'), Wt(71, 'ever'), Wt(71, 'sell'), Wt(71, 'him')], wmax=1500, t=t, an='c', hot=('sell', 'share')), t < LS(71) and say(im, 'Remember that last part.', W / 2, 440, 100, (t - u + .05, .2), t=t, an='c', f='serif-italic', col=GREY))[0])
sh(72, None, full('be_22', (1.02, 1.12), (.5, .6), g='warm'))
sh(73, None, full('be_dress', (1.08, 1.02), (.5, .5), g='dark'))
# ---------- 4. the boys who went before
sh(74, None, lambda im, u, d, t: (im.__setitem__(slice(None), ground()), say(im, 'This is not the first time.', W / 2, 430, 130, (t - u + .1, .18), wmax=1600, t=t, an='c', hot=('first',)))[0])
sh(75, None, full('dra', (1.03, 1.1), (.45, .45), g='film', tg=('Drammen, Norway', "Strømsgodset's ground"), more=lambda im, u, d, t: rise(im, '2015', 110, 120, 260, u, f='head', glow=12)))
sh(77, None, full('ode_nor15', (1.04, 1.2), (.55, .4), (.55, .35)))
def nm(k, L, sub, h=1180, x=1420, y=110, bg=INK, col='#ffffff', px=250, g='film', yy=300):
    return lambda im, u, d, t: (im.__setitem__(slice(None), ground(bg, 18)), lines2(im, L, 100, yy, px, u, .12, col), cutman(im, k, h, x, y, u, d, g), rise(im, sub, 112, yy + px * 1.06 * len(L) + 30, 44, u - .4, f='body', col=GREY if bg == INK else '#5a6065'))[0]
sh(78, None, nm('ode_nor9', ['Martin', 'Ødegaard'], 'signed by Real Madrid at 16', 1500, 1450, 70))
sh(79, None, split('be_tour', 'ds_match', 'Train with the stars', 'Play for Castilla', cr=(.6, .5), when=LS(81) - LS(79) - .3))
sh(82, None, full('ode_cas', (1.0, 1.1), (.5, .22), (.5, .16), tg=('Ødegaard at Castilla', 'February 2015'), g='film'))
def two(im, u, d, t):
    im[:] = ground(PAPER, 6); a, b = t - LS(84), t - LS(85); dot(im, 560, 460, 250 * out(a / .4), INK); b > 0 and dot(im, 1360, 460, 250 * out(b / .4), RED); a > .2 and text(im, 'trained with', 560, 360, 44, 'body', '#b8bdc0', out((a - .2) / .3), 'c'); a > .2 and text(im, 'First team', 560, 420, 92, 'head', '#ffffff', out((a - .2) / .3), 'c')
    if b > .1: text(im, 'played for', 1360, 360, 44, 'body', '#ffd9d2', out((b - .1) / .3), 'c'); text(im, 'Castilla', 1360, 420, 92, 'head', '#ffffff', out((b - .1) / .3), 'c'); k = .5 + .5 * math.sin(b * 5); dot(im, 830 + 260 * k, 780, 22, INK); text(im, 'and one teenager in between', W / 2, 830, 40, 'serif-italic', '#5a6065', out((b - .3) / .3), 'c')
sh(84, None, two)
sh(86, None, full('ode_lens', (1.04, 1.12), (.72, .4), (.76, .4), g='cold', dark=.15, more=lambda im, u, d, t: (say(im, 'like an outsider', 1040, 300, 150, (Wt(86, 'like'), .28), wmax=800, t=t), rise(im, "from Ødegaard's own account, The Players' Tribune", 1046, 700, 30, u - 1., f='body', col='#c9ced1'))))
sh(87, None, full('cas_dep', (1.02, 1.12), (.4, .5), (.6, .5), g='cold', tg=('Castilla away from home', '')))
def worry(im, u, d, t): im[:] = ground(); say(im, 'Worrying about mistakes, instead of playing his own game.', 160, 280, 118, (Wt(88, 'worrying') - .05, .27), wmax=1500, t=t, hot=('mistakes',))
sh(88, 'worrying', worry)
def twice(im, u, d, t):
    im[:] = ground(); n = t - Wt(89, 'twice'); rise(im, 'First-team games in his first two years', 120, 110, 56, u, f='text'); dots(im, 170, 300, 72, 0, 18, 22, 92, u - .1, .012); n > -.1 and dots(im, 170, 300, 2, 2, 18, 26, 92, n + .1, .15); text(im, '2', 1690, 560, 380, 'head', RED, out((n + .1) / .2), 'r'); rise(im, 'each dot stands for one match a side can play', 120, 830, 30, u - .8, f='body', col=GREY)
def twice2(im, u, d, t): im[:] = ground(); n = t - Wt(89, 'twice') + .1; rise(im, 'First-team games for Real Madrid,\nhis first two years', W / 2, 150, 60, u + .1, f='text', an='c', col='#c9ced1'); text(im, '2', W / 2, 260, 560, 'head', RED, out(n / .15), 'c')
sh(89, None, twice2)
def loans(im, u, d, t):
    a = u / d; s = lerp(.8, .84, a); ox, oy = 330, -370; scene_map(im, s, ox, oy); rise(im, 'The loans', 96, 100, 110, u, f='head'); route(im, MAD, HEE, t - LS(91) + .15, 'Heerenveen', s, ox, oy, -52); route(im, MAD, ARN, t - LS(92) + .15, 'Arnhem', s, ox, oy, 4); route(im, MAD, SSE, t - LS(93) + .15, 'San Sebastián', s, ox, oy, -50, -24, an='r'); x, y = mp(*MAD); text(im, 'Madrid', x * s + ox - 28, y * s + oy - 26, 46, 'text', '#ffffff', 1, 'r', glow=6)
    for k, l, xx, yy, c in (('hee', 91, 1420, 90, (.45, .4)), ('vit', 92, 1420, 480, (.5, .4))):
        v = t - LS(l) - .1; v > 0 and boxed(im, photo(k, 1000), xx, yy, 440, 350, v, 4, t, c=c)
sh(90, None, loans)
sh(94, None, full('ode_face', (1.0, 1.08), (.5, .35), (.5, .34), g='warm'))
sh(95, None, framed('ars_champ', 200, 80, 1520, 830, INK, (.5, .42), lambda im, u, d, t: tag(im, 'Champions of England, 2026', 'Martin Ødegaard, captain of Arsenal', u - .1, 200, 780)))
sh(96, None, full('ars_dress', (1.03, 1.08), (.5, .4)))
sh(97, None, full('endp', (1.0, 1.08), (.5, .2), (.5, .17), tg=('Endrick', 'at Palmeiras, 2024')))
sh(98, None, full('endw', (1.0, 1.06), (.5, .3), dark=.3, more=lambda im, u, d, t: rise(im, '€60m', 110, 280, 340, u, f='head', glow=12)))
sh(99, None, full('lyo', (1.03, 1.14), (.55, .4), (.62, .35), tg=('Lyon, France', 'Endrick, on loan')))
sh(100, None, full('riv', (1.02, 1.12), (.5, .5), tg=('Buenos Aires', "River Plate's stadium")))
sh(101, None, full('riv2', (1.02, 1.08), (.6, .5), more=lambda im, u, d, t: rise(im, '17', 140, 160, 420, u, f='head', glow=12)))
sh(102, None, full('fio', (1.02, 1.12), (.5, .5), tg=('Florence, Italy', 'Franco Mastantuono, on loan at Fiorentina')))
def three(im, u, d, t):
    im[:] = ground(); v = t - LS(105)
    for i, (k, n, s, c) in enumerate((('ode_nor', 'Ødegaard', 'four years, three loans', (.5, .14)), ('endf', 'Endrick', 'Lyon', (.45, .25)), ('mas', 'Mastantuono', 'Fiorentina', (.48, .42)))):
        w = u - i * .3
        if w > 0: x = 90 + i * 590; boxed(im, photo(k, 1400, 'film' if v < 0 else 'bw'), x, 90, 560, 660, w, 6, t, (1.02, 1.08) if k != 'mas' else (1.75, 1.82), c); text(im, n, x, 770, 60, 'head', '#ffffff', out(w / .3)); v > 0 and text(im, 'left on loan: ' + s if i else 'left on loan', x, 846, 34, 'text', RED, out((v - i * .2) / .3))
sh(103, None, three)
sh(106, None, full('be_atl', (1.02, 1.1), (.5, .5), g='film'))
sh(107, None, full('vin18', (1.02, 1.12), (.65, .45), (.72, .42), tg=('Summer 2018', 'his first weeks at Real Madrid'), more=lambda im, u, d, t: rise(im, '€45m', 110, 170, 280, t - Wt(107, 'forty') + .1, f='head', glow=12)))
sh(108, None, vid('4587', .5, .8, g='cold'))
sh(109, None, full('ds_day', (1.03, 1.14), (.4, .5), (.6, .5), tg=('Castilla', '2018')))
def v54(im, u, d, t):
    im[:] = ground(); v = t - LS(111); lines2(im, ['5 games'], 150, 170, 150, u); dots(im, 210, 460, 5, 0, 5, 62, 160, u - .1, .08); v > -.05 and (lines2(im, ['4 goals'], 150, 620, 150, v, hot=(0,)), dots(im, 210, 460, 4, 4, 5, 62, 160, v, .1)); put(im, photo('vinf', 1700, 'film'), 1080, 0, 840, H, 1.05 + .05 * u / d, .48, .4)
sh(110, None, v54)
sh(112, None, full('vincel', (1.03, 1.12), (.5, .4), (.58, .4), g='warm'))
sh(113, None, nm('vin26', ['Vinícius', 'Júnior'], 'Real Madrid since 2018', 1240, 1440, 60, PAPER, INK))
sh(114, None, full('vinhood', (1.0, 1.08), (.5, .42), (.5, .41), g='film'))
def path(im, u, d, t):
    im[:] = ground(PAPER, 6)
    for i, (s, w) in enumerate((('Castilla', 'Castilla'), ('First team', 'first'), ('To stay', 'stay'))):
        v = t - Wt(115, w) + .1; q = out(v / .35); x, y = 110 + i * 575, 640 - i * 190
        if v > 0: rect(im, x, y + (1 - q) * 60, 550, 900 - y, RED if i == 2 else INK if i else '#5f666b', q); text(im, s, x + 30, y + 24 + (1 - q) * 60, 80, 'head', '#ffffff', q)
sh(115, None, path)
sh(116, None, vid('27292', .3, .8, g='warm'))
sh(117, None, full('cas_tol', (1.03, 1.1), (.5, .5), tg=('Castilla away at Toledo', 'a real league, with a real crowd')))
def rel(im, u, d, t):
    im[:] = ground(); v = t - Wt(118, 'relegation'); table(im, 110, 70, 900, 20, 8, u, 42, 5 if v > -.1 else None); lines2(im, ['Grown men'], 1100, 250, 130, t - Wt(118, 'grown') + .1); lines2(im, ['Points'], 1100, 420, 130, t - Wt(118, 'points') + .1); lines2(im, ['Relegation'], 1100, 590, 130, v + .1, hot=(0,))
sh(118, None, rel)
sh(119, None, vid('2918', .4, .8))
sh(120, None, vid('2917', .4, .7, dark=.25, more=lambda im, u, d, t: rise(im, '28', 110, 160, 420, u - .1, f='head', glow=12)))
sh(121, None, full('ars_air', (1.02, 1.1), (.5, .5), g='warm'))
sh(122, None, full('ode_flow', (1.0, 1.08), (.45, .2), (.45, .16), tg=('Martin Ødegaard', 'no regrets about going to Madrid')))
sh(123, None, full('ode_clap', (1.0, 1.07), (.5, .42), dark=.25, more=lambda im, u, d, t: say(im, 'A massive part of who he is today.', 110, 300, 128, (Wt(123, 'massive') - .1, .22), wmax=1000, t=t, hot=('massive',))))
# ---------- 5. the table, the three things, the question
def tab(im, u, d, t):
    r = t - LS(130); q = io((r + .15) / .6); put(im, photo('ot_air2', 1900, 'cold'), 0, 0, W, H, 1.05, .5, .5, t, 1.5); b = np.zeros((H, W, 3), np.uint8); put(b, photo('be_26', 1900, 'film'), 0, 0, W, H, 1.05, .5, .45, t, 1.5); im[:, W // 2:] = b[:, W // 2:]; dim(im, .66); e = lerp(1150, 770, q); rect(im, W / 2 - 3, 0, 6, H, '#ffffff'); r < 0 and rect(im, W / 2 + 3, 0, W / 2, H, INK, .55); r > 0 and rect(im, 0, 0, W / 2 - 3, H, INK, .55 * out(r / .5))
    for x, h_, a, I in ((90, 'What he left', LS(126), (('A club that already knew him', LS(127)), ('A manager who protected\nhim in public', LS(128)), ('A debut, reportedly\none evening away', LS(129)))), (1040, 'What he gets', LS(130), (('A three-year contract\nwith Real Madrid', LS(131)), ('Football against grown\nmen, at 16', LS(132)), ('A path that Vinícius\nJúnior has walked', LS(133))))):
        rise(im, h_, x, 110, 110, t - a + .05, f='head')
        for i, (s, z) in enumerate(I):
            v = t - z + .05; y = 320 + i * 190
            if v > 0: k = out(v / .35); rect(im, x, y + 6, 8, 112, RED, k); text(im, s, x + 36 + (1 - k) * 30, y + (0 if '\n' in s else 28), 54, 'text', '#ffffff', k)
sh(124, None, lambda im, u, d, t: (put(im, clip('4642', .3 + u * .8, 'cold'), 0, 0, W, H, 1.02 + .02 * u), dim(im, .3), lines2(im, ['Two lists.'], 110, 400, 190, t - LS(125) + .05))[0])
sh(126, None, tab)
sh(128, None, full('carr5', (1.0, 1.08), (.62, .32), (.6, .31), g='cold', more=lambda im, u, d, t: rise(im, 'Protected in public', 96, 640, 110, u - .3, f='head', glow=10)))
sh(129, None, tab)
sh(132, None, vid('42529', .3, .8, g='cold', more=lambda im, u, d, t: rise(im, 'Grown men, at 16', 96, 640, 110, u - .2, f='head', glow=10)))
sh(133, None, full('vin28', (1.02, 1.1), (.5, .4), tg=('Vinícius Júnior', 'at Real Madrid, summer 2018')))
sh(133, 'walked', tab)
def queue(im, u, d, t):
    im[:] = ground(); rect(im, 0, 880, W, 200, '#0a0b0d'); al = t - LS(140); X = (230, 600, 980, 1350, 1700)
    for i, (k, n, l, h, y) in enumerate((('mba', 'Mbappé', 135, 1250, 170), ('vin94', 'Vinícius', 136, 1250, 170), ('rod', 'Rodrygo', 137, 860, 170), ('end26', 'Endrick', 138, 880, 170), ('dio', 'Diomande', 139, 1130, 170))):
        v = t - LS(l) + .08
        if v > 0: q = out(v / .3); a = cutout(k, h)[:880 - y]; over(im, a, X[i] - a.shape[1] / 2 + (1 - q) * 80, y, q); rect(im, 0, 880, W, 6, RED if al > 0 else '#2b3035'); text(im, n, X[i], 896, 50, 'head', '#ffffff', q, 'c')
    al > 0 and text(im, 'All forwards', W / 2, 46, 90, 'head', RED, out(al / .2), 'c'); LS(134) <= t < LS(135) and say(im, 'Who stands in front of him?', W / 2, 400, 120, (t - u + .05, .2), wmax=1500, t=t, an='c')
C['noCap'] = (135, 140)
sh(134, None, queue)
sh(141, None, vid('14190', .2, .9, dark=.35, more=lambda im, u, d, t: lines2(im, ['Watch', 'three things'], 110, 330, 180, u, .4)))
def thing(n, L, k=None, v=None, l0=0, s0=.3, c=(.5, .5), extra=None):
    def f(im, u, d, t):
        im[:] = ground(PAPER, 6); text(im, str(n), 90, 60, 420, 'head', RED, out(u / .25)); lines2(im, L, 110, 560, 92, t - LS(l0) - .1, .5, INK); boxed(im, clip(v, s0 + u * .7, 'film') if v else photo(k, 1500), 960, 90, 850, 810, u, d, t, (1.03, 1.1), c, .25); extra and extra(im, u, d, t)
    return f
sh(142, None, thing(1, ['Live with Castilla?', 'Or be split in two?'], v='736', l0=143, s0=.5))
sh(144, None, full('ode_back', (1.0, 1.08), (.5, .3), (.5, .24), g='cold'))
def mins(im, u, d, t): im[:] = ground(PAPER, 6); text(im, '2', 90, 60, 420, 'head', RED, out(u / .25)); lines2(im, ['How many', 'minutes?'], 110, 560, 120, t - LS(146), .25, INK); n = int(90 * io((t - LS(146) - .1) / 2.4)); cv2.ellipse(im, (1370, 480), (330, 330), -90, 0, 360, bgr('#d5d9d9'), 44, cv2.LINE_AA); n and cv2.ellipse(im, (1370, 480), (330, 330), -90, 0, 4 * n, bgr(RED), 44, cv2.LINE_AA); text(im, f"{n}'", 1370, 350, 220, 'head', INK, 1, 'c')
sh(145, None, mins)
sh(148, None, thing(3, ['No minutes?', 'Then a loan?'], v='22403', l0=149, s0=.2, c=(.7, .5)))
def ends(im, u, d, t):
    s = .8 + .03 * u / d; ox, oy = 560, -370; scene_map(im, s, ox, oy)
    for i, (P, n, dy) in enumerate(((HEE, 'Ødegaard', -52), (LYO, 'Endrick', -56), (FLO, 'Mastantuono', -20))): route(im, MAD, P, u - .1 - i * .45, n, s, ox, oy, dy)
    x, y = mp(*MAD); text(im, 'Madrid', x * s + ox - 28, y * s + oy - 26, 46, 'text', '#ffffff', 1, 'r', glow=6); lines2(im, ['Three', 'boys,', 'three', 'loans'], 90, 210, 130, u, .15)
sh(150, None, ends)
def vs(im, u, d, t):
    im[:] = ground(); v = t - LS(152) + .05; rect(im, W / 2 - 2, 180, 4, 620, '#33383d'); lines2(im, ['20'], 480, 180, 420, u + .1, an='c'); rise(im, 'minutes, asked for in September', 480, 700, 44, u - .3, f='body', col=GREY, an='c')
    if v > 0: lines2(im, ['3'], 1440, 180, 420, t - Wt(152, 'three') + .1, hot=(0,), an='c'); rise(im, 'years, given by Madrid', 1440, 700, 44, t - Wt(152, 'three') + .0, f='body', col=GREY, an='c')
sh(151, None, vs)
sh(153, None, full('bri_d', (1.02, 1.05), (.5, .5), g='dark', dark=.35, more=lambda im, u, d, t: say(im, 'You are sixteen.', W / 2, 400, 170, (LS(154), .25), t=t, an='c', hot=('sixteen',))))
sh(155, None, vid('4808', .4, .9, more=lambda im, u, d, t: rise(im, 'Madrid', 1130, 130, 150, u, f='head', glow=10)))
sh(156, None, full('ot_in', (1.02, 1.12), (.5, .5), (.5, .45), g='warm'))
def last(im, u, d, t):
    im[:] = ground(); v = t - LE(157); say(im, 'Which one do you pick?', W / 2, 300, 150, (LS(157), .16), wmax=1700, t=t, an='c', hot=('you',)); v > -.2 and (rise(im, 'Manchester United, tonight', 480, 640, 58, v + .2, f='text', an='c'), rise(im, 'Real Madrid, three years', 1440, 640, 58, v, f='text', an='c'), rect(im, W / 2 - 2, 620, 4, 110, RED))
sh(157, None, last)
if __name__ == '__main__': main()
