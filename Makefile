# SPC5002 has one Makefile, and it grows with the repository because each week's
# zip replaces it with a longer version of itself.
#
# Every target you have ever been given still works, and this matters because
# the Week 12 check clones your repository and runs `make setup && make run`,
# where `make run` was a Week 1 target.
#
# If you cannot say what a target does, ask a demonstrator in the Friday lab.

PY := python

# The command `python` exists only once the virtual environment is activated, and
# the check below falls back to `python3` when it is missing, since otherwise make
# prints "python: No such file or directory", which does not tell you that the
# fix is `source .venv/bin/activate`.
ifeq (,$(shell command -v $(PY) 2>/dev/null))
  ifneq (,$(shell command -v python3 2>/dev/null))
    PY := python3
  endif
endif

.PHONY: help setup test clean verify run ingest profile check agree clean-data leak-lab features encoding-lab imbalance evaluate clinic clinic-baseline clinic-scan clinic-ingest clinic-audit clinic-clean clinic-features clinic-imbalance clinic-evaluate clinic-slices clinic-unique check9

help:
	@echo "make run          run the Week 1 script, write outputs/metrics.json"
	@echo "make ingest       read the three sources, join, write the report and the joined table"
	@echo "make profile      profile both datasets, write outputs/profile.json"
	@echo "make check        run your constraints, write outputs/violations.csv"
	@echo "make agree        code the ten comments on your own, in silence"
	@echo "make clean-data   run your cleaning, write outputs/orders_clean.csv and the ledger"
	@echo "make leak-lab     clean, then the two Week 4 measurements, write outputs/leak_lab.json"
	@echo "make features     fit the feature pipeline, score it with and without dates, write outputs/features.json"
	@echo "make encoding-lab three encodings of the customer, random and grouped, write outputs/encoding_lab.json"
	@echo "make imbalance    baselines, class weights and the matching threshold, write outputs/imbalance.json"
	@echo "make evaluate     your pipeline, two alternatives and your rule on the same 25 folds, write outputs/evaluation.json"
	@echo ""
	@echo "Week 9, the clinic table, one target for each stage"
	@echo "make clinic-baseline   stage 1, the first model, write outputs/clinic/baseline.json"
	@echo "make clinic-scan       stage 1, one model for each column, sorted"
	@echo "make clinic-ingest     stage 2, three sources into one table"
	@echo "make clinic-audit      stage 3, the dictionary as rules, write outputs/clinic/violations.csv"
	@echo "make clinic-clean      stage 4, the cleaning and its ledger"
	@echo "make clinic-features   stage 5, the feature pipeline, random and grouped"
	@echo "make clinic-imbalance  stage 6, baselines, class weights and the matching threshold"
	@echo "make clinic-evaluate   stage 7, 25 folds with the spread, the floor and the paired differences"
	@echo "make clinic-slices     stage 8, the per-slice table of Milestone 3, write outputs/clinic/slices.csv"
	@echo "make clinic-unique     stage 9, how few columns make rows unique, write outputs/clinic/uniqueness.json"
	@echo "make clinic            stages 1 to 9 in order, stopping at the first one that fails"
	@echo "make check9            run every stage, then print which are done and what is still missing"
	@echo ""
	@echo "make test         run every contract test in the repository"
	@echo "make verify       run the finished clinic stages twice and compare every output"
	@echo "make clean        delete outputs and caches"

setup:
	$(PY) -m pip install -r requirements.txt

test:
	$(PY) -m pytest -q

clean:
	rm -rf outputs .pytest_cache
	find . -name '__pycache__' -type d -exec rm -rf {} +
	find . -name '.ipynb_checkpoints' -type d -exec rm -rf {} +

run:
	$(PY) src/run.py

ingest:
	$(PY) src/ingest.py

profile:
	$(PY) src/profile.py

check:
	$(PY) src/constraints.py

agree:
	$(PY) src/agreement.py

clean-data:
	$(PY) src/cleaning.py

# The leak lab reads the cleaned table, so this target runs the cleaning step
# before it starts the lab.
leak-lab: clean-data
	$(PY) src/leak_lab.py

features:
	$(PY) src/features.py

encoding-lab:
	$(PY) src/encoding_lab.py

imbalance:
	$(PY) src/imbalance.py

evaluate:
	$(PY) src/evaluate.py

# The clinic lab, one target for each stage. Each stage reads what the one before
# it wrote, so make clinic runs them in order and stops at the first that fails.
clinic-baseline:
	$(PY) src/clinic_baseline.py

clinic-scan:
	$(PY) src/clinic_scan.py

clinic-ingest:
	$(PY) src/clinic_ingest.py

clinic-audit:
	$(PY) src/clinic_audit.py

clinic-clean:
	$(PY) src/clinic_clean.py

clinic-features:
	$(PY) src/clinic_features.py

clinic-imbalance:
	$(PY) src/clinic_imbalance.py

clinic-evaluate:
	$(PY) src/clinic_evaluate.py

clinic-slices:
	$(PY) src/clinic_slices.py

clinic-unique:
	$(PY) src/clinic_unique.py

clinic: clinic-baseline clinic-ingest clinic-audit clinic-clean clinic-features clinic-imbalance clinic-evaluate clinic-slices clinic-unique

# The scoreboard. It runs all nine stages whatever happens to each of them, so that
# one stage that stops does not hide the others, and then says which are done.
check9:
	@$(PY) src/clinic_check.py --run || true

# This is the target that matters. It runs the finished clinic stages twice, hashes
# every file they write and exits non-zero when the two runs differ, because a check
# that cannot fail is not a check. The work is done in src/verify.py, which is
# supplied so that Windows, where make is usually missing, can run
# python src/verify.py.
verify:
	@$(PY) src/verify.py
