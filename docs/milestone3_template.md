<!-- This is the Milestone 3 datasheet. Copy it to docs/milestone3_datasheet.md and
     write it there in prose, over two to four pages, with the per-slice table in
     part 4 and one other table at most, in part 3. Every number in it comes from
     a file in outputs/clinic, and docs/milestone3_brief.md says what goes into
     each part. The comments are not counted, so you may delete them or leave
     them as they are. -->

# Datasheet for the clinic's appointment table

## 1. What the dataset is and why it exists

<!-- Why the clinic wants the table and what question it answers, what one row is,
     how many rows there are before and after the cleaning, the columns and the
     answer, and how no_show is defined. What is missing and how much, how the
     rows relate to each other, and what that means for evaluating a model. -->

## 2. How it was collected and what was done to it

<!-- The systems the rows come from, who writes each column and when, and the
     period covered, with one sentence to say that the files are generated.
     Then every fault the audit found with its count, what you did and why,
     where each of the 2,400 appointments went, what is still wrong, and the
     column that exists only after the outcome. -->

## 3. Who the rows are about and how easily they can be found

<!-- Whether the table is personal data and which columns make it so. A small
     table of the sets of columns from Stage 9, with what each lets somebody do.
     What hashing the patient id protects, with the result of reversing the
     sample. What you would remove, coarsen or replace before an outsider has
     the table, and how long the clinic should keep it. -->

## 4. How well a model works on it, and for whom

<!-- What the model is for, its score over 25 folds with its spread beside the
     one-line rule, why the first score of Stage 1 and the highest score of
     Stage 5 were wrong, and the threshold of Stage 6 with what it costs. Then
     the per-slice table from outputs/clinic/slices.csv, and in words which
     slices the model serves best and worst, how large they are, which are
     marked small, and what the clinic should and should not do with the score. -->

## 5. Who may use it, who looks after it, and what is left to ask

<!-- Who may have the table and in what form, what you would share in place of
     the rows, which role owns each system and which role to tell about a fault,
     how a fault is corrected and how often the table is rebuilt. Then the
     questions that an outsider would still have to ask you, each with its answer
     or the role that has it. -->
