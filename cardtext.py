import numpy as np
from PIL import Image, ImageDraw, ImageFont
from skimage.morphology import skeletonize
from skimage.measure import approximate_polygon
from skan import Skeleton, summarize
import config

SIZE = 200
SPUR_MIN = 12
SIMPLIFY = 2.0

def wrap(text: str, max_chars: int = 12) -> list[str]:
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + (1 if cur else 0) <= max_chars:
            cur = (cur + " " + w).strip()
        else:
            if cur: lines.append(cur)
            while len(w) > max_chars:          # 너무 긴 단어는 강제 분할
                lines.append(w[:max_chars]); w = w[max_chars:]
            cur = w
    if cur: lines.append(cur)
    return lines[:3] or [""]

def _render(lines):
    font = ImageFont.truetype(config.FONT_PATH, SIZE)
    lh = int(SIZE * 1.6)
    w = int(SIZE * (max(len(l) for l in lines) + 2))
    img = Image.new("L", (w, lh * len(lines) + SIZE // 2), 255)
    d = ImageDraw.Draw(img)
    for i, l in enumerate(lines):
        d.text((SIZE // 2, SIZE // 5 + i * lh), l, font=font, fill=0)
    return np.array(img) < 128

def _order(paths):
    rest, cur, out = paths[:], np.array([0.0, 0.0]), []
    while rest:
        best, bi, brev = 1e18, 0, False
        for i, p in enumerate(rest):
            d0 = np.hypot(*(p[0] - cur)); d1 = np.hypot(*(p[-1] - cur))
            if d0 < best: best, bi, brev = d0, i, False
            if d1 < best: best, bi, brev = d1, i, True
        p = rest.pop(bi)
        if brev: p = p[::-1]
        out.append(p); cur = p[-1]
    return out

def text_to_paths(text, area_w_mm=None, area_h_mm=None, max_chars=12):
    """문구 -> 선 목록(mm 단위, 영역 안에 맞춤/가운데 정렬). 반환: (paths, w_mm, h_mm)"""
    area_w_mm = area_w_mm or config.TEXT_AREA_W_MM
    area_h_mm = area_h_mm or config.TEXT_AREA_H_MM
    lines = wrap(text, max_chars)
    mask = _render(lines)
    skel = skeletonize(mask)
    if not skel.any():
        return [], area_w_mm, area_h_mm
    sk = Skeleton(skel)
    df = summarize(sk, separator="-")
    paths = []
    for i in range(sk.n_paths):
        if df.loc[i, "branch-type"] == 1 and df.loc[i, "branch-distance"] < SPUR_MIN:
            continue
        c = approximate_polygon(sk.path_coordinates(i), tolerance=SIMPLIFY)
        if len(c) >= 2:
            paths.append(c[:, ::-1].astype(float))
    paths = _order(paths)

    allp = np.vstack(paths)
    mn, mx = allp.min(axis=0), allp.max(axis=0)
    size = mx - mn
    scale = min(area_w_mm / size[0], area_h_mm / size[1])
    off = np.array([(area_w_mm - size[0] * scale) / 2, (area_h_mm - size[1] * scale) / 2])
    paths = [(p - mn) * scale + off for p in paths]
    return paths, area_w_mm, area_h_mm

def to_svg(paths, w_mm, h_mm, out_path):
    d = "".join("M" + " L".join(f"{x:.2f},{y:.2f}" for x, y in p) + " " for p in paths)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w_mm} {h_mm}" '
           f'width="{w_mm}mm" height="{h_mm}mm"><path d="{d}" fill="none" '
           f'stroke="black" stroke-width="0.4" stroke-linecap="round"/></svg>')
    open(out_path, "w", encoding="utf-8").write(svg)

def to_gcode(paths, origin_x=0, origin_y=0, feed=3000,
             pen_up="M5", pen_down="M3 S1000", dwell=0.15):
    """Y축 방향/펜 명령은 기기마다 다름 -> 확인 후 config로 조정"""
    g = ["G21", "G90", pen_up]
    for p in paths:
        x0, y0 = p[0]
        g.append(f"G0 X{origin_x + x0:.2f} Y{origin_y + y0:.2f}")
        g += [pen_down, f"G4 P{dwell}"]
        for x, y in p[1:]:
            g.append(f"G1 X{origin_x + x:.2f} Y{origin_y + y:.2f} F{feed}")
        g += [pen_up, f"G4 P{dwell}"]
    g.append("G0 X0 Y0")
    return g
