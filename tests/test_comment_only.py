"""Exercise the sweep check against real Git trees, without a user identity or hooks."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CHECK = Path(__file__).resolve().parents[1] / "skills/tflow-work/scripts/comment_only.py"


class CommentCheck(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.git("init", "-q")

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.root).strip().decode()

    def check(self, base, expected):
        result = subprocess.run([sys.executable, str(CHECK), base], cwd=self.root,
                                text=True, capture_output=True)
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)

    def change(self, name, before, after, expected):
        path = self.root / name
        path.write_text(before)
        self.git("add", "--", name)
        base = self.git("write-tree")
        path.write_text(after)
        self.check(base, expected)
        self.git("add", "--", name)

    def test_ordinary_comments(self):
        self.change("app.py", "# demo\nmsg = '# foo'  # bar\n", "msg = '# foo'\n", 0)
        self.change("a file.js", "// explain\nconst a = 3; // three\n", "const a = 3;\n", 0)
        self.change("a.sql", "-- note\nSELECT 1;\n", "SELECT 1;\n", 0)
        self.change("a.rs", "/* first\n * middle\n */\nfn main() {}\n", "fn main() {}\n", 0)
        self.change("app.c", "int n;\n", "int n; /* note */\n", 0)

    def test_operators_are_code(self):
        self.change("a.js", "let x = 3\n  * 2;\n", "let x = 3\n", 1)
        self.change("a.c", "void f(int *p){\n *p = 3;\n}\n", "void f(int *p){\n}\n", 1)
        self.change("b.js", "let n = x * 2\n", "let n = x\n", 1)
        self.change("a.css", "* { color: red }\n", "", 1)

    def test_mixed_changes(self):
        self.change("a.c", "/* note */ int n;\n", "", 1)
        self.change("a.ts", "foo(); /* note */ bar();\n", "foo();\n", 1)
        self.change("a.sql", "-- note\nSELECT 1;\n", "SELECT 2;\n", 1)
        self.change("a.py", "x = 3  # tail\n", "x = 4\n", 1)
        self.change("b.js", "// note\u2028run();\n", "", 1)
        self.change("split.c", "/*\n */ int n;\n", "", 1)

    def test_strings_and_directives(self):
        self.change("a.py", "x = '''\n# data\n'''\n", "x = '''\n'''\n", 1)
        self.change("a.js", "const x = `\n// data\n`\n", "const x = `\n`\n", 1)
        self.change("a.py", "#!/usr/bin/python3\nprint(1)\n", "print(1)\n", 1)
        self.change("a.py", "x = 1  # type: ignore\n", "x = 1\n", 1)
        self.change("a.go", "//go:build linux\npackage main\n", "package main\n", 1)
        self.change("a.ts", "// @ts-ignore\nfoo();\n", "foo();\n", 1)
        self.change("a.rs", "  /** api\n   */\nfn f() {}\n", "fn f() {}\n", 1)
        self.change("app.sh", "cat <<EOF\n# data\nEOF\n", "cat <<EOF\nEOF\n", 1)

    def test_regex_literal_with_comment_marker(self):
        line = 'const x = /[ //]/.test("x"); console.log(1);\n'
        self.change("demo.js", line, line.replace("log(1)", "log(2)"), 1)

    def test_cgo_preamble_is_executable(self):
        code = 'package main\n/*\nint add(int a) { return a+1; }\n*/\nimport "C"\n'
        self.change("add.go", code, code.replace("a+1", "a+2"), 1)

    def test_yaml_literal_with_header_comment(self):
        self.change("a.yml", "value: | # message\n  # keep me\n  user\n",
                    "value: | # message\n  user\n", 1)

    def test_unsupported_changes(self):
        self.change("mystery.xyz", "// note\n", "", 1)
        self.change("binary.c", "a\x00b", "b\x00b", 1)

    def test_metadata_changes(self):
        path = self.root / "a.py"
        path.write_text("# note\n")
        self.git("add", "a.py")
        base = self.git("write-tree")
        self.check(base, 0)
        self.git("update-index", "--chmod=+x", "a.py")
        path.chmod(0o755)
        self.check(base, 1)
        path.chmod(0o644)
        self.git("mv", "a.py", "renamed.py")
        self.check(base, 1)
        self.git("rm", "-f", "renamed.py")
        self.check(base, 1)
        empty = self.git("write-tree")
        self.check(empty, 0)
        path.write_text("# note\n")
        self.git("add", "a.py")
        self.check(empty, 1)
