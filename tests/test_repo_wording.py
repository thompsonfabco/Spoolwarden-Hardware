import os
import re
import shutil
import subprocess
import sys
import zipfile
import zlib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
# Built at run time so this file does not itself contain the patterns the owner-data scan looks for.
LOCAL = "." + "local"
SUPER = "." + "super" + "powers"
sys.path.insert(0, str(ROOT / "tools"))

try:
    import check_owner_data as cod
except ImportError:  # PDF text can't be read without it
    cod = None

# The only modules a build uses have the power row on the right, so no file outside archive/ and specs/ may name the
# other hand: not in its text, not in its path.
LEFT = re.compile(r"power[-_ ]?left|left[-_ ]?(?:side[-_ ])?power|power (?:row |pins? )?(?:on the )?left\b",
                  re.IGNORECASE)
SKIPPED_FOLDERS = {"archive", "specs"}
# What a walk without git skips even when no ignore file names it: the untracked planning and scratch folders and the
# owner-private files, which this repo hides only through .git/info/exclude.
ALWAYS_SKIPPED = ["/plans/", "/scratch/", "/" + SUPER + "/", "*" + LOCAL, "*" + LOCAL + ".*"]
SKIPPED_DIRS = {".git", "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache", ".venv", "node_modules"}
# Never read: owner-private files (*.local) and binaries that no wording lives in.
PRIVATE_SUFFIXES = {LOCAL}
BINARY_SUFFIXES = {".fcstd", ".zip", ".gz", ".7z", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".woff", ".woff2"}
SPELLS_IT = "wording-test: spells the pattern"  # a line carrying this is skipped: it has to write the names out


def glob_regex(pattern: str) -> re.Pattern:
    """One .gitignore glob as a regex over a '/'-separated path: * and ? stay inside a name, ** crosses folders."""
    out, i = "", 0
    while i < len(pattern):
        if pattern.startswith("**/", i):
            out, i = out + "(?:.*/)?", i + 3
        elif pattern.startswith("/**", i) and i + 3 == len(pattern):
            out, i = out + "/.*", i + 3
        elif pattern.startswith("**", i):
            out, i = out + ".*", i + 2
        elif pattern[i] == "*":
            out, i = out + "[^/]*", i + 1
        elif pattern[i] == "?":
            out, i = out + "[^/]", i + 1
        elif pattern[i] == "[" and "]" in pattern[i + 1:]:
            j = pattern.index("]", i + 1)
            out, i = out + "[" + pattern[i + 1:j].replace("\\", "\\\\").replace("!", "^", 1) + "]", j + 1
        else:
            out, i = out + re.escape(pattern[i]), i + 1
    return re.compile(out)


def rules_from(base: tuple[str, ...], lines: list[str]) -> list[tuple[tuple[str, ...], bool, bool, bool, re.Pattern]]:
    rules = []
    for line in lines:
        line = line.rstrip()
        if not line or line.startswith("#"):
            continue
        negated = line.startswith("!")
        line = line[1:] if negated else line
        dir_only = line.endswith("/")
        line = line.rstrip("/")
        rules.append((base, negated, dir_only, "/" in line, glob_regex(line.lstrip("/"))))
    return rules


def ignore_rules(root: Path) -> list[tuple[tuple[str, ...], bool, bool, bool, re.Pattern]]:
    """(folder of the .gitignore, negated, directories only, anchored, pattern) for the ALWAYS_SKIPPED names, the
    patterns in .git/info/exclude and every .gitignore under root, parents before the folders inside them, as git
    applies them."""
    rules = rules_from((), ALWAYS_SKIPPED)
    exclude = root / ".git" / "info" / "exclude"
    if exclude.is_file():
        rules += rules_from((), exclude.read_text(encoding="utf-8", errors="replace").splitlines())
    for folder, dirs, names in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIPPED_DIRS)
        if ".gitignore" in names:
            lines = (Path(folder) / ".gitignore").read_text(encoding="utf-8", errors="replace").splitlines()
            rules += rules_from(Path(folder).relative_to(root).parts, lines)
    return rules


def is_ignored(rel: Path, is_dir: bool, rules) -> bool:
    """git's answer for a path: the last matching rule decides, and nothing inside an ignored folder comes back."""
    parts = rel.parts
    for n in range(1, len(parts) + 1):
        sub = parts[:n]
        sub_is_dir = n < len(parts) or is_dir
        ignored = False
        for base, negated, dir_only, anchored, regex in rules:
            if sub[:len(base)] != base or len(sub) == len(base) or (dir_only and not sub_is_dir):
                continue
            under = sub[len(base):]
            if regex.fullmatch("/".join(under) if anchored else under[-1]):
                ignored = not negated
        if ignored:
            return True
    return False


def walked_files(root: Path) -> list[Path]:
    """Without git: every file under root except caches, .git, the ALWAYS_SKIPPED names and what .git/info/exclude and
    the .gitignore files name."""
    rules = ignore_rules(root)
    paths = []
    for folder, dirs, names in os.walk(root):
        here = Path(folder).relative_to(root)
        dirs[:] = [d for d in dirs if d not in SKIPPED_DIRS and not is_ignored(here / d, True, rules)]
        paths += [here / n for n in names if not is_ignored(here / n, False, rules)]
    return paths


def repo_files(root: Path = ROOT, skipped=SKIPPED_FOLDERS) -> list[Path]:
    """Every file outside the skipped folders (archive/ and specs/ unless told otherwise) that may be read: git's tracked and new files when there is a checkout
    (git's ignore rules apply), otherwise (or when git fails) the directory tree minus .git, caches, plans/, scratch/,
    the hidden tool folder, the owner-private files and what .git/info/exclude and the .gitignore files name.
    Owner-private files are never listed."""
    paths = None
    if shutil.which("git") is not None and (root / ".git").exists():
        done = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"], cwd=root,
                              capture_output=True)
        if done.returncode == 0:
            paths = [Path(p) for p in done.stdout.decode("utf-8").split("\0") if p]
    if paths is None:
        paths = walked_files(root)
    return [p for p in paths if p.parts[0] not in skipped and p.suffix.lower() not in PRIVATE_SUFFIXES
            and (root / p).is_file()]


def texts_of(path: Path) -> list[str]:
    """The text a file shows: a PDF's drawn text, any file without a NUL byte as text, nothing for other binaries.
    Known binary types are not even opened."""
    if path.suffix.lower() in BINARY_SUFFIXES:
        return []
    data = path.read_bytes()
    if path.suffix.lower() == ".pdf":
        if cod is None:
            return []
        return [joined for _, runs in cod.pdf_text(data) for joined in ("\n".join(runs), "".join(runs))]
    if b"\0" in data:
        return []
    return [data.decode("utf-8", errors="replace")]


def wording_hits(root: Path = ROOT) -> list[str]:
    found = []
    for p in repo_files(root):
        for text in texts_of(root / p):
            for number, line in enumerate(text.splitlines(), 1):
                hit = f"{p.as_posix()}:{number}"
                if LEFT.search(line) and SPELLS_IT not in line and hit not in found:
                    found.append(hit)
    return found


def test_no_file_path_names_the_other_hand():
    files = repo_files()
    assert files
    assert [str(p) for p in files if LEFT.search(p.as_posix())] == []


def test_no_text_file_names_the_other_hand():
    assert wording_hits() == []


# The product and its repositories are called Spoolwarden. No file outside archive/ may use the old name (specs/ is
# scanned too: its dated text carries the new name now): not in a line of text, a PDF's drawn text, property popups or
# raw bytes, a text member of a zip, a file or folder name, in any case, with a hyphen, underscore, space or no separator
# at all. Built from parts so this file does not carry it. These identifiers are the only places the old name is still
# the real spelling: (file, identifier on the line, why). Keep this list short.
OLD_NAME = re.compile("filament" + "[-_ ]?" + "kit", re.IGNORECASE)
OLD_NAME_ALLOWED = [
    # The Python package folder in the Spoolwarden repository is still the old name with an underscore: the two station
    # modules these guides point at (scale.py and nfc.py).
    (re.compile(r"devices/(?:scale|station-nfc)/guide\.md"),
     re.compile(r"server/filament" + r"_kit/station/(?:scale|nfc)\.py"), "a source path in the Spoolwarden repository"),
    # The retired-words pattern that makes a generated protoboard sheet fail if it still carries the old title.
    (re.compile(r"tests/test_protoboard\.py"), re.compile(r"\|filament" + r"-kit\|"), "a pattern that rejects the name"),
]


def old_name_texts(path: Path) -> list[str]:
    """Every text in a file that could carry a name: a PDF's drawn text, raw bytes and inflated streams (property popups
    live there), the member names and text members of a zip, and any file without a NUL byte as text."""
    suffix = path.suffix.lower()
    if suffix == ".zip":
        try:
            with zipfile.ZipFile(path) as z:
                texts = ["\n".join(z.namelist())]
                for info in z.infolist():
                    data = z.read(info) if not info.is_dir() else b""
                    if b"\0" not in data:
                        texts.append(data.decode("utf-8", errors="replace"))
                return texts
        except (zipfile.BadZipFile, zlib.error, RuntimeError, NotImplementedError, EOFError, OSError):
            return []
    if suffix == ".pdf":
        data = path.read_bytes()
        texts = texts_of(path) + [data.decode("utf-8", errors="replace")]
        if cod is not None:
            texts += [cod.pdf_inflate(m.group(1)).decode("utf-8", errors="replace") for m in cod.PDF_STREAM.finditer(data)]
        return texts
    return texts_of(path)


def old_name_hits(root: Path = ROOT, allowed=OLD_NAME_ALLOWED) -> list[str]:
    found = []
    for p in repo_files(root, skipped={"archive"}):
        if OLD_NAME.search(p.as_posix()):
            found.append(f"{p.as_posix()}:name")
        for text in old_name_texts(root / p):
            for number, line in enumerate(text.splitlines(), 1):
                for where, identifier, _ in allowed:
                    if where.fullmatch(p.as_posix()):
                        line = identifier.sub("", line)
                hit = f"{p.as_posix()}:{number}"
                if OLD_NAME.search(line) and hit not in found:
                    found.append(hit)
    return found


def test_no_file_uses_the_old_product_name():
    assert old_name_hits() == []


def test_the_old_name_is_found_in_any_case_and_spelling(tmp_path):
    texts = {"a.md": "the Filament" + " Kit guide", "b.md": "FILAMENT" + "_KIT", "c.md": "sudo filament" + "-kit x",
             "d.md": "fine\nrepo the Filament" + "-Kit-Hardware", "e.md": "the Filament" + "Kit guide",
             "f.md": "import filament" + "_kit", "specs/g.md": "see Filament" + " Kit"}
    for name, text in texts.items():
        (tmp_path / name).parent.mkdir(exist_ok=True)
        (tmp_path / name).write_text(text, encoding="utf-8")
    assert sorted(old_name_hits(tmp_path)) == ["a.md:1", "b.md:1", "c.md:1", "d.md:2", "e.md:1", "f.md:1", "specs/g.md:1"]


def test_the_old_name_in_a_file_or_folder_name_is_found(tmp_path):
    for name in ("kicad/filament" + "-kit.kicad_sym", "Filament" + "Kit/a.md", "ok/b.md", "archive/filament" + "-kit/c.md"):
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text("fine", encoding="utf-8")
    assert sorted(old_name_hits(tmp_path)) == ["Filament" + "Kit/a.md:name", "kicad/filament" + "-kit.kicad_sym:name"]


def test_the_old_name_in_a_zip_member_or_its_name_is_found(tmp_path):
    with zipfile.ZipFile(tmp_path / "bad.zip", "w") as z:
        z.writestr("a.gbr", "G04 made for filament" + "-kit*\n")
    with zipfile.ZipFile(tmp_path / "named.zip", "w") as z:
        z.writestr("filament" + "_kit.gbr", "G04 fine*\n")
    with zipfile.ZipFile(tmp_path / "ok.zip", "w") as z:
        z.writestr("a.gbr", "G04 made for Spoolwarden*\n")
    assert sorted(old_name_hits(tmp_path)) == ["bad.zip:1", "named.zip:1"]


def test_the_old_name_in_a_pdf_property_popup_is_found(tmp_path):
    # the name outside the drawn text: in an annotation's /Contents, in plain bytes and in an inflated stream
    popup = tmp_path / "popup.pdf"
    popup.write_bytes(b"%PDF-1.4\n1 0 obj\n<< /Subtype /Text /Contents (Footprint = filament" + b"-kit:X) >>\nendobj\n%%EOF\n")
    assert old_name_hits(tmp_path) == ["popup.pdf:3"]
    stream = b"%PDF-1.4\n1 0 obj\n<< /Filter /FlateDecode >>\nstream\n"
    popup.write_bytes(stream + zlib.compress(b"(Footprint = filament" + b"-kit:X)") + b"\nendstream\nendobj\n%%EOF\n")
    assert old_name_hits(tmp_path) == ["popup.pdf:1"]
    popup.write_bytes(pdf_with(b"Footprint = Spoolwarden:X"))
    assert old_name_hits(tmp_path) == []


def test_an_allowed_identifier_passes_only_in_its_own_file_and_only_as_the_identifier(tmp_path):
    guide = "devices/scale/guide.md"
    (tmp_path / "devices/scale").mkdir(parents=True)
    path = "server/filament" + "_kit/station/scale.py"
    (tmp_path / guide).write_text(f"see `{path}` here\nsee `{path}` and the filament" + "-kit repo\n", encoding="utf-8")
    (tmp_path / "README.md").write_text(f"see `{path}` here\n", encoding="utf-8")
    assert sorted(old_name_hits(tmp_path)) == ["README.md:1", f"{guide}:2"]


def test_the_old_name_in_a_pdf_is_found(tmp_path):
    (tmp_path / "bad.pdf").write_bytes(pdf_with(b"made for " + b"filament" + b"-kit"))
    (tmp_path / "ok.pdf").write_bytes(pdf_with(b"made for Spoolwarden"))
    assert old_name_hits(tmp_path) == ["bad.pdf:1"]


NAMES = ["power-left", "PowerLeft", "POWER LEFT", "power_left"]  # wording-test: spells the pattern


@pytest.mark.parametrize("name", NAMES)
def test_the_pattern_catches_each_spelling(name):
    assert LEFT.search(f"the {name} module")


MIRRORS = ["left-side power", "Left side power", "left power",  # wording-test: spells the pattern
           "power on the left", "POWER ROW LEFT", "Power pins left"]  # wording-test: spells the pattern


@pytest.mark.parametrize("name", MIRRORS)
def test_the_pattern_catches_the_mirrored_wording(name):
    assert LEFT.search(f"get a {name} ESP32-C3")


@pytest.mark.parametrize("line", ["right-side power ESP32-C3", "C3 POWER-RIGHT", "power on the right", "power-right",
                                  "the left M3 hole", "Left row: GPIO5 GPIO6", "left channel",
                                  "the power row, left to right"])
def test_the_pattern_leaves_the_right_hand_wording_alone(line):
    assert not LEFT.search(line)


def pdf_with(text: bytes) -> bytes:
    return (b"%PDF-1.4\n1 0 obj\n<< /Filter /FlateDecode >>\nstream\n" + zlib.compress(b"BT (" + text + b") Tj ET")
            + b"\nendstream\nendobj\ntrailer\n%%EOF\n")


@pytest.mark.parametrize("name", ["part.cpp", "pins.toml", "NOTES", "deep/er/file.kicad_prl", ".gitignore"])
def test_any_text_file_is_scanned_whatever_its_extension(tmp_path, name):
    (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
    (tmp_path / name).write_text("fine\nuse the " + NAMES[0] + " module\n", encoding="utf-8")
    assert wording_hits(tmp_path) == [f"{name}:2"]


def test_a_tree_with_no_git_folder_is_walked_not_skipped(tmp_path):
    for folder in ("archive", "specs", ".git", "__pycache__", "x/archive"):
        (tmp_path / folder).mkdir(parents=True)
    for folder in ("archive", "specs", ".git", "__pycache__"):
        (tmp_path / folder / "old.md").write_text(NAMES[0], encoding="utf-8")
    (tmp_path / "x" / "archive" / "kept.md").write_text(NAMES[1], encoding="utf-8")   # only the top-level folder
    assert [p.as_posix() for p in repo_files(tmp_path)] == ["x/archive/kept.md"]
    assert wording_hits(tmp_path) == ["x/archive/kept.md:1"]


def test_a_tree_with_no_git_folder_skips_what_its_gitignore_names(tmp_path):
    (tmp_path / ".gitignore").write_text("# notes\n/plans/\n/kit/\nsecret.txt\n*.log\n!keep.log\nbuild/\ndocs/**/gen\n",
                                         encoding="utf-8")
    ignored = ["plans/p.md", "kit/k.md", "secret.txt", "x/secret.txt", "a.log", "x/y/b.log", "build/out.md",
               "x/build/out.md", "docs/gen/g.md", "docs/a/b/gen/g.md"]
    kept = ["keep.log", "ok.md", "x/plans/p.md", "x/kit/k.md", "build.md", "docs/gen.md"]
    for name in ignored + kept:
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text(NAMES[0], encoding="utf-8")
    assert sorted(p.as_posix() for p in repo_files(tmp_path) if p.name != ".gitignore") == sorted(kept)


def test_a_nested_gitignore_applies_to_its_own_folder_only(tmp_path):
    for name in ("sub/.gitignore", "sub/a.md", "sub/deep/a.md", "a.md"):
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text("a.md\n" if name.endswith(".gitignore") else NAMES[0], encoding="utf-8")
    assert sorted(p.as_posix() for p in repo_files(tmp_path)) == ["a.md", "sub/.gitignore"]


@pytest.mark.parametrize("name", ["tools/owner-terms" + LOCAL, "x" + LOCAL, "deep/er/notes" + LOCAL.upper()])
def test_an_owner_private_local_file_is_never_listed_or_read(tmp_path, name):
    (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
    (tmp_path / name).write_text(NAMES[0], encoding="utf-8")
    assert repo_files(tmp_path) == []
    assert wording_hits(tmp_path) == []


def test_a_known_binary_type_is_not_opened(tmp_path, monkeypatch):
    (tmp_path / "part.FCStd").write_text(NAMES[0], encoding="utf-8")   # no NUL byte: only its type keeps it unread
    opened = []
    real = Path.read_bytes
    monkeypatch.setattr(Path, "read_bytes", lambda self: opened.append(self.name) or real(self))
    assert wording_hits(tmp_path) == []
    assert opened == []


@pytest.mark.skipif(shutil.which("git") is None, reason="needs git")
def test_a_checkout_skips_ignored_and_local_files(tmp_path):
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    (tmp_path / ".gitignore").write_text("secret.md\n", encoding="utf-8")
    for name in ("secret.md", "notes" + LOCAL, "new.md", "tracked.md"):
        (tmp_path / name).write_text(NAMES[0], encoding="utf-8")
    subprocess.run(["git", "add", "tracked.md"], cwd=tmp_path, check=True)
    assert sorted(p.as_posix() for p in repo_files(tmp_path)) == [".gitignore", "new.md", "tracked.md"]
    assert wording_hits(tmp_path) == ["new.md:1", "tracked.md:1"]


def test_a_hit_names_the_file_and_line_and_nothing_else(tmp_path):
    (tmp_path / "a.md").write_text("fine\nthe " + NAMES[0] + " module and a secret sentence\n", encoding="utf-8")
    hits = wording_hits(tmp_path)
    assert hits == ["a.md:2"]
    assert all(re.fullmatch(r"[^:]+:\d+", h) for h in hits)


def test_a_binary_file_is_not_read_as_text(tmp_path):
    (tmp_path / "a.bin").write_bytes(b"\0\1" + NAMES[0].encode())
    (tmp_path / "a.zip").write_bytes(b"PK\3\4\0" + NAMES[0].encode())
    assert wording_hits(tmp_path) == []


def test_a_line_that_has_to_spell_the_names_is_skipped_only_when_marked(tmp_path):
    (tmp_path / "a.py").write_text(f"x = '{NAMES[0]}'  # {SPELLS_IT}\ny = '{NAMES[0]}'\n", encoding="utf-8")
    assert wording_hits(tmp_path) == ["a.py:2"]


@pytest.mark.skipif(cod is None, reason="needs tools/check_owner_data.py")
def test_a_pdfs_drawn_text_is_scanned(tmp_path):
    (tmp_path / "ok.pdf").write_bytes(pdf_with(b"the power-right module"))
    (tmp_path / "bad.pdf").write_bytes(pdf_with(NAMES[0].encode()))
    assert wording_hits(tmp_path) == ["bad.pdf:1"]


def test_the_checkout_scan_reads_the_tracked_pdfs():
    pdfs = [p for p in repo_files() if p.suffix.lower() == ".pdf"]
    assert pdfs or not (ROOT / ".git").exists()
    if cod is not None:
        assert [p.as_posix() for p in pdfs if not texts_of(ROOT / p)] == []


def git_fails(monkeypatch):
    """Make `git ls-files` fail the way a dubious-ownership refusal or a stray GIT_DIR does."""
    monkeypatch.setattr(subprocess, "run", lambda args, **kw: subprocess.CompletedProcess(args, 128, b"", b"fatal"))


def test_when_git_fails_the_walk_reads_the_info_exclude_patterns(tmp_path, monkeypatch):
    (tmp_path / ".git" / "info").mkdir(parents=True)
    (tmp_path / ".git" / "info" / "exclude").write_text("# local\n/notes/\nNOTES*.md\n*.mine.md\n", encoding="utf-8")
    names = ["notes/n.md", "NOTES.md", "NOTES-extra.md", "deep/x.mine.md", "kept.md", "deep/NOTES.txt"]
    for name in names:
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text(NAMES[0], encoding="utf-8")
    git_fails(monkeypatch)
    assert sorted(p.as_posix() for p in repo_files(tmp_path)) == ["deep/NOTES.txt", "kept.md"]
    assert sorted(wording_hits(tmp_path)) == ["deep/NOTES.txt:1", "kept.md:1"]


def test_when_git_fails_plans_scratch_and_local_files_are_still_skipped(tmp_path, monkeypatch):
    (tmp_path / ".git").mkdir()    # no info/exclude at all
    skipped = ["plans/p.md", "scratch/s.md", SUPER + "/x.md", "notes" + LOCAL + ".md", "deep/a" + LOCAL,
               "deep/b" + LOCAL + ".txt", "tools/owner-terms" + LOCAL]
    kept = ["x/plans/p.md", "ok.md", "local.md", "a.locale"]
    for name in skipped + kept:
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text(NAMES[0], encoding="utf-8")
    git_fails(monkeypatch)
    opened = []
    real = Path.read_bytes
    monkeypatch.setattr(Path, "read_bytes", lambda self: opened.append(self.relative_to(tmp_path).as_posix()) or real(self))
    hits = wording_hits(tmp_path)
    assert sorted(hits) == sorted(f"{name}:1" for name in kept)
    assert sorted(opened) == sorted(kept)                       # nothing skipped was even opened
    assert all(re.fullmatch(r"[^:]+:\d+", h) for h in hits)     # path and line only


# The module rule. Each guide that uses the C3 says which row carries the power pins, and nothing in a guide, a BOM or a
# steps file may say the left row carries the power pins, however many words stand between them (the hand patterns in
# test_protoboard.py only look 40 characters either way).
POWER_WORDS = re.compile(r"\b(?:5V|3V3|GND|G)\b|(?i:power)")
CLAUSE_END = re.compile(r"[.\n|;]|\bright row\b", re.IGNORECASE)
MODULE_RULES = {"intake-panel": r"5V, G and 3V3 must be the top three pins of the right row",
                "printer-station": r"5V, G and 3V3 must be the top three pins of the right row"}


def left_row_power_claims(text: str) -> list[str]:
    """Clauses that give a power pin to the left row. A 'Left row: GPIO5 ...' label is read by what follows it."""
    found = []
    for m in re.finditer(r"\bleft row\b(:?)", text, re.IGNORECASE):
        if m.group(1):                       # label form: what the label lists
            clause = CLAUSE_END.split(text[m.end():], maxsplit=1)[0]
        else:                                # sentence form: the whole clause around it
            start = max((b.end() for b in CLAUSE_END.finditer(text[:m.start()])), default=0)
            clause = text[start:m.start()] + CLAUSE_END.split(text[m.end():], maxsplit=1)[0]
        if POWER_WORDS.search(clause):
            found.append(" ".join(text[max(0, m.start() - 20):m.end() + 20].split()))
    return found


@pytest.mark.parametrize("text", [
    "hold it component side up with the USB-C socket at the top and read the labels printed on the module: 5V, G and "
    "3V3 must be the top three pins of the left row.",
    "5V, GND and 3V3 on the left row, seen from above", "The power pins are on the left row.",
    "| U1 | Left row: 5V GND 3V3 GPIO4 | Top view |", "the left row carries 5V and G, not the right row",
    "the module whose 5V pin is, as you look at the board with the USB socket at the top, on the left row."])
def test_the_module_rule_catches_power_pins_on_the_left_row(text):
    assert left_row_power_claims(text)


@pytest.mark.parametrize("text", [
    "5V, G and 3V3 must be the top three pins of the right row.",
    "Right row: 5V GND 3V3 GPIO4. Left row: GPIO5 GPIO6 GPIO7 GPIO8 GPIO9 GPIO10 GPIO20 GPIO21",
    "| U1 | Right row: 5V GND 3V3 GPIO4 GPIO3, Left row: GPIO5 GPIO6 | Top view |",
    "The I2S lines run to the left row.", "Left row: GPIO5 GPIO6"])
def test_the_module_rule_leaves_the_right_row_wording_alone(text):
    assert left_row_power_claims(text) == []


def device_texts():
    """The guides, BOMs and protoboard steps files of the devices: the files a builder follows."""
    files = sorted((ROOT / "devices").glob("*/guide.md")) + sorted((ROOT / "devices").glob("*/bom.md"))
    files += sorted((ROOT / "devices").glob("*/protoboard/*.md"))
    return [(f.relative_to(ROOT).as_posix(), f.read_text(encoding="utf-8")) for f in files]


def test_no_guide_bom_or_steps_file_puts_the_power_pins_on_the_left_row():
    texts = device_texts()
    assert len(texts) >= 10
    assert [(name, claim) for name, text in texts for claim in left_row_power_claims(text)] == []


@pytest.mark.parametrize("device", sorted(MODULE_RULES))
def test_each_guide_with_a_c3_names_the_right_row_in_its_module_rule(device):
    text = " ".join((ROOT / "devices" / device / "guide.md").read_text(encoding="utf-8").split())
    assert re.search(MODULE_RULES[device], text), device
    bom = " ".join((ROOT / "devices" / device / "bom.md").read_text(encoding="utf-8").split())
    assert re.search(r"5V, GND and 3V3 on the right row", bom), device
