# Should the retailer send a fit check before an order ships?

## 1. The decision

Each year, take the orders the returns model says are worth a fit check, let a coin toss decide which 250 of them get one, and compare them with the rest, so that you learn whether it works on these orders. The number that decides whether this pays is the share of returns the fit check stops. The pilot puts it at 19.9%, somewhere between 8.3% and 30.1%, against the 10.1% needed to break even. That is probably enough, but not certainly. Picking the 250 highest-value orders would do almost as well. I use the model's list because, once corrected, its probabilities also say how many orders are worth a check.

## 2. What the model can and cannot do

The model ranks orders only a little better than chance. Shown one order that was returned and one that was not, it puts the returned one higher about 61% of the time (a ROC-AUC of 0.61). After its probabilities are corrected against what actually happened, they can be believed: the average gap between predicted and actual return rates falls from 0.035 to 0.028. A version fitted with balanced weights, which treats returns as if they were as common as keeps, ranks just as well but its probabilities are far too high, with a gap of 0.287. Believed as they stand, they would send 1,313 fit checks worth £101 instead of 404 worth £610, if the team had no limit on how many it could handle. Against the simple rule of picking the highest-value orders, the model adds £6 a year, somewhere between −£69 and £83. These orders don't show a gain, which is not the same as saying the model is useless.

## 3. What the fit check is worth

If the fit check stops 25% of returns, as the retailer assumes, checking the model's 250 orders is worth £555 a year (£320 to £822). That interval only covers which orders happened to be returned; it says nothing about whether 25% is right. The chosen orders are expensive ones, with a median value of £281 against £71 for all orders. That matters. Picking the 250 orders most likely to be returned would earn only £72, because the likeliest returns are cheap orders (median £82), where the expected saving often doesn't cover the £1.50 cost of the check. The fit check pays as long as it stops at least 10.1% of returns.

## 4. What the pilot showed, and what it did not

In weeks 1–2 of the pilot the care team chose which orders got a check, and picked its regular customers: treated orders had far more earlier orders than untreated ones, so any difference could come from the customers rather than the check. I left those weeks out. In weeks 3–6 the checks look randomly assigned, and they stopped 19.9% of returns (8.3% to 30.1%). Weeks 1–2 alone would have said 38.9%, nearly double. At the low end of the interval the scheme pays on only 47 orders, worth £55 a year; at the estimate it is worth £366 on all 250 orders; at the high end, £745. The pilot covered all shops and all kinds of orders, not this shop's high-value ones, so it cannot show that the effect holds there.

## 5. What to do next

Launch by pooling the orders worth acting on (404 a year at the assumed 25%) and letting a coin toss decide which get the check: about 250 treated, the rest as the comparison group. The two groups are then alike, as in weeks 3–6. This costs a little of the £555, because some of the best orders go to the comparison group. The test is still slow. About 22% of the chosen orders are returned, so detecting the 19.9% the pilot found needs about 1,300 orders in each group, and telling an effect near 10% from zero needs about 5,250. One shop cannot supply that for years, so the test must pool shops. If the measured effect comes in below 10.1%, stop. After launch, watch complaints, cancellations and size swaps as well as returns, because a check that turns returns into cancellations saves nothing. This analysis cannot tell you whether the effect will hold next year, or in other shops.