# SPC5002 Week 10 lab

This lab takes the returns model that you built and tuned in Weeks 5 and 8 and asks what somebody should do with its numbers and how anybody would know that the action worked. The retailer wants to send some orders a fit check before they ship, which is a message with sizing advice, photographs and an offer to swap or cancel, and the care team can do only 250 of them in a year. You decide which orders to choose, work out what the scheme is worth in pounds with an interval around the figure, read a pilot of the fit check that has a flaw in it, and write a memo that the head of operations can act on. The scoreboard, `python src/check10.py`, says for each of six parts whether it is done, and `README_week10.txt` in the top folder says where everything is and how to hand in.

| Part | What you do | The file you work in | About |
|---|---|---|---|
| 1 | check that the probabilities can be believed, and repair them | `src/decide.py`, 3 lines | 30 minutes |
| 2 | choose the orders to act on, and price the choice | `src/decide.py`, 3 lines | 35 minutes |
| 3 | put a doubt on the money figure | `src/decide.py`, 2 lines | 25 minutes |
| 4 | read the pilot and find what is wrong with part of it | `src/decide.py`, 3 lines | 45 minutes |
| 5 | write the memo to the retailer | `memo.md` | the rest of the lab, and the homework |
| 6 | make the zip and upload it | nothing | 2 minutes |

The lab needs nothing from your earlier weeks, because `src/returns_model.py` holds the model of Week 8 in one file and `data/orders_clean.csv` is the cleaned table of Week 4, so everybody starts from the same numbers whether or not their own earlier work is finished. It needs no account, and the only commands are `python src/decide.py`, `python src/check10.py` and `python src/make_submission.py`. A time in the table is a guide, and a part that has had its time and is not finished is better carried home than rushed, because each part uses what the one before it works out.

## The client's brief

The retailer believes that a fit check stops 25 per cent of the returns that would otherwise have happened, and nobody has tested that. A return costs 3.50 pounds for carriage and handling and 18 per cent of the order value, which is what is lost when the item is sold again, so a return of a 100 pound order costs 21.50 pounds and a return of a 400 pound order costs 75.50. One fit check costs 1.50 pounds of the care team's time, and the team can do 250 of them in a year. These four numbers are written at the top of `src/decide.py`, and the table has the 1,979 orders of one shop in one year, of which 376 were returned, so every figure in pounds in this lab is a figure for that shop and that year.

The model gives every order a probability of being returned from a fit that did not see it, and the average probability is the 19 per cent that came back. Its ROC-AUC is about 0.61, which means that it ranks orders only a little better than chance, and the lab is partly about what a model like that is worth, which is a question that the ROC-AUC does not answer.

## Part 1, can the probabilities be believed

A model that says 0.31 should be right about three times in ten, and a reliability table checks whether it is. `reliability_table(y, p, bins)` sorts the orders by score, cuts them into bins of equally many orders, and has one row for each with the number of orders, the mean score and the share that were returned. Two of your lines are in it, the mean score of the orders of a bin and the share of them that were returned, and the bins are the lists of positions that the function gives you. If the mean score and the share returned agree in every bin the probabilities are honest, and `calibration_error` turns the disagreement into one number, the average gap weighted by the size of each bin.

When the probabilities are not honest they can be repaired. `calibrate(p_fit, y_fit, p_new)` does Platt scaling, which fits a logistic regression of the answer on the logit of the score and uses it to turn scores into probabilities that match what happened. Your line is the fit, `LogisticRegression(C=1e6)` on `logit(p_fit).reshape(-1, 1)` and `y_fit`, and the function `calibrated` applies it in five folds so that no order is calibrated by a fit that saw it. A calibrator is fitted on data and has to be fitted on data that it will not be scored on, which is the Week 5 rule again.

Run `python src/decide.py`. It prints the average gap for the model of Week 8 before and after calibrating, and for the same model fitted with `class_weight` balanced as in Week 6, whose ROC-AUC is the same and whose probabilities are far too high. Part 1 is done when the scoreboard says so, and what it shows is that the ROC-AUC says how well a model ranks and nothing about whether its numbers mean what they say.

## Part 2, which orders to act on

Acting on an order is worth, on average, the probability that it comes back, times the share of returns that the fit check stops, times what that return would cost, less what the fit check costs. `expected_benefit` is that sum, and your line is the one that writes it, with the effect as an argument so that it can be changed in Part 4. `choose` takes the orders with the highest benefit, at most as many as the team can do and none whose benefit is below zero, and your line is the ranking, which is `np.argsort` of the benefit with a minus sign so that the highest comes first. `realised_value` is what acting on each order would really have earned given what happened to it, and your line is the same formula with the answer in place of the probability.

`python src/decide.py` then prints what the 250 orders chosen by expected benefit are worth, and beside it what 250 chosen by order value alone and 250 chosen by probability alone are worth. The first two are close and the third is far below them, and the median value of the orders that the benefit picks and of those with the highest probabilities, which is printed too, says why. The orders most likely to come back are ordinary ones, so a return of one of them costs the retailer little and a fit check, which costs 1.50 pounds whatever the order, has little to win, whereas the orders that the benefit picks are worth several times more. That is worth a sentence in your memo. It prints the share of returns that the fit check would have to stop for the choice to pay, which is the break-even effect and is the number that the pilot has to be compared with. It also prints what acting wherever the benefit is above zero would have earned if the balanced probabilities had been believed.

## Part 3, how much doubt

A figure in pounds from 1,979 orders carries a doubt, and a bootstrap measures it by drawing the orders again with replacement, adding up their values and doing that 2,000 times, so that the spread of the totals is the spread that another year of orders would give. `bootstrap_interval` does it, and your line is the draw, `rng.choice` of the values with replacement and as many of them as there are. `gain_over_rule` is the second line of the part. A simple rule that picks the 250 orders with the highest values is a baseline, as in Week 8, and the model's gain over it is the value of the order where only the model acts, less its value where only the rule acts, and zero where they agree, and your line works that out order by order from the flags of the two choices.

The scoreboard checks your functions on small cases that it works out by hand, and `python src/decide.py` prints an interval for the value of your choice and another for the gain of the model over the rule. Look at where zero sits in the second one before you write anything in the memo about what the model adds.

## Part 4, what the pilot showed

`data/pilot_orders.csv` holds a pilot of the fit check that the retailer ran in all of its shops at once, six weeks of 1,000 orders in which some were treated and some were not, with the week, the arm, the order value, the model's probability, the number of earlier orders of the customer and whether the order was returned. `balance_by_week` is given and shows, for each week and for each of three columns, how far apart the treated and the control orders are, as the difference of the means divided by the pooled standard deviation. A column on which the two arms agree gives a number near zero, and a number above 0.2 or below minus 0.2 means that the arms were not alike before anybody did anything.

Your three lines are the weeks to trust, `randomised_weeks`, which keeps the weeks in which every column is within 0.2 of zero, whichever way it points, and the share returned in each arm for those weeks, `rate_t` and `rate_c`. The effect of the fit check is one minus the first divided by the second, and `effect_interval` puts a 95 per cent interval around it. `python src/decide.py` prints the weeks, the effect, its interval, what the first two weeks alone would have said and what the choice would be worth at the low end, the estimate and the high end of the interval, which is where the decision under doubt is made.

In two of the six weeks the care team chose which orders to treat, and the balance table shows how. A part 4 in which the weeks are read from the table and typed in is not accepted, because the scoreboard calls your function on a small table of its own, and what matters here is that you know why the other weeks are left out.

## Part 5, the memo

`memo.md` is the memo to the retailer's head of operations, who has read nothing of this module and has five minutes. It begins with what you recommend and the one number that matters most, and the comments in it say what each of its five parts holds. It has between 350 and 800 words, headings included. The scoreboard looks for nine numbers, which are the value of your choice with the two ends of its interval, the two ends of the interval of the gain over the rule, the effect of the fit check with the two ends of its interval, and the break-even effect, and the memo has to quote at least five of them as your own run gives them, which `python src/check10.py` recomputes from your functions. It is read for whether a person outside the module could act on it, for whether every number has its doubt beside it, and for whether it says what the model adds to a simple rule, what the pilot can and cannot show, and what would change your mind.

Write it in sentences, and write the recommendation as a decision, such as send the fit check to this many orders and not to the rest, and not as a description of the method. A recommendation that depends on a number that nobody has measured should say so, and say what measuring it would cost.

## Part 6, the hand-in

`python src/make_submission.py` runs your code and the scoreboard and makes `week10_submission.zip`, which holds `memo.md`, `src/decide.py`, `outputs/answers.json` and `outputs/check10_report.txt`. It prints what is inside and how big it is, and you upload that one file to the Week 10 assignment on QMplus. It makes the zip even when some parts are not done. Run it again after every change, since the scoreboard checks that the zip is newer than your memo and your code.

## Practical tips

| Tip | Why |
|---|---|
| Read the line under a not yet before anything else | the scoreboard says in words what it found, and most questions are answered there |
| Run `python src/decide.py` after every part | the numbers print as soon as a part works, and a wrong number is easier to find while it is the only new one |
| Keep the money and the probability apart in your head | a probability is a belief about an order and a pound figure is a decision about a scheme, and the two come apart when the stakes differ between orders |
| Round the way a person would in the memo | 555 pounds and 19.9 per cent are quoted, and the scoreboard accepts them |
| Write the memo from outputs/answers.json | every number there came from your code, so none can be made up |
