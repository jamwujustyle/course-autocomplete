# Course Catalog Autocomplete Viva Notes

## How to introduce the project

> I built a course title search for students who know the first few letters of a title. It shows up to five suggestions and can recover from one typing mistake. I used a trie to share work between titles with the same beginning, then compared it with checking every title one by one to see how search performance changed as the catalog grew.

Use the 48-course sample catalog to show what a student gets. `data` returns four exact prefix matches. `datta`, with an extra `t`, returns the same four as one-edit matches. `zzzz` returns no suggestions. [Sample catalog](../courses.csv)

## Why use a trie

A **trie** is a tree that stores common beginnings once. Data Structures, Data Science, Data Visualization, and Database Systems all share the path `d → a → t → a`. An exact search for `data` follows that path once, then collects the titles that continue from there. A full scan checks the start of each title individually. A common prefix can still leave many titles for the trie to collect and rank.

**Edit distance** is the smallest number of character changes needed to get from one string to another. The app allows one insertion, deletion, or substitution. During typo search, the trie lets titles on the same branch share the edit-distance work. When a branch can no longer produce a match within one edit, the search can skip the whole branch.

The trie makes sense for a catalog that loads once and answers repeated searches. It takes time to build and uses memory for its nodes. A full scan is a reasonable choice for a small list or a one-off lookup.

## Workflow and design choices

1. **Load the catalog once.** Read the course code, title, and sample popularity score from each CSV row. Build the trie before showing the search prompt.
2. **Start with exact matches.** A title qualifies if it starts with what the student typed. For example, `data` matches Database Systems because its first four letters are `data`. Matching ignores capitalization.
3. **Use typos to fill open spots.** Five suggestions make a short list a student can scan quickly. If there are fewer than five exact matches and the query has at least three characters, look for titles with a prefix within one edit. The edit limit keeps suggestions close to the input. The three-character minimum reduces loose matches from very short queries.
4. **Order suggestions predictably.** Exact matches get the spots first. Within each group, the higher sample popularity score goes first, and the earlier CSV row wins a tie. When many titles qualify, a heap helps pick the best few by keeping track of the strongest candidates seen so far.

## How the benchmark works

Compare the trie and a full scan on generated catalogs of 100, 1,000, and 10,000 courses. Both use the same catalog, queries, matching rules, and ranking, so the comparison focuses on how they find matches. The benchmark checks that both give the same suggestions in the same order for every query it tests. The generated data uses a fixed seed so the workload is repeatable.

Each timed batch contains six queries covering exact matching, three kinds of typing mistakes, a miss, and a short prefix. Take the median of five runs so a single unusually slow run has less influence. Time trie construction separately to show the startup cost. An edit-distance row is one update to the edit counts when checking one more character. Count those updates across the six queries to see how much typo-matching work each search does.

| Courses | Trie build (ms) | Trie search (ms) | Full scan (ms) | Trie rows | Full scan rows |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 100 | 0.52 | 0.76 | 1.27 | 672 | 1,063 |
| 1,000 | 7.08 | 3.66 | 12.72 | 3,294 | 10,584 |
| 10,000 | 96.83 | 10.98 | 151.44 | 7,946 | 105,736 |

At 10,000 titles, the trie was about **13.8 times faster for the six-query batch** in the recorded run. Its lower row count shows it did fewer edit-distance calculations. The speedup describes these generated catalogs and queries. Different titles, queries, and machines can change the timings. [Recorded benchmark](../Benchmark.txt)

## What to be ready to explain in the viva

AI can support your research and development. In the viva, your professor assesses how well you can explain and justify your work against the rubric. Practice answering these aloud in your own words with the app open.

- **Project purpose.** What can a student type, and what will the app give them?
- **Techniques.** What does the trie do for `data`? What does edit distance add when the student types `datta`?
- **Workflow.** What happens at startup, and what happens each time the student types a query?
- **Design decisions.** Why cap the list at five? Why give exact matches priority and require three characters for typo search?
- **Methodology.** Why compare with a full scan, check ordered results, and time the build separately?
- **Results and trade-offs.** What do the 10,000-title timings measure? What does the app pay upfront, and what can it save on later searches?

For a quick practice question, predict what happens with `computer`. Seven titles start with that word. Explain which rule picks the five that appear and why the search can finish with those five.
