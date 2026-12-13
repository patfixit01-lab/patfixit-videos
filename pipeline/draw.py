import math, re, sys, os
import cairocffi as cairo

W, H = 1920, 1080
BG = (0.06, 0.08, 0.13)
PANEL = (0.11, 0.14, 0.21)
LINE = (0.22, 0.27, 0.38)
WHITE = (0.96, 0.97, 1.0)
MUTED = (0.62, 0.67, 0.78)
ORANGE = (1.0, 0.55, 0.20)
GREEN = (0.25, 0.85, 0.50)
RED = (0.98, 0.33, 0.33)
BLUE = (0.35, 0.65, 1.0)
FONT = "Inter"


def rgb(c, a=1.0):
    return (*c, a)


def rr(cr, x, y, w, h, r):
    cr.new_sub_path()
    cr.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    cr.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    cr.close_path()


def text(cr, s, x, y, size, color=WHITE, bold=True, align="left", maxw=None):
    cr.select_font_face(FONT, cairo.FONT_SLANT_NORMAL,
                        cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    cr.set_font_size(size)
    if maxw:
        while cr.text_extents(s)[4] > maxw and size > 12:
            size -= 2
            cr.set_font_size(size)
    w = cr.text_extents(s)[4]
    if align == "center":
        x -= w / 2
    elif align == "right":
        x -= w
    cr.set_source_rgb(*color)
    cr.move_to(x, y)
    cr.show_text(s)
    cr.new_path()
    return w


def pill(cr, s, cx, cy, size, fg, bg):
    cr.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(size)
    w = cr.text_extents(s)[4]
    pw, ph = w + size * 1.2, size * 1.8
    rr(cr, cx - pw / 2, cy - ph / 2, pw, ph, ph / 2)
    cr.set_source_rgb(*bg)
    cr.fill()
    text(cr, s, cx, cy + size * 0.36, size, fg, align="center")


def wifi_arcs(cr, x, y, n, color, r0=28, step=30, alpha=1.0, spread=0.9):
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(n):
        cr.set_source_rgba(*color, alpha * (1 - i * 0.12))
        cr.set_line_width(10)
        r = r0 + i * step
        cr.arc(x, y, r, -math.pi / 2 - spread, -math.pi / 2 + spread)
        cr.stroke()
    cr.set_source_rgba(*color, alpha)
    cr.arc(x, y, 9, 0, 2 * math.pi)
    cr.fill()


def router(cr, x, y, s=1.0, color=WHITE):
    w, h = 200 * s, 64 * s
    cr.set_line_width(5 * s)
    cr.set_source_rgb(*color)
    for dx in (-0.32, 0.32):
        cr.move_to(x + dx * w, y - h / 2)
        cr.line_to(x + dx * w * 1.25, y - h / 2 - 70 * s)
        cr.stroke()
    rr(cr, x - w / 2, y - h / 2, w, h, 14 * s)
    cr.set_source_rgb(*PANEL)
    cr.fill_preserve()
    cr.set_source_rgb(*color)
    cr.stroke()
    for i in range(4):
        cr.set_source_rgb(*(GREEN if i < 3 else ORANGE))
        cr.arc(x - w * 0.3 + i * w * 0.2, y, 7 * s, 0, 2 * math.pi)
        cr.fill()


def box_device(cr, x, y, label, s=1.0, color=WHITE):
    w, h = 220 * s, 90 * s
    rr(cr, x - w / 2, y - h / 2, w, h, 14 * s)
    cr.set_source_rgb(*PANEL)
    cr.fill_preserve()
    cr.set_line_width(5 * s)
    cr.set_source_rgb(*color)
    cr.stroke()
    text(cr, label, x, y + 12 * s, 34 * s, color, align="center")


def phone(cr, x, y, title, status, color, s=1.0, spinner=False):
    w, h = 250 * s, 470 * s
    rr(cr, x - w / 2, y - h / 2, w, h, 36 * s)
    cr.set_source_rgb(0.03, 0.04, 0.07)
    cr.fill_preserve()
    cr.set_line_width(6 * s)
    cr.set_source_rgb(*LINE)
    cr.stroke()
    text(cr, title, x, y - h / 2 + 70 * s, 26 * s, MUTED, align="center", maxw=w - 30 * s)
    if spinner:
        cr.set_line_width(12 * s)
        cr.set_line_cap(cairo.LINE_CAP_ROUND)
        for i in range(8):
            a = i * math.pi / 4
            cr.set_source_rgba(*color, 0.25 + 0.09 * i)
            cr.move_to(x + math.cos(a) * 38 * s, y + math.sin(a) * 38 * s)
            cr.line_to(x + math.cos(a) * 62 * s, y + math.sin(a) * 62 * s)
            cr.stroke()
    else:
        # gauge
        cr.set_line_width(18 * s)
        cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.set_source_rgb(*LINE)
        cr.arc(x, y + 20 * s, 80 * s, math.pi * 0.8, math.pi * 2.2)
        cr.stroke()
        frac = 0.9 if color == GREEN else 0.15
        cr.set_source_rgb(*color)
        cr.arc(x, y + 20 * s, 80 * s, math.pi * 0.8, math.pi * (0.8 + 1.4 * frac))
        cr.stroke()
    text(cr, status, x, y + h / 2 - 70 * s, 48 * s, color, align="center", maxw=w - 30 * s)


def xmark(cr, x, y, r=30, color=RED):
    cr.set_line_width(10)
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.set_source_rgb(*color)
    cr.move_to(x - r, y - r); cr.line_to(x + r, y + r)
    cr.move_to(x + r, y - r); cr.line_to(x - r, y + r)
    cr.stroke()


def check(cr, x, y, r=22, color=GREEN):
    cr.set_line_width(9)
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.set_source_rgb(*color)
    cr.move_to(x - r, y); cr.line_to(x - r * 0.25, y + r * 0.75); cr.line_to(x + r, y - r * 0.8)
    cr.stroke()


def arrow(cr, x1, y1, x2, y2, color=WHITE, w=8):
    cr.set_line_width(w)
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.set_source_rgb(*color)
    cr.move_to(x1, y1); cr.line_to(x2, y2); cr.stroke()
    a = math.atan2(y2 - y1, x2 - x1)
    for d in (2.6, -2.6):
        cr.move_to(x2, y2)
        cr.line_to(x2 + math.cos(a + d) * 30, y2 + math.sin(a + d) * 30)
    cr.stroke()


def floorplan(cr, x, y, w, h, rooms):
    cr.set_line_width(6)
    cr.set_source_rgb(*LINE)
    rr(cr, x, y, w, h, 10)
    cr.stroke()
    for (rx, ry, rw, rh, name) in rooms:
        cr.rectangle(x + rx * w, y + ry * h, rw * w, rh * h)
        cr.stroke()
        text(cr, name, x + rx * w + 18, y + ry * h + 40, 24, MUTED, bold=False)


ROOMS = [(0, 0, 0.36, 0.5, "Bedroom"), (0.36, 0, 0.32, 0.5, "Hall"), (0.68, 0, 0.32, 0.5, "Office"),
         (0, 0.5, 0.5, 0.5, "Living room"), (0.5, 0.5, 0.5, 0.5, "Kitchen")]


# ---------------- scenes ----------------

def frame_base(cr, label, num=None):
    cr.set_source_rgb(*BG)
    cr.paint()
    # brand
    rr(cr, 60, 48, 44, 44, 10)
    cr.set_source_rgb(*ORANGE)
    cr.fill()
    text(cr, "P", 82, 82, 30, BG, align="center")
    text(cr, "PATFIXIT", 120, 81, 28, WHITE)
    if label:
        pill(cr, label, W / 2, 70, 30, BG, ORANGE)


def s_hook(cr):
    frame_base(cr, "SLOW WI-FI?")
    phone(cr, 640, 440, "Living room", "FAST", GREEN)
    phone(cr, 1280, 440, "Bedroom", "LOADING", RED, spinner=True)
    wifi_arcs(cr, 960, 470, 4, MUTED, alpha=0.5)


def s_turn(cr):
    frame_base(cr, "")
    text(cr, "Wi-Fi problem", 960, 300, 96, WHITE, align="center")
    text(cr, "or", 960, 400, 56, MUTED, align="center", bold=False)
    text(cr, "internet plan problem?", 960, 500, 96, ORANGE, align="center")
    for i in range(7):
        cx = 960 + (i - 3) * 130
        cr.arc(cx, 640, 46, 0, 2 * math.pi)
        cr.set_source_rgb(*PANEL); cr.fill_preserve()
        cr.set_line_width(4); cr.set_source_rgb(*ORANGE); cr.stroke()
        text(cr, str(i + 1), cx, 656, 44, WHITE, align="center")
    text(cr, "1 free test, then 7 fixes, cheapest first", 960, 760, 40, MUTED, align="center", bold=False)


def s_test(cr):
    frame_base(cr, "THE 1 TEST")
    floorplan(cr, 360, 150, 1200, 620, ROOMS)
    router(cr, 1180, 640, 0.8, ORANGE)
    wifi_arcs(cr, 1180, 560, 3, ORANGE, alpha=0.7)
    for (x, y, lab) in ((1330, 640, "Test 1: by router"), (520, 330, "Test 2: bad room")):
        rr(cr, x - 35, y - 60, 70, 120, 14)
        cr.set_source_rgb(*BLUE); cr.fill()
        pill(cr, lab, x + (0 if x > 900 else 40), y + 105, 28, BG, BLUE)
    text(cr, "speedtest.net   ·   fast.com", 960, 815, 34, MUTED, align="center", bold=False)


def s_bothslow(cr):
    frame_base(cr, "RESULT A")
    phone(cr, 470, 440, "By router", "SLOW", RED, s=0.85)
    phone(cr, 820, 440, "Bad room", "SLOW", RED, s=0.85)
    arrow(cr, 1010, 440, 1180, 440, WHITE)
    rr(cr, 1210, 330, 520, 220, 24)
    cr.set_source_rgb(*PANEL); cr.fill()
    text(cr, "Your line or plan", 1470, 420, 44, WHITE, align="center")
    text(cr, "Call your provider", 1470, 490, 40, ORANGE, align="center")


def s_farslow(cr):
    frame_base(cr, "RESULT B")
    phone(cr, 470, 440, "By router", "FAST", GREEN, s=0.85)
    phone(cr, 820, 440, "Bad room", "SLOW", RED, s=0.85)
    arrow(cr, 1010, 440, 1180, 440, WHITE)
    rr(cr, 1210, 330, 520, 220, 24)
    cr.set_source_rgb(*PANEL); cr.fill()
    text(cr, "Plan is fine", 1470, 420, 44, GREEN, align="center")
    text(cr, "Fix the Wi-Fi signal", 1470, 490, 40, WHITE, align="center")


def s_fix1(cr):
    frame_base(cr, "FIX 1  RESTART PROPERLY")
    box_device(cr, 600, 360, "Modem", 1.3)
    box_device(cr, 1320, 360, "Router", 1.3)
    for x in (600, 1320):
        cr.set_line_width(8); cr.set_source_rgb(*MUTED)
        cr.move_to(x, 420); cr.line_to(x, 520); cr.stroke()
        xmark(cr, x, 560, 22, RED)
    cr.arc(960, 400, 90, 0, 2 * math.pi)
    cr.set_line_width(10); cr.set_source_rgb(*ORANGE); cr.stroke()
    text(cr, "30s", 960, 422, 64, WHITE, align="center")
    pill(cr, "1  Plug in modem", 600, 680, 34, BG, GREEN)
    pill(cr, "2  Then router", 1320, 680, 34, BG, GREEN)


def s_fix2(cr):
    frame_base(cr, "FIX 2  MOVE THE ROUTER")
    floorplan(cr, 360, 150, 1200, 620, ROOMS)
    for i in range(5):
        cr.arc(960, 460, 90 + i * 95, 0, 2 * math.pi)
        cr.set_source_rgba(*ORANGE, 0.10)
        cr.fill()
    router(cr, 960, 470, 0.8, ORANGE)
    pill(cr, "High · central · in the open", 960, 600, 30, BG, ORANGE)
    for (x, y, lab) in ((520, 735, "floor"), (1060, 735, "cabinet"), (1380, 735, "behind TV")):
        xmark(cr, x - 70, y - 10, 16)
        text(cr, lab, x - 40, y, 30, RED)


def s_fix3(cr):
    frame_base(cr, "FIX 3  SIGNAL KILLERS")
    router(cr, 360, 480, 0.9, ORANGE)
    labels = ["Thick walls", "Mirrors", "Fish tanks", "Microwaves"]
    for i, lab in enumerate(labels):
        y = 270 + i * 140
        arrow(cr, 480, 480, 900, y, ORANGE, 6)
        rr(cr, 920, y - 50, 560, 100, 20)
        cr.set_source_rgb(*PANEL); cr.fill()
        xmark(cr, 975, y, 22)
        text(cr, lab, 1030, y + 16, 44, WHITE)


def s_fix4(cr):
    frame_base(cr, "FIX 4  PICK THE RIGHT BAND")
    for (cx, r, col, name, a, b) in ((620, 170, BLUE, "5 GHz", "Faster", "Shorter reach"),
                                      (1300, 290, GREEN, "2.4 GHz", "Slower", "Through walls")):
        cr.arc(cx, 450, r, 0, 2 * math.pi)
        cr.set_source_rgba(*col, 0.18); cr.fill_preserve()
        cr.set_line_width(5); cr.set_source_rgb(*col); cr.stroke()
        wifi_arcs(cr, cx, 470, 3, col, r0=22, step=24)
        text(cr, name, cx, 450 - r - 30, 54, col, align="center")
        text(cr, a + "  ·  " + b, cx, 800, 36, WHITE, align="center", bold=False)


def s_fix5(cr):
    frame_base(cr, "FIX 5  WHAT'S USING YOUR WI-FI")
    rr(cr, 560, 150, 800, 640, 30)
    cr.set_source_rgb(*PANEL); cr.fill()
    text(cr, "Connected devices", 610, 225, 40, WHITE)
    rows = [("Game console", "Downloading", RED), ("Cloud backup", "Uploading", RED),
            ("Camera", "Uploading video", RED), ("Phone", "Idle", GREEN), ("Laptop", "Idle", GREEN)]
    for i, (n, st, c) in enumerate(rows):
        y = 310 + i * 95
        cr.set_source_rgb(*LINE); cr.rectangle(610, y - 50, 700, 2); cr.fill()
        cr.arc(635, y - 10, 12, 0, 2 * math.pi); cr.set_source_rgb(*c); cr.fill()
        text(cr, n, 670, y, 36, WHITE)
        text(cr, st, 1290, y, 32, c, align="right", bold=False)


def s_fix6(cr):
    frame_base(cr, "FIX 6  UPDATE THE ROUTER")
    rr(cr, 560, 200, 800, 520, 30)
    cr.set_source_rgb(*PANEL); cr.fill()
    router(cr, 960, 360, 0.8, ORANGE)
    text(cr, "Firmware update available", 960, 500, 44, WHITE, align="center")
    rr(cr, 660, 560, 600, 34, 17); cr.set_source_rgb(*LINE); cr.fill()
    rr(cr, 660, 560, 420, 34, 17); cr.set_source_rgb(*GREEN); cr.fill()
    text(cr, "Free  ·  a few minutes", 960, 670, 34, MUTED, align="center", bold=False)


def s_fix7(cr):
    frame_base(cr, "FIX 7  MESH, LAST")
    rooms = ROOMS + []
    floorplan(cr, 260, 150, 1400, 620, rooms)
    for (x, y, col) in ((1450, 650, ORANGE), (960, 330, GREEN), (480, 330, GREEN)):
        cr.arc(x, y, 230, 0, 2 * math.pi)
        cr.set_source_rgba(*col, 0.12); cr.fill()
        wifi_arcs(cr, x, y + 30, 3, col, r0=20, step=22)
    pill(cr, "Main router", 1450, 735, 28, BG, ORANGE)
    pill(cr, "Mesh point", 960, 430, 28, BG, GREEN)
    pill(cr, "Mesh point", 480, 430, 28, BG, GREEN)
    text(cr, "Only after fixes 1 to 6", 960, 840, 40, ORANGE, align="center")


def s_recap(cr):
    frame_base(cr, "RECAP")
    items = ["Test: by router + bad room", "Restart properly", "Move the router", "Clear the way",
             "Switch bands", "Check devices", "Update", "Then buy"]
    for i, it in enumerate(items):
        col, row = i // 4, i % 4
        x, y = 360 + col * 640, 260 + row * 140
        rr(cr, x, y - 55, 560, 100, 20)
        cr.set_source_rgb(*PANEL); cr.fill()
        check(cr, x + 55, y - 5)
        text(cr, it, x + 100, y + 10, 38, WHITE, maxw=440)


def s_close(cr):
    frame_base(cr, "")
    rr(cr, 460, 220, 1000, 300, 30)
    cr.set_source_rgb(*PANEL); cr.fill()
    text(cr, "Which fix worked for you?", 960, 330, 60, WHITE, align="center")
    for i in range(7):
        cx = 960 + (i - 3) * 110
        cr.arc(cx, 430, 38, 0, 2 * math.pi)
        cr.set_source_rgb(*ORANGE); cr.fill()
        text(cr, str(i + 1), cx, 444, 38, BG, align="center")
    rr(cr, 760, 600, 400, 110, 55)
    cr.set_source_rgb(*RED); cr.fill()
    text(cr, "SUBSCRIBE", 960, 670, 46, WHITE, align="center")


SCENES = [s_hook, s_turn, s_test, s_bothslow, s_farslow, s_fix1, s_fix2, s_fix3, s_fix4,
          s_fix5, s_fix6, s_fix7, s_recap, s_close]


def caption(cr, s):
    if not s:
        return
    cr.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    size = 46
    cr.set_font_size(size)
    words, lines, cur = s.split(), [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if cr.text_extents(t)[4] > 1560:
            lines.append(cur); cur = wd
        else:
            cur = t
    lines.append(cur)
    lh = 62
    top = 1040 - len(lines) * lh - 30
    maxw = max(cr.text_extents(l)[4] for l in lines)
    rr(cr, 960 - maxw / 2 - 40, top - 10, maxw + 80, len(lines) * lh + 34, 22)
    cr.set_source_rgba(0, 0, 0, 0.78); cr.fill()
    for i, l in enumerate(lines):
        text(cr, l, 960, top + 48 + i * lh, size, WHITE, align="center")


def render(scene_idx, cap, out):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    cr = cairo.Context(surf)
    SCENES[scene_idx](cr)
    caption(cr, cap)
    surf.write_to_png(out)
