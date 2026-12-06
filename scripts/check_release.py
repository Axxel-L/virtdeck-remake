#!/usr/bin/env python3
"""Release consistency checks for the VirtDeck remake.

Stdlib only, so it runs on a bare CI runner (`python3`).

Checks:
1. versions      pyproject / __init__ / README agree.
2. ci-matrix     tests cover the Python floor and stay a subset of classifiers.
3. i18n          translation JSON files are in key parity and complete.
4. workflows     total workflow LOC < 250; no upstream private infrastructure.
5. attribution   GPL license, upstream link, HeroIcons MIT notice.
6. artifacts     macOS spec/icon/docs and the HeroIcons manifest exist.

Exit 0 = all checks passed, 1 = at least one failure.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
LOC_BUDGET = 250
UPSTREAM_MARKERS = ("repo.mclure.ru", "mclure.ru", "117DEABD3EA48810B219BA6B401F700FB97DE8B8")

failures: list[str] = []


def fail(msg: str) -> None:
    failures.append(msg)
    print("FAIL  " + msg)


def ok(msg: str) -> None:
    print("ok    " + msg)


def read(relpath: str) -> str:
    return (REPO / relpath).read_text(encoding="utf-8")


def normalize_version(version: str) -> str:
    """Normalize tag/dev spellings to PEP 440 for release matching."""
    value = version.strip()
    if value.startswith("v"):
        value = value[1:]
    if re.fullmatch(r"\d+\.\d+\.\d+-dev", value):
        value = value[:-4] + ".dev0"
    return value


def check_versions() -> str:
    pyproject = read("pyproject.toml")
    match = re.search(r'^version\s*=\s*"([^"]+)"', pyproject, re.M)
    if not match:
        fail("pyproject.toml: [project] version not found")
        return "unknown"
    version = match.group(1)

    init = read("virtdeck/__init__.py")
    match = re.search(r'^__version__\s*=\s*"([^"]+)"', init, re.M)
    if not match or match.group(1) != version:
        fail(f"virtdeck/__init__.py __version__ "
             f"({match.group(1) if match else 'missing'}) != pyproject {version}")
    else:
        ok(f"pyproject.toml and __init__.py agree on {version}")

    readme = read("README.md")
    documented = set(re.findall(r"\*\*Version ([0-9A-Za-z.+-]+)\*\*", readme))
    normalized_readme = {normalize_version(v) for v in documented}
    normalized_version = normalize_version(version)
    if normalized_readme != {normalized_version}:
        fail(f"README version marker {sorted(documented)} != {version}")
    else:
        ok(f"README references the current version {version}")
    return version


def check_ci_matrix() -> None:
    pyproject = read("pyproject.toml")
    classifiers = set(re.findall(
        r'"Programming Language :: Python :: (3\.\d+)"', pyproject))
    match = re.search(r'requires-python\s*=\s*">=(\d+\.\d+)"', pyproject)
    floor = match.group(1) if match else None

    ci = read(".github/workflows/ci.yml")
    matrices = [
        set(re.findall(r"'(\d+\.\d+)'", block))
        for block in re.findall(r"python-version:\s*\[([^\]]*)\]", ci)
    ]
    if not matrices:
        fail("ci.yml: no python-version matrix found")
        return
    if not classifiers:
        fail("pyproject.toml: no versioned Python classifiers")
        return

    for matrix in matrices:
        if not matrix:
            fail("ci.yml: empty python-version matrix")
            continue
        if matrix != matrices[0]:
            fail(f"ci.yml: matrices differ: {sorted(matrix)} vs "
                 f"{sorted(matrices[0])}")
        if not matrix <= classifiers:
            fail(f"ci.yml matrix {sorted(matrix)} is not a subset of declared "
                 f"support {sorted(classifiers)}")
        if floor and floor not in matrix:
            fail(f"requires-python floor {floor} is missing from the CI matrix")
        if matrix == classifiers:
            fail("ci.yml tests every declared version; keep only edge versions "
                 f"({sorted(classifiers)}) to stay under the CI budget")
    else:
        if matrices[0] and floor in matrices[0] and matrices[0] <= classifiers:
            ok(f"CI edge matrix {sorted(matrices[0])} covers the floor "
               f"{floor} within declared support")

    for job in ("macos-smoke", "release-checks"):
        if job not in ci:
            fail(f"ci.yml: {job} job is missing")
        else:
            ok(f"ci.yml: {job} present")


def check_i18n() -> None:
    i18n_dir = REPO / "virtdeck" / "ui" / "i18n"
    json_langs = {p.stem for p in i18n_dir.glob("*.json")}
    init = read("virtdeck/ui/i18n/__init__.py")

    match = re.search(r"_JSON_LANGS\s*=\s*\{([^}]*)\}", init)
    registry = set(re.findall(r'"(\w+)"', match.group(1))) if match else set()
    if not match or registry != json_langs:
        fail(f"i18n/_JSON_LANGS {sorted(registry)} != JSON files "
             f"{sorted(json_langs)}")
    else:
        ok(f"i18n: _JSON_LANGS matches the {len(json_langs)} JSON files")

    match = re.search(r"_SUPPORTED_LANGUAGES\s*=\s*\{(.*?)\}", init, re.S)
    supported = set(re.findall(r'"(\w+)":', match.group(1))) if match else set()
    if not match or supported != {"en"} | json_langs:
        fail(f"i18n/_SUPPORTED_LANGUAGES {sorted(supported)} != en + JSON files")
    else:
        ok("i18n: _SUPPORTED_LANGUAGES covers en + every shipped JSON")

    keysets: dict[str, set] = {}
    for path in sorted(i18n_dir.glob("*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001 - report any parse failure
            fail(f"i18n/{path.name}: not valid JSON: {exc}")
            continue
        keysets[path.stem] = set(data)
        empty = [k for k, v in data.items() if not str(v).strip()]
        if empty:
            fail(f"i18n/{path.name}: empty translations: {sorted(empty)[:5]}")
    if keysets:
        ref = keysets.get("ru") or next(iter(keysets.values()))
        broken = [lang for lang, keys in keysets.items() if keys != ref]
        if broken:
            for lang in broken:
                missing = sorted(ref - keysets[lang])[:5]
                extra = sorted(keysets[lang] - ref)[:5]
                fail(f"i18n parity: {lang} vs ru — missing {missing}, "
                     f"extra {extra}")
        else:
            ok(f"i18n: {len(keysets)} JSON files in parity "
               f"({len(ref)} keys each)")


def check_workflows() -> None:
    workflow_dir = REPO / ".github" / "workflows"
    files = sorted(workflow_dir.glob("*.yml"))
    loc = sum(len(p.read_text(encoding="utf-8").splitlines()) for p in files)
    if loc >= LOC_BUDGET:
        fail(f"workflows: {loc} LOC >= budget {LOC_BUDGET}")
    else:
        ok(f"workflows: {loc} LOC < budget {LOC_BUDGET} ({len(files)} files)")

    combined = "\n".join(p.read_text(encoding="utf-8") for p in files)
    for marker in UPSTREAM_MARKERS:
        if marker in combined:
            fail(f"workflows: upstream private infrastructure reference {marker!r}")
    if "repo-packages" in combined:
        fail("workflows: repo-packages must not be a CI workflow")
    if not (workflow_dir / "docs.yml").is_file():
        fail("workflows: docs.yml is missing (docs-only path needs its own job)")
    else:
        ok("workflows: no upstream infrastructure references")


def check_attribution() -> None:
    readme = read("README.md")
    if "mcluremail/virtdeck" not in readme:
        fail("README.md: upstream attribution link is missing")
    else:
        ok("README.md: upstream attribution present")
    license_text = read("LICENSE")
    if "GNU GENERAL PUBLIC LICENSE" not in license_text or "Version 3" not in license_text:
        fail("LICENSE: GPL-3.0 text missing")
    else:
        ok("LICENSE: GPL-3.0 present")
    notices = read("docs/THIRD-PARTY-NOTICES.md")
    if "HeroIcons" not in notices or "MIT" not in notices:
        fail("docs/THIRD-PARTY-NOTICES.md: HeroIcons MIT notice missing")
    else:
        ok("docs/THIRD-PARTY-NOTICES.md: HeroIcons MIT notice present")


def check_artifacts() -> None:
    required = [
        "packaging/virtdeck-macos.spec",
        "packaging/virtdeck.icns",
        "docs/BUILD_MACOS.md",
        "docs/REBUILD_PLAN.md",
        "virtdeck/ui/icons/heroicons/manifest.json",
    ]
    for rel in required:
        if not (REPO / rel).is_file():
            fail(f"missing build/release artifact: {rel}")
    if all((REPO / rel).is_file() for rel in required):
        ok("macOS build inputs, docs, and the HeroIcons manifest exist")

    manifest = json.loads(read("virtdeck/ui/icons/heroicons/manifest.json"))
    if manifest.get("license") != "MIT" or not manifest.get("version"):
        fail("HeroIcons manifest: version/license missing")
    else:
        ok(f"HeroIcons manifest records v{manifest['version']} (MIT)")


def main() -> int:
    print(f"Release checks in {REPO}\n")
    version = check_versions()
    if len(sys.argv) > 1:
        if sys.argv[1] != "--tag" or len(sys.argv) != 3:
            fail("usage: scripts/check_release.py [--tag vX.Y.Z]")
        else:
            tag = sys.argv[2]
            if normalize_version(tag) != normalize_version(version):
                fail(f"tag {tag} does not match project version {version}")
            else:
                ok(f"tag {tag} matches project version {version}")
    check_ci_matrix()
    check_i18n()
    check_workflows()
    check_attribution()
    check_artifacts()

    print()
    if failures:
        print(f"{len(failures)} failure(s)")
        return 1
    print("all release consistency checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
