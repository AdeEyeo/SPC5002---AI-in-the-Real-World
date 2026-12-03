<!-- The Week 9 brief sits in docs/ because README.md at the top of the repository
     is yours, written in the Week 1 homework, and a later zip must never
     overwrite it. -->

# SPC5002 Week 9 lab

The homework that follows this lab is described in `docs/week09_homework.md`, and the file `README_week09.txt` in the top folder gathers both documents in plain terms.

This lab gives you a table that you have not seen and takes it through nine stages, seven of which repeat the work of an earlier week while the last two belong to this week's guest lecture on governance, anonymisation and fairness, so that nothing is taught today. The question is whether what you learned carries over to data that nobody has prepared for you. You run the scoreboard with `make check9`, and it says for every stage whether the thing that stage is about has been dealt with, looking only at what your code leaves behind and never at how you wrote it, and asserting no score.

The table is the booking record of a clinic with six sites, which booked 2,400 appointments in 2025, and about 13 per cent of them were missed. The clinic would like to know when an appointment is booked whether it is likely to be missed, so that a receptionist can phone the patient beforehand, and `docs/clinic_dictionary.md` says what each column holds, which values it may take and when the clinic writes it. The three files that the table is made from are described in `data/clinic/CLINIC_SOURCE.md`, and every row in them is generated, so that nobody in the data exists.

| Stage | From | What you do | The file you work in | About |
|---|---|---|---|---|
| 1 | Week 1 | find out why the first score is too good | `src/clinic_baseline.py` | 15 minutes |
| 2 | Week 2 | read three sources and join them | `src/clinic_ingest.py` | 40 minutes |
| 3 | Week 3 | write the dictionary as rules | `src/clinic_audit.py` | 35 minutes |
| 4 | Week 4 | clean the table and account for every row | `src/clinic_clean.py` | 60 minutes |
| 5 | Week 5 | build the features and split by patient | `src/clinic_features.py` | 45 minutes |
| 6 | Week 6 | price the imbalance | `src/clinic_imbalance.py` | 45 minutes |
| 7 | Week 8 | evaluate on 25 folds | `src/clinic_evaluate.py` | 45 minutes |
| 8 | Week 9 | report the model for every slice of the table | `src/clinic_slices.py` | 40 minutes |
| 9 | Week 9 | count how few columns make rows unique | `src/clinic_unique.py` | 20 minutes |

Stages 1 to 4 belong to the lab, and the homework finishes whatever is left of them and covers stages 5 to 9 and Milestone 3, the datasheet, with Stage 4 the longest and the part of it that the lab does not reach carried home. The times are a guide, and a stage that has had its time and is not finished is better carried home than rushed, because every stage reads the file that the stage before it wrote.

## Getting it into your repository

Copy everything inside this `lab_week09` folder into your repository, as in earlier weeks, which replaces the Makefile, `requirements.txt`, `.gitignore` and `src/verify.py` and adds the clinic data, the clinic scripts and the scoreboard, this brief, the homework, the dictionary, the Milestone 3 brief and template, `README_week09.txt` and this week's tests. Because a second copy would replace the stage files that you have filled in with empty ones, the copy is made once only.

Run the commands below in a terminal, in the folder that holds both `lab_week01` and `lab_week09`.

    cp -R lab_week09/. lab_week01/
    cd lab_week01
    source .venv/bin/activate          # Windows: .venv\Scripts\activate
    make check9
    git add -A
    git commit -m "Add the Week 9 lab"

On Windows you drag everything from `lab_week09` into your repository in Explorer, say yes to replacing, and run the remaining commands in PowerShell. Nothing new is installed this week, and if `make` is not installed, you can run `python src/clinic_check.py --run` in place of `make check9`, `python src/verify.py` in place of `make verify` and `python -m pytest -q` in place of `make test`, and each stage has a command of its own, which is `python src/clinic_ingest.py` for Stage 2 and so on.

## How the scoreboard works

Running `make check9` runs the nine stage scripts in order, whatever happens to each of them, and then prints a line for every stage and for the datasheet with the words done or not yet and, under it, either what the stage achieved or what is still missing. Before anything is filled in it reports 0 of 10 done, and the first line gives the ROC-AUC of the first model, which is the number that Stage 1 is about.

A script that stops is a stage that is not done, and its line says how it stopped, which is usually the message of a check that you wrote yourself in an earlier week, such as the row count of Week 2. That message is the most useful thing on the screen, so read it before you change anything. Each stage reads the file that the stage before it wrote, so when two lines read not yet, the upper one is the one to work on.

A stage is done when its result is in order, and the scoreboard says nothing about whether you could explain that result, which is what the datasheet is for. You may change only the lines marked TODO or FIX and the lists that the stage files ask you to fill in, and `src/clinic_check.py`, `src/clinic_scan.py`, `src/verify.py` and the tests are supplied and are not yours to change.

## Stage 1, the first score

This is Week 1 again, and its question is the one that every score that looks good has to answer. `src/clinic_baseline.py` reads `data/clinic/clinic_appointments_week1.csv` and fits one model on every column that is not an identifier, a date or the answer. Run `make clinic-baseline`, read the ROC-AUC that it prints, and ask of it what you asked of the penguins and of the orders, which is whether an appointment table can give a score like that.

If it cannot, the quickest way to see why is `make clinic-scan`, which fits one model on each column alone and sorts them, as your Week 1 `src/scan.py` does, so that a column that does the work of a whole model stands out from the rest. In the dictionary you then find when the clinic writes that column, and the question to ask of it is whether the clinic would know its value at the moment of booking. The line to fill in is `DROPPED` in `src/clinic_baseline.py`, which takes every column that fails that question together with its reason in a sentence, and a reason of fewer than six words is refused, since a column dropped without one is a guess. The stage is done when the score that remains is one that an appointment table can give, and that score is the one to carry forward, since the table that it was measured on has not been checked yet. The file `outputs/clinic/baseline.json` also keeps the score of the model with every column beside the one that remains, and the datasheet quotes both.

## Stage 2, three files and one table

This is Week 2 again, with appointments that come from two sources, the booking portal's CSV and the reception's phone log, which hold the same kind of record in two formats, and with the patients' details in a third, a spreadsheet of the registration system with two title rows above its header. The three readers in `src/clinic_ingest.py` are given, each of them doing for its file what your Week 2 `src/ingest.py` did for the file of the same kind, and what is yours is the join.

Before the join runs, work out from the sources how many rows the joined table must have, because every step that can change the number of rows has to say first how many it expects, and a number taken from the join itself would only repeat what the join did. The register is meant to hold one row for each patient, and whether it does is yours to find out, since a join that adds rows is a fault however many it adds, and what to do about it is a decision that the report has to state. Five places are left, marked TODO, which are `to_ask` and `expected` in `main`, the sentence in `KEPT`, the line `one_each` in `join` and the `validate` argument of the merge, which asks pandas to refuse a join that is not many to one.

Running `make clinic-ingest` writes `outputs/clinic/joined.csv` and `outputs/clinic/ingest_report.json`, and it also sets your join beside the table of Stage 1, because that table was made by a join that nobody checked.

## Stage 3, the audit

This is Week 3 again, and its tool is the one that your `src/constraints.py` used, a rule written as the set of rows that break it. `docs/clinic_dictionary.md` says what every column may hold, and a rule in `src/clinic_audit.py` is one sentence of that dictionary written as code that can fail, so that a row which breaks the sentence is listed with its reason. Two rules are given to show the form, and the others are yours, which means going through the dictionary line by line and asking of each column in how many ways a row can break what it says.

Run `make clinic-audit` after every rule that you add and look at how many rows it flags before you write the next. A rule that flags nothing is either right about a column that is clean or written against the wrong column, which a look at the column settles, and a rule that flags nearly the whole table has probably been written against the wrong sentence. Every broken rule is written, row by row, to `outputs/clinic/violations.csv`, and the stage is done when each kind of fault in the table is flagged by at least one rule and the rules together flag a minority of the appointments.

## Stage 4, the cleaning

This is Week 4 again, and `src/clinic_clean.py` holds the `Ledger` class of Week 4 and one step that is given, `add_lead_days`, which adds the lead time of the dictionary, and every other decision is a function of yours with its reason in its docstring, listed in `STEPS` in the order in which the steps run. A step that changes a date has to be followed by `add_lead_days` again, since the lead time is worked out from the two dates. A step that changes a value and keeps the row says in the ledger that it removed none, and a step that removes rows says how many and why, so that the removed column adds up to the number of appointments that left, which `main` asserts.

Since the audit has told you what is wrong, the choice for each fault is between repairing the value and removing the row. A row stays when the row is right and a single value in it is wrong, a row goes when no value in it can be trusted and none can be rebuilt, and a table that has lost a quarter of its rows has been shortened and not cleaned. The answer, `no_show`, is defined in the dictionary as a DNA or a late cancel, and it has to be worked out after the statuses are right. Whatever the clinic writes after the outcome stays out of the table that the model reads, and `make clinic-clean` writes `outputs/clinic/clinic_clean.csv` and `outputs/clinic/ledger.csv`.

## Stage 5, the features

This is Week 5 again, and `src/clinic_features.py` builds the feature pipeline of your Week 5 `src/features.py` for the clinic table, with every step that learns a number inside the pipeline. It then measures three ways of telling the model about a patient, each scored twice, with a random split and with a split in which no patient is in training and in test at once. A patient has several appointments, which is why the two splits can disagree, and the table of scores that `make clinic-features` prints is the evidence for choosing between the three routes.

Four lines are yours, which are `NUMERIC` and `CATEGORICAL`, the columns of `outputs/clinic/clinic_clean.csv` that the model reads, `GROUP_COLUMN`, the column whose rows have to stay together, and `FINAL`, the route that Stages 6 and 7 build on, which you choose after reading the scores that the file prints while `FINAL` is still empty. Stage 5 is done when no column that the clinic writes after the outcome is among the inputs and when the split is grouped. The route that you chose also has to be one that an honest evaluation can stand on, which the scores in the table let you decide, and the reason for your choice goes into part 4 of the datasheet.

## Stage 6, the imbalance

This is Week 6 again, with the lines that you wrote then, applied to a trade that the clinic decides and the data does not, since a receptionist can phone only so many patients in a day, and a call to somebody who would have come costs staff time whereas a lost slot cannot be refilled. `src/clinic_imbalance.py` prices the majority baseline, your one-line rule, the pipeline of Stage 5 at 0.5, the same pipeline with `class_weight="balanced"` and the lower threshold at which the unweighted pipeline finds as many no-shows as the weighted one does, and its splits are grouped by patient as in Stage 5.

Five places are yours, which are `RULE` and `rule_flags`, your own one-line rule in words and as a column of 0 and 1, the majority baseline in `baselines`, the out-of-fold probability in `oof_proba` and the comparison with the threshold in `matching_threshold`. Each of them is a line that you wrote in Week 6, apart from the groups that `cross_val_predict` now needs. Running `make clinic-imbalance` writes `outputs/clinic/imbalance.json`, and part 4 of the datasheet says which threshold you chose and what a wrong call costs the clinic in each direction.

## Stage 7, the evaluation

This is Week 8 again, with its four lines, and `src/clinic_evaluate.py` scores your pipeline, the same pipeline with class weights, a depth-4 tree and your Stage 6 rule on the same 25 folds, which are 5 folds shuffled with 5 seeds and grouped by patient. It reports every score beside its spread, PR-AUC beside its floor and each alternative against your pipeline fold by fold. They are the `FIX` that shuffles with the seed of its pass, the floor, which is the share of no-shows in a test fold, and the difference and the wins in `paired`, each of them as you wrote it in Week 8 and as your own `src/evaluate.py` has it.

Run `make clinic-evaluate` and read the table the way Week 8 taught, by asking which differences are larger than their sd, whether your pipeline beats your own one-line rule in most folds and by how much, and what the lift says that PR-AUC alone does not. Stage 7 is done when the files are right, and part 4 of the datasheet is where the reading goes.

## Stage 8, the per-slice table

This is the first half of Milestone 3, and it comes from this week's guest lecture, which is about reporting a model for the people that it serves as well as for the table as a whole. `src/clinic_slices.py` takes the pipeline of Stage 5, collects its probabilities out of fold with the splits grouped by patient, using the `oof_proba` of your own `src/clinic_imbalance.py`, and flags the appointments at the threshold that Stage 6 found. For every slice of the appointments it then reports how many appointments and no-shows the slice holds, how many the model flags and the recall and the precision there. A slice is every appointment that has one value of one column, such as the site Westgate, so the slices of one column cover the table once and their counts have to add up to the whole.

Four lines are yours, which are `SLICES`, the columns to slice by, `MIN_NO_SHOWS`, the fewest no-shows that a slice needs before its recall is worth reading, and the recall and the precision in `slice_row`. Choose slices for which somebody would ask whether the model is fair to them, which means at least four columns of which one is the age or the sex of the patient, and set the minimum from how many no-shows you think a recall needs before you would quote it, which cannot be fewer than ten. Running `make clinic-slices` writes `outputs/clinic/slices.csv`, and the stage is done when the table adds up and every slice with fewer than ten no-shows is marked small.

## Stage 9, how few columns make rows unique

This is the second half of Milestone 3, and it asks how hard it is to find a person in a table that holds no names. `src/clinic_unique.py` counts, for sets of columns that you choose, how many appointments are the only ones with their values in those columns and how many are in a group of fewer than five appointments with the same values. It then hashes the patient ids of a sample, as a clinic might do before sharing a table, and tries to reverse every hash.

Two places are yours, which are `SETS`, at least three sets of at most four columns that look harmless one at a time, one of which has to make most of the appointments unique, and `candidates`, every id that somebody who held a hash would have to try. You work those ids out from what the dictionary says that a patient id looks like, since somebody who holds a hash does not know which ids are in the table. Running `make clinic-unique` writes `outputs/clinic/uniqueness.json`, and the stage is done when its counts are right and every hash of the sample has been reversed.

## The datasheet

Milestone 3 is a datasheet for the clinic's table with a per-slice table attached, and `docs/milestone3_brief.md` says what it is, why it is asked for and what goes into each of its five numbered parts. Copy `docs/milestone3_template.md` to `docs/milestone3_datasheet.md` and write it there in prose over two to four pages, with every number taken from a file in `outputs/clinic`, and the scoreboard counts it as the last line.

## Before you leave

Run `make check9` to see where you stand, and then `make verify`, which runs the stages that are finished twice and checks that the two runs wrote the same files. Commit each stage as soon as the scoreboard says that it is done, with a message that says which stage it was, and carry what is not done home.
