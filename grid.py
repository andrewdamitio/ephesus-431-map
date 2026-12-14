"""Detect table grid on a scanned page and return row/col boundaries."""
import cv2, numpy as np, sys

def cluster(vals, gap=6):
    vals = sorted(vals)
    out, cur = [], [vals[0]] if vals else []
    for v in vals[1:]:
        if v - cur[-1] <= gap:
            cur.append(v)
        else:
            out.append(int(np.mean(cur))); cur = [v]
    if cur: out.append(int(np.mean(cur)))
    return out

def grid(path):
    im = cv2.imread(path, 0)
    bw = (im < 160).astype(np.uint8) * 255
    H, W = bw.shape
    hk = cv2.getStructuringElement(cv2.MORPH_RECT, (W // 6, 1))
    vk = cv2.getStructuringElement(cv2.MORPH_RECT, (1, 25))
    hl = cv2.morphologyEx(bw, cv2.MORPH_OPEN, hk)
    vl = cv2.morphologyEx(bw, cv2.MORPH_OPEN, vk)
    rows = cluster([y for y in range(H) if hl[y].sum() / 255 > W * 0.3], 4)
    # vertical lines: columns with long runs inside table vertical span
    if len(rows) >= 2:
        sub = vl[rows[0]:rows[-1]]
        colsum = sub.sum(0) / 255
        cols = cluster([x for x in range(W) if colsum[x] > (rows[-1] - rows[0]) * 0.5], 4)
    else:
        cols = []
    return im, bw, rows, cols

if __name__ == "__main__":
    for p in sys.argv[1:]:
        im, bw, rows, cols = grid(p)
        print(p, im.shape, "rows", len(rows), "cols", len(cols))
        print(" cols", cols)
        print(" rows", rows[:6], "...", rows[-3:])
