<!-- This is the Milestone 3 datasheet. Copy it to docs/milestone3_datasheet.md and
     write it there in prose, over two to four pages, with the per-slice table in
     part 4 and one other table at most, in part 3. Every number in it comes from
     a file in outputs/clinic, and docs/milestone3_brief.md says what goes into
     each part. The comments are not counted, so you may delete them or leave
     them as they are. -->

# Datasheet for the clinic's appointment table

## 1. What the dataset is and why it exists

The clinic is a network of six sites that books patients into six kinds of appointment, and in 2025 about one appointment in eight was missed. A missed slot cannot be given to anyone else, so the clinic wants to know at the moment of booking whether an appointment is likely to be missed, so that a receptionist can phone the patient beforehand. This table exists to answer that question, and it is built so that every column in it is known by the time the booking is made.

One row is one appointment booked for 2025, with appointment dates from 6 January to 19 December and booking dates from 2 October 2024. The table has 2,400 rows before cleaning and 2,400 after, because every fault found was repaired and no appointment was removed (part 2). It has 14 columns: two identifiers (`appointment_id`, `patient_id`), the booking (`booking_channel`, `site`, `clinic`, `booked_on`, `appt_date`, `appt_hour`, `lead_days`, `reminder_sms`), the patient as registered (`age`, `sex`, `distance_km`) and the answer, `no_show`. Following the clinic's dictionary, `no_show` is 1 when the status was DNA (the patient neither came nor cancelled) or Late cancel (cancelled on the day itself), because those are the two ways a slot is lost, and 0 for an attended appointment or one cancelled at least a day ahead. There are 319 no-shows, a rate of 0.1329.

Two values are blank where the clinic did not know them: `age` in 70 appointments and `sex` in 113. No other column has blanks.

The rows are not independent. The 2,400 appointments belong to 829 patients, a median of 2 each and up to 17, and only 291 patients have a single appointment. A patient's habits carry from one appointment to the next: 232 patients missed at least one appointment and 54 missed two or more. If the same patient's appointments appear in both training and test, a model is rewarded for recognising the patient rather than the booking. So every score in this datasheet comes from folds grouped by `patient_id`, which keeps all of a patient's appointments on one side of the split.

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
