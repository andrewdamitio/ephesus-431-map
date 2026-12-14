"""Extract the Ephesus 431 attendance matrices (Guillén Pérez de Ploch 2001, cap. IV)
from scanned table pages into a long CSV: one row per table line, one column per list.

Cell classes: '+' present/signed, '-' absent, '+?' uncertain, '' blank (section row).
Name style: bold (=changed assembly), italic (=absent but represented / went to CP),
underlined (=diocese/province label). Bold/italic detected heuristically.
"""
import cv2, numpy as np, subprocess, csv, sys, json, re, os
from grid import grid, cluster

CYR = "P1 P2 P3 P4 S1 S2 S3 S4 G1 V1 V2 C1 A1 A2 D1 D2 D3 D4 A3 D5 D6 D7 D8 D9 D10".split()
ORI = "Pr1 Pr2 S1 A1 A2 A3 C1 A4 A5 D1 D2 D3 D4 D5 D6 D7".split()
CYR_COLS = [229, 542, 591, 637, 684, 731, 780, 828, 873, 922, 967, 1016, 1066, 1110, 1156,
            1207, 1252, 1297, 1343, 1389, 1435, 1482, 1529, 1578, 1624, 1673, 1723]
ORI_COLS = [226, 463, 543, 622, 696, 772, 857, 930, 1018, 1097, 1171, 1249, 1328, 1408,
            1488, 1564, 1642, 1720]

def fix_cols(cols, tmpl):
    """Align detected column lines to template (handles a missed line / page shift)."""
    if len(cols) >= 2:
        shift = int(np.median([min(cols, key=lambda c: abs(c - t)) - t for t in tmpl]))
    else:
        shift = 0
    out = []
    for t in tmpl:
        near = [c for c in cols if abs(c - (t + shift)) < 12]
        out.append(near[0] if near else t + shift)
    return out

def fix_rows(rows, bottom_limit):
    rows = [r for r in rows if r <= bottom_limit]
    if len(rows) < 3:
        return rows
    h = np.median(np.diff(rows))
    out = [rows[0]]
    for r in rows[1:]:
        gap = r - out[-1]
        n = int(round(gap / h))
        if n > 1:
            for k in range(1, n):
                out.append(int(out[-1] + gap / n) if k == 1 else int(out[0]))  # placeholder
        out.append(r)
    # rebuild cleanly
    res = [rows[0]]
    for r in rows[1:]:
        gap = r - res[-1]
        n = max(1, int(round(gap / h)))
        step = gap / n
        base = res[-1]
        for k in range(1, n + 1):
            res.append(int(round(base + step * k)))
    return res

def classify(gray, x0, x1, y0, y1):
    c = ((gray[y0 + 4:y1 - 3, x0 + 4:x1 - 3] < 205) * 255).astype(np.uint8)
    if c.size == 0:
        return ''
    H, W = c.shape
    n, _, st, _ = cv2.connectedComponentsWithStats(c, connectivity=8)
    comps = []
    for x, y, w, h, a in st[1:]:
        if a < 2:
            continue
        if (y == 0 or y + h >= H) and h <= 3:      # grid-line debris at top/bottom
            continue
        if (x == 0 or x + w >= W) and w <= 3:      # grid-line debris at sides
            continue
        comps.append((x, y, w, h, a))
    if not comps:
        return ''
    x0_ = min(c_[0] for c_ in comps); x1_ = max(c_[0] + c_[2] for c_ in comps)
    y0_ = min(c_[1] for c_ in comps); y1_ = max(c_[1] + c_[3] for c_ in comps)
    h, w = y1_ - y0_, x1_ - x0_
    if w >= 17 and h >= 8:      # '+?' : plus followed by question mark
        return '+?'
    r = is_plus(c[y0_:y1_, x0_:x1_])
    return '+' if r is True else ('+b' if r == 'bar' else '-')

def is_plus(b):
    """In these tables '-' is a small dot (<=5px wide at 200dpi); '+' has a bar >=7px.
    Returns True (clear plus), 'bar' (wide bar, no visible stem: degraded plus or long dash), False."""
    h, w = b.shape
    if h >= 9:
        return True
    rw = (b > 0).sum(1)
    if rw.max() < 7:
        return False
    bar = int(np.argmax(rw))
    stem = [x for k, x in enumerate(rw) if abs(k - bar) >= 2 and 0 < x <= 4]
    if h >= 6 and stem:
        return True
    return 'bar'

def ocr(img):
    big = cv2.resize(img, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
    cv2.imwrite('/tmp/_c.png', big)
    r = subprocess.run(['tesseract', '/tmp/_c.png', '-', '-l', 'spa', '--psm', '7'],
                       capture_output=True, text=True)
    return re.sub(r'\s+', ' ', r.stdout).strip()

def style(bw_cell):
    """Return (stroke_width, underline, slant) for a name cell."""
    c = bw_cell
    ys, xs = np.nonzero(c)
    if len(ys) < 20:
        return 0, False, 0.0
    # underline: a long horizontal run near bottom of the text
    rowsum = c.sum(1) / 255
    text_w = xs.max() - xs.min() + 1
    under = False
    for y in range(c.shape[0] - 1, int(c.shape[0] * 0.55), -1):
        if rowsum[y] > 0.6 * text_w and text_w > 30:
            under = True
            break
    dt = cv2.distanceTransform(c, cv2.DIST_L2, 3)
    sw = float(np.percentile(dt[dt > 0], 90))
    # slant: shear that maximises vertical projection sharpness
    best, bslant = -1, 0.0
    H = c.shape[0]
    for s in np.linspace(-0.35, 0.35, 15):
        M = np.float32([[1, s, -s * H / 2], [0, 1, 0]])
        sh = cv2.warpAffine(c, M, (c.shape[1], H))
        v = (sh.sum(0) / 255.0)
        sc = float((v ** 2).sum())
        if sc > best:
            best, bslant = sc, s
    return sw, under, bslant

def process(page_png, table):
    im, bw, rows, cols = grid(page_png)
    tmpl = CYR_COLS if table == 'CYR' else ORI_COLS
    codes = CYR if table == 'CYR' else ORI
    cols = fix_cols(cols, tmpl)
    # table bottom = lowest y where the first vertical line still has ink
    x = cols[0]
    strip = bw[:, max(0, x - 2):x + 3].max(1)
    ys = np.nonzero(strip)[0]
    bottom = ys.max() if len(ys) else bw.shape[0]
    rows = fix_rows(rows, bottom + 3)
    out = []
    for i in range(len(rows) - 1):
        y0, y1 = rows[i], rows[i + 1]
        if y1 - y0 < 15:
            continue
        name_cell = bw[y0 + 3:y1 - 2, cols[0] + 3:cols[1] - 3]
        name = ocr(255 - name_cell)
        cells = [classify(im, cols[j], cols[j + 1], y0, y1) for j in range(1, len(cols) - 1)]
        sw, under, slant = style(name_cell)
        out.append(dict(page=os.path.basename(page_png), y=y0, name=name,
                        cells=cells, sw=round(sw, 2), under=under, slant=round(slant, 3)))
    return codes, out

if __name__ == '__main__':
    table, pages = sys.argv[1], sys.argv[2:]
    res = []
    for p in pages:
        codes, rows = process(p, table)
        res.extend(rows)
        print(p, len(rows), file=sys.stderr)
    json.dump(dict(codes=codes, rows=res), open(f'raw_{table}.json', 'w'), ensure_ascii=False, indent=0)
