# tools

The prerequisite map and the book covers in the profile README are generated, not drawn.
Editing the course table and re-running the scripts is the whole workflow.

```bash
pip install fonttools
cd tools
python fonts.py          # once: the covers' two faces, pinned, into tools/fonts/
python curriculum.py     # -> ../img/curriculum-light.svg, ../img/curriculum-dark.svg
python covers.py         # -> ../img/cover-*.svg
```

Both scripts write into `../img/`, so run them from this directory. `curriculum.py` prints
the faces it resolved and audits the table before drawing; read that output rather than
assuming it worked.

## Editing the map

`curriculum.py` holds one table at the top:

```python
("MATH", "수학", [
    #  code        english title    korean title   stage  status  level
    ("MATH 110", "Linear Algebra", "선형대수학",      2,   "pub",  "ug"),
    ...
]),
```

- **stage** is prerequisite depth, 1–6, not the course number. A course sits one stage to the
  right of its deepest prerequisite. Stacking inside a lane is automatic; the widest stage
  sets that lane's height.
- **status** is `pub` (solid node), `wip` (outlined) or `plan` (hairline).
- **level** is `base`, `ug` or `grad`, printed in the node's top-right corner as 기초 · 학부 ·
  대학원. It is independent of stage: a volume can be shallow in the graph and still be
  written at graduate level, which is exactly what `ECON 510` is.
- `EDGES` are prerequisites inside one department, `CROSS` are the dashed ones between
  departments. Keep `CROSS` short — every entry adds a line that sweeps across the whole
  figure. The map draws the primary prerequisite only; the README table may list more.

`audit()` runs on every build and refuses to stay quiet about duplicate course codes or an
edge that does not move left to right. An edge pointing backwards would draw as a loop, so
fix the stage numbers rather than the drawing code.

Adding a course is three lines: the row in `LANES`, its edge, and the row in the README
table. Nothing else needs touching.

## Editing the covers

The covers wear the clothes of www.voidmain443.com: the site's light page (`#eceef1`), the title
in Pretendard ExtraBold, small labels in JetBrains Mono, and a line drawing in the site's own
vocabulary — hairlines, dashed construction lines, round nodes and boxed tags — of one exact
thing from the book. The head reads `MATH 101 —— 수학` the way the site heads a section, and the
foot carries the site's 2 × 2 mark. The title sits at the top; the drawing takes the room the
title leaves, from just under the English line (never above y = 300) down to y = 556.

**A new volume** needs three things:

1. Its row in `BOOKS` in `profile_readme.py`, with `cover="<key>"`. The course code, the title
   and the status are read from there; `status="wip"` puts a 집필 중 tag at the head.
2. A row in `BOOKS` in `covers.py`: `key`, `ko` (the title, one string per line), `en`, `fig`
   and, if the book has one, `note` for a series name or edition ("SQL_in_deep", "2판").
3. A `fig_<key>(cv, box)` function that draws inside `box = (x0, y0, x1, y1)` with the cover's
   `Cv` (`path`, `rect`, `dot`, `arrow`, `hatch`, `chip`, `text`).

**Titles** are broken by hand, at the places a reader would pause, in at most four lines. Up
to three lines are set at 66 units and four at 54; nothing goes below 48, which is 13 px at the
127 px the README shows. The build stops if a line is wider than the measure, or if the lines
and the note together no longer spell the title in `profile_readme.py` — so a retitled book
needs its `ko` lines changed here too.

**Drawings** use the site's inks only (`INK`, `INK2`, `INK3`, `RULE` on `PAPER`), no colour.
Keep the strokes that carry the idea at 2 units or more, since one unit is about a quarter of
a pixel in the README; hairlines and tags are texture at that size, and that is fine. A drawing
shows something exact from that book: assert the mathematics in the function, name the source
of any data in its docstring, check a number against the book's site before using it, and tag
a schematic `모식도`.

The build also stops if one cover passes 55 KB or the set passes 750 KB. After changing
`svgtext.py`, run `curriculum.py` too and check that the map did not change.

## Why the SVGs are large

Every glyph is flattened to a path, so the files carry no font reference and render the same
whether or not the reader has a Korean font installed — including inside GitHub's image
sandbox, which strips `<style>` and blocks `@font-face`. The cost is that a repeated
character is a repeated outline: the map is about 700 KB raw and about 215 KB over the wire,
and each cover 20 to 35 KB raw. Changing a title changes the paths, so always regenerate
rather than hand-editing an SVG.

## Fonts

The covers use the site's faces: Pretendard Variable for Korean and Latin text and JetBrains
Mono for labels (it has no Hangul, so Korean tags fall back to Pretendard), plus Noto Serif KR
for the equation on ECON 510. Both site faces are under the SIL Open Font License; `fonts.py`
fetches pinned versions (Pretendard 1.3.9, JetBrains Mono 2.304) and checks their SHA-256, and
`svgtext.py` also finds them if they are installed system-wide. The covers read a variable font
glyph by glyph at the weight they need (`svgtext.live`) rather than instancing all of it, so a
rebuild takes about a second. The rest of this section is about the map.

`svgtext.py` resolves Noto Sans KR and DejaVu Sans Mono, falling back to Apple SD Gothic Neo
/ Menlo on macOS and Malgun Gothic / Consolas on Windows. Different fonts change metrics, so
regenerate both the map and the covers together to keep them consistent.

Noto ships on Windows only as `NotoSansKR-VF.ttf`, a variable font whose default instance is
Thin — drawing from it directly would render every run hairline. `svgtext.py` instances it to
400 / 500 / 700 before taking outlines, so a variable font and three static weights give the
same result. `python -c "import svgtext; print(svgtext.describe())"` prints what a machine
actually resolved.

On Debian or Ubuntu:

```bash
sudo apt install fonts-noto-cjk fonts-dejavu-core
```

## The README itself

`profile_readme.py` holds the content tables (blog card, projects, textbooks by department,
archives, journal) and renders the README drafts; `capture.py` takes the site captures and GIFs
the drafts reference.

```bash
cd tools
python capture.py linalg2 https://voidmain443.github.io/linear_algebra_foundation_book/   # -> ../img/shots/linalg2.jpg
python capture.py --gif econmap https://.../index.html https://.../map.html               # -> ../img/shots/econmap.gif
python profile_readme.py             # -> ../drafts/README-merged.md (+ A and F)
python profile_readme.py --final M   # -> ../README.md (M = merged, or A | F)
```

Adding a textbook: one row in `BOOKS`, one capture, one row in `curriculum.py`, then run all
three scripts. Adding a project: one row in `PROJ` plus its GIF. A journal entry is one row at
the top of `JOURNAL`; rows beyond `JOURNAL_VISIBLE` fold automatically.

Link policy: private repositories are never linked, only their public Pages sites. The blog is
described as a blog, never as its engine.
