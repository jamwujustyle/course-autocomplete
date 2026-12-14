from random import Random
from statistics import median
from string import ascii_lowercase
from time import perf_counter

from autocomplete import CourseCatalog


def make_rows(size):
    random = Random(2026)
    rows = []
    for i in range(size):
        word = "".join(random.choices(ascii_lowercase, k=8))
        rows.append((f"DS{i:05d}", f"{word} course {i:05d}", random.randint(1, 1000)))
    return rows


def benchmark_queries(rows):
    first = rows[0][1][:6]
    second = rows[len(rows) // 4][1][:6]
    third = rows[len(rows) // 2][1][:6]
    fourth = rows[3 * len(rows) // 4][1][:6]
    return [
        first,
        second[:2] + second[3:],
        third[:2] + "x" + third[2:],
        fourth[:2] + ("x" if fourth[2] != "x" else "y") + fourth[3:],
        "zzzzzz",
        "a",
    ]


def batch_time(search, queries):
    start = perf_counter()
    for query in queries:
        search(query)
    return (perf_counter() - start) * 1000


def show_ms(value):
    return "<0.01" if value < 0.01 else str(round(value, 2))


def benchmark():
    print("Synthetic catalogs. Six queries per batch, median of five runs.")
    print("Trie and linear scan return the same results. Row counts are per batch.")
    print("Catalog construction is measured separately from search.")
    print(f"{'Courses':>8} {'Build ms':>10} {'Trie ms':>10} {'Linear ms':>10}"
          f" {'Trie rows':>11} {'Linear rows':>12}")
    for size in (100, 1000, 10000):
        rows = make_rows(size)
        queries = benchmark_queries(rows)
        build_times = []
        for _ in range(5):
            catalog = None
            start = perf_counter()
            catalog = CourseCatalog(rows)
            build_times.append((perf_counter() - start) * 1000)

        trie_rows = 0
        linear_rows = 0
        for query in queries:
            trie_matches, checked_by_trie = catalog.search(query)
            linear_matches, checked_by_scan = catalog.linear_search(query)
            if trie_matches != linear_matches:
                raise AssertionError(f"Results disagree for {query!r} with {size} courses")
            trie_rows += checked_by_trie
            linear_rows += checked_by_scan

        trie_times = []
        linear_times = []
        for _ in range(5):
            trie_times.append(batch_time(catalog.search, queries))
            linear_times.append(batch_time(catalog.linear_search, queries))

        print(f"{size:>8,} {show_ms(median(build_times)):>10} {show_ms(median(trie_times)):>10}"
              f" {show_ms(median(linear_times)):>10} {trie_rows:>11,} {linear_rows:>12,}")


if __name__ == "__main__":
    benchmark()
