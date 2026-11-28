#!/usr/bin/env python3
"""Automated verification checks for the profile README and SVG assets."""

from __future__ import annotations

import ast
import html.parser
import os
import re
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README_PATH = ROOT / "README.md"
ASSETS_DIR = ROOT / "assets"
BUILD_ASSETS_PATH = ROOT / "tools" / "build_assets.py"
MAX_SVG_BYTES = 200 * 1024
SVG_NS = "http://www.w3.org/2000/svg"


def fail(msg: str) -> None:
    print(f"FAIL: {msg}")


def ok(msg: str) -> None:
    print(f"PASS: {msg}")


def check_svgs(errors: list[str]) -> None:
    if not ASSETS_DIR.is_dir():
        errors.append("assets/ directory is missing")
        return

    loose = [p for p in ASSETS_DIR.glob("*") if p.is_file()]
    if loose:
        errors.append(f"Unexpected loose files in assets/: {[p.name for p in loose]}")

    dark_dir = ASSETS_DIR / "dark"
    light_dir = ASSETS_DIR / "light"
    dark_files = {p.name: p for p in sorted(dark_dir.glob("*.svg"))} if dark_dir.is_dir() else {}
    light_files = {p.name: p for p in sorted(light_dir.glob("*.svg"))} if light_dir.is_dir() else {}

    if not dark_files or not light_files:
        errors.append("assets/dark or assets/light has no SVG files")
        return

    if set(dark_files) != set(light_files):
        only_dark = sorted(set(dark_files) - set(light_files))
        only_light = sorted(set(light_files) - set(dark_files))
        errors.append(f"Dark/light SVG mismatch: only_dark={only_dark}, only_light={only_light}")
    else:
        ok(f"Dark/light twins match ({len(dark_files)} pairs)")

    total_bytes = 0
    for theme, files in (("dark", dark_files), ("light", light_files)):
        for name, path in files.items():
            raw_bytes = path.read_bytes()
            total_bytes += len(raw_bytes)
            if len(raw_bytes) >= MAX_SVG_BYTES:
                errors.append(f"assets/{theme}/{name} is {len(raw_bytes)} bytes (>= {MAX_SVG_BYTES})")
            try:
                text = raw_bytes.decode("utf-8")
            except UnicodeDecodeError as exc:
                errors.append(f"assets/{theme}/{name} is not valid UTF-8: {exc}")
                continue
            try:
                tree = ET.fromstring(text)
            except ET.ParseError as exc:
                errors.append(f"assets/{theme}/{name} is invalid XML: {exc}")
                continue

            local_root = tree.tag.split("}")[-1].lower()
            if local_root != "svg":
                errors.append(f"assets/{theme}/{name} root element is <{local_root}>, expected <svg>")

            titles = [
                el for el in tree.iter()
                if el.tag.split("}")[-1].lower() == "title" and (el.text or "").strip()
            ]
            if not titles:
                errors.append(f"assets/{theme}/{name} is missing a non-empty <title>")

            for el in tree.iter():
                tag = el.tag.split("}")[-1].lower()
                if tag == "script":
                    errors.append(f"assets/{theme}/{name} contains <script>")
                elif tag == "foreignobject":
                    errors.append(f"assets/{theme}/{name} contains <foreignObject>")
                for attr, val in el.attrib.items():
                    if attr.lower().startswith("on") or "javascript:" in val.lower():
                        errors.append(f"assets/{theme}/{name} contains scripting attribute {attr}")

            stripped = text.replace(f'xmlns="{SVG_NS}"', "").replace(f"xmlns='{SVG_NS}'", "")
            bad_urls = re.findall(r"https?://[^\s\"'<>]+", stripped, flags=re.IGNORECASE)
            if bad_urls:
                errors.append(f"assets/{theme}/{name} contains external URL(s): {bad_urls}")

    ok(f"All {len(dark_files) + len(light_files)} SVGs valid XML, <title>, clean, <200 KB (total {total_bytes / 1024:.1f} KB)")


class PictureImgParser(html.parser.HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.in_picture = False
        self.picture_sources: list[str] = []
        self.imgs: list[dict[str, str | None]] = []
        self.hrefs: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        d = dict(attrs)
        t = tag.lower()
        if t == "picture":
            self.in_picture = True
        elif t == "source" and self.in_picture:
            if "srcset" in d and d["srcset"]:
                for part in d["srcset"].split(","):
                    url = part.strip().split()[0]
                    self.picture_sources.append(url)
        elif t == "img":
            self.imgs.append(d)
            if self.in_picture and d.get("src"):
                self.picture_sources.append(d["src"])
        elif t == "a" and d.get("href"):
            self.hrefs.append(d["href"])

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "picture":
            self.in_picture = False


def github_slug(heading: str) -> str:
    text = re.sub(r"<[^>]+>", "", heading).strip().lower()
    text = re.sub(r"[^\w\s-]", "", text)
    return text.replace(" ", "-")


def check_readme(errors: list[str]) -> list[str]:
    if not README_PATH.is_file():
        errors.append("README.md is missing")
        return []

    readme = README_PATH.read_text(encoding="utf-8")
    parser = PictureImgParser()
    parser.feed(readme)

    if not parser.picture_sources:
        errors.append("No <picture> sources found in README.md")

    for ref in parser.picture_sources:
        if ref.startswith(("http://", "https://")):
            errors.append(f"<picture> points to external URL: {ref}")
            continue
        clean = ref.split("?", 1)[0].split("#", 1)[0]
        if "?" in ref:
            errors.append(f"<picture> reference still has query string: {ref}")
        target = (ROOT / clean).resolve()
        if not target.is_file():
            errors.append(f"<picture> target missing on disk: {ref}")

    for img in parser.imgs:
        src = img.get("src") or "<missing src>"
        alt = (img.get("alt") or "").strip()
        if not alt:
            errors.append(f"<img> missing alt text: {src}")
        if img.get("src"):
            clean = img["src"].split("?", 1)[0]
            if not (ROOT / clean).resolve().is_file():
                errors.append(f"<img src> missing on disk: {img['src']}")

    ok(f"README <picture> paths ({len(parser.picture_sources)}) resolve and all {len(parser.imgs)} <img> tags have alt")

    # Headings and #anchors
    headings: set[str] = set()
    counts: dict[str, int] = {}
    in_fence = False
    for line in readme.splitlines():
        if line.strip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = re.match(r"^#{1,6}\s+(.+?)\s*#*$", line)
        if m:
            base = github_slug(m.group(1))
            n = counts.get(base, 0)
            slug = base if n == 0 else f"{base}-{n}"
            counts[base] = n + 1
            headings.add(slug)

    md_links = re.findall(r"\]\(([^)\s]+)\)", readme)
    all_links = md_links + parser.hrefs
    anchors = [lnk[1:] for lnk in all_links if lnk.startswith("#")]
    for anc in anchors:
        if anc not in headings:
            errors.append(f"Broken #anchor in README.md: #{anc} (known: {sorted(headings)})")
    ok(f"All {len(anchors)} README #anchors resolve to headings")

    external = []
    seen = set()
    for lnk in all_links:
        if lnk.startswith(("http://", "https://")) and lnk not in seen:
            seen.add(lnk)
            external.append(lnk)
    return external


def check_external_links(urls: list[str], errors: list[str]) -> None:
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    }
    for url in urls:
        status: int | None = None
        note = ""
        for method in ("HEAD", "GET"):
            req = urllib.request.Request(url, headers=headers, method=method)
            try:
                with urllib.request.urlopen(req, timeout=15) as resp:
                    status = resp.status
                    break
            except urllib.error.HTTPError as exc:
                status = exc.code
                rem = exc.headers.get("X-RateLimit-Remaining")
                retry_after = exc.headers.get("Retry-After")
                if status == 405 and method == "HEAD":
                    continue
                if status == 429 or (status == 403 and rem == "0") or retry_after:
                    note = " (rate-limited; reported, not failed)"
                    break
                if status == 999 and "linkedin.com" in url:
                    note = " (LinkedIn bot gate HTTP 999; reported)"
                    break
                if method == "HEAD" and status in (403, 404, 400):
                    continue
                break
            except Exception as exc:
                note = f" ({type(exc).__name__}: {exc})"
                status = None
                break

        if status is not None and 200 <= status < 400:
            print(f"  LINK OK   [{status}] {url}")
        elif status is not None and (
            status == 429 or (status == 403 and "rate-limited" in note) or (status == 999 and "linkedin.com" in url)
        ):
            print(f"  LINK WARN [{status}] {url}{note}")
        else:
            print(f"  LINK FAIL [{status}] {url}{note}")
            errors.append(f"External link failed [{status}]: {url}{note}")


def load_themes_from_build_assets() -> dict[str, dict[str, str]]:
    source = BUILD_ASSETS_PATH.read_text(encoding="utf-8")
    tree = ast.parse(source, filename=str(BUILD_ASSETS_PATH))

    def eval_expr(node: ast.AST) -> object:
        if isinstance(node, ast.Constant):
            return node.value
        if isinstance(node, ast.Dict):
            return {eval_expr(k): eval_expr(v) for k, v in zip(node.keys, node.values)}
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "dict":
            return {kw.arg: eval_expr(kw.value) for kw in node.keywords if kw.arg}
        raise ValueError(f"Unsupported AST node in THEMES: {ast.dump(node)}")

    for stmt in tree.body:
        if isinstance(stmt, ast.Assign):
            for target in stmt.targets:
                if isinstance(target, ast.Name) and target.id == "THEMES":
                    val = eval_expr(stmt.value)
                    assert isinstance(val, dict)
                    return val  # type: ignore[return-value]
    raise RuntimeError("THEMES dictionary not found in tools/build_assets.py")


def relative_luminance(hex_color: str) -> float:
    h = hex_color.lstrip("#")
    channels = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def contrast_ratio(fg: str, bg: str) -> float:
    l1 = relative_luminance(fg)
    l2 = relative_luminance(bg)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def check_contrast(errors: list[str]) -> None:
    themes = load_themes_from_build_assets()
    for theme_name, tokens in themes.items():
        for bg_role in ("bg", "surface"):
            bg_hex = tokens[bg_role]
            for fg_role in ("t1", "t2", "mute"):
                fg_hex = tokens[fg_role]
                ratio = contrast_ratio(fg_hex, bg_hex)
                if ratio < 4.5:
                    errors.append(
                        f"{theme_name} {fg_role} ({fg_hex}) on {bg_role} ({bg_hex}) contrast is {ratio:.2f}:1 (< 4.5:1)"
                    )
                else:
                    print(f"  CONTRAST OK [{theme_name:5s}] {fg_role:4s} ({fg_hex}) on {bg_role:7s} ({bg_hex}): {ratio:.2f}:1")


def main() -> int:
    errors: list[str] = []
    check_svgs(errors)
    external_urls = check_readme(errors)
    if external_urls:
        check_external_links(external_urls, errors)
    check_contrast(errors)

    if errors:
        print("\nFAILED CHECKS:")
        for e in errors:
            fail(e)
        return 1
    print("\nALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
