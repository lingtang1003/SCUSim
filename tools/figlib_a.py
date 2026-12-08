# -*- coding: utf-8 -*-
"""SCUSim 详细设计（A 分工）插图绘制库。

统一风格：白底、黑色细线、微软雅黑（CJK）/Consolas（代码）混排，
与 B/D 分工详细设计说明书的插图风格保持一致（类图 + 组件图 + 活动图 + 顺序图 + 状态图）。
"""
from PIL import Image, ImageDraw, ImageFont
import os

SS = 2  # 超采样倍数
FONT_DIR = r"C:\Windows\Fonts"
YAHEI = os.path.join(FONT_DIR, "msyh.ttc")
YAHEI_B = os.path.join(FONT_DIR, "msyhbd.ttc")
CONSOLA = os.path.join(FONT_DIR, "consola.ttf")
BLACK = (0, 0, 0)
GRAY = (90, 90, 90)
WHITE = (255, 255, 255)


def _font(size, path=YAHEI):
    return ImageFont.truetype(path, size)


class Fig:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.img = Image.new("RGB", (w * SS, h * SS), WHITE)
        self.d = ImageDraw.Draw(self.img)

    # ---------- 基础图元 ----------
    def line(self, x1, y1, x2, y2, width=2, dash=None, fill=BLACK):
        x1, y1, x2, y2 = x1 * SS, y1 * SS, x2 * SS, y2 * SS
        w = width * SS
        if not dash:
            self.d.line([x1, y1, x2, y2], fill=fill, width=w)
            return
        import math
        dx, dy = x2 - x1, y2 - y1
        L = math.hypot(dx, dy) or 1
        ux, uy = dx / L, dy / L
        pos = 0.0
        on = dash[0] * SS
        off = dash[1] * SS
        while pos < L:
            e = min(pos + on, L)
            self.d.line([x1 + ux * pos, y1 + uy * pos, x1 + ux * e, y1 + uy * e], fill=fill, width=w)
            pos = e + off

    def poly(self, pts, width=2, fill=None, outline=BLACK):
        pts2 = [(x * SS, y * SS) for x, y in pts]
        if fill is not None:
            self.d.polygon(pts2, fill=fill)
        if outline is not None:
            self.d.line(pts2 + [pts2[0]], fill=outline, width=width * SS, joint="curve")

    def rect(self, x, y, w, h, radius=0, width=2, dash=None, fill=None):
        box = [x * SS, y * SS, (x + w) * SS, (y + h) * SS]
        if fill is not None:
            if radius:
                self.d.rounded_rectangle(box, radius=radius * SS, fill=fill)
            else:
                self.d.rectangle(box, fill=fill)
        if radius:
            if dash:
                # 虚线圆角矩形：逐段描边（近似）
                seg = 10
                for i in range(seg):
                    pass
            self.d.rounded_rectangle(box, radius=radius * SS, outline=BLACK, width=width * SS)
        else:
            if dash:
                self._dash_rect(x, y, w, h, width, dash)
            else:
                self.d.rectangle(box, outline=BLACK, width=width * SS)

    def _dash_rect(self, x, y, w, h, width, dash):
        self.line(x, y, x + w, y, width, dash)
        self.line(x + w, y, x + w, y + h, width, dash)
        self.line(x + w, y + h, x, y + h, width, dash)
        self.line(x, y + h, x, y, width, dash)

    def text(self, x, y, s, size=28, font=YAHEI, fill=BLACK, anchor="mm", bold=False):
        f = _font(size * SS, YAHEI_B if bold else font)
        if isinstance(s, (list, tuple)):
            s = "\n".join(s)
        self.d.multiline_text((x * SS, y * SS), s, font=f, fill=fill, anchor=anchor,
                              align="center", spacing=6 * SS)

    def label(self, x, y, s, size=24, anchor="mm", fill=BLACK, bg=True, pad=4):
        if isinstance(s, (list, tuple)):
            s = "\n".join(s)
        f = _font(size * SS)
        bb = self.d.multiline_textbbox((x * SS, y * SS), s, font=f, anchor=anchor, align="center")
        if bg:
            self.d.rectangle([bb[0] - pad * SS, bb[1] - pad * SS, bb[2] + pad * SS, bb[3] + pad * SS], fill=WHITE)
        self.d.multiline_text((x * SS, y * SS), s, font=f, fill=fill, anchor=anchor, align="center")

    # ---------- UML 图元 ----------
    def head(self, x, y, angle, size=14, open_=False):
        import math
        a1 = angle + math.radians(155)
        a2 = angle - math.radians(155)
        p1 = (x + size * math.cos(a1), y + size * math.sin(a1))
        p2 = (x + size * math.cos(a2), y + size * math.sin(a2))
        pts = [(x, y), p1, p2]
        if open_:
            self.d.line([(p1[0] * SS, p1[1] * SS), (x * SS, y * SS), (p2[0] * SS, p2[1] * SS)],
                        fill=BLACK, width=2 * SS)
        else:
            self.d.polygon([(px * SS, py * SS) for px, py in pts], fill=BLACK)

    def arrow(self, x1, y1, x2, y2, width=2, dash=None, open_=False, size=14, fill=BLACK):
        import math
        ang = math.atan2(y2 - y1, x2 - x1)
        # 线收缩到箭头根部
        sx, sy = x2 - math.cos(ang) * (size * 0.9), y2 - math.sin(ang) * (size * 0.9)
        self.line(x1, y1, sx, sy, width, dash, fill=fill)
        self.head(x2, y2, ang, size, open_)

    def diamond(self, cx, cy, w, h, width=2):
        pts = [(cx, cy - h / 2), (cx + w / 2, cy), (cx, cy + h / 2), (cx - w / 2, cy)]
        self.poly(pts, width=width)

    def start(self, cx, cy, r=14):
        self.d.ellipse([(cx - r) * SS, (cy - r) * SS, (cx + r) * SS, (cy + r) * SS], fill=BLACK)

    def end(self, cx, cy, r=15):
        self.d.ellipse([(cx - r) * SS, (cy - r) * SS, (cx + r) * SS, (cy + r) * SS],
                       outline=BLACK, width=2 * SS)
        self.d.ellipse([(cx - r * .6) * SS, (cy - r * .6) * SS, (cx + r * .6) * SS, (cy + r * .6) * SS], fill=BLACK)

    def compose_diamond(self, cx, cy, size=11):
        self.poly([(cx, cy - size), (cx + size, cy), (cx, cy + size), (cx - size, cy)], width=2, fill=BLACK)

    def action(self, cx, cy, w, h, lines, size=26):
        self.rect(cx - w / 2, cy - h / 2, w, h, radius=h / 2)
        self.text(cx, cy, lines, size=size)

    def note(self, x, y, s, size=22):
        self.text(x, y, s, size=size, fill=GRAY, anchor="lm")

    def save(self, path):
        img = self.img.resize((self.w, self.h), Image.LANCZOS)
        img.save(path, "PNG")
        return path


# ---------- 复合图元 ----------
def uml_class(fig, x, y, w, name, stereotype=None, attrs=None, methods=None, owner=None,
              header_h=52, attr_h=0, meth_h=0, dashed=False, bold=False):
    """UML 类框：标题 / 属性 / 方法 三栏。"""
    total_h = header_h + attr_h + meth_h
    fig.rect(x, y, w, total_h, width=3 if bold else 2, dash=(8, 6) if dashed else None)
    fig.text(x + w / 2, y + header_h / 2, name, size=28, bold=True)
    if owner:
        fig.text(x + w - 14, y + header_h / 2, owner, size=22, anchor="rm", fill=GRAY)
    cy = y + header_h
    if attrs:
        fig.line(x, cy, x + w, cy)
        fig.text(x + w / 2, cy + attr_h / 2, attrs, size=22)
        cy += attr_h
    if methods:
        fig.line(x, cy, x + w, cy)
        fig.text(x + w / 2, cy + meth_h / 2, methods, size=22)
    return (x + w / 2, y), (x + w / 2, y + total_h)


def caption(fig, s, y=None):
    y = y if y is not None else fig.h - 26
    fig.text(fig.w / 2, y, s, size=24, fill=GRAY)
