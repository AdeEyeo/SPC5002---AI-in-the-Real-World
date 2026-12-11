<!-- This is the memo for the retailer's head of operations, who has read nothing of this module and has five minutes.
     It is memo.md in the top folder, and you write it in place of these comments. It has five numbered parts and
     between 350 and 800 words, headings included, and the comments are not counted. Every number in it comes from
     your own run of python src/decide.py, which writes them to outputs/answers.json, and the scoreboard checks that
     the memo quotes at least five of the nine that the brief names. Write in sentences that a person outside the module follows. -->

# Should the retailer send a fit check before an order ships?

## 1. The decision

<!-- One short paragraph that begins with what you recommend, in words that the head of operations can act on, and
     gives the one number that matters most for that recommendation, with its doubt beside it. Do not begin with the method. -->

## 2. What the model can and cannot do

<!-- What the returns model is worth as a model. Its ROC-AUC and what that means for a person who has to choose
     orders. Whether its probabilities can be believed, and what the model fitted with balanced weights would have
     done to the decisions. What the model adds to a simple rule that picks the orders with the highest values, and
     how sure you are of that. -->

## 3. What the fit check is worth

<!-- The value in pounds of acting on the 250 orders that you chose if the fit check stops the 25 per cent of returns
     that the retailer assumes, with the interval that comes from which orders happened to be returned, and the share
     of returns that the fit check has to stop for it to pay, which is the break-even effect. Say which orders are
     chosen, in words, and why a high probability alone is not enough. The doubt about the effect itself comes in
     part 4. -->

## 4. What the pilot showed, and what it did not

<!-- Which weeks of the pilot you used and why you left the others out. The share of returns that the fit check
     stopped, with its interval, and what the first two weeks would have said if somebody had trusted them. What the
     pilot is worth if the effect is at the low end of its interval, and at the high end. -->

## 5. What to do next

<!-- The next step that you would take, and what would make you change your mind. What you would watch after launch,
     and one thing that this analysis cannot tell the retailer. -->
