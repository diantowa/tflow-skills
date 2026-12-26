"""Step 0 of /tflow-setup: read a project and report facts as JSON. Asks nothing.

  python3 -I detect.py [PROJECT_DIR]

Read-only: runs git read commands and reads files, writes nothing.
Reports kind (greenfield, brownfield, non-code), privacy mode and the evidence
for it, stack, house style, ship paths, and an existing companion repo if any.
"""
import json, os, re, subprocess, sys
from collections import Counter
from itertools import islice

AGENT_NAMES = ["AGENTS.md", "CLAUDE.md", ".claude/", ".agents/", ".cursor/", ".agent.md", "GEMINI.md"]
DOC_NAMES = ["CONTEXT.md", "docs/adr/"]
MANIFESTS = {
    "Cargo.toml": "rust", "package.json": "node", "svelte.config.js": "svelte",
    "svelte.config.ts": "svelte", "go.mod": "go", "pyproject.toml": "python",
    "requirements.txt": "python", "pom.xml": "java", "build.gradle": "java",
    "build.gradle.kts": "kotlin", "Gemfile": "ruby", "composer.json": "php",
    "pubspec.yaml": "dart", "Package.swift": "swift", "deno.json": "deno",
}
ARTIFACTS = {
    "video": ".mp4 .mov .mkv .webm .m4v .avi .prproj .aep .fcpxml .drp",
    "audio": ".wav .mp3 .m4a .flac .aac .ogg",
    "design": ".fig .sketch .psd .ai .indd .blend .xd",
    "document": ".doc .docx .odt .pdf .rtf .pages .ppt .pptx .odp .xlsx .xls .ods .numbers",
    "image": ".png .jpg .jpeg .webp .tif .tiff .gif .svg .heic",
}
ARTIFACT_BY_EXT = {ext: kind for kind, exts in ARTIFACTS.items() for ext in exts.split()}
SKIP_DIRS = {"node_modules", "vendor", "__pycache__", "target", "dist", "build", "venv"}
SAMPLE_LIMIT = 5000
COMMENT = {
    ".rs": "//", ".ts": "//", ".tsx": "//", ".js": "//", ".jsx": "//", ".svelte": "//",
    ".go": "//", ".java": "//", ".kt": "//", ".swift": "//", ".dart": "//", ".c": "//",
    ".cpp": "//", ".php": "//", ".py": "#", ".rb": "#", ".sh": "#",
}
SOURCE = set(COMMENT) | {".mjs", ".cjs", ".vue", ".h", ".cc", ".hpp", ".cs", ".html", ".css",
                         ".scala", ".lua", ".ex", ".exs", ".sql", ".zig", ".r", ".csproj", ".sln"}
CONVENTIONAL = re.compile(r"^(feat|fix|chore|docs|refactor|test|perf|build|ci|style|revert)(\(.+\))?!?:")
AI_TRAILER = re.compile(r"(co-authored-by:.*(claude|anthropic|copilot|cursor|codex|openai|gemini|devin))"
                        r"|generated with|🤖", re.I)
BROWNFIELD_COMMITS = 20  # fewer commits and one author still counts as greenfield


def git(root, *args):
    r = subprocess.run(["git", "-C", root, *args], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else ""


def loose_files(root):
    for directory, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if not d.startswith(".") and d not in SKIP_DIRS]
        for name in files:
            yield os.path.relpath(os.path.join(directory, name), root)


def project_files(root, is_git):
    """Keep untracked evidence name-only. Limit both file count and Git output bytes."""
    if not is_git:
        names = list(islice(loose_files(root), SAMPLE_LIMIT + 1))
        return names[:SAMPLE_LIMIT], [], len(names) > SAMPLE_LIMIT

    paths = subprocess.check_output(["git", "-C", root, "ls-files", "-z"])
    tracked = os.fsdecode(paths).split("\0")[:-1]
    cmd = ["git", "-C", root, "ls-files", "--others", "-z", "--exclude-standard", "--exclude=.*/"]
    cmd.extend("--exclude=" + d + "/" for d in SKIP_DIRS)
    limit = 1024 * 1024
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as process:
        data = process.stdout.read(limit + 1)
    names = os.fsdecode(data[:limit]).split("\0", SAMPLE_LIMIT + 1)[:-1]
    limited = len(names) > SAMPLE_LIMIT or len(data) > limit or process.returncode != 0
    return tracked, names[:SAMPLE_LIMIT], limited


def project_kind(files, hist, limited):
    stack = set()
    artifacts = Counter()
    sources = 0
    for path in files:
        if path.startswith((".agents/", ".claude/", ".cursor/")):
            continue
        name = os.path.basename(path)
        ext = os.path.splitext(name)[1].lower()
        if name in MANIFESTS:
            stack.add(MANIFESTS[name])
        elif ext in SOURCE:
            sources += 1
        elif ext in ARTIFACT_BY_EXT:
            artifacts[ARTIFACT_BY_EXT[ext]] += 1

    media = sum(artifacts[k] for k in ("video", "audio", "design"))
    evidence = {"artifacts": artifacts, "source_files": sources,
                "mixed": bool(artifacts and (stack or sources)), "sample_limited": limited}
    if artifacts and not sources and (not stack or media):
        kind = "non-code"
    elif hist and (hist["commits"] >= BROWNFIELD_COMMITS or hist["authors"] > 1):
        kind = "brownfield"
    else:
        kind = "greenfield"
    return kind, evidence, sorted(stack), media


def ignore_source(root, name):
    """Which committed .gitignore ignores `name`, or None.

    Only the team's tracked .gitignore files count as a signal. The user's own
    .git/info/exclude and global excludes are personal, so they're skipped.
    """
    out = git(root, "check-ignore", "-v", "--no-index", name)
    if not out:
        return None
    src = out.split(":", 1)[0]
    rel = os.path.relpath(os.path.join(root, src), root) if not os.path.isabs(src) else src
    if os.path.basename(rel) != ".gitignore" or not git(root, "ls-files", rel):
        return None
    return rel


def history(root):
    count = git(root, "rev-list", "--count", "HEAD")
    if not count:
        return {"commits": 0, "authors": 0, "first": "", "conventional": 0.0, "ai_trailers": 0}
    authors = sum("[bot]" not in l for l in git(root, "shortlog", "-sn", "HEAD").splitlines())
    first = git(root, "log", "--reverse", "--format=%as", "--max-parents=0", "HEAD").splitlines()
    msgs = git(root, "log", "-200", "--format=%s%n%b%x00").split("\x00")
    subjects = [m.strip().splitlines()[0] for m in msgs if m.strip()]
    conv = sum(bool(CONVENTIONAL.match(s)) for s in subjects)
    return {
        "commits": int(count), "authors": authors, "first": first[0] if first else "",
        "conventional": round(conv / len(subjects), 2) if subjects else 0.0,
        "ai_trailers": sum(bool(AI_TRAILER.search(m)) for m in msgs),
    }


def comment_density(root, files):
    """Share of non-blank lines that are line comments, per language, from up to 40 files each."""
    seen, lines = Counter(), {}
    for f in files:
        ext = os.path.splitext(f)[1]
        mark = COMMENT.get(ext)
        if not mark or seen[ext] >= 40:
            continue
        seen[ext] += 1
        try:
            with open(os.path.join(root, f), errors="ignore") as fh:
                body = [l.strip() for l in fh if l.strip()]
        except OSError:
            continue
        c, t = lines.get(ext, (0, 0))
        lines[ext] = (c + sum(l.startswith(mark) for l in body), t + len(body))
    return {ext: round(c / t, 3) for ext, (c, t) in lines.items() if t}


def ship_paths(root):
    out = []
    df = os.path.join(root, "Dockerfile")
    if os.path.exists(df):
        with open(df, errors="ignore") as fh:
            copies_all = any(re.match(r"\s*(COPY|ADD)\s+\.\s", l, re.I) for l in fh)
        covered = []
        di = os.path.join(root, ".dockerignore")
        if os.path.exists(di):
            with open(di) as fh:
                pats = {l.strip().rstrip("/") for l in fh}
            covered = [n for n in ("AGENTS.md", "CLAUDE.md") if n in pats]
        out.append({"file": "Dockerfile", "copies_whole_tree": copies_all, "dockerignore_covers": covered})
    return out


HEAVY_BUILD = {"pom.xml": "maven", "build.gradle": "gradle", "build.gradle.kts": "gradle",
               "docker-compose.yml": "compose", "compose.yaml": "compose", "*.sln": "dotnet"}


def runtime_hints(root, files):
    """Where this project is built, tested and deployed. Names only, never file contents."""
    base = {os.path.basename(f) for f in files}
    ci = sorted({f.split("/")[0] + "/" + f.split("/")[1] for f in files
                 if f.startswith((".github/workflows/", ".gitlab-ci", ".circleci/", ".woodpecker"))
                 and f.count("/") >= 1})
    envs = sorted({b for b in base if re.match(r"\.env\.(\w+)", b) and not b.endswith(".example")}
                  | {b for b in base if re.match(r"(application|appsettings)[-.](\w+)\.(ya?ml|properties|json)$", b)})
    return {
        "heavy_build": sorted({v for k, v in HEAVY_BUILD.items() if k in base}
                              | ({"dotnet"} if any(b.endswith(".sln") for b in base) else set())),
        "ci": ci or sorted({b for b in base if b in (".gitlab-ci.yml", "Jenkinsfile", "bitbucket-pipelines.yml")}),
        "env_files": envs,
        "deploy_files": sorted(base & {"fly.toml", "wrangler.toml", "wrangler.jsonc", "vercel.json",
                                       "netlify.toml", "render.yaml", "app.yaml", "Procfile", "kamal.yml"}),
    }


def companion(root, remote):
    """A sibling dir whose link.json names this project's remote or path."""
    parent = os.path.dirname(os.path.abspath(root))
    for d in sorted(os.listdir(parent)):
        link = os.path.join(parent, d, "link.json")
        if not os.path.isfile(link):
            continue
        try:
            with open(link) as fh:
                data = json.load(fh)
        except (OSError, ValueError):
            continue
        if (remote and data.get("remote") == remote) or os.path.abspath(root) in data.get("paths", []):
            return os.path.join(parent, d)
    return None


def main():
    root = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
    is_git = bool(git(root, "rev-parse", "--git-dir"))
    top = git(root, "rev-parse", "--show-toplevel") if is_git else root
    root = top or root
    files, extra, limited = project_files(root, is_git)
    hist = history(root) if is_git else None
    kind, evidence, stack, media = project_kind(files + extra, hist, limited)
    remote = git(root, "remote", "get-url", "origin") if is_git else ""

    agent_files = {}
    for n in AGENT_NAMES + DOC_NAMES:
        tracked = bool(is_git and git(root, "ls-files", n.rstrip("/")))
        ignored_by = ignore_source(root, n) if is_git else None
        if tracked or ignored_by or os.path.exists(os.path.join(root, n)):
            agent_files[n] = {"tracked": tracked, "ignored_by": ignored_by,
                              "present": os.path.exists(os.path.join(root, n))}

    ignored_agent = [n for n in AGENT_NAMES if is_git and ignore_source(root, n)]
    tracked_agent = [n for n, v in agent_files.items() if v["tracked"] and n in AGENT_NAMES]
    if ignored_agent:
        mode, why = "private", f"team .gitignore ignores {', '.join(ignored_agent)}"
    elif tracked_agent:
        mode, why = "open", f"tracked: {', '.join(tracked_agent)}"
    elif hist and hist["ai_trailers"]:
        mode, why = "open", f"history already shows AI use: {hist['ai_trailers']} AI co-author trailers"
    else:
        mode, why = "unknown", "no signal; ask once"

    comp = companion(root, remote) if is_git else None

    json.dump({
        "root": root, "git": is_git, "remote": remote, "kind": kind,
        "kind_evidence": evidence,
        "mode": mode, "mode_evidence": why, "stack": stack, "media_files": media,
        "history": hist, "agent_files": agent_files,
        "comment_density": comment_density(root, files), "ship": ship_paths(root),
        "runtime": runtime_hints(root, files),
        "companion": comp, "setup": "relink" if comp else "new",
    }, sys.stdout, indent=1)
    print()


if __name__ == "__main__":
    main()
