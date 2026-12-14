# Course search rehearsal guide

Start with this sentence. **I built a course search that can handle one typing mistake.** Run `data`, `datta` and `zzzz`. You should be able to explain the difference in those three results before trying to explain the code.

- **Trie**. A tree of characters used to find titles that share a beginning.
- **Edit distance**. The fewest letters you must add, remove or change to turn one string into another. The app uses one row of a calculation at a time to try nearby prefixes.
- **Heap**. The ranking tool that keeps the best few matches from the candidates it receives.

A trie finds candidates. Edit distance lets a mistyped prefix qualify. A heap helps rank them.

## What to show

Open the slides and a terminal. In the terminal run `cd ~/Desktop/course_autocomplete`. On slide 5, switch to the terminal and run the demo.

```bash
python3 autocomplete.py data datta zzzz
```

You get four exact results, the same four as one-edit results, and no matches. Run `python3 autocomplete.py computer` as a second demo if asked about the heap. The CSV has seven titles starting with “Computer” and you will see the best five. To type searches one at a time, run `python3 autocomplete.py` and press Enter after each query. A blank line exits. The deck includes the three-query output for when you can't switch windows.

Slides 1–7 are the talk. Slide 3 shows 11 catalog titles and traces the four exact matches below `data`. Slides 8 and 9 are available if you get asked about the program flow or ranking. You only need to run the benchmark if asked. `python3 benchmark.py` prints a fresh run, so the times can vary.

## Follow the code in this order

Open `autocomplete.py` in your editor. The line numbers below refer to the Desktop copy.

| Lines | Code | What to explain |
| --- | --- | --- |
| 1–4 | Imports | `argparse` reads command-line input, `csv` reads the course file, `heapq` ranks a small set, and `Path` handles paths. |
| 181–182, 153–178 | `main()` | When you run the file, Python calls `main`. It reads the query arguments and an optional `--catalog`. The default CSV is next to the script. It loads the catalog once. With query arguments it runs each query and exits. Without them it waits for typed queries. |
| 123–141 | `load_catalog(path)` | `DictReader` uses the CSV headers. Each row gives a code, title and integer score. The program checks for required headers, missing codes or titles, and repeated codes. It returns a `CourseCatalog`. |
| 7–10, 32–43 | `TrieNode` and `CourseCatalog.__init__` | A course is stored as `(code, title, popularity)`. The catalog also keeps a casefolded copy of each title for matching. Each trie node has a dictionary from characters to child nodes and a list of indexes for courses ending there. The constructor walks each title one character at a time and reuses existing children. |
| 50–56 | `exact_indexes(query)` | Start at the root and follow the query characters. A missing child means no exact prefix. After the last letter, every title below that point starts with the query. |
| 13–18 | `course_indexes(node)` | A list works as a stack. It pops one node, yields any course indexes there, and puts its children on the stack. This visits the subtree without recursion. `yield` lets the caller consume results as they are found. |
| 58–69 | First half of `search(query)` | `strip` removes spaces at either end, and `casefold` makes matching case-insensitive. An empty query returns no results. The code ranks exact results first and labels them with 0 edits. Five exact results already fill the answer. Queries shorter than three characters stop after exact search. |
| 21–29 | `next_row(previous, letter, query)` | Read the worked row below. This is the calculation that lets different branches accept a one-edit prefix or stop early. |
| 71–84 | `fuzzy_indexes()` | The stack holds a node and its distance row. Starting at the root, the row is `0, 1, 2, ...` because matching an empty title prefix to a query prefix costs its length. For each child character, calculate the next row and count it. If the last value is at most one, collect that child's courses and leave out courses already found exactly. If the last value is too high but some other value is still at most one, put the child on the stack and keep looking. Otherwise skip that branch. |
| 45–48, 86–88 | `ranked()` and the return | `ranked` returns up to the requested number of candidates in score order. `search` ranks only enough fuzzy candidates to fill any spots left by exact results, labels them with 1 edit, and returns the ordered matches and the number of rows calculated. |
| 144–150 | `show_matches()` | Takes the ordered matches, discards the row count for the normal demo, and prints the original code and title with the match label. |
| 90–120 | `linear_search()` | The comparison method checks every normalized title with `startswith`. It then checks fuzzy prefixes one title at a time, using the same row calculation and ranking. It only needs to try prefix lengths up to query length plus one, because a longer prefix already has a length difference of at least two. It shares no prefix rows across titles. |

The child dictionaries let the program look up one letter at a time. The sets track seen codes and exact matches so the program can check membership quickly. The stacks use `append` or `extend` to add work and `pop` to take the most recently added item. `nonlocal rows_checked` lets the nested `fuzzy_indexes()` update the counter in `search()`. The `_` in `show_matches()` is the row count that the demo does not use.

### A trie on the whiteboard

```text
root
└─ d → a → t → a   end of the typed prefix
               ├─ space
               │  ├─ s
               │  │  ├─ t … Data Structures
               │  │  └─ c … Data Science
               │  └─ v … Data Visualization
               └─ b … Database Systems
```

Each solid step takes one character. The word “space” stands for one blank character in the title. The dots skip the remaining letters leading to the full course title. Course indexes are stored where the complete titles end. The stack visits the branches below the last `a` to collect those indexes. The ranking step decides the order on screen.

### The distance row for datta

A cell represents the minimum number of edits to turn the **current title prefix** into the query prefix above that column.

| Title prefix | Empty | d | da | dat | datt | datta |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| dat | 3 | 2 | 1 | 0 | 1 | 2 |
| data | 4 | 3 | 2 | 1 | 1 | **1** |

- The first column is the length of the current title prefix. Turning `data` into an empty string takes four deletions.
- Each next cell takes the smallest of three options. Above plus 1 deletes the new title letter. Left plus 1 inserts the next query letter. Diagonal adds 0 when the letters match or 1 when they differ.
- At the final cell, above gives `2 + 1`, left gives `1 + 1` and diagonal gives `1 + 0`. Both strings end in `a`, so 1 wins. You can also explain the edit in the other direction by deleting one `t` from `datta`.
- The **last cell** asks whether this prefix matches the whole query. The **minimum of the row** asks whether to look deeper. If every entry is above 1, each child cell starts from values already above 1 and adds zero or one, so a child cannot get back to 1.
- Once a prefix qualifies, titles beneath it already start with a qualifying prefix. That is why the code can collect them without doing distance math for every remaining letter.

One row takes time proportional to query length. The stack may keep several rows while alternative branches are waiting. “One edit” is a match label for the prefix, even if the complete title has many more letters.

## Where the heap comes in

Look at `ranked()` on line 45. It passes `(-popularity, CSV_index)` as the ranking key to `heapq.nsmallest`. A bigger score gives a smaller key. For a tie, the earlier CSV index gives a smaller key. For example, `-91` comes before `-63`.

For `computer`, all seven candidates are exact.

| Course | Score | Result |
| --- | ---: | --- |
| Computer Graphics | 91 | Shown |
| Computer Security | 86 | Shown |
| Computer Vision | 84 | Shown |
| Computer Networks | 72 | Shown |
| Computer Organization | 67 | Shown |
| Computer Architecture | 63 | Outside the five |
| Computer Ethics | 60 | Outside the five |

Imagine the first five kept scores are 72, 63, 91, 86 and 84. The worst one is 63. When 67 comes in it replaces 63. A later 60 is too low to replace anyone. The trie can visit the candidates in a different order and get the same final ranking.

Python normally uses a bounded max-heap for this call. The largest key at its root is the worst of the retained candidates, so a better candidate can replace it. A heap only keeps a parent-child ordering and can find the top item quickly. The retained candidates are returned sorted. You can say `nsmallest` picks the best five without sorting the full stream of matches in the usual case. If only one spot remains, Python can use `min` directly. The app ranks exact and fuzzy matches in separate groups, so a high-scoring fuzzy match still follows any exact matches.

## How to change something live

### Add a course with a test CSV

Make a copy of the catalog for practice.

```bash
cd ~/Desktop/course_autocomplete
cp courses.csv demo_courses.csv
printf '%s\n' 'CS499,Data Ethics,99' >> demo_courses.csv
python3 autocomplete.py --catalog demo_courses.csv data datta
```

Data Ethics should appear first for both queries, with the appropriate match label. The new code must be unique, the score must be an integer and the title goes in the middle. Put a title with a comma in quotes, like `CS498,"Security, Privacy and Ethics",80`. To update the main list later, edit `courses.csv` in a text editor and restart the app so it rebuilds the trie. This project reads the file at startup.

### Change the ranking

In your demo CSV change the 99 on Data Ethics to 50. Run the same command again. The course moves behind higher scores. The ranking compares CSV order only when scores tie. A high score cannot turn an unrelated title into a match.

### Show only three suggestions

Practice this in a copy of `autocomplete.py`. Make the same three edits in both `search()` and `linear_search()`.

1. Pass 3 instead of 5 when ranking exact matches.
2. Return early at `len(exact) == 3`.
3. Set the fuzzy limit to `3 - len(exact)`.

Test `computer`. It should show Graphics, Security and Vision. Test `datta` and `zzzz` too, since they exercise the other branches. If you keep this change, a named `RESULT_LIMIT` used at all six sites makes the behavior easier to change again. The saved benchmarks describe the five-result version.

### Other requests you can explain

| Request | What you would change |
| --- | --- |
| Allow typo search for two typed characters | Lower the `len(query) < 3` cutoff in both search methods. A one-letter edit on a short query can produce many loosely related candidates. |
| Allow two edits | Review the acceptance and pruning checks in both methods, the linear search's prefix-length bound, and the result labels. The current early subtree collection only proves that a title qualifies within the limit. To distinguish and rank one-edit versus two-edit matches, track the best distance across the prefixes of each title. |
| Search by course code | Add an explicit code lookup, for example a separate dictionary keyed by a normalized code. The current trie contains title characters. |
| Make the list change without restarting | Reload the CSV and rebuild the index explicitly, or implement an insertion that updates both lists and the trie. Changing only the list of courses would leave the index out of sync. |
| Find words anywhere in a title | This would require another matching rule. A word index could support queries like `structures` for Data Structures. The current search follows the beginning of the complete title. |

## Explain the benchmark

- `make_rows(size)` makes repeatable synthetic catalogs from seed 2026. The small demo CSV is separate.
- `benchmark_queries(rows)` picks six queries with exact, typo, short-prefix and no-match cases.
- `batch_time()` times all six queries together using `perf_counter`. `show_ms()` formats the numbers.
- `benchmark()` times each trie build separately, checks both methods give the same ordered results on every query, and takes the median from five runs for each time. It also counts how many **edit-distance rows** each method calculated across the batch. The row counts exclude work done only for exact matching.
- At 10,000 titles, the measured medians were **10.98 ms** for the trie and **151.44 ms** for the full scan. The trie used **7,946** rows and the scan **105,736**. The median build was **96.83 ms**, measured separately. Those are results from this workload and machine.

If asked for the time complexity, start with the work you actually do. Building visits each character in every title once. Exact search follows the query and then visits the matching subtree to collect courses. Fuzzy search spends work proportional to the query length on each calculated row. Ranking usually costs up to O(c log k) for c candidates and k result slots when k is at least two. A single slot takes one pass. Here k is at most five. A broad prefix can still match many titles, and the trie uses extra memory for its nodes.

## Short viva drills

1. Explain `datta` in one sentence. A valid prefix is `data` and deleting one extra `t` costs one edit.
2. Why does `DATA` work? The query and titles use the same casefolding. Printing still uses the original title.
3. Why does the last cell tell a different story from the row minimum? The last cell tests the prefix you are at. The minimum lets you decide if you can safely skip the rest of that branch.
4. What happens with an exact course scored 60 and a fuzzy course scored 99? The exact course comes first.
5. Why is the trie faster here? It reuses rows along shared character paths and skips branches. The baseline repeats distance calculations on each title that reaches its fuzzy check.
6. Is swapping two adjacent letters one edit? With this Levenshtein calculation a swap is not a separate operation. It can take two edits, as in `dtaa` versus `data`.
