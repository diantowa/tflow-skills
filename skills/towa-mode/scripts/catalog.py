"""Read-only shortlist of optional skills. Usage: catalog.py TERM [TERM ...]"""
import json
from pathlib import Path
import sys


def search(entries, terms):
    hits = []
    for name, entry in entries.items():
        if not isinstance(entry, dict):
            continue
        description = " ".join(str(entry.get("description") or "").split())
        title = name.casefold()
        text = description.casefold()
        matches = sum(term in title or term in text for term in terms)
        if matches:
            in_name = sum(term in title for term in terms)
            hits.append((-matches, title not in terms, -in_name, name, description[:180]))
    return [{"name": name, "description": desc} for *_, name, desc in sorted(hits)[:5]]


def main():
    terms = {t.strip().casefold() for t in sys.argv[1:] if t.strip()}
    if not terms:
        sys.exit(__doc__)
    try:
        library = json.loads((Path.home() / ".tflow/library.json").read_text())
    except FileNotFoundError:
        library = {}
    except (OSError, ValueError) as error:
        sys.exit(f"Cannot read skill catalog: {error}")
    if not isinstance(library, dict) or not isinstance(library.get("skills", {}), dict):
        sys.exit("Invalid skill catalog format")
    print(json.dumps(search(library.get("skills", {}), terms), ensure_ascii=False))


if __name__ == "__main__":
    main()
