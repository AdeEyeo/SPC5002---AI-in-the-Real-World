SPC5002 WEEK 10, WHAT IS IN THIS FOLDER AND WHAT YOU HAVE TO DO

WHAT THE WEEK IS ABOUT

A model that ranks orders a little better than chance does nothing until
somebody decides what to do with its numbers, and this week you make that
decision for the returns model of Weeks 5 and 8. The retailer wants to send
some orders a fit check before they ship, which is a message with sizing
advice and an offer to swap or cancel, and the care team can only do 250 of
them in a year, so you work out which orders to choose, what the scheme is
worth in pounds, how sure anybody can be of that, and what a pilot of the fit
check really showed. You end with a short memo to the head of operations.
Everything happens inside this folder, so none of your earlier work is needed,
and the hand-in is one zip that a script makes for you, with nothing to commit
or push.

THE WORK AT A GLANCE

    Part  What you do                                    The file you edit  What it needs
    1     check that the probabilities can be believed   src/decide.py      3 lines
    2     choose the orders to act on                    src/decide.py      3 lines
    3     put a doubt on the money figure                src/decide.py      2 lines
    4     read a pilot and find its flaw                 src/decide.py      3 lines
    5     write the memo to the retailer                 memo.md            350 to 800 words
    6     make the zip and upload it                     nothing            one command

python src/check10.py is the scoreboard. It has six lines, one for each part,
says done or not yet for each, and under a line that is not done says in words
what is missing. The work is complete when it says 6 of 6 done. The Friday lab
covers parts 1 to 4, and the homework finishes them, writes the memo and makes
the hand-in.

HOW TO START

You need Python 3.11 or newer with the packages of the earlier weeks, which
are pandas, numpy, scikit-learn and matplotlib, and nothing else is installed
this week. If you have no such environment, requirements.txt lists the
packages, and pip install -r requirements.txt installs them. Every command is
a Python command, so it works in the same way on Mac, Linux and Windows, and
if python is not found on your machine, py or python3 is the same program.

    unzip lab_week10.zip        (or extract it with your file manager)
    cd lab_week10
    python src/check10.py

The scoreboard should say 0 of 6 done and, under every line, what is still
missing. If it does, everything is installed and you can begin.

WHERE EVERYTHING IS

    lab_week10/
        README_week10.txt        this file
        memo.md                  your memo, which you write in place of the comments in it
        requirements.txt         the packages, as in the earlier weeks
        docs/week10_brief.md     the instruction sheet of the lab, part by part
        docs/week10_homework.md  what is finished at home, and what is read when it is marked
        docs/memo_template.md    the memo as it was handed out, which the scoreboard compares yours with
        data/orders_clean.csv    the 1,979 orders of Week 4, with the column returned
        data/pilot_orders.csv    the pilot of the fit check, 6,000 orders over six weeks
        src/returns_model.py     the returns model of Weeks 5 and 8 and its scores, supplied
        src/decide.py            parts 1 to 4, the only code file that you edit
        src/check10.py           the scoreboard, supplied
        src/make_submission.py   makes week10_submission.zip, supplied

Running the scripts adds outputs/answers.json, which holds every number that
your code works out, outputs/check10_report.txt, which is the scoreboard as it
last ran, and week10_submission.zip, which is the hand-in. Only src/decide.py
and memo.md are yours to change.

THE CLIENT'S BRIEF

The retailer believes that a fit check stops 25 per cent of the returns that
would otherwise have happened, which nobody has tested. A return costs 3.50
pounds of carriage and handling plus 18 per cent of the order value, which is
what is lost when the item is sold again, and one fit check costs 1.50 pounds
of the care team's time. The team can do 250 fit checks in a year. These four
numbers are written at the top of src/decide.py, and the table is the 1,979
orders of data/orders_clean.csv, which stand for one year of orders in one of
the retailer's shops, so a figure in pounds in this lab is a figure for that
shop and that year.

WHAT YOU DO IN THE LAB

Part 1 asks whether the probabilities of the model can be believed. You fill
in three lines of src/decide.py, which are the mean score and the share
returned of each bin of a reliability table, and the line that fits a logistic
regression to the logit of the score, which is Platt scaling. After that
python src/decide.py prints the average gap between what the model says and
what happened, before and after calibrating, for the model of Week 8 and for
the same model fitted with balanced class weights.

Part 2 chooses the orders. The three lines are the expected benefit of acting
on an order, the ranking of the orders from the highest benefit to the lowest,
and what acting on each order really earned given what happened to it. python
src/decide.py then prints what the 250 orders chosen by expected benefit are
worth, what 250 chosen by order value alone are worth, and what 250 chosen by
probability alone are worth, with the median value of the orders that the
benefit picks and of those with the highest probabilities, which says why the
last is worth so little, and the share of returns that the fit check has to
stop for the scheme to pay.

Part 3 puts a doubt on the money. The two lines are the resampling step of a
bootstrap, which draws the values again with replacement, and the gain that
the choice of the model adds to the choice of a simple rule, order by order.
The result is an interval in pounds for the value of the choice and another
for the gain of the model over the rule.

Part 4 reads the pilot in data/pilot_orders.csv, which the retailer ran in all
of its shops at once, six weeks of 1,000 orders in which some were given a fit
check and some were not. The three lines pick the weeks in which the treated
and the control orders look alike and work out the share returned in each arm.
In two of the six weeks the care team chose which orders to treat, which the
balance table shows, and the other four weeks are the ones that tell you what
the fit check does.

A part is done when its line of the scoreboard says done. Run python
src/decide.py to see the numbers and python src/check10.py to see what is
missing, and do the parts in order, because each one uses what the one before
it works out. The full wording of each part is in docs/week10_brief.md.

THE MEMO

memo.md is the memo to the retailer's head of operations, who has read nothing
of this module and has five minutes. It has the five parts that the file
names, which are a recommendation first, what the model can and cannot do,
what the fit check is worth, what the pilot showed and what to do next. It has
between 350 and 800 words, headings included and comments not counted. It
quotes at least five of nine numbers that your own run of src/decide.py
prints, and the nine are the value of your choice with the two ends of its
interval, the two ends of the interval of the gain of the model over the rule,
the effect of the fit check with the two ends of its interval, and the break-
even effect, which the scoreboard checks against your code. It is read for
whether a person outside the module could act on it, and for whether it claims
anything that your numbers do not support.

WHAT YOU HAVE TO HAND IN

You hand in one file, week10_submission.zip, which the command below makes. It
runs your code and the scoreboard, puts memo.md, src/decide.py,
outputs/answers.json and outputs/check10_report.txt into the zip, and lists
what is in it. You upload that file to the Week 10 assignment on QMplus and
nothing else. The zip is a few kilobytes, so no upload should fail for size,
and it does not matter if some parts still say not yet, because a hand-in that
is not finished is worth more than none. Run the command again after every
change, since the scoreboard checks that the zip is newer than your work.

    python src/make_submission.py

If QMplus refuses the file, check that it is the file called
week10_submission.zip, try another browser, and show the problem to a
demonstrator or to the module organiser on the same day with a screenshot of
the error, which is the quickest way to get it solved. Do not upload the
folder.

WHEN THE ASSIGNMENT IS COMPLETE

python src/check10.py ends at 6 of 6 done, memo.md is your own writing, and
week10_submission.zip is uploaded.

IF A COMMAND STOPS

A message that says python is not found means that your terminal does not know
the name, and py or python3 is the same program on many machines. A message
that says that a module such as sklearn is missing means that you are not in
the environment of the earlier weeks, so activate it, or run pip install -r
requirements.txt.

A line of the scoreboard that says not yet always says why, and the first
thing to do is read it. The causes that come up most often are a TODO line
that is still empty, which stops src/decide.py with a message that names the
function, a ranking that runs the wrong way round, which prints a large
negative value in Part 2, and a memo that is still the template or is shorter
than 350 words or longer than 800.

A memo that quotes fewer than five of your numbers is told which ones it is
missing, and the numbers are written to outputs/answers.json by python
src/decide.py. The scoreboard accepts a number rounded as a person would round
it, so 555 for 555.2 and 19.9 per cent for 0.199. It works things out from
your functions every time that it runs, so a change to src/decide.py changes
the numbers, and a memo written from earlier numbers has to be written again.