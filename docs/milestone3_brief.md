# Milestone 3, the datasheet and a per-slice table

This milestone is the written part of Week 9, which is a datasheet for the clinic's appointment table, written for somebody outside the team who has to decide whether they are allowed to use it, with a per-slice table of how the model does attached, and it is finished only when that reader would not have to email you. Like the other milestones it is not marked on its own and gets written feedback, and you commit it to your repository as `docs/milestone3_datasheet.md`.

It runs to two to four pages, which is about 900 to 1,800 words of prose beside the tables, with the per-slice table in part 4 and one other table at most, in part 3. The scoreboard counts it as its last line, and it checks only that the datasheet has its five numbered parts, enough words and a table that names the slices, and never whether what it says is right.

## What a datasheet is

A datasheet travels with a dataset and answers, before anybody has to ask, why the data was made, what is in it, how it was collected, what was done to it, what it should and should not be used for and who looks after it. Gebru and colleagues proposed the idea after the data sheet that comes with every electronic component, and their paper is on the reading list for this week. You do not need their questions in their order, since the five numbered parts below cover them for this table, but you need every question that a stranger would ask of a table of patients' appointments.

## Two ideas that are new this week

### The per-slice table

One number for the whole table is an average over groups that are not equally large and not equally easy to predict. The group that a model handles worst is usually the smallest, which is why the average barely moves when that group gets worse and why a problem for one group of patients can sit in a system for a year without anybody noticing. Stage 8 therefore reports the same model at the same threshold for every slice of the appointments, with the number of appointments and of no-shows beside every recall and precision, because a recall from twelve no-shows says very little and a table that does not show the twelve hides it. A slice with fewer no-shows than the minimum that you choose is marked small, and the datasheet says what that mark means for anybody who reads the table.

### How few columns make rows unique

A table with no names in it is not anonymous for that reason alone, because anybody who knows a few facts about a person can look for the rows that match them, and when only one row matches, that row is the person's. Stage 9 counts, for sets of columns that look harmless one at a time, how many appointments are the only ones with their values and how many are in a group of fewer than five with the same values, and a handful of columns turns out to be enough for most rows. The patient id is a second way in, since a clinic that replaces ids by their hashes believes that it has hidden them, whereas a hash can be computed from a guess. When the ids that could have been hashed number about a thousand, trying every one takes less than a second, which Stage 9 does for a sample of your table. Neither result makes the table unusable, and both make the datasheet the place where the owner of the table says what a stranger may do with it, in what form it may be shared and for how long it should be kept.

## The five parts

The five parts follow the order in which a stranger asks, and each says what goes into it and which files hold its numbers. The files are generated, which one sentence of part 2 says, and from there on you write as though the patients were real, since that is the exercise.

### 1. What the dataset is and why it exists

Say why the clinic wants the table and what question it answers, what one row is, how many rows there are before and after the cleaning, which columns there are and which of them is the answer, and how `no_show` is defined from the status. Say what is missing and how much, how the rows relate to each other, since a patient has several appointments, and what that means for the way a model has to be evaluated on it, with the numbers taken from `outputs/clinic/ingest_report.json` and `outputs/clinic/clinic_clean.csv`.

### 2. How it was collected and what was done to it

Say which systems the rows come from, who writes each column and when, and which period the table covers, and then every fault that the audit found, with the number of appointments that it touched, what you did about it and why, where each of the 2,400 appointments went and what is still wrong that an outsider ought to know. One column exists only after the outcome, so say which and what happens to a model that is given it, and take the numbers of this part from `outputs/clinic/violations.csv`, `outputs/clinic/ledger.csv` and `outputs/clinic/baseline.json`.

### 3. Who the rows are about and how easily they can be found

Say whether the table is personal data and which of its columns make it so, and give the numbers of Stage 9 in a small table, with a sentence on what each set of columns lets somebody do who knows those values about a patient. Say what hashing the patient id protects, with the result of reversing the sample, and what you would remove, coarsen or replace before the table went to an outsider and for how long the clinic should keep it. If the files were real they would hold the health information of identifiable people, so write the part as the clinic's data protection lead would want to read it and take its numbers from `outputs/clinic/uniqueness.json`.

### 4. How well a model works on it, and for whom

Say what the model is for, which is a phone call to the patients who are most likely to miss, and what it scores over 25 folds with its spread beside the one-line rule. Then say why the first score of Stage 1 and the highest score of Stage 5 were wrong, and what the threshold of Stage 6 costs in calls made and in no-shows missed. Attach the per-slice table, which is `outputs/clinic/slices.csv` or only the slices of it that matter if you say why the others are left out, and say in words which slices the model serves best and worst, how large they are and which are marked small. Finish the part with what the clinic should and should not do with the score in the light of that, and take every number in it from `baseline.json`, `features.json`, `imbalance.json`, `evaluation.json` and `slices.csv`, all in `outputs/clinic`.

### 5. Who may use it, who looks after it, and what is left to ask

Say who may have the table and in what form, what you would share in place of the rows, which role owns each of the three systems, as `data/clinic/CLINIC_SOURCE.md` names them, and which role to tell about a fault, how a fault is corrected and how often the table is rebuilt. Finish with the questions that an outsider would still have to ask you after reading everything above, each with its answer or the role that has it, because a datasheet that leaves a question open has said so, and one that leaves it unsaid has not finished.

## How it is judged

A reader outside your team should be able to decide from the datasheet alone whether they may use the table and what to expect of a model built on it, and if they would still have to email you, it is not finished. Part 3 is judged by whether its numbers show that a table without names can still point at a person, and part 4 by whether a reader can tell which patients the model serves worst and what the clinic should do about it. Every number comes from a file in `outputs/clinic`, and a number that you cannot know is written as not known, with the role that would know it.

## Starting

Copy `docs/milestone3_template.md` to `docs/milestone3_datasheet.md` and write there, and Stages 8 and 9 write the per-slice table and the uniqueness numbers that parts 3 and 4 quote, and `docs/week09_brief.md` says what each of them asks of you.
