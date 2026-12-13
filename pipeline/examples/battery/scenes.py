import math
import cairocffi as cairo
from draw import (W, H, BG, PANEL, LINE, WHITE, MUTED, ORANGE, GREEN, RED, BLUE,
                  rr, text, pill, wifi_arcs, phone, xmark, check, arrow, frame_base, caption)

YELLOW = (1.0, 0.80, 0.25)


def battery(cr, x, y, w, h, level, color):
    cr.set_line_width(8)
    cr.set_source_rgb(*WHITE)
    rr(cr, x, y, w, h, 16)
    cr.stroke()
    rr(cr, x + w, y + h * 0.32, 18, h * 0.36, 6)
    cr.set_source_rgb(*WHITE)
    cr.fill()
    pad = 14
    rr(cr, x + pad, y + pad, max(10, (w - 2 * pad) * level), h - 2 * pad, 8)
    cr.set_source_rgb(*color)
    cr.fill()


def bar_row(cr, x, y, label, frac, color, w=760):
    text(cr, label, x, y, 36, WHITE)
    rr(cr, x + 330, y - 30, w - 330, 34, 17)
    cr.set_source_rgb(*LINE); cr.fill()
    rr(cr, x + 330, y - 30, (w - 330) * frac, 34, 17)
    cr.set_source_rgb(*color); cr.fill()


def toggle(cr, x, y, on):
    rr(cr, x, y - 28, 96, 56, 28)
    cr.set_source_rgb(*(GREEN if on else LINE)); cr.fill()
    cr.arc(x + (68 if on else 28), y, 22, 0, 2 * math.pi)
    cr.set_source_rgb(*WHITE); cr.fill()


def settings_panel(cr, title, rows, x=560, y=170, w=800):
    rr(cr, x, y, w, 120 + len(rows) * 100, 30)
    cr.set_source_rgb(*PANEL); cr.fill()
    text(cr, title, x + 50, y + 75, 42, WHITE)
    for i, (label, on) in enumerate(rows):
        yy = y + 170 + i * 100
        cr.set_source_rgb(*LINE); cr.rectangle(x + 50, yy - 55, w - 100, 2); cr.fill()
        text(cr, label, x + 50, yy, 36, WHITE, maxw=w - 260)
        toggle(cr, x + w - 150, yy - 12, on)


def s_hook(cr):
    frame_base(cr, "BEFORE YOU BUY A NEW PHONE")
    battery(cr, 560, 330, 620, 260, 0.12, RED)
    text(cr, "12%", 870, 500, 110, WHITE, align="center")
    text(cr, "by lunch?", 960, 720, 60, MUTED, align="center", bold=False)


def s_turn(cr):
    frame_base(cr, "")
    text(cr, "What is really", 960, 300, 92, WHITE, align="center")
    text(cr, "draining your battery?", 960, 410, 92, ORANGE, align="center")
    for i in range(7):
        cx = 960 + (i - 3) * 130
        cr.arc(cx, 590, 46, 0, 2 * math.pi)
        cr.set_source_rgb(*PANEL); cr.fill_preserve()
        cr.set_line_width(4); cr.set_source_rgb(*ORANGE); cr.stroke()
        text(cr, str(i + 1), cx, 606, 44, WHITE, align="center")
    text(cr, "1 screen, then 7 free fixes", 960, 730, 40, MUTED, align="center", bold=False)


def s_screen(cr):
    frame_base(cr, "SETTINGS  >  BATTERY")
    rr(cr, 520, 160, 880, 640, 30)
    cr.set_source_rgb(*PANEL); cr.fill()
    text(cr, "Battery use by app", 580, 240, 42, WHITE)
    rows = [("Video app", 0.85, RED), ("Social app", 0.6, ORANGE), ("Game", 0.45, ORANGE),
            ("Maps", 0.25, YELLOW), ("Messages", 0.1, GREEN)]
    for i, (n, f, c) in enumerate(rows):
        bar_row(cr, 580, 340 + i * 95, n, f, c)
    pill(cr, "Barely opened it? Suspect #1", 960, 860, 30, BG, ORANGE)


def s_display(cr):
    frame_base(cr, "FIX 1  THE DISPLAY")
    cx, cy = 700, 470
    for i in range(12):
        a = i * math.pi / 6
        cr.set_line_width(10); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_source_rgb(*YELLOW)
        cr.move_to(cx + math.cos(a) * 120, cy + math.sin(a) * 120)
        cr.line_to(cx + math.cos(a) * 170, cy + math.sin(a) * 170); cr.stroke()
    cr.arc(cx, cy, 90, 0, 2 * math.pi); cr.set_source_rgb(*YELLOW); cr.fill()
    rr(cr, 1020, 300, 520, 120, 24); cr.set_source_rgb(*PANEL); cr.fill()
    text(cr, "Auto brightness", 1060, 375, 38, WHITE); toggle(cr, 1400, 360, True)
    rr(cr, 1020, 470, 520, 120, 24); cr.set_source_rgb(*PANEL); cr.fill()
    text(cr, "Auto-lock: 30 sec", 1060, 545, 38, WHITE); check(cr, 1470, 530)


def s_background(cr):
    frame_base(cr, "FIX 2  BACKGROUND ACTIVITY")
    settings_panel(cr, "Background refresh", [("Video app", False), ("Social app", False),
                                              ("Game", False), ("Messages", True)])


def s_location(cr):
    frame_base(cr, "FIX 3  LOCATION")
    cx, cy = 560, 470
    cr.arc(cx, cy - 40, 110, math.pi, 0)
    cr.line_to(cx, cy + 170); cr.close_path()
    cr.set_source_rgb(*RED); cr.fill()
    cr.arc(cx, cy - 40, 45, 0, 2 * math.pi); cr.set_source_rgb(*BG); cr.fill()
    rr(cr, 820, 300, 760, 110, 24); cr.set_source_rgb(*PANEL); cr.fill()
    xmark(cr, 880, 355, 22); text(cr, "Always", 930, 370, 42, RED)
    arrow(cr, 1200, 460, 1200, 520, WHITE)
    rr(cr, 820, 560, 760, 110, 24); cr.set_source_rgb(*PANEL); cr.fill()
    check(cr, 880, 615); text(cr, "While using the app", 930, 630, 42, GREEN)


def s_signal(cr):
    frame_base(cr, "FIX 4  WEAK SIGNAL")
    for i in range(4):
        h = 70 + i * 60
        rr(cr, 420 + i * 90, 640 - h, 60, h, 10)
        cr.set_source_rgb(*(RED if i == 0 else LINE)); cr.fill()
    text(cr, "Bad signal = phone works harder", 560, 760, 38, MUTED, align="center", bold=False)
    arrow(cr, 860, 480, 1060, 480, WHITE)
    wifi_arcs(cr, 1330, 560, 4, GREEN, r0=40, step=45, spread=0.8)
    pill(cr, "Use Wi-Fi where coverage is poor", 1330, 700, 30, BG, GREEN)


def s_notify(cr):
    frame_base(cr, "FIX 5  NOTIFICATIONS")
    for i, (n, keep) in enumerate([("Shopping app", False), ("Game rewards", False),
                                    ("Coupon app", False), ("Messages", True)]):
        y = 230 + i * 140
        rr(cr, 560, y, 800, 110, 26); cr.set_source_rgb(*PANEL); cr.fill()
        rr(cr, 590, y + 25, 60, 60, 14); cr.set_source_rgb(*(GREEN if keep else ORANGE)); cr.fill()
        text(cr, n, 680, y + 70, 38, WHITE)
        (check(cr, 1300, y + 55) if keep else xmark(cr, 1300, y + 55, 24))


def s_updates(cr):
    frame_base(cr, "FIX 6  UPDATES")
    rr(cr, 560, 220, 800, 520, 30); cr.set_source_rgb(*PANEL); cr.fill()
    cr.arc(960, 400, 90, 0, 2 * math.pi); cr.set_line_width(14); cr.set_source_rgb(*BLUE); cr.stroke()
    arrow(cr, 960, 340, 960, 450, BLUE, 12)
    text(cr, "Software update available", 960, 560, 44, WHITE, align="center")
    rr(cr, 660, 610, 600, 34, 17); cr.set_source_rgb(*LINE); cr.fill()
    rr(cr, 660, 610, 380, 34, 17); cr.set_source_rgb(*GREEN); cr.fill()
    text(cr, "System + apps  ·  often include battery fixes", 960, 820, 34, MUTED, align="center", bold=False)


def s_heat(cr):
    frame_base(cr, "FIX 7  HEAT")
    cx = 600
    rr(cr, cx - 40, 200, 80, 400, 40); cr.set_source_rgb(*PANEL); cr.fill()
    cr.arc(cx, 640, 80, 0, 2 * math.pi); cr.set_source_rgb(*RED); cr.fill()
    rr(cr, cx - 22, 280, 44, 380, 22); cr.set_source_rgb(*RED); cr.fill()
    for i, lab in enumerate(["Hot car", "Thick case while fast charging"]):
        y = 360 + i * 200
        rr(cr, 860, y - 70, 760, 120, 26); cr.set_source_rgb(*PANEL); cr.fill()
        xmark(cr, 920, y - 10, 24); text(cr, lab, 980, y + 5, 40, WHITE, maxw=620)


def s_health(cr):
    frame_base(cr, "LAST  BATTERY HEALTH")
    battery(cr, 400, 330, 520, 220, 0.62, YELLOW)
    text(cr, "Health", 660, 640, 48, MUTED, align="center", bold=False)
    rr(cr, 1080, 300, 520, 140, 26); cr.set_source_rgb(*PANEL); cr.fill()
    text(cr, "New battery", 1340, 360, 40, WHITE, align="center")
    text(cr, "$", 1340, 415, 44, GREEN, align="center")
    rr(cr, 1080, 480, 520, 140, 26); cr.set_source_rgb(*PANEL); cr.fill()
    text(cr, "New phone", 1340, 540, 40, WHITE, align="center")
    text(cr, "$$$$", 1340, 595, 44, RED, align="center")


def s_recap(cr):
    frame_base(cr, "RECAP")
    items = ["Check the battery screen", "Display", "Background", "Location",
             "Signal", "Notifications", "Updates + heat", "Then think about buying"]
    for i, it in enumerate(items):
        col, row = i // 4, i % 4
        x, y = 360 + col * 640, 260 + row * 140
        rr(cr, x, y - 55, 560, 100, 20); cr.set_source_rgb(*PANEL); cr.fill()
        check(cr, x + 55, y - 5)
        text(cr, it, x + 100, y + 10, 38, WHITE, maxw=440)


def s_close(cr):
    frame_base(cr, "")
    rr(cr, 460, 220, 1000, 300, 30); cr.set_source_rgb(*PANEL); cr.fill()
    text(cr, "Which app was at the top", 960, 330, 56, WHITE, align="center")
    text(cr, "of your battery list?", 960, 420, 56, ORANGE, align="center")
    rr(cr, 760, 600, 400, 110, 55); cr.set_source_rgb(*RED); cr.fill()
    text(cr, "SUBSCRIBE", 960, 670, 46, WHITE, align="center")


SCENES = [s_hook, s_turn, s_screen, s_display, s_background, s_location, s_signal,
          s_notify, s_updates, s_heat, s_health, s_recap, s_close]


def render(scene_idx, cap, out):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    cr = cairo.Context(surf)
    SCENES[scene_idx](cr)
    caption(cr, cap)
    surf.write_to_png(out)
