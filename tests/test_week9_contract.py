"""
tests/test_week9_contract.py

These eleven tests were not written by you and you may not change them.

The first nine run the nine clinic stage scripts from a clean outputs/clinic and ask
src/clinic_check.py whether one stage is done, the tenth checks the datasheet of Milestone 3,
and the eleventh runs the stages twice and compares every file they write. None of them asserts
a score, since your cleaning and your features are yours. make check9 prints the same verdicts
in a table, which is the quicker way to read them.

    python -m pytest -q tests/test_week9_contract.py
"""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import clinic_check as cc  # noqa: E402

OUTPUTS = ["baseline.json", "ingest_report.json", "joined.csv", "violations.csv", "clinic_clean.csv",
           "ledger.csv", "features.json", "imbalance.json", "evaluation.json", "evaluation_folds.csv",
           "slices.csv", "uniqueness.json"]


@pytest.fixture(scope="module")
def ended():
    """How each of the nine stage scripts ended, after running them in order."""
    for name in ("online_bookings_2025.csv", "phone_bookings_2025.json", "patient_register.xlsx",
                 "clinic_appointments_week1.csv"):
        if not (ROOT / "data" / "clinic" / name).exists():
            pytest.fail(f"data/clinic/{name} is missing. It is in lab_week09.zip.")
    for script in cc.SCRIPTS:
        if not (ROOT / "src" / script).exists():
            pytest.fail(f"src/{script} is missing. It is in lab_week09.zip.")
    return cc.run_scripts()


def done(ended, index):
    label, script, check = cc.STAGES[index]
    if script and ended.get(script):
        pytest.fail(f"src/{script} stopped with {ended[script]}")
    try:
        check()
    except cc.Fail as e:
        pytest.fail(str(e))
    except Exception as e:
        pytest.fail(f"could not read what the stage wrote ({type(e).__name__}: {e})")


def test_stage_1_the_first_score(ended):
    done(ended, 0)


def test_stage_2_one_row_for_each_appointment(ended):
    done(ended, 1)


def test_stage_3_the_audit(ended):
    done(ended, 2)


def test_stage_4_the_cleaning_and_its_ledger(ended):
    done(ended, 3)


def test_stage_5_the_features(ended):
    done(ended, 4)


def test_stage_6_the_imbalance(ended):
    done(ended, 5)


def test_stage_7_the_evaluation(ended):
    done(ended, 6)


def test_stage_8_the_slices(ended):
    done(ended, 7)


def test_stage_9_the_uniqueness(ended):
    done(ended, 8)


def test_the_datasheet_has_its_five_parts():
    try:
        cc.datasheet()
    except cc.Fail as e:
        pytest.fail(str(e))


def test_the_clinic_stages_are_seeded(ended):
    """The same stages twice give the same files, because every shuffle has a seed."""
    out = ROOT / "outputs" / "clinic"
    if any(ended.values()):
        pytest.fail("a stage stopped, so there are no two runs to compare. Fix that stage first.")
    first = {n: hashlib.sha256((out / n).read_bytes()).hexdigest() for n in OUTPUTS}
    again = cc.run_scripts()
    if any(again.values()):
        pytest.fail("a stage stopped on the second run.")
    second = {n: hashlib.sha256((out / n).read_bytes()).hexdigest() for n in OUTPUTS}
    differ = [n for n in OUTPUTS if first[n] != second[n]]
    assert not differ, f"two runs gave different files, {', '.join(differ)}"
