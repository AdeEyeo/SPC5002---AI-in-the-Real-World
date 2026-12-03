SPC5002 WEEK 9, WHAT IS IN THIS FOLDER AND WHAT YOU HAVE TO DO

WHAT THE WEEK IS ABOUT

This week you meet a table that you have not seen and take it through the
steps of the earlier weeks, with nothing taught beforehand, so that the
question is whether what you learned carries over to data that nobody has
prepared for you. The table is the booking record of a clinic with six sites,
which booked 2,400 appointments in 2025, and about 13 per cent of them were
missed. The clinic would like to know when an appointment is booked whether it
is likely to be missed, so that a receptionist can phone the patient
beforehand, and every row of the data is generated, so that nobody in it
exists.

The work is split into nine stages, seven of which repeat the work of one
earlier week on the clinic's files. Those are the first model of Week 1, the
three sources and their join of Week 2, the audit of Week 3, the cleaning of
Week 4, the features of Week 5, the imbalance of Week 6 and the evaluation of
Week 8. The last two stages come from this week's guest lecture on governance,
anonymisation and fairness, and they are the per-slice table of how the model
does for each part of the table and the count of how few columns make rows
unique. A stage is done when the scoreboard says that it is, and the
scoreboard looks only at what your code leaves behind, never at how you wrote
it, and it asserts no score.

In the Friday lab you work on stages 1 to 4, and the homework finishes
whatever is left of them and adds stages 5 to 9 and Milestone 3, which is a
datasheet for the clinic's table with a per-slice table attached. Everything
is done inside the repository that you built in the earlier weeks, and this
folder is copied into it once.

WHAT IS IN THIS FOLDER

The folder holds the following files, and the paragraphs after the listing say
what each of them is.

    lab_week09/
        README_week09.txt
        Makefile
        requirements.txt
        .gitignore
        data/clinic/online_bookings_2025.csv
        data/clinic/phone_bookings_2025.json
        data/clinic/patient_register.xlsx
        data/clinic/clinic_appointments_week1.csv
        data/clinic/CLINIC_SOURCE.md
        docs/week09_brief.md
        docs/week09_homework.md
        docs/milestone3_brief.md
        docs/milestone3_template.md
        docs/clinic_dictionary.md
        docs/week09_slide_code.md
        src/clinic_baseline.py
        src/clinic_scan.py
        src/clinic_ingest.py
        src/clinic_audit.py
        src/clinic_clean.py
        src/clinic_features.py
        src/clinic_imbalance.py
        src/clinic_evaluate.py
        src/clinic_slices.py
        src/clinic_unique.py
        src/clinic_check.py
        src/verify.py
        tests/test_week9_contract.py

The folder data/clinic holds the clinic's files, and
data/clinic/CLINIC_SOURCE.md says what each of them is. There are three
sources, which are the booking portal's CSV, the reception's phone log as JSON
with the booking nested inside each call and the registration system's
spreadsheet with two title rows above its header. A fourth file,
clinic_appointments_week1.csv, is the table that operations made from the
three by one unchecked join, and the first model of Stage 1 reads it.

The nine files src/clinic_baseline.py, src/clinic_ingest.py,
src/clinic_audit.py, src/clinic_clean.py, src/clinic_features.py,
src/clinic_imbalance.py, src/clinic_evaluate.py, src/clinic_slices.py and
src/clinic_unique.py are the stages, each written for you except for the lines
marked TODO or FIX and the lists that the file asks you to fill in. Each stage
reads what the ones before it wrote and writes its own files into
outputs/clinic, and src/clinic_scan.py, which fits one model on each column
alone and sorts them, belongs to Stage 1 and is supplied complete.

The file src/clinic_check.py is the scoreboard, and make check9 runs it after
running all nine stages, whatever happens to each, so that one stage that
stops does not hide the others. It prints done or not yet for each stage and
for the datasheet, and for a stage that is not done it says what is still
missing. The file src/verify.py is supplied as well, and make verify runs it,
so that the stages that are finished are run twice and every file that they
write is checked for being the same both times, and the line the two runs
match appears once all nine are finished. The Makefile collects the commands
of every week into targets such as make clinic-ingest, make check9 and make
verify, and requirements.txt lists the packages with their exact versions,
none of which is new this week.

The folder tests holds eleven tests that you did not write and may not change.
They assert no score, since your cleaning and your features are yours, but
nine of them run the stages and ask the scoreboard whether each is done, one
checks that your datasheet exists with its five parts and a table, and one
checks that two runs of the stages write the same files.

The folder docs holds the documents of the week, and its brief,
docs/week09_brief.md, is the instruction sheet for the Friday lab, with a
section for every stage, whereas the homework, docs/week09_homework.md, says
what you hand in, and docs/milestone3_brief.md and docs/milestone3_template.md
describe Milestone 3 and give the starting point of your datasheet. The
dictionary, docs/clinic_dictionary.md, says what every column of the table
holds, which values it may take and when the clinic writes it, and it is what
the audit of Stage 3 is written from, and docs/week09_slide_code.md repeats
every code box of the Friday slides, so that you can copy the code with its
indentation intact.

HOW TO PUT THE FOLDER INTO YOUR REPOSITORY

Copy everything inside lab_week09 into your repository once only, because a
second copy would replace your filled-in stage files with the empty ones. Run
the commands below in a terminal, in the folder that holds both lab_week01 and
lab_week09.

    cp -R lab_week09/. lab_week01/
    cd lab_week01
    source .venv/bin/activate          # Windows: .venv\Scripts\activate
    make check9
    git add -A
    git commit -m "Add the Week 9 lab"

On Windows you drag everything from lab_week09 into your repository in
Explorer, say yes to replacing, and run the remaining commands in PowerShell.
If make is not installed, you can run python src/clinic_check.py --run in
place of make check9, python src/verify.py in place of make verify and python
-m pytest -q in place of make test, and each stage has a command of its own,
which is python src/clinic_ingest.py for Stage 2 and so on.

Before any line is filled in, make check9 reports 0 of 10 done, and its first
line gives the ROC-AUC of the first model, which is the number that Stage 1 is
about. At this point the command python -m pytest -q
tests/test_week9_contract.py reports 11 failed, as it should.

WHAT YOU DO IN THE FRIDAY LAB

The lab covers stages 1 to 4, and the full wording of each stage is in
docs/week09_brief.md. A stage that has had its time and is not finished is
better carried home than rushed, because every stage reads the file that the
stage before it wrote.

Stage 1 is the first score, from Week 1, and you start it by running make
clinic-baseline, reading the ROC-AUC that it prints and asking whether an
appointment table can give a score like that, after which make clinic-scan,
which fits one model on each column alone, shows which column does the work.
The dictionary says when the clinic writes each column, and the line to fill
in is DROPPED in src/clinic_baseline.py, which takes every column that the
clinic would not know at the moment of booking, with its reason in a sentence.

Stage 2 is three files and one table, from Week 2, and its three readers in
src/clinic_ingest.py are given, so that the join is yours. You work out from
the sources how many rows the joined table must have, you find out why the
join as operations ran it gives more, and you decide what to do about it, in
five places marked TODO, one of which is the sentence in KEPT that says which
row you keep.

Stage 3 is the audit, from Week 3, in which you turn every line of
docs/clinic_dictionary.md that a row can break into a rule in
src/clinic_audit.py, in the form of the two rules that are given. The stage is
done when each kind of fault in the table is flagged by some rule and the
rules together flag a minority of the appointments.

Stage 4 is the cleaning, from Week 4, in which you write one function for each
decision in src/clinic_clean.py, with its reason in its docstring, and list
them in STEPS in the order in which they run, so that every appointment that
leaves is named in the ledger and every value that was wrong is repaired or
its row removed. The answer, no_show, is a DNA or a late cancel as the
dictionary defines them.

Before you leave the lab, run make check9, which says where you stand, and
make verify, which runs the stages that are finished twice and checks that the
two runs wrote the same files, and you commit each stage as soon as the
scoreboard says that it is done.

WHAT YOU HAVE TO HAND IN

The homework has three parts that together take about six hours beyond the
Friday lab. Part A is whatever is left of stages 1 to 4, finished and
committed one stage at a time, since the later stages read what these write.

Part B is stages 5 to 9, and in Stage 5 you fill in four lines of
src/clinic_features.py, which are NUMERIC, CATEGORICAL, GROUP_COLUMN and
FINAL, after reading the scores of three ways of telling the model about a
patient, each with a random split and with a split grouped by patient. In
Stage 6 you fill in the lines of src/clinic_imbalance.py that you wrote in
Week 6, which are your rule in words and as 0 and 1, the majority baseline,
the out-of-fold probability and the threshold comparison. In Stage 7 you fill
in the four lines of src/clinic_evaluate.py that you wrote in Week 8, which
are the seed in the fold loop, the floor, and the difference and the wins in
the paired comparison.

In Stage 8 you fill in four lines of src/clinic_slices.py, which are the
columns to slice by, the fewest no-shows that a slice needs before its recall
is worth reading, and the recall and the precision of a slice. In Stage 9 you
fill in two places of src/clinic_unique.py, which are the sets of columns
whose uniqueness is counted and the ids that somebody who held a hash would
have to try. Once the five stages are done, you add make clinic to the section
Running this in your README.

Part C is Milestone 3, the datasheet in docs/milestone3_datasheet.md, which is
written in prose over two to four pages and holds the per-slice table in part
4 and one other table at most, in part 3. A reader outside the clinic's team
has to be able to decide from it whether they may use the table, so it is
finished only when that reader would not have to email you.
docs/milestone3_brief.md says what goes into each of the datasheet's five
numbered parts and that every number in them comes from a file in
outputs/clinic.

Part 1 says what the dataset is and why it exists, which means what one row
is, how many rows there are before and after the cleaning, the columns and the
answer. Part 2 says how it was collected and what was done to it, with each
kind of fault that the audit found, its number of appointments, your decision
for it and where every one of the 2,400 appointments went, and with the column
that exists only after the outcome. Part 3 says who the rows are about and how
easily they can be found, with the numbers of Stage 9, and what you would
remove or coarsen before an outsider had the table.

Part 4 says how well a model works on it and for whom, with the two scores
that fell, the threshold that you chose and the per-slice table of Stage 8,
and says in words which slices the model serves best and worst. Part 5 says
who may use the table, who looks after it and what an outsider would still
have to ask. Part 3 is judged by whether its numbers show that a table without
names can still point at a person, and part 4 by whether a reader can tell
which patients the model serves worst and what the clinic should do about it.

WHEN THE ASSIGNMENT IS COMPLETE

Your repository then holds the nine stages filled in and committed, with make
check9 ending at 10 of 10 done, a datasheet of two to four pages with its five
numbered parts and its per-slice table, a README that lists make clinic, and
at least five commits that each record one thing you did. With every earlier
week finished, make test ends at 61 passed, and this week's eleven tests pass
on their own.

HOW YOU HAND IN

Until the GitHub setup is fixed, you hand in one zip of your repository on
QMplus, made in the folder that holds lab_week01. The zip is under 2 MB, so a
size of tens of megabytes means that .venv went in. Check the repository with
git status and git log --oneline, then move up one folder and make the zip
with the command for your system.

    git status
    git log --oneline
    cd ..
    zip -r homework.zip lab_week01 -x "lab_week01/.venv/*"   # Mac, Linux, JupyterHub
    tar -a -c -f homework.zip --exclude=.venv lab_week01      # Windows PowerShell
