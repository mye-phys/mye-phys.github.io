#!/usr/bin/env python3
"""Build the website from the data files.

    python3 build.py            # writes the site into docs/
    python3 build.py --serve    # builds, then serves docs/ at http://localhost:8000

Inputs:  data/*.yml, data/papers.bib, templates/*.html, static/*
Output:  docs/  (GitHub Pages can serve this folder directly: Settings > Pages > Deploy from branch > /docs)

Needs only Python 3 with PyYAML and Jinja2.
"""
import datetime
import html
import re
import shutil
import sys
import unicodedata
from pathlib import Path

import yaml
from jinja2 import Environment, FileSystemLoader

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
OUT = ROOT / "docs"
ME = ("Ye", "M.")  # (last name, initials) as written in papers.bib

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

errors = []
warnings = []


# --------------------------------------------------------------------------- BibTeX

def parse_bib(text):
    """Minimal BibTeX parser for the well-formed entries in data/papers.bib."""
    text = "\n".join(l for l in text.splitlines() if not l.lstrip().startswith("%"))
    entries = []
    i = 0
    head = re.compile(r"@(\w+)\s*\{\s*([^,\s]+)\s*,")
    while True:
        m = head.search(text, i)
        if not m:
            break
        fields = {"_type": m.group(1).lower(), "key": m.group(2)}
        i = m.end()
        while True:
            while i < len(text) and text[i] in " \t\r\n,":
                i += 1
            if i >= len(text) or text[i] == "}":
                i += 1
                break
            eq = text.index("=", i)
            name = text[i:eq].strip().lower()
            i = eq + 1
            while text[i] in " \t\r\n":
                i += 1
            if text[i] == "{":
                depth, j = 0, i
                while True:
                    if text[j] == "{":
                        depth += 1
                    elif text[j] == "}":
                        depth -= 1
                        if depth == 0:
                            break
                    j += 1
                value, i = text[i + 1:j], j + 1
            elif text[i] == '"':
                j = text.index('"', i + 1)
                value, i = text[i + 1:j], j + 1
            else:
                j = i
                while text[j] not in ",}\n":
                    j += 1
                value, i = text[i:j].strip(), j
            fields[name] = " ".join(value.split())
        entries.append(fields)
    return entries


ACCENTS = {"'": "́", "`": "̀", '"': "̈", "^": "̂", "~": "̃", "v": "̌", "c": "̧"}
MACROS = {r"\alpha": "α", r"\beta": "β", r"\gamma": "γ", r"\delta": "δ", r"\theta": "θ", r"\Theta": "Θ",
          r"\pi": "π", r"\mu": "μ", r"\nu": "ν", r"\Delta": "Δ", r"\Phi": "Φ", r"\&": "&amp;", r"\%": "%"}


def latex_to_html(s):
    """Convert the small amount of LaTeX used in titles and names to HTML."""
    s = html.escape(s, quote=False)
    s = re.sub(r"\{?\\([\'`\"^~vc])\{?([A-Za-z])\}?\}?",
               lambda m: unicodedata.normalize("NFC", m.group(2) + ACCENTS[m.group(1)]), s)

    def math(m):
        t = m.group(1)
        for k, v in MACROS.items():
            t = t.replace(k, v)
        t = re.sub(r"_\{([^}]*)\}", r"<sub>\1</sub>", t)
        t = re.sub(r"_(\w)", r"<sub>\1</sub>", t)
        t = re.sub(r"\^\{([^}]*)\}", r"<sup>\1</sup>", t)
        t = re.sub(r"\^(\w)", r"<sup>\1</sup>", t)
        return t.replace("-", "−")

    s = re.sub(r"\$([^$]*)\$", math, s)
    for k, v in MACROS.items():
        s = s.replace(k, v)
    s = s.replace("---", "—").replace("--", "–").replace("~", " ")
    return s.replace("{", "").replace("}", "")


def format_author(name, equal=False):
    last, first = ([p.strip() for p in name.split(",", 1)] if "," in name
                   else (name.split()[-1], " ".join(name.split()[:-1])))
    shown = latex_to_html(f"{first} {last}" if first else last) + ("*" if equal else "")
    return f'<span class="me">{shown}</span>' if (last, first) == ME else shown


def prepare_paper(e):
    authors = [a.strip() for a in e.get("author", "").split(" and ") if a.strip()]
    equal = {int(x) for x in e.get("equal", "").split(",") if x.strip()}
    names = [format_author(a, i + 1 in equal) for i, a in enumerate(authors)]
    author_line = ", ".join(names)  # every author, on every page

    year = e.get("year", "")
    pages = e.get("pages", "").replace("--", "–")
    if "journal" in e:
        venue = f"<i>{latex_to_html(e['journal'])}</i>" + (f" <b>{e['volume']}</b>" if e.get("volume") else "")
        venue += (f", {pages}" if pages else "") + f" ({year})"
        cite = f"{latex_to_html(e['journal'])} {year}"
    elif "booktitle" in e:
        venue = f"In <i>{latex_to_html(e['booktitle'])}</i>" + (f", pp. {pages}" if pages else "") + f" ({year})"
        cite = f"{latex_to_html(e['booktitle'])} {year}"
    elif e.get("type") == "patent":
        venue, cite = latex_to_html(e.get("note", "Patent application")), "patent"
    else:
        venue = f"arXiv:{e['arxiv']} ({year})" if e.get("arxiv") else year
        cite = f"arXiv {year}"

    arxiv = f"https://arxiv.org/abs/{e['arxiv']}" if e.get("arxiv") else ""
    doi = f"https://doi.org/{e['doi']}" if e.get("doi") else ""
    return {
        "key": e["key"],
        "title": latex_to_html(e.get("title", "")),
        "authors": author_line,
        "venue": venue,
        "note": "" if e.get("type") == "patent" else latex_to_html(e.get("note", "")),
        "cite": cite,
        "url": doi or arxiv,         # the title links here
        "arxiv": arxiv if doi else "",  # extra arXiv link when the title goes to the journal
        "year": int(year) if year.isdigit() else 0,
        "month": int(e.get("month", "0") or 0),
        "selected": e.get("selected", "").strip().lower() == "true",
    }


# --------------------------------------------------------------------------- helpers

def fmt_month(ym):
    m = re.match(r"(\d{4})-(\d{1,2})$", str(ym))
    return f"{MONTHS[int(m.group(2)) - 1]} {m.group(1)}" if m else str(ym)


def load(name):
    with open(DATA / name, encoding="utf-8") as f:
        return yaml.safe_load(f)


def find_todos(obj, where):
    if isinstance(obj, dict):
        for k, v in obj.items():
            find_todos(v, f"{where}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            find_todos(v, f"{where}[{i}]")
    elif isinstance(obj, str) and "TODO" in obj:
        warnings.append(f"{where}: contains TODO")


def newest_first(papers):
    return sorted(papers, key=lambda p: (p["year"], p["month"]), reverse=True)


# --------------------------------------------------------------------------- build

def build():
    site, research, talks_data = load("site.yml"), load("research.yml"), load("talks.yml")
    teaching, activities = load("teaching.yml"), load("activities.yml")
    for name, obj in [("site.yml", site), ("research.yml", research), ("talks.yml", talks_data),
                      ("teaching.yml", teaching), ("activities.yml", activities)]:
        find_todos(obj, name)

    papers = {}
    for e in parse_bib((DATA / "papers.bib").read_text(encoding="utf-8")):
        if e["key"] in papers:
            errors.append(f"papers.bib: duplicate key {e['key']}")
        papers[e["key"]] = prepare_paper(e)

    def lookup(key, where):
        if key not in papers:
            errors.append(f"{where}: unknown paper {key}")
            return None
        return papers[key]

    def cite(text, where):
        def rep(m):
            p = lookup(m.group(1), where)
            return f'<a href="{p["url"]}">{p["cite"]}</a>' if p else m.group(0)
        return re.sub(r"\[\[([\w:-]+)\]\]", rep, text)

    # Research topics and selected publications
    topics = []
    for t in research["topics"]:
        where = f"research.yml ({t['slug']})"
        if t.get("figure") and not (ROOT / t["figure"]).exists():
            errors.append(f"{where}: figure {t['figure']} not found")
        topics.append(dict(
            t,
            description=cite(t.get("description", ""), where),
            papers=newest_first([p for p in (lookup(k, where) for k in t["papers"]) if p]),
        ))
    # Publications page: papers with selected = {true} in papers.bib, grouped by year, newest first
    selected = newest_first([p for p in papers.values() if p["selected"]])
    pub_years = []
    for p in selected:
        if not pub_years or pub_years[-1]["year"] != p["year"]:
            pub_years.append({"year": p["year"], "papers": []})
        pub_years[-1]["papers"].append(p)
    n_selected = len(selected)

    # Talks: only events up to the current month are shown; talks ordered by most recent event
    this_month = datetime.date.today().strftime("%Y-%m")
    talks = []
    for t in talks_data["talks"]:
        past = []
        for ev in t["events"]:
            ev = dict(ev, date=str(ev["date"]), when=fmt_month(ev["date"]))
            if ev["date"] <= this_month:
                past.append(ev)
        if past:
            past.sort(key=lambda e: e["date"], reverse=True)
            talks.append({"id": t["id"], "title": t.get("title", ""), "events": past})
    talks.sort(key=lambda t: t["events"][0]["date"], reverse=True)
    discussions = [dict(d, when=fmt_month(d["date"])) for d in talks_data.get("discussions", [])]

    # Teaching
    course_pages = [c for c in teaching["courses"] if c.get("slug")]
    slugs = {c["slug"] for c in course_pages}
    for c in course_pages:
        if c.get("see_also") and c["see_also"]["slug"] not in slugs:
            errors.append(f"teaching.yml: {c['slug']} links to unknown course page {c['see_also']['slug']}")

    if errors:
        print("Build failed:")
        for e in errors:
            print("  ERROR", e)
        sys.exit(1)

    # ---- render
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "teaching").mkdir(parents=True)
    (OUT / "research").mkdir()
    shutil.copytree(ROOT / "static", OUT / "static")
    (OUT / ".nojekyll").write_text("")

    env = Environment(loader=FileSystemLoader(str(ROOT / "templates")), autoescape=False,
                      trim_blocks=True, lstrip_blocks=True)
    common = {"site": site, "topics": topics, "updated": datetime.date.today().strftime("%B %-d, %Y"),
              "version": datetime.datetime.now().strftime("%Y%m%d%H%M%S")}

    def render(template, out, root="", **ctx):
        (OUT / out).write_text(env.get_template(template).render(root=root, **common, **ctx), encoding="utf-8")

    render("index.html", "index.html", page="home", intro=research["intro"])
    render("research.html", "research.html", page="research", intro=research["intro"])
    for t in topics:
        render("topic.html", f"research/{t['slug']}.html", root="../", page="research", topic=t)
    render("publications.html", "publications.html", page="publications", years=pub_years, count=n_selected)
    render("talks.html", "talks.html", page="talks", talks=talks, discussions=discussions)
    render("teaching.html", "teaching.html", page="teaching", teaching=teaching)
    for c in course_pages:
        render("course.html", f"teaching/{c['slug']}.html", root="../", page="teaching", course=c,
               archival_note=teaching.get("archival_note", ""))
    render("activities.html", "activities.html", page="activities", sections=activities["sections"])
    render("404.html", "404.html", page="")

    print(f"Built {7 + len(topics) + len(course_pages)} pages into docs/ "
          f"({n_selected} selected papers, {len(topics)} research pages, {len(talks)} talks).")
    for w in warnings:
        print("  WARNING", w)


if __name__ == "__main__":
    build()
    if "--serve" in sys.argv:
        import functools
        import http.server
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(OUT))
        print("Serving http://localhost:8000  (Ctrl-C to stop)")
        http.server.ThreadingHTTPServer(("127.0.0.1", 8000), handler).serve_forever()
