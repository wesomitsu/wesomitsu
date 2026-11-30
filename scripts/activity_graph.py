"""Draw the last 31 days of public contributions as an SVG (no dependencies)."""
import re, sys, urllib.request
from datetime import date

user, out = sys.argv[1:3]
req = urllib.request.Request(f"https://github.com/users/{user}/contributions",
                             headers={"User-Agent": "activity-graph", "Accept-Language": "en"})
html = urllib.request.urlopen(req, timeout=30).read().decode()
days = {}
for tag in re.findall(r"<td[^>]*data-date=[^>]*>", html):
    days[re.search(r'\bid="([^"]+)"', tag)[1]] = re.search(r'data-date="([^"]+)"', tag)[1]
counts = {}
for ref, text in re.findall(r'<tool-tip[^>]*\bfor="([^"]+)"[^>]*>([^<]*)', html):
    if ref in days:
        m = re.match(r"\s*([\d,]+) contribution", text)
        counts[days[ref]] = int(m[1].replace(",", "")) if m else 0
data = sorted((d, n) for d, n in counts.items() if d <= date.today().isoformat())[-31:]
if len(data) < 31:
    sys.exit("Could not read contributions; GitHub's markup may have changed")

W, H, L, R, T, B = 1000, 360, 60, 30, 70, 50
step = max(1, -(-max(n for _, n in data) // 5))
top = step * 5
pts = [(L + i * (W - L - R) / 30, H - B - n / top * (H - T - B)) for i, (_, n) in enumerate(data)]
line = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Segoe UI,Ubuntu,sans-serif">',
     f'<title>{user} contribution graph</title><rect width="{W}" height="{H}" rx="8" fill="#1a1b27"/>',
     f'<text x="{W/2}" y="38" fill="#70a5fd" font-size="20" font-weight="600" text-anchor="middle">{user}\'s Contribution Graph</text>']
for k in range(6):
    y = H - B - k / 5 * (H - T - B)
    s.append(f'<path d="M{L} {y:.1f}H{W-R}" stroke="#38bdae" stroke-opacity=".18"/>'
             f'<text x="{L-10}" y="{y+4:.1f}" fill="#38bdae" font-size="12" text-anchor="end">{k*step}</text>')
s.append(f'<polygon points="{L},{H-B} {line} {W-R},{H-B}" fill="#bf91f3" fill-opacity=".2"/>'
         f'<polyline points="{line}" fill="none" stroke="#bf91f3" stroke-width="3" stroke-linejoin="round"/>')
for (x, y), (d, n) in zip(pts, data):
    s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="#38bdae"><title>{d}: {n}</title></circle>'
             f'<text x="{x:.1f}" y="{H-B+20}" fill="#38bdae" font-size="12" text-anchor="middle">{int(d[-2:])}</text>')
s.append(f'<text x="{W/2}" y="{H-8}" fill="#70a5fd" font-size="13" text-anchor="middle">Days</text></svg>')
open(out, "w").write("".join(s))
