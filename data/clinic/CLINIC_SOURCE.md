# The clinic files

Every file in this folder is generated, so nobody in them exists, and the clinic, its sites and its patients are invented. They imitate the three systems that a small network of clinics could run, and each of them has the format that its system happens to write.

| File | System | Rows | Format |
|---|---|---|---|
| `online_bookings_2025.csv` | the booking portal | 2,148 | CSV, dates day first |
| `phone_bookings_2025.json` | the reception phone log | 252 calls | JSON, with the booking nested inside each call |
| `patient_register.xlsx` | the registration system | 1,330 | spreadsheet, with two title rows above the header |
| `clinic_appointments_week1.csv` | operations, from the three above | 2,467 | CSV |

The booking portal exports one row for every appointment that a patient booked online, with the day of the booking, the day and time of the appointment, what happened to it and the day it was cancelled when it was. The reception phone log holds the appointments that patients booked by telephone, one call to an object, and it uses its own words for sites, clinics and outcomes, and records the time of the call in UTC and not as a date. The two together hold every appointment of 2025, and an appointment is in one of them only.

The registration system holds what the clinic knows about each patient, which is the age, the sex as the clerk typed it and the distance from the patient's home to the nearest site. The spreadsheet has two title rows above its header that have to be skipped when it is read.

The booking portal is run by the online services team, the reception phone log is kept by the reception supervisor and the registration system belongs to the registration team. The front desk of each site types the status of its appointments under the site manager, and the clinic's data protection lead is the person who knows what patients were told about the use of their data.

`clinic_appointments_week1.csv` is the table that operations made in the first week of the clinic's project, by joining the three sources in one step and keeping the columns that looked useful. It is what the first model of Stage 1 reads, and Stage 2 builds the table again from the sources and sets the two side by side.
