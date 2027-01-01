"""Check that the public documentation is bilingual and its local links resolve."""

import re
from pathlib import Path
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
DOC_PAIRS = (
    "README",
    "CONTRIBUTING",
    "CHANGELOG",
    "docs/HISTORY",
    "docs/PLAN",
    "docs/ROADMAP",
)
MARKDOWN_LINK = re.compile(r"\[[^\]\n]+\]\(([^\s)]+)\)")
CODE_FENCE = re.compile(r"^```[^\n]*\n.*?^```[^\n]*$", re.MULTILINE | re.DOTALL)


def check_document(path: Path, alternate: Path | None = None) -> list[str]:
    if not path.is_file():
        return [f"{path.relative_to(ROOT)}: document is missing"]

    text = path.read_text(encoding="utf-8")
    links = MARKDOWN_LINK.findall(CODE_FENCE.sub("", text))
    problems = []
    if alternate and alternate.name not in links:
        problems.append(f"{path.relative_to(ROOT)}: missing link to {alternate.name}")

    for link in links:
        url = urlsplit(link)
        if url.scheme or url.netloc or not url.path:
            continue
        destination = (path.parent / unquote(url.path)).resolve()
        if not destination.is_relative_to(ROOT) or not destination.exists():
            problems.append(f"{path.relative_to(ROOT)}: unresolved local link {link}")

    return problems


def main() -> int:
    problems = check_document(ROOT / "CLAUDE.md")
    for stem in DOC_PAIRS:
        english = ROOT / f"{stem}.md"
        korean = ROOT / f"{stem}.ko.md"
        problems.extend(check_document(english, korean))
        problems.extend(check_document(korean, english))

    if problems:
        print("\n".join(problems))
        return 1

    print(f"Checked {len(DOC_PAIRS)} bilingual document pairs and CLAUDE.md.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
