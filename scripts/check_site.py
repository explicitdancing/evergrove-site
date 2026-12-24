#!/usr/bin/env python3
"""Offline checks of the static page in public/. Standard library only, no network.

Usage: check_site.py <repo-root>. Prints OK/FAIL lines, exits 1 on any failure.
"""
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

TEXTS = [
    "Evergrove is an autonomous product and architectural foundation within a growing ecosystem"
    " of independently evolving products, services and infrastructure.",
    "It does not imply a shared runtime, a monorepo, a central backend, a mandatory portal or a"
    " unified deployment model. Other products keep their own implementation and decisions.",
    "Evergrove is at an early, documentation-first stage. Its vision and visual direction are"
    " still being established.",
]
STEPS = [
    "Proposed",
    "People or AI agents write the change in an isolated branch, small enough to read.",
    "Checked",
    "The checks run, and what could not be checked is written down.",
    "Reviewed",
    "When the risk calls for it, someone who did not write the change tries to break it.",
    "Decided by a person",
    "The owner merges by hand. A green check is not an approval.",
]
TEXTS_404 = ["Page not found", "There is nothing at this address.", "Go to the Evergrove page"]
VOID = {"meta", "link", "br", "hr", "img", "input"}
URL = re.compile(r"(https?:)?//|\burl\(\s*['\"]?\s*(https?:|//)", re.I)


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack, self.tags, self.errors = [], [], []
        self.text, self.attrs, self.body_text = [], [], []

    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)
        self.attrs += [(tag, k, v or "") for k, v in attrs]
        if tag not in VOID:
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if tag in self.stack:
            while self.stack and self.stack[-1] != tag:
                self.errors.append(f"unclosed <{self.stack.pop()}> before </{tag}>")
            self.stack.pop()
        else:
            self.errors.append(f"stray </{tag}>")

    def handle_data(self, data):
        self.text.append(data)
        if "body" in self.stack and data.strip():
            self.body_text.append(" ".join(data.split()))


def svg(html):
    m = re.search(r"<svg\b.*?</svg>", html, re.S)
    return m.group(0) if m else ""


def main(root):
    pub = Path(root) / "public"
    fails = []

    def check(name, bad):
        print(("FAIL " if bad else "OK ") + name + (f": {bad}" if bad else ""))
        if bad:
            fails.append(name)

    html = (pub / "index.html").read_text(encoding="utf-8")
    p = Page()
    p.feed(html)
    check("html-wellformed", "; ".join(p.errors + [f"unclosed <{t}>" for t in p.stack]))
    check("html-doctype", "" if html.lstrip().lower().startswith("<!doctype html>") else "missing")
    root_attrs = {k: v for t, k, v in p.attrs if t == "html"}
    check("html-lang-en", "" if root_attrs.get("lang") == "en" else "lang is not en")
    check("html-viewport", "" if any(t == "meta" and k == "name" and v == "viewport"
                                     for t, k, v in p.attrs) else "missing")
    check("html-one-h1", "" if p.tags.count("h1") == 1 else f"{p.tags.count('h1')} h1")
    check("html-title", "" if "<title>Evergrove</title>" in html else "title is not Evergrove")
    check("no-script", "script tag or on* handler" if "script" in p.tags or any(
        k.startswith("on") for _, k, _ in p.attrs) else "")
    check("no-forbidden-elements", ", ".join(sorted({t for t in p.tags if t in {
        "form", "iframe", "object", "embed", "img", "video", "audio", "base", "input"}})))
    ext = [(t, k, v) for t, k, v in p.attrs if k in ("src", "href", "action") and not v.startswith("/")
           and not v.startswith("#")]
    check("no-external-urls-html", "; ".join(f"{t}[{k}]={v}" for t, k, v in ext))
    css = "".join(f.read_text(encoding="utf-8") for f in pub.glob("*.css"))
    check("no-external-urls-css", "external url or @import" if URL.search(css) or "@import" in css
          else "")
    flat = " ".join(" ".join(p.text).split())
    missing = [t[:40] for t in TEXTS + STEPS if t not in flat]
    check("exact-text", f"missing: {missing}" if missing else "")
    allowed = ["Evergrove", TEXTS[0], "What it is not", TEXTS[1],
               "How a change gets in", *STEPS, "Status", TEXTS[2]]
    check("no-extra-text", "" if p.body_text == allowed else
          f"body text differs from the approved text: {[t[:30] for t in p.body_text]}")
    meta = [v for t, k, v in p.attrs if t == "meta" and k == "content" and v == TEXTS[0]]
    other = [v for t, k, v in p.attrs if t == "meta" and k == "content" and v not in
             (TEXTS[0], "width=device-width, initial-scale=1", "light dark")]
    check("meta-description", "" if meta and not other else "meta description differs")
    check("name-evergrove", "" if "<h1>Evergrove</h1>" in html else "h1 is not Evergrove")

    # 404.html: without it Cloudflare Pages answers every unknown address with index.html.
    nf = pub / "404.html"
    nf_html = nf.read_text(encoding="utf-8") if nf.is_file() else ""
    n = Page()
    n.feed(nf_html)
    check("404-wellformed", "missing file" if not nf_html else
          "; ".join(n.errors + [f"unclosed <{t}>" for t in n.stack]))
    check("404-exact-text", "" if n.body_text == TEXTS_404 else f"body text is {n.body_text}")
    check("404-noindex", "" if '<meta name="robots" content="noindex">' in nf_html else "missing")
    check("404-same-canopy", "" if svg(nf_html) and svg(nf_html) == svg(html) else
          "the canopy differs from index.html")
    for name, page in (("index.html", p), ("404.html", n)):
        check(f"no-inline-style {name}", "blocked by the CSP" if "style" in page.tags or any(
            k == "style" for _, k, _ in page.attrs) else "")
        check(f"only-local-links {name}", ", ".join(sorted({
            v for _, k, v in page.attrs if k in ("src", "href", "action", "xlink:href")
            and v not in ("/", "/style.css", "/icon.svg")})))
    check("404-no-script", "script tag or on* handler" if "script" in n.tags or any(
        k.startswith("on") for _, k, _ in n.attrs) else "")
    icon = (pub / "icon.svg").read_text(encoding="utf-8") if (pub / "icon.svg").is_file() else ""
    check("icon", "" if re.fullmatch(
        r'<svg xmlns="http://www\.w3\.org/2000/svg" viewBox="[-\d ]+">'
        r'<path fill="#[0-9a-f]{6}" d="[-MQZ\d .]+"/></svg>\n', icon) else "missing or not one path")

    hdr = (pub / "_headers")
    h = hdr.read_text(encoding="utf-8") if hdr.is_file() else ""
    need = ["default-src 'none'", "style-src 'self'", "img-src 'self'", "frame-ancestors 'none'",
            "X-Content-Type-Options: nosniff", "Referrer-Policy: no-referrer",
            "Strict-Transport-Security: max-age=31536000"]
    check("headers-file", "" if hdr.is_file() else "public/_headers missing")
    check("headers-content", ", ".join(n for n in need if n not in h) if hdr.is_file() else "")
    bad_files = sorted(f.name for f in pub.iterdir() if f.suffix in {".js", ".mjs", ".map"})
    check("no-js-files", ", ".join(bad_files))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
