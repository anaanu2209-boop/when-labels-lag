"""Build the offline reader from README.md with Pandoc 3.8 or later. Not required to run the app."""
from hashlib import sha256
from html import escape
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]

CSS = """
*{box-sizing:border-box}html{scroll-padding-top:1.5rem}
body{margin:0;color:#183c39;background:#fafaf6;font:17px/1.62 system-ui,sans-serif}
.wrap{max-width:1210px;margin:auto;display:grid;grid-template-columns:248px minmax(0,1fr);gap:5%;padding:0 4%}
aside{position:sticky;top:0;align-self:start;padding:38px 0 20px;max-height:100vh;overflow:auto}
aside strong{display:block;font-size:18px;line-height:1.3;margin:8px 0 20px}
.label, .back{color:#126758;font-size:12px;letter-spacing:.1em;font-weight:700;text-transform:uppercase}
nav a{display:flex;gap:11px;text-decoration:none;padding:6px 0;font-size:14px;line-height:1.45}
nav span{font-variant-numeric:tabular-nums;color:#56736c}
a{color:#046858;text-underline-offset:3px}
a:hover{text-decoration-thickness:2px;color:#123633}a:focus-visible{outline:3px solid #af641e;outline-offset:2px}
main{padding:38px 0 80px;min-width:0;overflow-wrap:anywhere}
h1,h2{font-family:Georgia,serif;font-weight:400;line-height:1.12;letter-spacing:-.035em;text-wrap:balance}
h1{font-size:clamp(44px,5.2vw,76px);margin:12px 0 24px}
h1+p{font-size:1.18em;line-height:1.45}h2{font-size:clamp(32px,3vw,42px);margin:48px 0 20px;padding-top:30px;border-top:1px solid #bdcec6}
h3{font-size:21px;line-height:1.35;margin:32px 0 12px}
li{padding-left:4px;margin:8px 0}ul,ol{padding-left:1.4em}
code{font:0.89em/1.5 ui-monospace,Consolas,monospace;background:#e5eee9;border-radius:4px;padding:1px 4px}
pre{background:#113d39;color:#f3fff9;padding:18px;border-radius:10px;white-space:pre-wrap;overflow-wrap:anywhere}
pre code{background:transparent;padding:0;font-size:14px}
table{width:100%;table-layout:fixed;border-collapse:collapse;font-size:0.91em;background:#fff}
thead{background:#dbece4}th,td{padding:11px 14px;border:1px solid #c9dbd2;text-align:left;vertical-align:top}
th:first-child{width:34%}
img{width:100%;height:auto;display:block;border:1px solid #bccfc6;border-radius:10px}
figure{margin:22px 0}figcaption{margin-top:10px;font-size:14px;color:#4b665e}
.back{display:inline-block;margin-top:24px}
@media(max-width:860px){.wrap{display:flex;flex-direction:column}aside{position:static;max-height:none;overflow:visible;width:100%;padding:20px 0 0}
nav{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));column-gap:12px}
nav a{font-size:13px;gap:6px}aside strong{margin-bottom:10px}main{padding-top:24px}
th,td{padding:8px}body{font-size:16px}pre code{font-size:13px}pre{padding:14px}}
@media print{aside,.back{display:none}.wrap{display:block;padding:0}main{padding:0}body{font-size:10pt;background:white;color:#14211f}
h1{font-size:32pt}h2{font-size:20pt;margin-top:20px;padding-top:12px}h3{font-size:14pt}
h1,h2,h3{break-after:avoid}pre,tr,figure,img{break-inside:avoid}pre{background:white;border:1px solid #bbb;color:black}pre code{font-size:9pt}}
"""


def main():
    source = (ROOT/"README.md").read_bytes().replace(b"\r\n", b"\n")
    title = escape(source.decode("utf-8").splitlines()[0].removeprefix("# "))
    body = subprocess.run(["pandoc", "-f", "gfm", "-t", "html5", "--wrap=none", "--syntax-highlighting=none"],
                          input=source, stdout=subprocess.PIPE, check=True).stdout.decode("utf-8")
    headings = re.findall(r'<h2 id="([^"]+)">([^<]+)</h2>', body)
    if len(headings) != source.count(b"\n## "):
        raise ValueError("Review section anchors before rebuilding the manual")
    nav = "\n".join(f'<a href="#{slug}"><span>{i:02}</span>{label}</a>'
                    for i, (slug, label) in enumerate(headings, 1))
    page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="readme-sha256" content="{sha256(source).hexdigest()}">
<meta name="referrer" content="no-referrer">
<title>{title} · Reader’s guide</title><style>{CSS}</style></head>
<body id="top"><div class="wrap">
<aside><div class="label">Contents</div><strong>{title}</strong>
<nav aria-label="Contents">{nav}</nav></aside>
<main><div class="label">Manual setup &amp; research guide</div>
{body}<a class="back" href="#top">Back to contents ↑</a></main></div></body></html>
"""
    (ROOT/"START-HERE.html").write_bytes(page.encode("utf-8"))


if __name__ == "__main__":
    main()
