# Le 21 / Le 21 Électrique / La Bataille: THE CROUPIER (owner's wish of 11 December 2026: « choisir entre un croupier ou une
# croupière avant de lancer le jeu », a man in a classic shirt who deals the cards like the croupière). The owner's video
# (made with Gemini, copied as croupier.mp4: 720 × 1280, 24 / s, 10 s, with his voice): a croupier in white shirt, black
# waistcoat and bow tie at a green table; the camera does not move until frame 132, then pushes in (not used).
#   frames   0 →  38  he greets the player: « Bonjour, bienvenue à la table. » (his voice, 0.4 → 1.6 s);
#   frames  36 →  66  he takes a card from the shoe and slides it to the player (it lands on the middle box);
#   frames  74 → 102  he takes a second card and lays it in front of him (the dealer's card);
#   later             more cards, his words (« première carte pour vous », « 21 », « magnifique blackjack »…), camera push-in.
# -> assets/games/blackjack/croupier/
#    table-p.mp4 (+ .webp)  frames 0 → 110, muted (his words while dealing would be said again for every card): every card
#                           of the video erased (white shapes that do not come from his sleeves, his fingers stay), the painted
#                           rules erased (« BLACKJACK PAYS 3 TO 2 », a line of nonsense letters, « DEALER MUST STAND… ») but not
#                           the 2 white arcs, the 4 chip stacks at the bottom replaced by felt (our chips go there);
#    hand-p.png             his hands / sleeves over the felt, a mask per frame (our cards go under his fingers);
#    ouverture.mp4 (+ .webp) frames 0 → 40 with his « Bonjour, bienvenue à la table. », once when the player comes;
#    attente.mp4 (+ .webp)  frames 0 → 34 forward then back (eased turns), muted, looped while nobody plays (LOOP printed);
#    and the card he pushes followed frame by frame -> BJTRACK_H in games/bjtable.js (with the hand mask table).
# python3 tools/art/blackjack/croupier.py   (pip install opencv-python-headless numpy pillow; needs ffmpeg)
#   --inject : only write BJTRACK_H again from croupier.json
import os, sys, json, subprocess
import numpy as np, cv2
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '../../../assets/games/blackjack/croupier')
sys.path.insert(0, os.path.join(HERE, '..'))
from videobg import read, grow  # noqa: E402

SRC = os.path.join(HERE, 'croupier.mp4')
W, H, FPS = 720, 1280, 24
N = 111                       # frames of the table video (0 → 110)
OPEN, OPEN_S = 41, 1.70       # the opening: frames 0 → 40, his voice until 1.70 s
IDLE = 35                     # the idle loop: frames 0 → 34
REST = 62                     # his rest pose between 2 cards (hand on the felt, the shoe in the other): the poster, CLIPS of the game
EASE, TAIL = 16, 12
FELT_Y, CUT_Y = 748, 1150     # the felt starts at FELT_Y; under CUT_Y: the chips (erased), no card goes there
SHOE = (492, 835)             # x >= 492 and y < 835: the shoe (its cards stay)
TEXT_Y = 812                  # the painted rules: under this line (his hand rests above it)
CHIPS = (112, 1146, 596, 1280)
SLIDES = {'p': (38, 58), 'd': (80, 99)}  # frames where the card he pushes is searched (player's card, then his)
HB = (0, 735, 720, 1160); HS = 0.25       # the box of the hand masks, and their scale


def white(a):
    a = a.astype(np.int16)
    return (a.min(2) > 140) & ((a.max(2) - a.min(2)) < 70)


def skin(a, pips=True):
    """skin colours; without the small blobs of the same colours lying in a card's white (a red card's pips, blurred)"""
    a16 = a.astype(np.int16); r, g, b = a16[..., 0], a16[..., 1], a16[..., 2]
    sk = (r > 80) & (r > g + 10) & (g > b - 8) & (g > 0.45 * r) & (r - b > 18)
    if pips: return sk
    wf = cv2.boxFilter(white(a).astype(np.float32), -1, (11, 11)); sf = cv2.boxFilter(sk.astype(np.float32), -1, (11, 11))
    return sk & ~((wf > 0.33) & (sf < 0.6))


def arcs(plate):
    """the 2 white arcs around « DEALER MUST STAND… »: a curve y(x) each, from the brightest pixel of every column"""
    a = plate.astype(np.int16); wh = a.min(2) > 110
    X1, Y1, X2, Y2 = [], [], [], []
    for x in range(W):
        ys = np.nonzero(wh[840:975, x])[0] + 840
        if not len(ys): continue
        runs, s, p = [], ys[0], ys[0]
        for y in ys[1:]:
            if y != p + 1: runs.append((s, p)); s = y
            p = y
        runs.append((s, p))
        X1.append(x); Y1.append(np.mean(runs[0]))
        for r in runs[1:]:
            if 25 <= np.mean(r) - np.mean(runs[0]) <= 48: X2.append(x); Y2.append(np.mean(r))
    xs = np.arange(W); out = []
    for X, Y in ((X1, Y1), (X2, Y2)):
        c = np.polyval(np.polyfit(X, Y, 4), xs)
        lum = a.sum(2)
        pk = np.array([c[x] - 6 + np.argmax(lum[int(c[x]) - 6:int(c[x]) + 7, x]) for x in xs], np.float64)
        ok = np.abs(pk - c) < 5
        out.append(np.polyval(np.polyfit(xs[ok], pk[ok], 4), xs))
    return out


def chips_fill(img):
    """the chip stacks at the bottom: felt, a smooth surface fitted on the felt around them (out of focus, no grain)"""
    x0, y0, x1, y1 = CHIPS
    f = img.astype(np.float64)
    near = np.zeros((H, W), bool); near[y0 - 30:y1, max(0, x0 - 60):x1 + 60] = True
    hole = np.zeros((H, W), bool); hole[y0:y1, x0:x1] = True
    fit = near & ~grow(hole, 4)
    yy, xx = np.nonzero(fit)
    A = lambda x, y: np.stack([np.ones_like(x), x, y, x * x, x * y, y * y, y * y * y], 1).astype(np.float64)
    sx, sy = (x0 + x1) / 2, (y0 + y1) / 2
    coef = np.linalg.lstsq(A((xx - sx) / W, (yy - sy) / 200), f[yy, xx], rcond=None)[0]
    by, bx = np.mgrid[y0 - 12:y1, x0 - 12:x1 + 12]
    est = (A((bx.ravel() - sx) / W, (by.ravel() - sy) / 200) @ coef).reshape(by.shape + (3,))
    k = np.zeros((H, W), np.float32); k[y0:y1, x0:x1] = 1; k = cv2.GaussianBlur(k, (0, 0), 5)[y0 - 12:y1, x0 - 12:x1 + 12, None]
    out = img.copy()
    out[y0 - 12:y1, x0 - 12:x1 + 12] = (f[y0 - 12:y1, x0 - 12:x1 + 12] * (1 - k) + est * k).clip(0, 255).astype(np.uint8)
    return out


def cards(f, static):
    """the cards of the video in frame f: their whole shapes (convex hull), without his fingers; and each card's white pixels"""
    felt = np.zeros((H, W), bool); felt[FELT_Y:CUT_Y] = True; felt[:SHOE[1], SHOE[0]:] = False
    wm = white(f) & felt & ~static
    wm = cv2.morphologyEx(wm.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))  # a card's pips do not split it
    num, lab, st, _ = cv2.connectedComponentsWithStats(wm, 8)
    m = np.zeros((H, W), np.uint8); comps = []
    for j in range(1, num):
        x, y, w, h, area = st[j]
        if area < 250 or y <= FELT_Y + 2: continue  # small specks, or his sleeve (it comes from above the felt)
        cs, _ = cv2.findContours((lab == j).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        cv2.fillConvexPoly(m, cv2.convexHull(np.concatenate(cs)), 1)
        comps.append(lab == j)
    # his fingers stay: the skin-coloured blobs that come from above the felt (his hand, from his wrist); a red card's pips
    # look like skin too, but they lie alone on the felt
    sk = skin(f, False); sk[:FELT_Y - 60] = False
    sk = cv2.morphologyEx(sk.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    num, lab, sst, _ = cv2.connectedComponentsWithStats(sk, 8)
    fing = np.zeros((H, W), bool)
    if num > 1:
        top = (sst[:, cv2.CC_STAT_TOP] <= FELT_Y + 4) | (sst[:, cv2.CC_STAT_HEIGHT] > 92); top[0] = False  # a hand is tall
        fing = top[lab]
    m = grow(m > 0, 5) & ~grow(fing, 1)  # the motion blur around a moving card goes too
    return m, comps


def hands(f):
    """his hands and sleeves over the felt: skin-coloured or white blobs that come from above the felt (or tall, like a hand)"""
    out = np.zeros((H, W), bool)
    for msk, tall in ((skin(f, False), 92), (white(f), 10 ** 6)):
        msk = msk.copy(); msk[:FELT_Y - 60] = False
        msk = cv2.morphologyEx(msk.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
        num, lab, st, _ = cv2.connectedComponentsWithStats(msk, 8)
        if num > 1:
            keep = (st[:, cv2.CC_STAT_TOP] <= FELT_Y + 4) | (st[:, cv2.CC_STAT_HEIGHT] > tall); keep[0] = False
            out |= keep[lab]
    return out


def rect(comp):
    """centre, width (its side nearest to horizontal: the table squashes the cards' height), height, angle (degrees)"""
    pts = np.column_stack(np.nonzero(comp))[:, ::-1].astype(np.float32)
    r = cv2.minAreaRect(pts); (cx, cy) = r[0]
    bp = cv2.boxPoints(r)
    e1, e2 = bp[1] - bp[0], bp[2] - bp[1]
    a1, a2 = [((np.degrees(np.arctan2(e[1], e[0])) + 90) % 180) - 90 for e in (e1, e2)]
    (ew, aw), eh = ((e1, a1), e2) if abs(a1) <= abs(a2) else ((e2, a2), e1)
    return [float(cx), float(cy), float(np.hypot(*ew)), float(np.hypot(*eh)), float(aw)]


def run():
    fr = read(SRC)
    print('frames', len(fr))
    fr = fr[:max(N, OPEN, IDLE)]
    plate0 = np.median(fr[:30], axis=0).astype(np.uint8)
    static = grow(white(plate0), 3)  # the arcs, the boxes, the shoe: kept
    # pass 1: the cards of every frame -> the felt as it is when nothing lies on it (median of what is not a card: his hands
    # move, the median keeps the felt)
    cm = [cards(f, static)[0] for f in fr[:N]]
    bg = np.empty_like(plate0)
    for y in range(0, H, 64):
        blk = fr[:N, y:y + 64].astype(np.float32)
        blk[np.stack(cm)[:, y:y + 64]] = np.nan
        med = np.nanmedian(blk, axis=0)
        bg[y:y + 64] = np.where(np.isnan(med), plate0[y:y + 64], med).astype(np.uint8)
    # the painted rules: gold letters above the upper arc, white letters between the arcs
    a1, a2 = arcs(bg)
    yy = np.arange(H)[:, None]
    arcband = (np.abs(yy - a1[None]) <= 3.2) | (np.abs(yy - a2[None]) <= 3.2)
    ba = bg.astype(np.int16)
    gold = (ba[..., 0] > 52) & (ba[..., 0] - ba[..., 2] > 14)
    zone_g = (yy > TEXT_Y) & (yy < a1[None] - 2.5)
    zone_w = (yy > a1[None] + 2.5) & (yy < a2[None] - 2.5)
    tm = (zone_g & gold) | (zone_w & (ba.min(2) > 70))
    tm = grow(tm, 3) & ~arcband & ((yy > TEXT_Y) & (yy < a2[None] + 2))
    clean = cv2.inpaint(bg, tm.astype(np.uint8), 6, cv2.INPAINT_TELEA)
    k0 = cv2.GaussianBlur(tm.astype(np.float32), (0, 0), 1.5)[..., None]
    clean = (clean * (1 - k0) + cv2.GaussianBlur(clean, (0, 0), 2.2) * k0).astype(np.uint8)
    clean = chips_fill(clean)
    tzone = (yy > TEXT_Y - 4) & (yy < a2[None] + 3)
    tzone_x = (yy > TEXT_Y - 24) & (yy < a2[None] + 24) & (yy >= FELT_Y)
    feltz = np.zeros((H, W), bool); feltz[FELT_Y:CUT_Y] = True; feltz[:SHOE[1], SHOE[0]:] = False
    chipk = np.zeros((H, W), np.float32); x0, y0, x1, y1 = CHIPS; chipk[y0 - 6:y1, x0 - 6:x1 + 6] = 1
    chipk = cv2.GaussianBlur(chipk, (0, 0), 4)[..., None]
    bgb = cv2.GaussianBlur(bg, (0, 0), 5).astype(np.float32)
    out = np.empty_like(fr)
    track = {'p': {}, 'd': {}}
    hw, hh = int((HB[2] - HB[0]) * HS), int((HB[3] - HB[1]) * HS)
    masks = []
    for i, f in enumerate(fr):
        m, comps = cards(f, static) if i >= 36 else (np.zeros((H, W), bool), [])
        for k, (sa, sb) in SLIDES.items():
            if sa <= i <= sb and comps:
                # the moving card: the one farthest from where the cards already lie (player's: the Ace stays from 50 on)
                cand = [c for c in comps if c.sum() > 600]
                if k == 'd': cand = [c for c in cand if np.nonzero(c)[0].mean() < 935]
                else: cand = [c for c in cand if np.nonzero(c)[0].mean() > 860]
                if cand: track[k][i] = [round(v, 1) for v in rect(max(cand, key=lambda c: c.sum()))]
        # the light of this frame (the AI video breathes a little): the clean felt brought to it
        ring = feltz & ~grow(m, 8) & ~tzone & (np.abs(cv2.GaussianBlur(f, (0, 0), 5).astype(np.float32) - bgb).sum(2) < 40)
        off = np.median(f[ring].astype(np.float32) - clean[ring].astype(np.float32), axis=0) if ring.sum() > 500 else np.zeros(3, np.float32)
        cl = (clean.astype(np.float32) + off).clip(0, 255)
        g = f.astype(np.float32)
        # each card: the felt under it brought to the light around it (his arm's shadow, the card's own shadow)
        fill = cl.copy()
        if m.any():
            num, lab = cv2.connectedComponents(m.astype(np.uint8), 8)
            near = ~grow(m, 5) & feltz & ~tzone & (np.abs(cv2.GaussianBlur(f, (0, 0), 3).astype(np.float32) - (bgb + off)).sum(2) < 45)
            for j in range(1, num):
                cj = lab == j; rg = grow(cj, 18) & near
                if rg.sum() > 80:
                    lo = np.median(f[rg].astype(np.float32) - cl[rg], axis=0)
                    fill[cj] = (cl[cj] + lo).clip(0, 255)
        k2 = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.2)[..., None]
        g = g * (1 - k2) + fill * k2
        # the painted rules (their letters wobble from frame to frame), except under his hand / sleeve; the clean felt brought
        # to the light of each place (his hand's shadow): the difference frame − clean felt, smoothed over the felt around
        hand = grow(hands(f), 4)
        fa = f.astype(np.int16)
        tf = (zone_g & (fa[..., 0] > 52) & (fa[..., 0] - fa[..., 2] > 14)) | (zone_w & (fa.min(2) > 70))
        lt = tzone & grow(tm | tf, 2) & ~arcband
        st_ = lt & ~hand
        if st_.any():
            ok = (tzone_x & ~grow(lt, 2) & ~grow(hand, 3) & ~arcband & ~grow(m, 3)).astype(np.float32)
            dif = (g - clean.astype(np.float32)) * ok[..., None]
            den = cv2.GaussianBlur(ok, (0, 0), 9)[..., None]
            lof = np.where(den > 0.03, cv2.GaussianBlur(dif, (0, 0), 9) / np.maximum(den, 1e-3), off)
            k3 = cv2.GaussianBlur(st_.astype(np.float32), (0, 0), 1.0)[..., None]
            g = g * (1 - k3) + (clean.astype(np.float32) + lof).clip(0, 255) * k3
        g = g * (1 - chipk) + cl * chipk
        g = g.clip(0, 255).astype(np.uint8)
        out[i] = g
        if i < N:
            d2 = np.abs(g.astype(np.int16) - cl.astype(np.int16)).sum(2)
            hm = ((d2 > 110) | hands(f))[HB[1]:HB[3], HB[0]:HB[2]].astype(np.uint8)
            hm = cv2.morphologyEx(hm, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
            hm = cv2.dilate(hm, np.ones((7, 7), np.uint8))
            masks.append(cv2.resize(hm * 255, (hw, hh), interpolation=cv2.INTER_AREA))
    os.makedirs(OUT, exist_ok=True)
    if os.environ.get('BJ_DEBUG'): np.save('/tmp/bj_croupier.npy', out)
    # the hand masks: identical/empty frames share one cell
    cells, idx, blank = [], [], None
    for m in masks:
        if m.max() < 40 or (m > 128).sum() < 20:
            if blank is None: blank = len(cells); cells.append(np.zeros_like(m))
            idx.append(blank); continue
        idx.append(len(cells)); cells.append(m)
    cols = 8; rows = (len(cells) + cols - 1) // cols
    sheet = np.zeros((rows * hh, cols * hw), np.uint8)
    for j, c in enumerate(cells): sheet[(j // cols) * hh:(j // cols + 1) * hh, (j % cols) * hw:(j % cols + 1) * hw] = c
    rgba = np.zeros(sheet.shape + (4,), np.uint8); rgba[..., :3] = 255; rgba[..., 3] = 255 - sheet
    Image.fromarray(rgba, 'RGBA').save(os.path.join(OUT, 'hand-p.png'), optimize=True)
    # the table video (muted), the opening (his voice), the idle loop
    encode(out[:N], os.path.join(OUT, 'table-p.mp4'), crf=23, gop=4)
    Image.fromarray(out[REST]).save(os.path.join(OUT, 'table-p.webp'), quality=82, method=6)
    encode(out[:OPEN], os.path.join(OUT, 'ouverture.mp4'), crf=24, gop=24, audio=OPEN_S)
    Image.fromarray(out[0]).save(os.path.join(OUT, 'ouverture.webp'), quality=82, method=6)
    body = pingpong(out[:IDLE])
    encode(np.concatenate([body, body[:TAIL]]), os.path.join(OUT, 'attente.mp4'), crf=24, gop=24)
    Image.fromarray(body[0]).save(os.path.join(OUT, 'attente.webp'), quality=80, method=6)
    print(f'attente: loop {len(body)} + {TAIL} (IDLE_LOOP = {len(body)}/{FPS} = {len(body) / FPS:.4f} s)')
    # the middle of the 2 white arcs (our rules are written along it, like his painted « DEALER MUST STAND… »)
    mid = [[x, round(float((a1[x] + a2[x]) / 2), 1)] for x in range(0, W, 24)] + [[W - 1, round(float((a1[-1] + a2[-1]) / 2), 1)]]
    return {'track': track, 'hand': {'box': list(HB), 'cols': cols, 'rows': rows, 'w': hw, 'h': hh, 'idx': idx}, 'loop': len(body), 'arc': mid}


def pingpong(seq):
    """forward then back, the two turns eased (a triangle wave averaged over EASE frames), fractional frames blended"""
    n = len(seq); P = 2 * (n - 1)
    tri = lambda t: np.where((t % P) <= n - 1, t % P, P - (t % P))
    s = np.linspace(-EASE / 2, EASE / 2, 121)
    pos = np.array([tri(k + s).mean() for k in range(P)])
    f32 = seq.astype(np.float32); out = []
    for p in pos:
        a = int(np.floor(p)); b = min(n - 1, a + 1); t = p - a
        out.append((f32[a] * (1 - t) + f32[b] * t).round().astype(np.uint8))
    return np.stack(out)


def encode(frames, path, crf=24, gop=24, audio=None):
    n, h, w = frames.shape[:3]
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', str(FPS), '-i', '-']
    if audio:
        cmd += ['-i', SRC, '-map', '0:v', '-map', '1:a', '-af', f'atrim=0:{audio},afade=t=out:st={audio - 0.12}:d=0.12', '-c:a', 'aac', '-b:a', '96k', '-shortest']
    else:
        cmd += ['-an']
    cmd += ['-vf', 'unsharp=5:5:0.25:5:5:0', '-c:v', 'libx264', '-preset', 'veryslow', '-crf', str(crf), '-pix_fmt', 'yuv420p', '-g', str(gop),
            '-keyint_min', str(min(gop, 4)), '-sc_threshold', '0', '-profile:v', 'high', '-movflags', '+faststart', path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    p.communicate(np.ascontiguousarray(frames).tobytes())


def smooth(tr, land):
    """the card he pushes, until it lands: [cx, cy, width, angle] smoothed (his fingers hide a part of it)"""
    fs = sorted(int(f) for f in tr)
    if not fs: return None
    raw = {int(f): v for f, v in tr.items()}
    wmed = float(np.median([raw[f][2] for f in fs if f >= land - 4] or [raw[f][2] for f in fs]))
    out = []
    for f in range(fs[0], land + 1):
        near = [raw[g] for g in range(f - 1, f + 2) if g in raw] or [raw[min(fs, key=lambda g: abs(g - f))]]
        cx = float(np.mean([r[0] for r in near])); cy = float(np.mean([r[1] for r in near]))
        w = float(np.median([min(max(r[2], wmed * 0.75), wmed * 1.12) for r in near]))
        out.append([round(cx, 1), round(cy, 1), round(w, 1), round(float(np.median([r[4] for r in near])), 1)])
    return {'s': fs[0], 'f': out, 'up': 1}


def landing(tr):
    """the first frame from which the card no longer moves"""
    fs = sorted(int(f) for f in tr); raw = {int(f): tr[f] for f in tr}
    for f in fs:
        nxt = [raw[g] for g in (f + 1, f + 2, f + 3) if g in raw]
        if len(nxt) == 3 and all(np.hypot(n[0] - raw[f][0], n[1] - raw[f][1]) < 5 for n in nxt): return f
    return fs[-1]


def inject(res):
    tr = {k: {str(f): v for f, v in res['track'][k].items()} for k in res['track']}
    js = {'p': {'hand': res['hand'], 'arc': res['arc'], 'loop': res['loop']}}
    for k in ('p', 'd'):
        ld = landing(tr[k]); js['p'][k] = smooth({f: v for f, v in tr[k].items() if int(f) <= ld}, ld); js['p'][k]['land'] = ld
        js['p'][k]['rest'] = [round(v, 1) for v in tr[k][str(ld)]]
    path = os.path.join(HERE, '../../../games/bjtable.js')
    src = open(path).read()
    a, b = src.index('/* BJTRACK_H */'), src.index('/* /BJTRACK_H */')
    src = src[:a] + '/* BJTRACK_H */ const BJTRACK_H = ' + json.dumps(js, separators=(',', ':')) + '; ' + src[b:]
    open(path, 'w').write(src)
    for k in ('p', 'd'): print(k, 'from', js['p'][k]['s'], 'land', js['p'][k]['land'], 'rest', js['p'][k]['rest'])


if __name__ == '__main__':
    if sys.argv[1:] == ['--inject']:
        inject(json.load(open(os.path.join(HERE, 'croupier.json'))))
    else:
        res = run()
        with open(os.path.join(HERE, 'croupier.json'), 'w') as fh: json.dump(res, fh)
        if '--no-inject' not in sys.argv: inject(res)
