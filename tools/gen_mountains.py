"""겹겹이 이어진 수묵 산 + 구름 띠 SVG 생성기.
출력: <g> 조각(히어로 인라인용). 사용: python3 gen_mountains.py > out.svgfrag
"""
import random, math, sys

W, H = 1600, 900
random.seed(17)

def ridge(base, peaks, amp, rough, seed):
    rnd = random.Random(seed)
    # 산봉우리: 위치·높이·폭이 다른 삼각형 꼴 봉우리를 겹침
    ps = []
    for _ in range(peaks):
        cx = rnd.uniform(-100, W + 100)
        h = rnd.uniform(.45, 1) * amp
        w = rnd.uniform(160, 380)
        ps.append((cx, h, w))
    pts = []
    step = 4
    n = 0.0
    for x in range(-40, W + 41, step):
        y = 0
        for cx, h, w in ps:
            d = abs(x - cx) / w
            if d < 1:
                y = max(y, h * (.6 * (1 - d) ** 1.25 + .4 * (1 - d * d * (3 - 2 * d))))
        # 잔물결(나무 끝 들쭉날쭉) — 랜덤 워크
        n += rnd.uniform(-rough, rough)
        n *= .82
        pts.append((x, base - y + n + rnd.uniform(-rough * .6, rough * .6)))
    return pts

def path(pts, bottom):
    d = f"M{pts[0][0]} {bottom} " + " ".join(f"L{x:.0f} {y:.1f}" for x, y in pts) + f" L{pts[-1][0]} {bottom} Z"
    return d

# 뒤 → 앞. (기준선, 봉우리 수, 높이, 거칠기, 색, 진하기)
layers = [
    (330, 9, 150, 2.2, "#8d9aa4", .45),
    (420, 8, 170, 2.6, "#6f7d88", .55),
    (510, 7, 190, 3.0, "#566470", .68),
    (610, 6, 220, 3.4, "#3f4c57", .80),
    (730, 5, 250, 3.8, "#283642", .94),
]

out = []
out.append('<defs>')
out.append('''<filter id="foliage" filterUnits="userSpaceOnUse" x="-100" y="-100" width="1800" height="1100">
  <feTurbulence type="fractalNoise" baseFrequency=".09" numOctaves="3" seed="4" result="t"/>
  <feDisplacementMap in="SourceGraphic" in2="t" scale="13" result="d"/>
  <feTurbulence type="fractalNoise" baseFrequency=".035" numOctaves="4" seed="21" result="m"/>
  <feColorMatrix in="m" type="matrix" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .9 .32" result="mm"/>
  <feComposite in="d" in2="mm" operator="arithmetic" k1="1" k2="0" k3="0" k4="0"/>
</filter>
<filter id="cloud" filterUnits="userSpaceOnUse" x="-200" y="-200" width="2000" height="1300">
  <feTurbulence type="fractalNoise" baseFrequency=".012 .03" numOctaves="4" seed="9" result="t"/>
  <feDisplacementMap in="SourceGraphic" in2="t" scale="70"/>
  <feGaussianBlur stdDeviation="16"/>
</filter>''')
for i, (base, pk, amp, rough, col, op) in enumerate(layers):
    top = base - amp
    out.append(f'<linearGradient id="mg{i}" gradientUnits="userSpaceOnUse" x1="0" y1="{top}" x2="0" y2="{base + 120}">'
               f'<stop offset="0" stop-color="{col}" stop-opacity="{op}"/>'
               f'<stop offset=".55" stop-color="{col}" stop-opacity="{op * .7:.2f}"/>'
               f'<stop offset="1" stop-color="{col}" stop-opacity="0"/></linearGradient>')
out.append('</defs>')

# 하늘의 옅은 구름
crnd = random.Random(3)
def clouds(y, count, rx, ry, op, cls=""):
    s = [f'<g filter="url(#cloud)" fill="#ffffff" opacity="{op}"{cls}>']
    for _ in range(count):
        s.append(f'<ellipse cx="{crnd.uniform(-100, W + 100):.0f}" cy="{y + crnd.uniform(-ry, ry):.0f}" '
                 f'rx="{crnd.uniform(rx * .6, rx * 1.3):.0f}" ry="{crnd.uniform(ry * .6, ry * 1.2):.0f}"/>')
    s.append('</g>')
    return "".join(s)

out.append('<rect width="1600" height="900" fill="#eef0ef"/>')
out.append(clouds(120, 10, 220, 50, .9))
for i, (base, pk, amp, rough, col, op) in enumerate(layers):
    pts = ridge(base, pk, amp, rough, 100 + i)
    out.append(f'<g class="wash wash-{min(i + 1, 4)}"><path filter="url(#foliage)" d="{path(pts, base + 200)}" fill="url(#mg{i})"/></g>')
    # 산 허리를 감싸는 구름
    out.append(clouds(base + 30, 14, 200, 34, .92))
# 맨 앞 하단 구름
out.append(clouds(880, 12, 240, 50, .95))
print("\n".join(out))
