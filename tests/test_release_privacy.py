"""Keep the approved private research disposition out of the public candidate."""
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_private_publication_paths_are_absent():
    private_paths = [
        "DIYSolar.md", "Reddit.md", "peak_shaver_original.py",
        "docs/ac500-ui-screens.zip", "docs/whitepaper-brief.md",
        "docs/winter-2026-findings.md", "docs/winter-offpeak-handoff.md",
        "docs/analysis-plan.md", "docs/notes.md", "docs/original-idea.md",
        "docs/performance-tracking-plan.md", "docs/verification-checklist.md",
        "docs/weekend-test-2026-11-20.md",
    ]
    assert not [name for name in private_paths if (ROOT / name).exists()]
    for directory in (ROOT / "docs/archive", ROOT / "docs/whitepaper"):
        assert not directory.exists() or not any(p.is_file() for p in directory.rglob("*"))


def test_download_markers_are_absent_from_public_directories():
    paths = list(ROOT.glob("*"))
    for directory in ("docs", "blueprints", "custom_components"):
        paths.extend((ROOT / directory).rglob("*"))
    assert not [p for p in paths if p.name.endswith("Zone.Identifier")]
