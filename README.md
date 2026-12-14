# Typo-Tolerant Course Catalog Autocomplete

The program searches course titles in a local CSV. It returns up to five courses, with exact title prefixes first. If fewer than five exact courses match and the query has at least three characters, it fills the remaining places with titles that have a prefix within one insertion, deletion or substitution. Higher sample popularity comes first within each group. CSV order breaks ties.

## Run

Use Python 3.10 or later. The program uses the standard library. Run the Python commands below from the repository directory. The `just` recipes are optional and require `just`.

| Command | What it does |
| --- | --- |
| `just` | Starts the interactive search. Press Enter on an empty line to exit. |
| `just demo` | Runs the three presentation queries. |
| `just benchmark` | Runs the comparison with a full scan. |

The commands also work directly as `python3 autocomplete.py`, `python3 autocomplete.py data datta zzzz`, and `python3 benchmark.py`. Use `--catalog PATH` to try a different CSV with the columns `code,title,popularity`. Each course code must be unique. The included catalog and popularity scores are sample data.

The benchmark uses three synthetic catalog sizes. Both searches use the same queries, matching rules and ranking. Trie construction is timed separately. Query times vary by machine.

## Final report

The [final project report](DS2_FinalProject_Abdulazizov_TypoTolerantCourseCatalogAutocomplete.pdf) covers the design, complexity analysis, and benchmark results. `Benchmark.txt` records an earlier run.

## Oral presentation

- [PowerPoint deck](presentations/Course_Catalog_Autocomplete.pptx)
- [Slide PDF](presentations/DS2_FinalProject_Abdulazizov_CourseAutocomplete.pdf)
- [Speech script](presentations/Speech.txt)
- [Presentation guide](presentations/Presentation_Guide.md)
- [Viva notes](presentations/Viva_Project_Notes.md)
