# Source register (Phase 7 reading, second pass, from 4 Dec 2026)

The owner's instruction: within the eight sources given, find and study every resource: pages, documents, papers,
projects, news, presentations. Each reader keeps one CSV here with one row per resource it found:

`url,title,type,doc_date,found_from,status,pages_or_size,one_line,relevance`

- `type`: page | pdf | slides | spreadsheet | news | video | podcast | project | paper | standard | other
- `status`: read_full | read_part (say which pages in one_line) | abstract_only | title_only | listed_not_read | failed (say why)
- `relevance` to LunarHaul (surface logistics, traffic and landing rules, rover messaging, the Moon Base plan): 0 none, 1 background, 2 useful, 3 must use
- CSV rules: quote every field with double quotes; double any quote inside a field; UTF-8; one header row.
A resource that could not be opened stays in the register as `failed` with the reason. Nothing is dropped silently.
