# The article edition of each paper (owner's request of 5 December 2026)

The owner's words: "for the research papers, there were less graphs and illustrations, include more related ones for
each and every paper and also make the paper format like other research paper and also make the number of pages as
usual ones that other researchers do, don't make it overcomplicated/complex/too long".

On 5 December the papers were 61, 70 and 81 pages (P1, P2, P3), with 1, 3 and 0 figures and 14 to 18 tables each,
and 42,000 to 60,000 words. The owner set the length: 25 to 30 pages each, with many more figures. This file fixes one format for all four papers.

## Two editions per paper
- **The article** (new): `paper/<id>/article/`. This is "the paper": what the Publications page links first, what a
  reader is expected to read.
- **The extended report** (what exists today): `paper/<id>/paper.html` and its PDF, unchanged in content, retitled on
  its first page "Extended technical report" with a line pointing to the article. It keeps every table, control run,
  derivation and the full proved / tested / assumed table. The article cites it for detail ("see the extended
  report, section x").

## The article: hard limits (the build enforces them)
**Changed on 5 December 2026 by the owner: "make 25-30 pages long each paper".** The first version of this file set 12
two-column pages; the owner's length replaces it. The layout becomes one column, as journal manuscripts of that
length are set.
- **Length**: 25 to 30 pages of A4 in the PDF, everything included (figures, tables, references, appendix). The
  build refuses fewer than 25 or more than 30.
- **Words**: 9,000 to 12,000 in the body (abstract to conclusion).
- **Abstract**: at most 250 words, one paragraph. Then 4 to 6 keywords.
- **Figures**: 10 to 14. At least two are schematics (the system: what talks to what; and the method or protocol as
  a sequence or flow), drawn as vector art; at least seven show results. A figure on about every second page.
- **Tables**: at most 8, each at most 12 rows.
- **References**: 40 to 60, only those the text needs. Numbered in order of first citation.
- **Sections**, in this order and with these names: 1 Introduction; 2 Related Work; 3 Methods (the model, then the
  experiment design); 4 Results; 5 Discussion (with a subsection "Limitations"); 6 Conclusion; then, short and
  unnumbered: Data and Code Availability; Use of AI Tools; Acknowledgements; References; and at most one short
  Appendix (two pages at most) for the one derivation or table the argument needs.
- **Layout**: one column, A4, 11 pt serif body, 25 mm margins, line spacing about 1.25; title block (title, author,
  affiliation, date, one line "Evidence: simulation, replay and calculation on assumed inputs; nothing measured on
  the Moon"), abstract, keywords; figures at text width or two side by side, placed near their first mention;
  captions under figures and over tables; numbered equations; page numbers. It should look like a manuscript from
  Acta Astronautica or the Journal of Field Robotics, not like a report.

## Writing
- One question per paper, stated in the first paragraph; four to six findings, each with its figures; one paragraph
  on what it means. A reader should be able to follow the paper from the figures and their captions alone.
- Plain, precise sentences; no hype; define each term once; no experiment codes in running text (a code may appear in
  a caption or in Data Availability). Do not list every control run: say what the main result is, name the two or
  three checks that matter, and point to the extended report.
- Honesty rules are unchanged: every number comes from a results file through the build (no typed numbers); a failed
  hypothesis is reported as failed; what was not tested is said; simulated results are called simulated; claims of
  novelty follow the research notes ("we found no ... in ...", with LuCCI and the prior work on terrain shielding
  named). One compact table "Claims and evidence" (8 to 12 rows: the claim, whether it is proved, tested or assumed,
  and where) stays in the article; the full table stays in the extended report.
- Captions say what the figure shows, the number of runs or seeds behind it, and what the error bars are.

## Figures
- Made by scripts from results files: `paper/<id>/article/figures.py` writes SVG (and PNG for the site) into
  `paper/<id>/article/fig/`, using one shared style module `paper/figstyle.py` (fonts, sizes for text-width and half-width
  figures, a palette that survives greyscale printing and colour-blind readers, the same in all four papers).
- Kinds to prefer: bar or dot plots with intervals for comparisons between rules; lines with bands for sweeps; small
  multiples in place of big tables; maps on the real terrain where the result is spatial; one timeline or sequence
  diagram where a protocol is explained; one schematic of the system.
- No figure repeats a table. No 3D charts, no pie charts, no decoration.
- Every plotted value is read from a results file by the script; the script fails if a file or key is missing.

## Build
- `paper/<id>/article/build_article.py` on a shared module `paper/article_build.py`: assembles
  `article.html` from part files, fills values through the same placeholder mechanism and `values.json` as the
  extended report (import it; do not copy values), runs the figure script, renders the PDF with headless Chrome,
  then checks: page count 25 to 30, word count in range, 10 to 14 figures, at most 8 tables, 40 to 60 references,
  every figure and table cited in the text, every reference cited, no pending placeholder unless `--allow-pending`.
- PDF name: `paper/<id>/article/<short-name>_article.pdf`.

## Order
P1 first, as the pattern (it also writes the shared modules). Then P2 and P3. P4 when its experiments (E61, E62) are
in; until then its article is drafted with placeholders like its report.
