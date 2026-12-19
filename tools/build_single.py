"""index.html → taebaeksan-clinic.html (글꼴·그림까지 모두 넣은 한 파일).

- 페이지에 쓰인 글자만 담은 글꼴을 Google Fonts의 text= 기능으로 받아 base64로 넣는다.
- images/doctor.webp도 base64로 넣는다.
실행: python3 tools/build_single.py  (taebaeksan-clinic 폴더에서)
"""
import base64, re, sys, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "index.html"
OUT = ROOT / "taebaeksan-clinic.html"
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")  # woff2를 받기 위한 일반 브라우저 UA

FAMILIES = {
    "Noto Serif KR": "300;500;700",
    "IBM Plex Sans KR": "400;500;600",
}


def get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def page_chars(html: str) -> str:
    # 문서 전체의 글자(본문, JS 안 문구 포함) + 기본 ASCII
    chars = set(html) | set(chr(c) for c in range(32, 127))
    chars |= set("–—·‘’“”…○")
    return "".join(sorted(c for c in chars if c.isprintable() and ord(c) < 0x30000))


def embed_fonts(html: str) -> str:
    text = page_chars(html)
    faces = []
    for fam, weights in FAMILIES.items():
        q = urllib.parse.urlencode({"family": f"{fam}:wght@{weights}", "text": text, "display": "swap"})
        css = get(f"https://fonts.googleapis.com/css2?{q}").decode()
        # 가변 글꼴은 굵기마다 같은 파일을 가리킴 → 파일 하나에 굵기 범위로 합침
        by_url = {}
        for block in re.findall(r"@font-face\s*{[^}]+}", css):
            url = re.search(r"url\((https://[^)]+)\)", block).group(1)
            w = int(re.search(r"font-weight:\s*(\d+)", block).group(1))
            by_url.setdefault(url, [block, []])[1].append(w)
        for url, (block, ws) in by_url.items():
            if len(ws) > 1:
                block = re.sub(r"font-weight:\s*\d+", f"font-weight: {min(ws)} {max(ws)}", block)
            fmt = re.search(r"format\('([^']+)'\)", block)
            data = base64.b64encode(get(url)).decode()
            mime = "font/woff2" if (fmt and fmt.group(1) == "woff2") else "font/ttf"
            block = re.sub(r"url\(https://[^)]+\)", f"url(data:{mime};base64,{data})", block)
            faces.append(block)
            print(f"  {fam}: {len(data) * 3 // 4 // 1024} KB", file=sys.stderr)
    style = "<style>\n/* 글꼴: 페이지에 쓰인 글자만 담음 (SIL Open Font License) */\n" + "\n".join(faces) + "\n</style>"
    html = re.sub(r'\s*<link rel="preconnect"[^>]*>', "", html)
    html, n = re.subn(r'<link href="https://fonts\.googleapis\.com/css2[^"]*" rel="stylesheet">', style, html)
    assert n == 1, "Google Fonts link를 찾지 못함"
    return html


def embed_images(html: str) -> str:
    def repl(m):
        p = ROOT / m.group(1)
        mime = {"webp": "image/webp", "png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg"}[p.suffix[1:].lower()]
        return f'src="data:{mime};base64,{base64.b64encode(p.read_bytes()).decode()}"'
    return re.sub(r'src="(images/[^"]+)"', repl, html)


if __name__ == "__main__":
    html = SRC.read_text(encoding="utf-8")
    html = embed_images(embed_fonts(html))
    OUT.write_text(html, encoding="utf-8")
    print(f"{OUT.name}: {OUT.stat().st_size // 1024} KB", file=sys.stderr)
