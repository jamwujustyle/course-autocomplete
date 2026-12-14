import argparse
import csv
import heapq
from pathlib import Path


class TrieNode:
    def __init__(self):
        self.children = {}
        self.courses = []


def course_indexes(node):
    stack = [node]
    while stack:
        node = stack.pop()
        yield from node.courses
        stack.extend(node.children.values())


def next_row(previous, letter, query):
    row = [previous[0] + 1]
    for column, typed in enumerate(query, 1):
        row.append(min(
            previous[column] + 1,
            row[column - 1] + 1,
            previous[column - 1] + (letter != typed),
        ))
    return row


class CourseCatalog:
    def __init__(self, rows):
        self.courses = list(rows)
        self.titles = [title.casefold() for _, title, _ in self.courses]
        self.root = TrieNode()
        for index, title in enumerate(self.titles):
            node = self.root
            for letter in title:
                if letter not in node.children:
                    node.children[letter] = TrieNode()
                node = node.children[letter]
            node.courses.append(index)

    def ranked(self, candidates, limit):
        return heapq.nsmallest(
            limit, candidates, key=lambda index: (-self.courses[index][2], index)
        )

    def exact_indexes(self, query):
        node = self.root
        for letter in query:
            node = node.children.get(letter)
            if node is None:
                return []
        return course_indexes(node)

    def search(self, query):
        query = query.strip().casefold()
        if not query:
            return [], 0

        exact = self.ranked(self.exact_indexes(query), 5)
        matches = [(self.courses[index], 0) for index in exact]
        if len(exact) == 5 or len(query) < 3:
            return matches, 0

        rows_checked = 0
        exact_set = set(exact)

        def fuzzy_indexes():
            nonlocal rows_checked
            stack = [(self.root, list(range(len(query) + 1)))]
            while stack:
                node, previous = stack.pop()
                for letter, child in node.children.items():
                    row = next_row(previous, letter, query)
                    rows_checked += 1
                    if row[-1] <= 1:
                        for index in course_indexes(child):
                            if index not in exact_set:
                                yield index
                    elif min(row) <= 1:
                        stack.append((child, row))

        fuzzy = self.ranked(fuzzy_indexes(), 5 - len(exact))
        matches.extend((self.courses[index], 1) for index in fuzzy)
        return matches, rows_checked

    def linear_search(self, query):
        query = query.strip().casefold()
        if not query:
            return [], 0

        exact = self.ranked(
            (index for index, title in enumerate(self.titles) if title.startswith(query)), 5
        )
        matches = [(self.courses[index], 0) for index in exact]
        if len(exact) == 5 or len(query) < 3:
            return matches, 0

        rows_checked = 0
        exact_set = set(exact)
        candidates = []
        for index, title in enumerate(self.titles):
            if index in exact_set:
                continue
            row = list(range(len(query) + 1))
            for letter in title[:len(query) + 1]:
                row = next_row(row, letter, query)
                rows_checked += 1
                if row[-1] <= 1:
                    candidates.append(index)
                    break
                if min(row) > 1:
                    break

        fuzzy = self.ranked(candidates, 5 - len(exact))
        matches.extend((self.courses[index], 1) for index in fuzzy)
        return matches, rows_checked


def load_catalog(path):
    courses = []
    codes = set()
    with path.open(newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        if not {"code", "title", "popularity"}.issubset(reader.fieldnames or []):
            raise ValueError("Expected CSV columns: code, title, popularity.")
        for row in reader:
            code = (row["code"] or "").strip()
            title = (row["title"] or "").strip()
            if not code or not title or code in codes:
                raise ValueError(f"Missing title, missing code or repeated code on line {reader.line_num}.")
            try:
                score = int(row["popularity"])
            except (TypeError, ValueError):
                raise ValueError(f"Popularity must be an integer on line {reader.line_num}.") from None
            codes.add(code)
            courses.append((code, title, score))
    return CourseCatalog(courses)


def show_matches(catalog, query):
    matches, _ = catalog.search(query)
    if not matches:
        print("No matches.")
    for (code, title, _), distance in matches:
        match_type = "exact" if distance == 0 else "one edit"
        print(f"{code}  {title}  ({match_type})")


def main():
    parser = argparse.ArgumentParser(description="Search a local course catalog by title.")
    parser.add_argument("queries", nargs="*")
    parser.add_argument("--catalog", type=Path, default=Path(__file__).with_name("courses.csv"))
    args = parser.parse_args()
    try:
        catalog = load_catalog(args.catalog)
    except (OSError, UnicodeError, ValueError) as error:
        parser.exit(1, f"{error}\n")

    if args.queries:
        for query in args.queries:
            print(f"Search: {query}")
            show_matches(catalog, query)
        return

    print("Course catalog search. Press Enter on an empty line to quit.")
    while True:
        try:
            query = input("Search: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not query:
            break
        show_matches(catalog, query)


if __name__ == "__main__":
    main()
