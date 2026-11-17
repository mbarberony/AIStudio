"""
test_deploy_exclude.py — regression guard for `exclude:` on a manifest glob entry (deploy_ops 3.17.0).

A broad route that names what it does NOT take must send a cover letter to its own folder
whatever the line order, and must still take an ordinary prep document.
"""
import importlib.util
import os
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("deploy_ops", REPO / "scripts/urc/deploy_ops.py")
d = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(d)

BROAD = {"type": "glob_latest", "glob": "JOB - PREP - *.docx", "exclude": "* - Cover Letter - *",
         "deploy_to": "meta/job_hunting/call_prep/", "status": "current"}
NARROW = {"type": "glob_latest", "glob": "job_hunting/cover_letters/JOB - PREP - * - Cover Letter - *",
          "deploy_to": "meta/job_hunting/cover_letters/", "status": "current"}

LETTER = "JOB - PREP - AXA XL - Chief Enterprise Architect - Cover Letter - 2026-09-06.docx"
PREP = "JOB - PREP - AXA XL - Leyla Delic - 2026-09-23.docx"


def test_entry_excludes_matches_basename():
    assert d.entry_excludes(BROAD, LETTER)
    assert not d.entry_excludes(BROAD, PREP)


def test_exclude_accepts_a_list_and_absence():
    assert d.entry_excludes({"exclude": ["x*", "*Letter*"]}, "a Letter b")
    assert not d.entry_excludes({}, LETTER)


def test_broad_route_alone_does_not_take_a_cover_letter():
    # BROAD placed FIRST: before 3.17.0 it would have won and sent the letter to call_prep/.
    man = {"entries": [BROAD, NARROW]}
    assert d.find_in_manifest(LETTER, man) is not None
    dest = os.path.dirname(str(d.find_in_manifest(LETTER, man)))
    assert dest.endswith("cover_letters")
    assert os.path.dirname(str(d.find_in_manifest(PREP, man))).endswith("call_prep")
