# Mengxing Ye research website

Personal research website for Mengxing Ye (condensed matter theory, Physics & Astronomy, University of Utah). It replaces the Google Site at https://sites.google.com/gcloud.utah.edu/mengxingye. Purpose: make the research easy to understand and attract graduate students and postdocs. Keep it clean and sparse; density was the main complaint about the first draft.

## Structure

- **Home** (`index.html`): profile (name, position, contact, links), short bio, research interests (intro plus one line per research direction), then "Join us" for graduate students and postdocs.
- **Research** (`research.html` and `research/<slug>.html`): one page per research direction: a cartoon figure, one short paragraph ending with a few open questions, then "Work so far" as a plain list of publications (no descriptions). The overview page shows each direction with its figure and one-sentence summary.
- **Publications** (`publications.html`): selected publications only, in chronological order (newest first) and grouped by year. Mengxing chooses the selection. The full list is left to Google Scholar and arXiv.
- **Talks**, **Teaching** (plus one page per course), **Activities**.
- There is no group page and no CV link. Do not add either unless Mengxing asks.

## Files

| File | Content | Source |
|---|---|---|
| `data/site.yml` | profile, bio, links, "Join us" text, funding line | CV header; Mengxing |
| `data/research.yml` | research intro and the research directions (one page each, with the papers shown on that page) | research statement `../../RPT 2026/RPTresearch_MYe_2026.tex`; Mengxing |
| `data/papers.bib` | every publication; `selected = {true}` puts a paper on the Publications page | CV publication list, checked against arXiv and Crossref |
| `data/talks.yml` | talks grouped by title; events dated `YYYY-MM`; events after the current month are hidden until that month (no "Upcoming" section) | CV "Invited Talks" |
| `data/teaching.yml` | courses and course pages (schedules with Google Drive links) | CV "Teaching"; old Google Site |
| `data/activities.yml` | organizing (first), editorial; no reviewing or university service | CV "Service and Leadership" |

`build.py` turns these into `docs/` (`python3 build.py`). Never edit `docs/` by hand. The build stops on a broken reference (unknown BibTeX key or course page) and warns about any value containing `TODO`.

## Rules for updates

1. **Trigger.** Updates happen only when Mengxing asks ("add this paper", "add this talk", "sync with my CV"). There is no automatic syncing.
2. **CV first.** The CV (`../CV_MYe.tex`) is the source of truth for facts: papers, talks, positions, courses, service. If a request adds something that is not in the CV, say so and ask whether to add it to the CV too (following the CV rules in `../../CLAUDE.md`).
3. **New paper.** Add it to `papers.bib` with metadata from the arXiv API and, once published, from Crossref, not from memory. If the published title or reference differs from the CV, use the published one and tell Mengxing. A new paper is **not** shown until Mengxing says it should be selected (`selected = {true}`); ask, and also ask whether it belongs on a research page. The Publications page is always chronological, grouped by year (Mengxing's explicit choice); do not regroup it by topic.
4. **Research pages.** Change the description, questions or paper lists only when asked, and show the new text to Mengxing before building. Keep each description to one short paragraph. "Work so far" lists published papers and arXiv preprints only, without commentary. Text drawn from proposals (`~/Documents/Grants`) must be public-safe: research questions are fine, preliminary results, proposal titles and funding details are not. Figures are SVG cartoons in `static/img/research/`, drawn by `tools/make_figs.py` (run `python3 tools/make_figs.py static/img/research`) or supplied by Mengxing; replace them if Mengxing provides better ones.
5. **Talks.** Add new talks to `talks.yml` under an existing title if the title matches; otherwise create a new entry. Do not add the CV's "Invitations Declined".
6. **Never put on the site:** the CV PDF, grant amounts or pending proposals, course enrollments, declined invitations, department committee work, thesis-committee lists, or unpublished results.
7. **Style.** Plain scientific prose, first person, no rhetorical flourishes. Keep entries short: one-sentence summaries, two to four questions per direction, one paragraph of work so far. Prefer removing text to adding it.
8. **Check before reporting.** Run `python3 build.py`, fix errors, look at the changed pages in the preview, and report warnings and any differences from the CV.
9. **Publishing.** The repository is https://github.com/mye-phys/mye-phys.github.io (public; this folder is its working copy) and the live site is https://mye-phys.github.io, served by GitHub Pages from `docs/` on `main`. After a change is built and checked: commit with a short message describing the change, and push (`git push`) only after Mengxing approves. Check the live page a minute or two later. `.gitignore` keeps `REVIEW.md` and the original photo out of the public repository; keep private notes out the same way.

## Preview

The Claude desktop preview cannot launch a server inside this iCloud folder. Start the server with Bash in the background instead: from the scratchpad, run `python3 -u -m http.server 8000 --bind 127.0.0.1 --directory <abs path>/website/docs`. Then call `preview_start` with the `website` entry in `../.claude/launch.json`, which attaches to http://localhost:8000. The stylesheet link carries a build timestamp, so reloads pick up CSS changes; add `?r=N` to a page URL if the browser still shows an old page.
