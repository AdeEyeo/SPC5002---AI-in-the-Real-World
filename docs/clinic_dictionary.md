# The clinic's dictionary

The clinic is a small network of six sites that books patients into six kinds of appointment, and the table of this lab holds every appointment that was booked for 2025, with the patient's details from the registration system and what happened on the day. The dictionary below says what each column holds, which values it may take and when the clinic writes it, and a rule in the audit of Stage 3 is one sentence of it written as code that a row can break.

| Column | What it holds | What it may be | When it is written |
|---|---|---|---|
| `appointment_id` | one appointment | APT- and six digits, different in every row | at booking |
| `patient_id` | the patient | five digits, from 10001 to 11300 | at booking |
| `booking_channel` | how the appointment was made | online or phone | at booking |
| `site` | where the appointment is | Millbrook Central, Eastfield, Harbour Road, Westgate, Stonebridge or Ashby Lane | at booking |
| `clinic` | the kind of appointment | General review, Physiotherapy, Diabetes review, Blood test, Dermatology or Counselling | at booking |
| `booked_on` | the day the booking was made | a date | at booking |
| `appt_date` | the day of the appointment | a date, Monday to Friday | at booking |
| `appt_hour` | the hour at which it starts | a whole number from 8 to 17 | at booking |
| `lead_days` | the days from the booking to the appointment | `appt_date` minus `booked_on`, from 0 to 120, because the clinic never books further ahead than that | worked out from two dates |
| `reminder_sms` | whether the front desk ticked the text reminder when it made the booking | Y or N | at booking |
| `age` | the patient's age in whole years | from 0 to 110, and blank when it is not known | at registration |
| `sex` | the patient's sex as the registration clerk recorded it | F or M, and blank when it was not recorded | at registration |
| `distance_km` | the distance from the patient's home to the nearest site | kilometres, above 0 | at registration |
| `status` | what happened to the appointment | Attended, DNA, Cancelled or Late cancel | after the appointment |
| `cancelled_on` | the day the patient cancelled | a date, and blank unless the appointment was cancelled | when the patient cancels |
| `letter_sent` | whether the front desk sent the patient a letter about the appointment | Y or N | by the front desk, once the status of the appointment is known |

The four statuses are defined by what the clinic could do with the slot, so that an appointment is Attended when the patient came and a DNA when the patient neither came nor cancelled. A Cancelled appointment was cancelled at least one day before it, which leaves time to give the slot to somebody else, and a Late cancel was cancelled on the day of the appointment itself.

A no-show is an appointment whose status is DNA or Late cancel, because those are the two ways in which the clinic loses a slot that it could have filled, and the answer that the models of this lab predict is `no_show`, which is 1 for a no-show and 0 for every other appointment.
