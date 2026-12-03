# SPC5002 Week 9 homework

The homework has three parts that together take about six hours beyond the Friday lab, and the first two are code and the third is Milestone 3.

| Part | What | Where | About |
|---|---|---|---|
| A | whatever is left of stages 1 to 4 | the stage files | what the lab did not finish |
| B | stages 5 to 9 | `src/clinic_features.py`, `src/clinic_imbalance.py`, `src/clinic_evaluate.py`, `src/clinic_slices.py`, `src/clinic_unique.py` | 3 hours |
| C | Milestone 3, the datasheet and a per-slice table | `docs/milestone3_datasheet.md` | 3 hours |

## Part A, the first four stages

Finish the stages that `make check9` still shows as not yet, and commit each of them as soon as it is done, with a message that says which stage it was. The later stages read what these four write, so they come first, and a stage that is done in the lab needs nothing more.

## Part B, the last five stages

Fill in the lines of Stages 5 to 9 as the brief describes them, in that order, since each of them reads what an earlier stage wrote, and commit each stage separately. Stages 8 and 9 write the per-slice table and the uniqueness numbers that the datasheet quotes. Add `make clinic` to the section Running this in your README, and make sure that `make verify` ends with the line the two runs match.

## Part C, Milestone 3, the datasheet

Copy `docs/milestone3_template.md` to `docs/milestone3_datasheet.md` and write the datasheet there, in prose, over two to four pages, with the per-slice table in part 4 and one other table at most, in part 3. It is written for a reader outside the clinic's team who has to decide whether they may use the table, and it is finished only when that reader would not have to email you, so `docs/milestone3_brief.md` says what Milestone 3 is and what goes into each part, and every number in it must come from a file in `outputs/clinic`.

Its five parts are what the dataset is and why it exists, how it was collected and what was done to it, who the rows are about and how easily they can be found, how well a model works on it and for whom, and who may use it, who looks after it and what is left to ask. Part 3 is judged by whether its numbers show that a table without names can still point at a person, and part 4 by whether a reader can tell which patients the model serves worst and what the clinic should do about it. A number that you cannot know is written as not known, with the role that would know it.

## Committing and handing in

Make at least five commits, each recording one thing that you did, and the scoreboard should end at 10 of 10 done. With every earlier week finished, `make test` ends at 61 passed, and this week's eleven tests pass on their own.

Until the GitHub setup is fixed, you hand in one zip of your repository on QMplus, made in the folder that holds `lab_week01`. The zip is under 2 MB, so a size of tens of megabytes means that `.venv` went in.

    zip -r homework.zip lab_week01 -x "lab_week01/.venv/*"   # Mac, Linux, JupyterHub
    tar -a -c -f homework.zip --exclude=.venv lab_week01      # Windows PowerShell
