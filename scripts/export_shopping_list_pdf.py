#!/usr/bin/env python3
"""
Convert an architectural shopping list & renovation works Markdown file into a
print-ready A4 PDF with clickable retailer links, optional hero render thumbnails,
and clean pagination.

Works cross-platform using headless Microsoft Edge, Google Chrome, or Chromium
(no third-party Python packages required).

Usage:
  python scripts/export_shopping_list_pdf.py --input templates/shopping_list.template.md --output shopping_list.pdf
  python scripts/export_shopping_list_pdf.py --input shopping_list.md --output shopping_list.pdf --images renders/vue1.png renders/vue2.png renders/vue3.png
"""

import argparse
import html
import os
import pathlib
import re
import shutil
import subprocess
import sys

ROOT_DIR = pathlib.Path(__file__).resolve().parent.parent

BROWSER_CANDIDATES = [
    # Windows
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    # macOS
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    # Linux / PATH
    "google-chrome",
    "chromium",
    "chromium-browser",
    "microsoft-edge",
    "msedge",
]


def find_headless_browser():
    for cand in BROWSER_CANDIDATES:
        if os.path.isabs(cand) and os.path.exists(cand):
            return cand
        resolved = shutil.which(cand)
        if resolved:
            return resolved
    return None


def md_inline(text: str) -> str:
    """Convert markdown inline formatting (links, bold, italic, code) to clean HTML."""
    s = html.escape(text.strip())
    s = re.sub(
        r"\[([^\]]+)\]\((https?://[^)]+)\)",
        r'<a href="\2" target="_blank">\1</a>',
        s,
    )
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", s)
    return s


def extract_title_and_subtitle(md_text: str):
    title = "Interior Design Shopping List & Scope of Works"
    subtitle = ""
    for line in md_text.splitlines():
        st = line.strip()
        if st.startswith("# "):
            title = st[2:].strip()
            break
    for line in md_text.splitlines():
        st = line.strip()
        if st.startswith("> ") and ("Project" in st or "Projet" in st):
            cleaned = re.sub(r"\*\*[^*]+\*\*\s*", "", st[2:]).strip()
            subtitle = cleaned
            break
    return title, subtitle


def extract_total_amount(md_text: str):
    m = re.search(r"TOTAL[^|]*\|\s*\*\*([^*]+)\*\*", md_text, re.I)
    return m.group(1).strip() if m else ""


def parse_markdown_to_html(md_text: str, break_keywords=()) -> str:
    lines = md_text.splitlines()
    out = []
    i = 0
    in_list = False
    in_quote = False

    def close_blocks():
        nonlocal in_list, in_quote
        if in_list:
            out.append("</ul>")
            in_list = False
        if in_quote:
            out.append("</div>")
            in_quote = False

    while i < len(lines):
        stripped = lines[i].strip()

        if not stripped:
            close_blocks()
            i += 1
            continue

        if stripped == "---":
            close_blocks()
            out.append('<hr class="sep"/>')
            i += 1
            continue

        if stripped.startswith("# "):
            close_blocks()
            i += 1
            continue

        if stripped.startswith("## "):
            close_blocks()
            heading_raw = stripped[3:]
            title = md_inline(heading_raw)
            do_break = any(k.lower() in heading_raw.lower() for k in break_keywords)
            cls = ' class="page-break"' if do_break else ""
            out.append(f"<h2{cls}>{title}</h2>")
            i += 1
            continue

        if stripped.startswith("### "):
            close_blocks()
            out.append(f"<h3>{md_inline(stripped[4:])}</h3>")
            i += 1
            continue

        if stripped.startswith("> "):
            if in_list:
                out.append("</ul>")
                in_list = False
            if not in_quote:
                out.append('<div class="meta-box">')
                in_quote = True
            out.append(f"<p>{md_inline(stripped[2:].rstrip())}</p>")
            i += 1
            continue

        if stripped.startswith("- "):
            if in_quote:
                out.append("</div>")
                in_quote = False
            if not in_list:
                out.append("<ul>")
                in_list = True
            out.append(f"<li>{md_inline(stripped[2:])}</li>")
            i += 1
            continue

        if stripped.startswith("|") and i + 1 < len(lines) and lines[i + 1].strip().startswith("|") and "---" in lines[i + 1]:
            close_blocks()
            headers = [c.strip() for c in stripped.strip("|").split("|")]
            align_raw = [c.strip() for c in lines[i + 1].strip().strip("|").split("|")]
            aligns = []
            for a in align_raw:
                if a.startswith(":") and a.endswith(":"):
                    aligns.append("center")
                elif a.endswith(":"):
                    aligns.append("right")
                else:
                    aligns.append("left")
            i += 2
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1

            is_budget = (len(headers) == 2)
            tbl_cls = "budget-table" if is_budget else ("shopping-table" if len(headers) >= 7 else "std-table")
            out.append(f'<table class="{tbl_cls}"><thead><tr>')
            for idx, h in enumerate(headers):
                al = aligns[idx] if idx < len(aligns) else "left"
                out.append(f'<th style="text-align:{al}">{md_inline(h)}</th>')
            out.append("</tr></thead><tbody>")
            for r in rows:
                is_total = any("TOTAL" in c.upper() for c in r)
                tr_cls = ' class="total-row"' if is_total else ""
                out.append(f"<tr{tr_cls}>")
                for idx, c in enumerate(r):
                    al = aligns[idx] if idx < len(aligns) else "left"
                    nowrap = ' class="num"' if al in ("right", "center") and len(c) <= 18 else ""
                    out.append(f'<td style="text-align:{al}"{nowrap}>{md_inline(c)}</td>')
                out.append("</tr>")
            out.append("</tbody></table>")
            continue

        close_blocks()
        out.append(f"<p>{md_inline(stripped)}</p>")
        i += 1

    close_blocks()
    return "\n".join(out)


def build_html(md_text: str, title: str, subtitle: str, badge_label: str, total_amt: str,
               image_paths, break_keywords, source_name: str) -> str:
    body_html = parse_markdown_to_html(md_text, break_keywords=break_keywords)

    gallery_html = ""
    valid_imgs = [pathlib.Path(p) for p in image_paths if pathlib.Path(p).exists()]
    if valid_imgs:
        imgs = "\n".join(
            f'<div class="thumb"><img src="{p.resolve().as_uri()}" alt="{html.escape(p.stem)}"/></div>'
            for p in valid_imgs[:4]
        )
        gallery_html = f'<div class="render-strip">{imgs}</div>'

    badge_html = ""
    if total_amt:
        badge_html = (
            f'<div class="badge">'
            f'<span class="lbl">{html.escape(badge_label)}</span>'
            f'<span class="amt">{html.escape(total_amt)}</span>'
            f"</div>"
        )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>{html.escape(title)}</title>
<style>
  @page {{
    size: A4 portrait;
    margin: 13mm 12mm 14mm 12mm;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    font-family: "Segoe UI", -apple-system, BlinkMacSystemFont, "Helvetica Neue", Arial, sans-serif;
    color: #242622;
    font-size: 9.1pt;
    line-height: 1.42;
    margin: 0;
    padding: 0;
    background: #FFFFFF;
  }}
  .header-banner {{
    background: linear-gradient(135deg, #39422A 0%, #525E3F 100%);
    color: #F7F4EC;
    padding: 14px 18px;
    border-radius: 7px;
    margin-bottom: 11px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 3px solid #C4A04A;
  }}
  .header-banner .title {{
    font-size: 16pt;
    font-weight: 700;
    letter-spacing: 0.2px;
    margin: 0 0 3px 0;
  }}
  .header-banner .subtitle {{
    font-size: 8.5pt;
    color: #E2E5D8;
    margin: 0;
  }}
  .header-banner .badge {{
    background: rgba(255,255,255,0.12);
    border: 1px solid rgba(196,160,74,0.75);
    border-radius: 6px;
    padding: 6px 12px;
    text-align: right;
    white-space: nowrap;
  }}
  .header-banner .badge .lbl {{
    font-size: 7.1pt;
    text-transform: uppercase;
    letter-spacing: 0.8px;
    color: #E4D4A7;
    display: block;
  }}
  .header-banner .badge .amt {{
    font-size: 13pt;
    font-weight: 700;
    color: #FFFFFF;
  }}
  .render-strip {{
    display: flex;
    gap: 8px;
    margin-bottom: 11px;
  }}
  .render-strip .thumb {{
    flex: 1;
    border-radius: 5px;
    overflow: hidden;
    border: 1px solid #DDD8CC;
    height: 112px;
  }}
  .render-strip .thumb img {{
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
  }}
  .meta-box {{
    background: #F6F4EE;
    border-left: 3.5px solid #7F876C;
    padding: 7px 12px;
    border-radius: 0 5px 5px 0;
    margin-bottom: 12px;
    font-size: 8.4pt;
    color: #3C4037;
  }}
  .meta-box p {{ margin: 2px 0; }}
  h2 {{
    font-size: 11.4pt;
    font-weight: 700;
    color: #39422A;
    border-bottom: 1.5px solid #D5D0C3;
    padding-bottom: 3px;
    margin: 14px 0 8px 0;
    page-break-after: avoid;
  }}
  h2.page-break {{
    page-break-before: always;
    margin-top: 0;
  }}
  h3 {{
    font-size: 9.6pt;
    font-weight: 700;
    color: #4D573B;
    margin: 10px 0 5px 0;
    page-break-after: avoid;
  }}
  hr.sep {{
    border: none;
    border-top: 1px solid #E6E2D8;
    margin: 10px 0;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    margin-bottom: 10px;
    font-size: 8.0pt;
    page-break-inside: auto;
  }}
  thead {{ display: table-header-group; }}
  tr {{ page-break-inside: avoid; }}
  th {{
    background: #39422A;
    color: #F7F5EF;
    font-weight: 600;
    padding: 5.5px 6px;
    border: 1px solid #39422A;
    font-size: 7.8pt;
  }}
  td {{
    padding: 5px 6px;
    border: 1px solid #DFDBD0;
    vertical-align: top;
  }}
  tbody tr:nth-child(even) {{ background: #FAF8F3; }}
  .shopping-table th:nth-child(1), .shopping-table td:nth-child(1) {{ width: 10%; }}
  .shopping-table th:nth-child(2), .shopping-table td:nth-child(2) {{ width: 30%; }}
  .shopping-table th:nth-child(3), .shopping-table td:nth-child(3) {{ width: 11%; }}
  .shopping-table th:nth-child(4), .shopping-table td:nth-child(4) {{ width: 9%; }}
  .shopping-table th:nth-child(5), .shopping-table td:nth-child(5) {{ width: 4%; }}
  .shopping-table th:nth-child(6), .shopping-table td:nth-child(6) {{ width: 9%; }}
  .shopping-table th:nth-child(7), .shopping-table td:nth-child(7) {{ width: 9%; }}
  .shopping-table th:nth-child(8), .shopping-table td:nth-child(8) {{ width: 18%; }}
  .budget-table {{
    width: 66%;
    font-size: 8.6pt;
  }}
  .total-row td {{
    background: #ECEFE4 !important;
    font-weight: 700;
    color: #2B331F;
    border-top: 2px solid #39422A;
    font-size: 9.2pt;
  }}
  td.num {{ white-space: nowrap; }}
  code {{
    font-family: Consolas, "Courier New", monospace;
    background: #EFECE4;
    padding: 1px 4px;
    border-radius: 3px;
    font-size: 7.6pt;
    color: #2F3623;
  }}
  a {{
    color: #2F5B3E;
    text-decoration: underline;
    font-weight: 600;
  }}
  ul {{
    margin: 4px 0 8px 0;
    padding-left: 16px;
    font-size: 8.3pt;
  }}
  li {{ margin-bottom: 3px; }}
  .footer-note {{
    margin-top: 12px;
    padding-top: 6px;
    border-top: 1px solid #DDD8CC;
    font-size: 7.5pt;
    color: #6B6E64;
    display: flex;
    justify-content: space-between;
  }}
</style>
</head>
<body>
  <div class="header-banner">
    <div>
      <div class="title">{html.escape(title)}</div>
      <div class="subtitle">{html.escape(subtitle)}</div>
    </div>
    {badge_html}
  </div>
  {gallery_html}
  {body_html}
  <div class="footer-note">
    <span>ArchAgent Interior Specification</span>
    <span>Generated from {html.escape(source_name)} · Clickable product links</span>
  </div>
</body>
</html>
"""


def main():
    p = argparse.ArgumentParser(description="Export a Markdown shopping list to an A4 architectural PDF.")
    p.add_argument("--input", "-i", default="templates/shopping_list.template.md", help="Input Markdown file path")
    p.add_argument("--output", "-o", default="", help="Output PDF path (defaults to <input_stem>.pdf)")
    p.add_argument("--images", nargs="*", default=[], help="Up to 4 hero render image paths for the top strip")
    p.add_argument("--title", default="", help="Override cover banner title")
    p.add_argument("--subtitle", default="", help="Override cover banner subtitle")
    p.add_argument("--badge-label", default="Total Budget (Incl. Tax)", help="Label above the total amount badge")
    p.add_argument(
        "--page-breaks",
        nargs="*",
        default=["Furniture, Lighting", "Budget Summary", "Mobilier, Luminaires", "Récapitulatif Budget"],
        help="Section H2 substrings that trigger a clean page break",
    )
    args = p.parse_args()

    md_path = pathlib.Path(args.input)
    if not md_path.is_absolute():
        md_path = ROOT_DIR / md_path
    if not md_path.exists():
        raise FileNotFoundError(f"Markdown file not found: {md_path}")

    pdf_path = pathlib.Path(args.output) if args.output else md_path.with_suffix(".pdf")
    if not pdf_path.is_absolute():
        pdf_path = ROOT_DIR / pdf_path

    md_text = md_path.read_text(encoding="utf-8")
    auto_title, auto_sub = extract_title_and_subtitle(md_text)
    title = args.title or auto_title
    subtitle = args.subtitle or auto_sub
    total_amt = extract_total_amount(md_text)

    html_str = build_html(
        md_text=md_text,
        title=title,
        subtitle=subtitle,
        badge_label=args.badge_label,
        total_amt=total_amt,
        image_paths=args.images,
        break_keywords=args.page_breaks,
        source_name=md_path.name,
    )

    tmp_html = pdf_path.parent / f"._tmp_{pdf_path.stem}.html"
    tmp_html.parent.mkdir(parents=True, exist_ok=True)
    tmp_html.write_text(html_str, encoding="utf-8")

    browser = find_headless_browser()
    if not browser:
        raise RuntimeError(
            "No headless Chromium/Edge/Chrome binary found. Install Microsoft Edge, Google Chrome, or Chromium."
        )

    cmd = [
        browser,
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_path}",
        tmp_html.resolve().as_uri(),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    try:
        tmp_html.unlink()
    except OSError:
        pass

    if res.returncode != 0 or not pdf_path.exists():
        raise RuntimeError(f"PDF export failed (rc={res.returncode}): {res.stderr}")
    print(f"[export_shopping_list_pdf] Created {pdf_path} ({pdf_path.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
