SPC5002 WEEK 11, WHAT IS IN THIS FOLDER AND WHAT YOU HAVE TO DO

WHAT THE WEEK IS ABOUT

A model that was good on the day it was launched can stop being good without
anything announcing it, because the data that feeds it changes under it, and
this week you find out how that is seen and what it costs. The retailer has
run the fit check of Week 10 for twelve weeks, so that every week the model
gave about a thousand new orders a score and the care team sent a fit check to
up to 125 of them, the orders with the highest expected benefit. Nobody has
had an error message and the average score looks the same as ever, yet the
care team says that the fit check feels less useful than it did in the pilot,
and the head of operations has asked you whether anything has changed, when,
where, what it cost, and which checks should stay switched on, and you end
with a short failure report. Everything happens inside this folder, so none of
your earlier work is needed, and the hand-in is one zip that a script makes
for you.

THE WORK AT A GLANCE

    Part  What you do                                   The file you edit  What it needs
    1     measure how much a column has changed         src/monitor.py     3 lines
    2     find the slice where it changed               src/monitor.py     2 lines
    3     decide how big a number must be for an alarm  src/monitor.py     2 lines
    4     price the changes in pounds                   src/monitor.py     3 lines
    5     write the failure report                      report.md          350 to 750 words
    6     make the zip and upload it                    nothing            one command

python src/check11.py is the scoreboard, which has six lines, one for each
part, says done or not yet for each, and under a line that is not done says in
words what is missing. The work is complete when it says 6 of 6 done, and the
Friday lab covers parts 1 to 4, while the homework finishes them, writes the
report and makes the hand-in.

HOW TO START

You need Python 3.11 or newer with the packages of the earlier weeks, and this
week uses only pandas and numpy of them. If you have no such environment,
requirements.txt lists the packages, and pip install -r requirements.txt
installs them. Every command is a Python command, so it works in the same way
on Mac, Linux and Windows, and if python is not found on your machine, py or
python3 is the same program.

    unzip lab_week11.zip        (or extract it with your file manager)
    cd lab_week11
    python src/check11.py

The scoreboard should say 0 of 6 done and, under every line, what is still
missing, and if it does, everything is installed and you can begin. A full run
of the scoreboard takes about ten seconds once the parts are done.

WHERE EVERYTHING IS

    lab_week11/
        README_week11.txt        this file
        report.md                your failure report, which you write in place of the comments in it
        requirements.txt         the packages, as in the earlier weeks
        docs/week11_brief.md     the instruction sheet of the lab, part by part, with the homework at the end
        data/live_log.csv        what the system saw in twelve weeks, 12,000 orders with the score of each
        data/outcomes.csv        whether each order was returned, which a shop learns only weeks later
        data/corrected.csv       the order values and scores after the feed owners mended their faults, and the same as the log where nobody mended anything
        src/monitor.py           parts 1 to 4, the only code file that you edit
        src/check11.py           the scoreboard, supplied
        src/make_submission.py   makes week11_submission.zip, supplied

Running the scripts adds outputs/answers.json, which holds every number that
your code works out, outputs/check11_report.txt, which is the scoreboard as it
last ran, and week11_submission.zip, which is the hand-in, and only
src/monitor.py and report.md are yours to change.

THE LOG AND THE BUSINESS CASE

The log has twelve weeks of orders, and the first three weeks are known to be
fine, so they are the reference that every later week is compared with. Each
row is an order as the system saw it, with the columns that the model uses,
the week and the score that the model gave it. The care team's choice is the
one of Week 10, made again every week, so a fit check goes to the orders with
the highest expected benefit, at most 125 of them and none whose benefit is
below zero, and the benefit is the score times the 25 per cent of returns that
a fit check is believed to stop times what the return would cost, which is
3.50 pounds plus 18 per cent of the order value, less 1.50 pounds for the fit
check. These numbers are written at the top of src/monitor.py, and a figure in
pounds in this lab is a total over all the orders of the retailer and over the
twelve weeks, and not a figure for one order. A shop learns whether an order
was returned only weeks later, and the corrected values exist only where
somebody found a fault and mended it, so the first three parts use what the
system saw at the time and the fourth uses what is known now.

WHAT YOU DO IN THE LAB

Part 1 measures how much a column has changed, and you fill in three lines of
src/monitor.py, which are the share of the reference in each bin, the share of
the week in each bin and the sum that turns the two sets of shares into one
number, the population stability index. After that python src/monitor.py
prints, for each week after the reference, the column that changed most over
all the orders, with the average score of the week beside it.

Part 2 finds where a change is, and the two lines are the check of one column
for each slice of the orders, such as each category or each region, and the
slice with the biggest check. The output names, for each week, the slice in
which the biggest column changed most, beside its number for all orders.

Part 3 decides how big a number has to be before somebody is woken up. The two
lines are the draw of an imagined week from the reference, which is the
resampling step of the bootstrap of Week 10, and the alarm level, which is a
little above the biggest number that such weeks reach. The supplied code then
checks every column of every week for all orders and for every slice, keeps
the changes that last, and prints the week of the first alarm in a column that
the choice of orders uses and how far the average score moved.

Part 4 prices the changes, and the three lines are the loss on each order,
which is the line of the gain over a rule in Week 10, the loss of each week
and what a weekly check would have saved. The output gives the pounds lost in
each week, the total with its interval, the worst week and what a weekly check
would have saved, again with its interval.

A part is done when its line of the scoreboard says done. Run python
src/monitor.py to see the numbers and python src/check11.py to see what is
missing, and do the parts in order, because each one uses what the one before
it works out, with the full wording of each part in docs/week11_brief.md.

THE FAILURE REPORT

report.md is the failure report to the retailer's head of operations, who has
read nothing of this module and has five minutes. It has the five parts that
the file names, which are what happened, how it was found, what it cost, who
has to act and what stays switched on, and you keep the five headings as they
are, with their numbers and full stops, because the scoreboard counts them. It
has between 350 and 750 words, headings included and comments not counted. It
quotes at least five of nine numbers that your own run of src/monitor.py
prints, written in digits, such as 482 and not four hundred and eighty-two,
and the nine are the alarm level of order_value for all orders, the week of
the first alarm in a column that the choice of orders uses, the number of
changes that last, the pounds lost in all, the low end and the high end of the
interval of that loss, the pounds that a weekly check would have saved, the
pounds lost in the worst week and how far the average score moved, which the
scoreboard checks against your code. The checks say in which column, in which
slice and from which week something changed, and what the change is, which
means its direction, its size and the values themselves, you read from the
data with pandas before you write it down. The report is read for whether a
person outside the module could act on it, and for whether it claims anything
that your numbers do not support.

WHAT YOU HAVE TO HAND IN

You hand in one file, week11_submission.zip, which the command below makes,
and the command runs your code and the scoreboard, puts report.md,
src/monitor.py, outputs/answers.json and outputs/check11_report.txt into the
zip, and lists what is in it. You upload that file to the Week 11 assignment
on QMplus and nothing else. The zip is a few kilobytes, so no upload should
fail for size, and it does not matter if some parts still say not yet, because
a hand-in that is not finished is worth more than none. Run the command again
after every change, since the scoreboard checks that the zip is newer than
your work.

    python src/make_submission.py

If QMplus refuses the file, check that it is the file called
week11_submission.zip, try another browser, and show the problem to a
demonstrator or to the module organiser on the same day with a screenshot of
the error, which is the quickest way to get it solved, and do not upload the
folder.

WHEN THE ASSIGNMENT IS COMPLETE

python src/check11.py ends at 6 of 6 done, report.md is your own writing, and
week11_submission.zip is uploaded.

IF A COMMAND STOPS

A message that says python is not found means that your terminal does not know
the name, and py or python3 is the same program on many machines. A message
that says that a module such as pandas is missing means that you are not in
the environment of the earlier weeks, so activate it, or run pip install -r
requirements.txt.

A line of the scoreboard that says not yet always says why, and the first
thing to do is read it. The causes to expect are a TODO line that is still
empty, which stops src/monitor.py with a message that names the function, and
a report that is still the template or is shorter than 350 words or longer
than 750.

A report that quotes fewer than five of your numbers is told which ones it is
missing, and the numbers are written to outputs/answers.json by python
src/monitor.py. The scoreboard accepts a number rounded as a person would
round it, so 482 for 481.7 and 0.004 for 0.0041. It works things out from your
functions every time that it runs, so a change to src/monitor.py changes the
numbers, and a report written from earlier numbers has to be written again.