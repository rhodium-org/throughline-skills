"""Fixture tests for the wording skill's script.

tl-wording TEST-0003 to TEST-0007, TEST-0009, TEST-0015 and TEST-0017. Each runs
the real script on fixture text, a fixture page or a fixture graph and asserts
what it reports. The graph fixture of TEST-0015 needs tl on PATH.
"""
import ast
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "scripts" / "wording.py"


def wording(*args, stdin=None):
    r = subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], input=stdin,
                       text=True, capture_output=True)
    assert r.returncode in (0, 1), f"{args}: {r.returncode}\n{r.stdout}\n{r.stderr}"
    return r


def findings(out: str) -> list[tuple[str, str, str]]:
    """(where, rule, detail) for each finding line; the summary starts with '#'."""
    rows = []
    for line in out.splitlines():
        if line.startswith("#") or not line.strip():
            continue
        head = line.split("  | ", 1)[0]
        parts = head.split("  ")
        rows.append((parts[0], parts[1], "  ".join(parts[2:])))
    return rows


def rules(out: str) -> list[str]:
    return [r for _, r, _ in findings(out)]


def words(n: int) -> str:
    return " ".join(["Word"] + ["word"] * (n - 2) + ["end."])


# ── TEST-0003: no word list, and none shipped ───────────────────────────────

# tl: verifies tl-wording/TEST-0003@e80faf58cefe
def test_runs_with_no_word_list_and_checks_structure_only():
    r = wording("text", "-", stdin="The zorblax was closed by the team; nobody knew why.\n")
    assert set(rules(r.stdout)) == {"passive", "semicolon"}
    assert r.returncode == 1


# tl: verifies tl-wording/TEST-0003@e80faf58cefe
def test_the_repository_ships_no_word_list():
    skill = REPO / "skills" / "wording"
    shipped = {p.relative_to(skill).as_posix() for p in skill.rglob("*")
               if p.is_file() and "idd" not in p.relative_to(skill).parts}
    assert shipped == {"SKILL.md", "references/brief.md"}
    assert not [p for p in (REPO / "scripts").iterdir() if p.suffix in (".json", ".txt", ".csv")]


# ── TEST-0004: each profile's limit ─────────────────────────────────────────

# tl: verifies tl-wording/TEST-0004@30b535612a4d
@pytest.mark.parametrize("profile,ok,over", [("procedural", 20, 21), ("descriptive", 25, 26)])
def test_sentences_at_and_over_each_profile_limit(profile, ok, over):
    r = wording("text", "-", "--profile", profile, stdin=f"{words(ok)} {words(over)}\n")
    long = [d for _, rule, d in findings(r.stdout) if rule == "long-sentence"]
    assert long == [f"{over} words, {profile} allows {ok}"]


# ── TEST-0005: passive, perfect tense, phrasal verb ─────────────────────────

CASES = [
    ("passive", "The record was signed by the operator.", "The operator signed the record."),
    ("perfect-tense", "The operator has signed the record.", "The operator signed the record."),
    ("phrasal-verb", "The operator set up the record.", "The operator made the record."),
]


# tl: verifies tl-wording/TEST-0005@52505ee48e27
@pytest.mark.parametrize("rule,bad,good", CASES)
def test_verb_rules_report_the_matched_words_and_pass_the_rewrite(rule, bad, good):
    hit = [(r, d) for _, r, d in findings(wording("text", "-", stdin=bad).stdout)]
    assert hit and all(r == rule for r, _ in hit)
    assert all(d.lower() in bad.lower() for _, d in hit)
    assert wording("text", "-", stdin=good).returncode == 0


# ── TEST-0006: semicolon, two obligations, aside ────────────────────────────

SHAPES = [
    ("semicolon", "The page opens; the reader reads it.", "The page opens. The reader reads it."),
    ("several-obligations", "The page shall open and shall show the text.",
     "The page shall open. It shows the text."),
    ("aside", "The page opens (after a short wait) and shows the text.",
     "The page opens after a short wait and shows the text."),
]


# tl: verifies tl-wording/TEST-0006@3de818e6d250
@pytest.mark.parametrize("rule,bad,good", SHAPES)
def test_sentence_shape_rules_report_and_pass_the_rewrite(rule, bad, good):
    assert rules(wording("text", "-", stdin=bad).stdout) == [rule]
    assert wording("text", "-", stdin=good).returncode == 0


# tl: verifies tl-wording/TEST-0006@3de818e6d250
def test_a_reference_in_brackets_is_not_an_aside():
    assert wording("text", "-", stdin="The page opens (REQ-0069, TEST-0057).").returncode == 0


# ── TEST-0007: the three layers ─────────────────────────────────────────────

def glossary_dump(path: Path) -> Path:
    path.write_text(json.dumps({"items": [
        {"uid": "TERM-0001", "type": "term", "status": "ratified", "title": "posting box",
         "attrs": {"aliases": ["parcel slot"], "deprecated_names": ["mailbox"]}}]}))
    return path


# tl: verifies tl-wording/TEST-0007@cb87d71a43fe
def test_three_layers_accept_and_reject_the_right_words(tmp_path):
    general = tmp_path / "general.txt"
    general.write_text("# general words\nopen  # v, to make not closed\nshow  # v\ntext  # n\n")
    tech = tmp_path / "tech.txt"
    tech.write_text("printer  # TN: equipment\n")
    gl = glossary_dump(tmp_path / "glossary.json")
    lists = ["--words", general, "--tech", tech, "--glossary", gl]

    ok = wording("text", "-", *lists, stdin="The printer opens the posting box and shows the text.")
    assert ok.returncode == 0, ok.stdout

    out = wording("text", "-", *lists, stdin="The printer opens the mailbox and zaps the text.").stdout
    got = [(r, d) for _, r, d in findings(out)]
    assert ("unlisted", "zaps") in got
    assert ("avoid", "mailbox -> posting box") in got
    assert not [d for r, d in got if r == "unlisted" and d.lower() == "mailbox"]


# ── TEST-0009: findings name the item or the block, and the rule ────────────

# tl: verifies tl-wording/TEST-0009@c548eb8bcf88
def test_graph_findings_name_the_uid_and_the_rule(tmp_path):
    d = tmp_path / "dump.json"
    d.write_text(json.dumps({"items": [
        {"uid": "REQ-0001", "type": "requirement", "status": "proposed",
         "text": "The page shall open and shall show the text.",
         "rationale": "It was asked for; readers need it."},
        {"uid": "REQ-0002", "type": "requirement", "status": "deleted",
         "text": "The page was closed by somebody."}]}))
    got = findings(wording("graph", "--dump", d).stdout)
    assert ("REQ-0001", "several-obligations") in [(w, r) for w, r, _ in got]
    assert {"REQ-0001 rationale"} <= {w for w, _, _ in got}
    assert not [w for w, _, _ in got if w.startswith("REQ-0002")]


# tl: verifies tl-wording/TEST-0009@c548eb8bcf88
def test_page_findings_name_the_block_and_the_rule(tmp_path):
    page = tmp_path / "page.html"
    page.write_text("""<html><body>
      <p id="intro" data-text="original">The page was opened; it is old.</p>
      <p data-text="ste">The reader opens the page.</p>
      <ul><li>The list was made by the team.</li></ul>
      <pre>it was run; twice</pre>
    </body></html>""")
    got = {(w, r) for w, r, _ in findings(wording("page", page).stdout)}
    assert {("p#intro", "passive"), ("p#intro", "semicolon"), ("li[1]", "passive")} <= got
    ste = findings(wording("page", page, "--text", "ste").stdout)
    assert [w for w, _, _ in ste] == ["li[1]"]


# ── TEST-0015: the script writes nothing and signs nothing ──────────────────

# tl: verifies tl-wording/TEST-0015@5060373ad000
@pytest.mark.skipif(shutil.which("tl") is None, reason="needs tl")
def test_running_the_script_leaves_every_item_proposed_and_unsigned(tmp_path):
    root = tmp_path / "graph"
    subprocess.run(["tl", "-C", str(root), "init", "--no-demo", "--name", "fixture"],
                   check=True, capture_output=True)
    for prefix, typ, title, ground in (("INT", "intent", "A subject", None),
                                       ("REQ", "requirement", "The page shall open and shall "
                                        "show the text", "INT-0001")):
        args = ["tl", "-C", str(root), "new", prefix, "--no-interactive", "--origin", "ai",
                "--type", typ, "--title", title, "--text", f"{title}."]
        if ground:
            args += ["--ground", ground, "--attr", "priority=must"]
        subprocess.run(args, check=True, capture_output=True)
    before = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
    wording("graph", root)
    wording("words", root)
    after = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
    assert after == before
    dump = json.loads(subprocess.run(["tl", "-C", str(root), "dump", "--local"],
                                     check=True, capture_output=True, text=True).stdout)
    items = dump["items"]
    items = list(items.values()) if isinstance(items, dict) else items
    assert items and all(i["status"] == "proposed" and not i.get("ratifications") for i in items)
    assert all((i.get("attrs") or {}).get("origin") == "ai" for i in items)


# ── TEST-0017: standard library only ────────────────────────────────────────

# tl: verifies tl-wording/TEST-0017@ba6fbd121dc0
def test_the_checker_imports_only_standard_library_modules():
    tree = ast.parse(SCRIPT.read_text())
    mods = {a.name.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
    mods |= {n.module.split(".")[0] for n in ast.walk(tree)
             if isinstance(n, ast.ImportFrom) and n.module and n.level == 0}
    assert mods and mods <= set(sys.stdlib_module_names) | {"__future__"}
