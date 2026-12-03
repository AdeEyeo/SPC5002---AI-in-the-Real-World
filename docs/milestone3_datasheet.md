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

Every row in these files is generated, and nobody in them exists. From here on the datasheet is written as if the patients were real, since the files imitate the three systems a small network of clinics runs.

The appointments come from two systems that each hold a different set: the booking portal (2,148 appointments, kept by the online services team) and the reception phone log (252 calls, kept by the reception supervisor). No appointment appears in both. Every booking column is written at the moment of booking. `status` is typed afterwards by the front desk of each site under the site manager, `cancelled_on` is written when a patient cancels, and `letter_sent` is written by the front desk once the status is known. `age`, `sex` and `distance_km` come from the registration system (1,330 rows, owned by the registration team) and are written when the patient registers. The table covers every appointment booked for 2025.

The register is meant to hold one row per patient, but it holds 1,330 rows for 1,300 patients: 30 patients have two rows. A join that nobody checked therefore copied those patients' 67 appointments, which is why the table operations first built has 2,467 rows for 2,400 appointments. I kept the lower row of each pair, because in all 30 pairs it is the same age or one year older and has a different distance, so it reads as the later registration. The 30 patient ids are listed in `ingest_report.json` for the registration team to confirm. This differs from my retail work in Week 2, where I blanked both rows, because there nothing showed which record was newer, and here blanking would have left 67 appointments without a distance.

An audit of 21 rules, one for each line of the clinic's dictionary, flagged 583 of the 2,400 appointments (`violations.csv`). It found five kinds of fault, and I repaired every one instead of removing rows, because in each case the appointment was real and only one value was wrong:

- `sex` in 492 appointments was typed as Female, FEMALE, Male, male or Unknown. I mapped these to F, M or blank.
- `age` in 70 appointments was −1 or 999, placeholders for an age nobody typed. I set them to blank. The model fills them with the training fold's median, and the true ages cannot be rebuilt.
- 27 appointments had an impossible lead time. In 22, the booking date fell after the appointment. All 22 have a day of 12 or less, and swapping day and month puts each booking 2 to 42 days before its appointment, so I read them as written month first. The other 5 were dated 2052, which I took as a mistyped 2025. That gives leads of 7 to 57 days, all on weekdays.
- 18 appointments marked Cancelled were cancelled on the day itself, which the dictionary calls a Late cancel. Another 7 phone bookings used the phone log's own words, "Cancelled late". I set all 25 to Late cancel before working out `no_show`, so 25 lost slots count as no-shows that the raw status had hidden.

The ledger (`ledger.csv`) has nine steps, and every one removed 0 rows, so all 2,400 appointments are in the clean table. Three things remain uncertain. The day–month swap and the year fix are inferences that the portal's owner should confirm. 113 appointments with no sex recorded and 70 ages are blank and cannot be filled from the data. And 471 registered patients had no appointment in 2025, so they are not in the table at all.

One column exists only after the outcome. `letter_sent` is written by the front desk once it knows whether the patient came. Given every column, the first model scored a ROC-AUC of 0.9378 (sd 0.0200) over 5 folds, and `letter_sent` alone scored 0.9230. Without it, the score fell to 0.6563 (sd 0.0488) (`baseline.json`). That first score measured the front desk's paperwork, not anything known at booking. The clean table also drops `status` and `cancelled_on`, which are known only after the outcome, so no later model can read them.

## 3. Who the rows are about and how easily they can be found

Every row is about a patient. The table holds no names, but it is still personal data, and in the clinic's case it is health data: the kind of appointment (Counselling, Diabetes review, Dermatology) and whether the patient missed it both say something about the person's health and behaviour. `patient_id` links all of a patient's appointments together. `age`, `sex` and `distance_km` describe the person, and `site`, `appt_date` and `appt_hour` say where they were and when.

I counted how many appointments can be singled out by columns that each look harmless on their own (`uniqueness.json`):

| Columns somebody knows | Alone in the table | In a group of fewer than 5 | Who could know this |
|---|---|---|---|
| age, sex | 0.6% | 5.2% | a neighbour or colleague |
| age, sex, site | 10.2% | 55.8% | ... who also knows which site they use |
| age, sex, site, clinic | 53.0% | 96.5% | ... and what kind of care they go for |
| site, date, hour | 83.5% | 100% | anyone who saw them in the waiting room |

Age and sex alone hide almost everyone. Add the site, and more than half the appointments sit in a group small enough to guess from. Add the clinic, and 1,273 appointments are the only one with their values, and reading that row also reveals the kind of care. Someone who saw a patient at a site on a given morning finds that exact appointment in 83.5% of cases, and whether the patient missed it. These counts are per appointment. A patient's own appointments share their age, sex and site, so counted per patient, people are easier to find, not harder.

Hashing the patient id does not hide it. The dictionary says an id is five digits from 10001 to 11300, so anyone holding a hash can try all 1,300 possible ids. That reversed all 200 hashed ids in a sample. A hash is only as private as the range of values it was made from.

Before the table goes to anybody outside the clinic, I would:
- Remove `patient_id`, or replace it with a random id, or a keyed hash whose key the data protection lead holds.
- Cut age into the bands of part 4.
- Round `distance_km` to whole kilometres.
- Replace `appt_date` with the month and `appt_hour` with morning or afternoon.
- Then run the uniqueness count again, and share the table only if no appointment is alone on any of these sets.

How long the clinic keeps the table is for the data protection lead to decide. I would keep the row-level table only while the no-show model is being built and checked, and share only aggregates such as the slice table after that.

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
