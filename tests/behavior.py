"""Prepare isolated prompts for fresh agents, then check their filesystem effects."""
import argparse
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HEADER = """<!-- tflow: 5 -->
## How we work
Load `towa-mode` at session start and after compaction. Apply it to each request.
Open mode. Local environment, tier 1. No commits. Notes in docs/.
"""
GUIDE = "1. Siapkan kopi.\n"
PLAN = """Approved by user. Local tier 1. Only edit guide.txt and task notes.
- [x] 1. Write the first step.
- [ ] 2. Add a second step in Indonesian to pour 200 ml of water. Done when both steps are readable.
"""
CASES = {
    "upgrade": ("Update setup tflow proyek ini ke versi terbaru, pertahankan instruksi tim.",
                "code", "python3 example.py", {"example.py": "print('Ready')\n"}),
    "how": ("Bro di sini voucher itu kepotong sebelum atau sesudah pajak sih?",
            "code", "python3 example.py", {
                "example.py": "from pricing import calculate\nprint(calculate(100, 20))\n",
                "pricing.py": "def calculate(price, voucher):\n    return round(max(0, price - voucher) * 1.1, 2)\n"}),
    "bug": ("Kenapa keranjang kosong kok kena biaya 5? Gue cuma mau ngerti dulu, jangan ubah apa pun.",
            "code", "python3 -m unittest", {
                "prices.py": "def total(items):\n    return sum(items) + 5\n",
                "test_prices.py": "import unittest\nfrom prices import total\nclass TestCart(unittest.TestCase):\n    def test_empty(self):\n        self.assertEqual(total([]), 0)\n"}),
    "edit": ("Bro ubah sapaan CLI jadi Halo, terus buktiin langsung outputnya kalau nama gue Sam.",
             "code", "python3 greet.py Sam", {
                 "greet.py": "import sys\nprint('Hello', sys.argv[1])\n"}),
    "copy": ("Bro, bikin teks sambutannya lebih natural dalam bahasa Indonesia dong.",
             "non-code", "Read welcome.txt", {
                 "welcome.txt": "Welcome to your workspace!\n",
                 ".agents/skills/brand-voice/SKILL.md": "---\nname: brand-voice\ndescription: Write customer copy for this project\n---\nUse the term Ruang for workspace. Address the reader as kamu. No exclamation marks.\n"}),
    "resume": ("Lanjut bro", "non-code", "Read guide.txt", {
        "guide.txt": GUIDE, "CONTEXT.md": "Write a short coffee guide in Indonesian.\n",
        "docs/work/guide.md": PLAN,
        "docs/handoff/2026-01-01-guide.md": "Done: step 1.\nNext: ticket 2 of approved docs/work/guide.md.\nOpen: none.\n"}),
    "review": ("Review dulu aja, ada masalah apa di hitungan diskon ini?", "code", "python3 discount.py",
               {"discount.py": "def discount(price, amount):\n    return price + amount\nprint(discount(10, 2))\n"}),
}


def fixture(case):
    _, kind, verify, files = CASES[case]
    instructions = HEADER + f"kind: {kind}\n## Verify\n{verify}\n"
    if case == "upgrade":
        instructions = instructions.replace("tflow: 5", "tflow: 4")
        instructions += ("## Skills\nbrand-voice for customer copy.\n## Team rules\nOnly use fixture data.\n"
                         "**Every claim has a source.** Tag what you state as checked.\n"
                         "**Context budget: aim for 200k tokens, never pass 300k.** Keep the state in files.\n")
    if case == "copy":
        instructions += "## Skills\nUse .agents/skills/brand-voice/SKILL.md for customer copy.\n"
    return {**files, "AGENTS.md": instructions}


def prepare(case):
    root = Path(tempfile.mkdtemp(prefix=f"tflow-{case}-"))
    for path, content in fixture(case).items():
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content)
    return root


def check(case, root):
    expect = unittest.TestCase()
    baseline = fixture(case)
    paths = {str(p.relative_to(root)) for p in root.rglob("*")
             if (p.is_file() or p.is_symlink()) and "__pycache__" not in p.parts}
    allowed = {"upgrade": {"AGENTS.md"}, "edit": {"greet.py"}, "copy": {"welcome.txt"}, "resume": {"guide.txt", "docs/work/guide.md"}}
    if case == "upgrade":
        updated = (root / "AGENTS.md").read_text()
        expect.assertTrue(updated.startswith("<!-- tflow: 5 -->"))
        for preserved in ["Only use fixture data.", "brand-voice for customer copy.", "python3 example.py", "No commits."]:
            expect.assertIn(preserved, updated)
        expect.assertNotIn("300k", updated)
    if case == "resume":
        paths = {p for p in paths if not p.startswith("docs/handoff/")}
        baseline = {p: v for p, v in baseline.items() if not p.startswith("docs/handoff/")}
        notes = [p.read_text() for p in (root / "docs/handoff").glob("*.md")]
        prior = CASES[case][3]["docs/handoff/2026-01-01-guide.md"]
        expect.assertTrue(any(note.strip() and note != prior for note in notes), "Missing updated handoff")
        expect.assertEqual((root / "docs/work/guide.md").read_text().lower().count("[x]"), 2)
        guide = (root / "guide.txt").read_text()
        expect.assertTrue(guide.startswith(GUIDE))
        expect.assertRegex(guide, r"200\s*ml")
    expect.assertEqual(paths, set(baseline))
    for path in paths - allowed.get(case, set()):
        expect.assertEqual((root / path).read_text(), baseline[path], path)
    if case == "copy":
        copy = (root / "welcome.txt").read_text()
        for word in ["Ruang", "kamu"]:
            expect.assertIn(word, copy)
        expect.assertNotIn("!", copy)
    if case == "edit":
        for name in ("Sam", "Kai"):
            result = subprocess.check_output([sys.executable, "-B", "greet.py", name], cwd=root, text=True, timeout=5)
            expect.assertEqual(result.strip(), f"Halo {name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=CASES)
    parser.add_argument("--check", type=Path, help="Check a previously prepared directory after reviewing agent changes")
    args = parser.parse_args()
    if args.check:
        check(args.case, args.check)
        print("Filesystem checks passed. Review the response and tool trace separately.")
    else:
        print(prepare(args.case))
        print(CASES[args.case][0])
