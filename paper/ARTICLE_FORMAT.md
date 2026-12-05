# The article edition of each paper (owner's request of 5 December 2026)

The owner's words: "for the research papers, there were less graphs and illustrations, include more related ones for
each and every paper and also make the paper format like other research paper and also make the number of pages as
usual ones that other researchers do, don't make it overcomplicated/complex/too long".

On 5 December the papers were 61, 70 and 81 pages (P1, P2, P3), with 1, 3 and 0 figures and 14 to 18 tables each,
and 42,000 to 60,000 words. A journal or conference article in this field is 8 to 15 pages with a figure on most
pages. This file fixes one format for all four papers.

## Two editions per paper
- **The article** (new): `paper/<id>/article/`. This is "the paper": what the Publications page links first, what a
  reader is expected to read.
- **The extended report** (what exists today): `paper/<id>/paper.html` and its PDF, unchanged in content, retitled on
  its first page "Extended technical report" with a line pointing to the article. It keeps every table, control run,
  derivation and the full proved / tested / assumed table. The article cites it for detail ("see the extended
  report, section x").

## The article: hard limits (the build enforces them)
- **Length**: at most 12 pages of A4 in the PDF, everything included (figures, references). Aim for 10 to 12.
- **Words**: 5,500 to 7,500 in the body (abstract to conclusion).
- **Abstract**: at most 200 words, one paragraph. Then 4 to 6 keywords.
- **Figures**: 6 to 8. At least one is a schematic of the system (what talks to what), drawn as vector art; at least
  four show results. A figure on most pages.
- **Tables**: at most 4, each at most 10 rows.
- **References**: 25 to 40, only those the article's text needs. Numbered in order of first citation.
- **Sections**, in this order and with these names: 1 Introduction; 2 Related Work; 3 Methods (the model, then the
  experiment design); 4 Results; 5 Discussion (with a subsection "Limitations"); 6 Conclusion; then, short and
  unnumbered: Data and Code Availability; Use of AI Tools; Acknowledgements; References.
- **Layout**: two columns, A4, 10 pt serif body, 20 mm margins, title block across both columns (title, author,
  affiliation, date, one line "Evidence: simulation, replay and calculation on assumed inputs; nothing measured on
  the Moon"), abstract across both columns, figures in one column or across both, captions under figures and over
  tables, numbered equations, running page numbers. It should look like an article from Acta Astronautica or an IEEE
  Aerospace paper, not like a report.

## Writing
- One question per paper, stated in the first paragraph; three or four findings, each with its figure; one paragraph
  on what it means. A reader should be able to follow the paper from the figures and their captions alone.
- Plain, precise sentences; no hype; define each term once; no experiment codes in running text (a code may appear in
  a caption or in Data Availability). Do not list every control run: say what the main result is, name the two or
  three checks that matter, and point to the extended report.
- Honesty rules are unchanged: every number comes from a results file through the build (no typed numbers); a failed
  hypothesis is reported as failed; what was not tested is said; simulated results are called simulated; claims of
  novelty follow the research notes ("we found no ... in ...", with LuCCI and the prior work on terrain shielding
  named). One compact table "Claims and evidence" (6 to 8 rows: the claim, whether it is proved, tested or assumed,
  and where) stays in the article; the full table stays in the extended report.
- Captions say what the figure shows, the number of runs or seeds behind it, and what the error bars are.

## Figures
- Made by scripts from results files: `paper/<id>/article/figures.py` writes SVG (and PNG for the site) into
  `paper/<id>/article/fig/`, using one shared style module `paper/figstyle.py` (fonts, sizes for one- and two-column
  widths, a palette that survives greyscale printing and colour-blind readers, the same in all four papers).
- Kinds to prefer: bar or dot plots with intervals for comparisons between rules; lines with bands for sweeps; small
  multiples in place of big tables; maps on the real terrain where the result is spatial; one timeline or sequence
  diagram where a protocol is explained; one schematic of the system.
- No figure repeats a table. No 3D charts, no pie charts, no decoration.
- Every plotted value is read from a results file by the script; the script fails if a file or key is missing.

## Build
- `paper/<id>/article/build_article.py` on a shared module `paper/article_build.py`: assembles
  `article.html` from part files, fills values through the same placeholder mechanism and `values.json` as the
  extended report (import it; do not copy values), runs the figure script, renders the PDF with headless Chrome,
  then checks: page count at most 12, word count in range, 6 to 8 figures, at most 4 tables, 25 to 40 references,
  every figure and table cited in the text, every reference cited, no pending placeholder unless `--allow-pending`.
- PDF name: `paper/<id>/article/<short-name>_article.pdf`.

## Order
P1 first, as the pattern (it also writes the shared modules). Then P2 and P3. P4 when its experiments (E61, E62) are
in; until then its article is drafted with placeholders like its report.
