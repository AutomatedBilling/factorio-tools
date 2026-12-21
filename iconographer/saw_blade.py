"""The saw-blade icon, moved here from forest-crawler.

A circular blade is flat geometry, so it is drawn in 2D rather than with the
isometric mesh renderer. Same output rules: 64x64, real alpha, no outline.
"""

from __future__ import annotations

import math

from PIL import Image

from engine import SIZE, save_icon

SS = 8
N = SIZE * SS
TEETH = 32
MARGIN = 3.2
TOOTH = 2.25
HOLE = 5.2
VENTS = 3
VENT_ARC = math.radians(74)
VENT_INNER = 0.46
VENT_OUTER = 0.575


def _wrap(angle):
    return (angle + math.pi) % math.tau - math.pi


def _smooth(edge0, edge1, value):
    if edge0 == edge1:
        return 0.0
    t = min(1.0, max(0.0, (value - edge0) / (edge1 - edge0)))
    return t * t * (3.0 - 2.0 * t)


def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _rim(angle, body, tooth):
    pitch = math.tau / TEETH
    local = (angle + math.pi / 2 + pitch / 2) % pitch
    width = pitch * 0.62
    shoulder = pitch * 0.16
    if local < shoulder:
        return body + tooth * (local / shoulder)
    if local < width - shoulder:
        return body + tooth
    if local < width:
        return body + tooth * ((width - local) / shoulder)
    return body


def _vent(radius, angle, body):
    inner = body * VENT_INNER
    outer = body * VENT_OUTER
    mid = (inner + outer) / 2.0
    thick = (outer - inner) / 2.0
    half = VENT_ARC / 2.0
    for index in range(VENTS):
        center = -math.pi / 2 + 0.55 + index * math.tau / VENTS
        delta = min(half, max(-half, _wrap(angle - center)))
        along = center + delta
        dx = radius * math.cos(angle) - mid * math.cos(along)
        dy = radius * math.sin(angle) - mid * math.sin(along)
        if dx * dx + dy * dy <= thick * thick:
            return True
    return False


def _shade(radius, angle, rim, hole):
    light_x, light_y = -0.55, -0.75
    grad = (math.cos(angle) * light_x + math.sin(angle) * light_y) * min(1.0, radius / max(rim * 0.9, 1.0))
    shadow = (48.0, 52.0, 50.0)
    steel = (150.0, 154.0, 146.0)
    lit = (220.0, 222.0, 210.0)
    # The bottom used to fall all the way to the shadow color. Keep it steel,
    # and lay a narrow reflection across the upper half the way the glass does.
    across = 0.72 + 0.28 * max(-1.0, min(1.0, grad / 0.85))
    color = _mix(steel, lit, _smooth(0.15, 0.85, across))
    band = math.exp(-((grad - 0.18) ** 2) / 0.0035)
    color = _mix(color, (255.0, 255.0, 255.0), min(1.0, band))
    rim_band = _smooth(0.90, 1.0, radius / max(rim, 1.0))
    color = _mix(color, lit if grad > 0.02 else steel, rim_band * 0.45)
    plate_edge = rim - TOOTH * SS
    groove = math.exp(-((radius - plate_edge) ** 2) / (1.15 * SS) ** 2)
    color = _mix(color, (36.0, 38.0, 36.0), groove * 0.65)
    bore = 1.0 - _smooth(hole, hole + 2.6 * SS, radius)
    if bore > 0.0:
        color = _mix(color, (24.0, 26.0, 24.0), bore * (0.45 + max(0.0, grad)))
        color = _mix(color, (206.0, 210.0, 198.0), bore * max(0.0, -grad) * 0.85)
    return tuple(int(min(255, max(0, channel))) for channel in color)


def render():
    body = (N / 2) - (MARGIN + TOOTH) * SS
    tooth = TOOTH * SS
    hole = HOLE * SS
    center = (N - 1) / 2.0
    big = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    pixels = big.load()
    for y in range(N):
        dy = y - center
        for x in range(N):
            dx = x - center
            radius = math.hypot(dx, dy)
            angle = math.atan2(dy, dx)
            rim = _rim(angle, body, tooth)
            if radius > rim or radius < hole or _vent(radius, angle, body):
                continue
            pixels[x, y] = (*_shade(radius, angle, rim, hole), 255)
    icon = big.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
    cleared = icon.load()
    for y in range(SIZE):
        for x in range(SIZE):
            if x < 1 or y < 1 or x >= SIZE - 1 or y >= SIZE - 1:
                red, green, blue, _alpha = cleared[x, y]
                cleared[x, y] = (red, green, blue, 0)
    return icon


def main():
    path = save_icon(render(), "saw-blade.png")
    print(f"wrote {path}")


if __name__ == "__main__":
    main()
