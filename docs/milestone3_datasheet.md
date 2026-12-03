# Datasheet for the clinic's appointment table
 
## 1. What the dataset is and why it exists
 
The clinic is a network of six sites, and in 2025 about one appointment in eight was missed. A missed slot cannot be given to anyone else, so the clinic wants to know at the moment of booking whether an appointment is likely to be missed, so that a receptionist can phone the patient beforehand. This table exists to answer that question, and every column in it is known by the time the booking is made.
 
One row is one appointment booked for 2025, with appointment dates from 6 January to 19 December. The table has 2,400 rows before cleaning and 2,400 after, because every fault was repaired and no appointment was removed. It has 14 columns: two identifiers (`appointment_id`, `patient_id`), the booking (`booking_channel`, `site`, `clinic`, `booked_on`, `appt_date`, `appt_hour`, `lead_days`, `reminder_sms`), the patient as registered (`age`, `sex`, `distance_km`) and the answer, `no_show`. Following the clinic's dictionary, `no_show` is 1 for a DNA (the patient neither came nor cancelled) or a Late cancel (cancelled on the day itself), the two ways a slot is lost. There are 319 no-shows, a rate of 0.1329. `age` is blank in 70 appointments and `sex` in 113, and no other column has blanks.
 
The rows are not independent. The 2,400 appointments belong to 829 patients, a median of 2 each and up to 17, and 54 patients missed two or more. A model whose test folds contain patients it trained on is rewarded for recognising the patient rather than the booking, so every score here comes from folds grouped by `patient_id`.
 
## 2. How it was collected and what was done to it
 
Every row in these files is generated and nobody in them exists. The datasheet is written as if the patients were real.
 
The appointments come from the booking portal (2,148, kept by the online services team) and the reception phone log (252, kept by the reception supervisor), and no appointment appears in both. The booking columns are written at booking. `status` is typed later by each site's front desk, and `letter_sent` is written by the front desk once the status is known. `age`, `sex` and `distance_km` come from the registration system (1,330 rows, owned by the registration team) and are written when the patient registers.
 
The register holds 1,330 rows for 1,300 patients, because 30 patients have two rows. A join that nobody checked copied those patients' 67 appointments, which is why the first table had 2,467 rows. I kept the lower row of each pair: in all 30 pairs it is the same age or one year older with a new distance, so it reads as the later registration. The 30 ids are listed in `ingest_report.json` for the registration team to confirm. In Week 2 I blanked both rows instead, but there nothing showed which record was newer.
 
An audit of 21 rules, one for each line of the dictionary, flagged 583 appointments (`violations.csv`). It found five kinds of fault, and I repaired all of them, because each appointment was real and only one value was wrong. I mapped 492 spellings of `sex` (Female, FEMALE, male, Unknown and others) to F, M or blank, and set 70 placeholder ages (−1, 999) to blank. 22 booking dates fell after their appointment. All 22 have a day of 12 or less, and swapping day and month puts each booking 2 to 42 days before the appointment. 5 appointments dated 2052 became 2025. 18 appointments marked Cancelled had been cancelled on the day, and 7 were marked "Cancelled late", so all 25 became Late cancels, which means 25 no-shows that the raw status hid now count. The ledger (`ledger.csv`) has nine steps that each removed 0 rows. The date repairs are inferences that the portal's owner should confirm.
 
`letter_sent` exists only after the outcome. With every column, the first model scored a ROC-AUC of 0.9378 (sd 0.0200), and `letter_sent` alone scored 0.9230. Without it, the score fell to 0.6563 (sd 0.0488) (`baseline.json`), so that first score measured the front desk's paperwork. The clean table also drops `status` and `cancelled_on`.
 
## 3. Who the rows are about and how easily they can be found
 
Every row is about a patient, so although the table holds no names, it is personal health data: the kind of appointment (Counselling, Diabetes review) and whether it was missed both say something about a person's health. `patient_id` links a patient's appointments together. `age`, `sex` and `distance_km` describe the person, and `site`, `appt_date` and `appt_hour` say where they were and when.
 
The table below counts how many appointments can be singled out by columns that each look harmless on their own (`uniqueness.json`):
 
| Columns somebody knows | Alone in the table | In a group of fewer than 5 |
|---|---|---|
| age, sex | 0.6% | 5.2% |
| age, sex, site | 10.2% | 55.8% |
| age, sex, site, clinic | 53.0% | 96.5% |
| site, date, hour | 83.5% | 100% |
 
A neighbour who knows a patient's age, sex and site narrows more than half the appointments to a group of fewer than five. Knowing the clinic as well leaves 1,273 appointments alone, and reading that row also reveals the kind of care. Anyone who saw a patient in a waiting room finds that appointment in 83.5% of cases, and learns whether they missed it. Because a patient's appointments share their age, sex and site, patients are easier to find than these per-appointment counts suggest.
 
Hashing the patient id hides nothing. The dictionary says an id is a number from 10001 to 11300, so anyone holding a hash can try all 1,300 possible ids, and doing so reversed all 200 hashed ids in a sample. Before the table goes to anyone outside the clinic, I would replace `patient_id` with a random id, cut age into the bands used in part 4, round `distance_km`, reduce `appt_date` to the month and `appt_hour` to morning or afternoon, and run the count again. How long the row-level table is kept is for the data protection lead to decide. I would keep it only while the model is built and checked.
 
## 4. How well a model works on it, and for whom
 
The model ranks the day's bookings so that reception can phone the patients most likely to miss. On 25 folds grouped by patient (`evaluation.json`), the logistic pipeline scores a ROC-AUC of 0.684 (sd 0.029) and a PR-AUC of 0.273, against a floor of 0.133, which is a lift of 2.05. The one-line rule "flag every Counselling or Dermatology appointment" scores 0.594 (sd 0.032), a lift of 1.32. The pipeline beats the rule in all 25 folds, by 0.090 (sd 0.025). A depth-4 tree is worse, by 0.045 (sd 0.034), and class weights change nothing, at +0.0004 (sd 0.0042). I chose the rule after looking at the whole table, so its score is slightly flattering.
 
Two earlier scores were wrong. The first, 0.938, came from `letter_sent` (part 2). The highest score in Stage 5, 0.937 (`features.json`), gave each appointment its patient's no-show rate, a rate that included that appointment's own outcome. Target-encoding the patient scored 0.711 on a random split but 0.685 grouped, because it was memorising patients who were also in the test folds, so I used the pipeline without the patient.
 
The model's probabilities are low: at 0.5 it flags 18 appointments and finds 10 no-shows (`imbalance.json`). At a threshold of 0.133 it flags 868 appointments, about 3.5 calls a working day, and finds 189 of the 319 no-shows (recall 0.593). 679 of those calls go to patients who would have come anyway, and 130 no-shows are still missed. The rule makes 465 calls and finds 114.
 
The table below is the model at 0.133, sliced by who the patient is and where they are seen (`slices.csv`). Booking channel and reminder are left out because they describe the booking, not the patient, and the gap between their values is small. Slices with fewer than 20 no-shows are marked small, because a recall from so few is too uncertain to quote.
 
| Slice | Appointments | No-shows | Rate | Recall | Precision |
|---|---|---|---|---|---|
| all | 2,400 | 319 | 0.133 | 0.593 | 0.218 |
| age under 30 | 308 | 64 | 0.208 | 0.719 | 0.284 |
| age 30 to 44 | 567 | 83 | 0.146 | 0.783 | 0.234 |
| age 45 to 59 | 700 | 79 | 0.113 | 0.456 | 0.154 |
| age 60 to 74 | 457 | 55 | 0.120 | 0.509 | 0.233 |
| age 75 and over | 298 | 29 | 0.097 | 0.345 | 0.196 |
| age unknown (small) | 70 | 9 | 0.129 | 0.444 | 0.174 |
| sex F | 1,294 | 158 | 0.122 | 0.500 | 0.205 |
| sex M | 993 | 145 | 0.146 | 0.710 | 0.237 |
| sex unknown (small) | 113 | 16 | 0.142 | 0.438 | 0.149 |
| Counselling | 254 | 73 | 0.287 | 0.986 | 0.289 |
| Dermatology | 211 | 41 | 0.194 | 0.829 | 0.222 |
| Physiotherapy | 374 | 59 | 0.158 | 0.661 | 0.195 |
| Diabetes review | 338 | 44 | 0.130 | 0.455 | 0.152 |
| General review | 834 | 72 | 0.086 | 0.292 | 0.196 |
| Blood test | 389 | 30 | 0.077 | 0.100 | 0.111 |
| Harbour Road | 407 | 73 | 0.179 | 0.740 | 0.238 |
| Ashby Lane | 263 | 25 | 0.095 | 0.360 | 0.170 |
 
The model mostly follows each slice's own no-show rate. It finds 72 of the 73 Counselling no-shows but 3 of the 30 in Blood test. The group it serves worst is not a small one. General review is the largest clinic and holds as many no-shows as Counselling, yet only 29% of them are found. Women are found at a recall of 0.500 against 0.710 for men, on 158 and 145 no-shows, and patients aged 75 and over at 0.345. The overall recall of 0.593 hides all of this.
 
The clinic should use the score as a call list, give General review and Blood test a lower threshold or a share of the calls of their own, and check recall by clinic and sex every month. It should not use the score to refuse, double-book or charge a patient, because four calls in five go to someone who would have come.
 
## 5. Who may use it, who looks after it, and what is left to ask
 
Reception and site managers may use the row-level table to plan calls. Anyone outside the clinic should get the aggregates instead (the slice table and `evaluation.json`), or the coarsened table described in part 3, and only with the data protection lead's agreement.
 
The booking portal belongs to the online services team, the phone log to the reception supervisor and the register to the registration team, and statuses are typed by each site's front desk under the site manager. A fault should be reported to the owner of the system it came from and corrected there, not in this table. The table is then rebuilt by running the nine stages again, and `make check9` and `make verify` must pass. How often it should be rebuilt is not known. I would suggest monthly, so that the slice checks above have fresh numbers.
 
Questions an outsider would still have:
 
- Were patients told their bookings would be used this way? Not known; the data protection lead.
- Which register row is right for the 30 patients? The registration team.
- Did the portal write the 22 dates month first? The online services team.
- How many calls can reception make a day? The site managers, and the answer sets the threshold.
- Do text reminders prevent no-shows? This table cannot say, because reminders were not assigned at random.
- Will 2026 look like 2025? Not known, because no model was tested on a later period.