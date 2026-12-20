# Failure report, the fit check after launch

## 1. What happened
 
Three things changed in the order data after the model went live, and one of them cost nearly all the money.
 
From week 6, the electronics feed stopped recording any order value above £150. This is a fault in the feed, not a change in what customers buy: once corrected, the average electronics order is £266 to £283. Order value helps decide which orders get a fit check, so the cap made expensive electronics orders look cheap. The returns score for electronics also moved, most likely as a knock-on of the same fault.
 
From week 4, Scottish deliveries took just over 7 days instead of about 3. This looks like a real change in delivery, not an error in the data.
 
From week 9, the payment label "Buy now, pay later" disappeared and "Klarna" appeared at a similar share of orders. This is probably a rename, but the payments team should confirm it.
 
## 2. How it was found
 
Each week, every column was compared with weeks 1–3. A column's alarm level is 1.5 times the largest difference seen in 500 made-up normal weeks, and an alarm counts as lasting once it sounds two weeks in a row. Measured against their alarm levels, the checks reached 70.7 times for the payment label, 13.4 times for electronics order value, 12.6 times for Scottish delivery days and 2.3 times for the electronics score. That makes four alarms but only three causes, because the score alarm most likely follows from the order value fault.
 
Checking each group separately mattered. In week 4, Scotland's check was 3.69, but for all orders together it was only 0.02, so the change was lost among the rest of the country's orders. In the same way, the model's average score moved only −0.0073, from 0.1905. Anyone watching that number alone would have missed all of this.
 
## 3. What it cost
 
Sending fit checks to the wrong orders cost about £1,422 over the twelve weeks (95% interval £969 to £1,866). The worst week was week 12, at roughly £275; any single week's figure is rough. Nearly all of the loss came from electronics. The payment label shows no clear loss. Scotland shows no loss that this method can measure, which is not the same as no loss.
 
These figures assume a fit check stops 25% of returns. The earlier pilot, run before launch, found 19.9% (8.3% to 30.1%), so the true loss could be lower or higher.
 
## 4. Who has to act
 
- **Electronics, first.** This week, the owner of the electronics order value feed should remove the £150 cap and correct the values recorded since week 6.
- **Payment label.** This week, the payments team should confirm whether Klarna replaced "Buy now, pay later". If it did, the model's owner maps the new label to the old one.
- **Scotland.** This week, the delivery team should confirm what changed. If the change is permanent, the model's owner updates the comparison weeks and refits the model.
 
## 5. What stays switched on
 
The week 6 alarm matters most: it was the first in a column that decides who gets a fit check. Had the fault been fixed straight after week 6, about £1,151 (£735 to £1,587) would have been saved.
 
Each week, keep checking order value and score by product category, delivery days by region, and payment method across all orders. The alarm level for order value is 0.0375 across all orders and 0.30 for electronics. Order value and score alarms go straight to the model's owner and the feed owner; the rest go into a weekly summary. Add a simple daily check on the largest order value in each category, which would have shown electronics stuck at £150.
 
The checks cannot see customers returning more of the same kind of order, because returns are only known weeks later. Only the returns themselves, checked as they arrive, will show that.