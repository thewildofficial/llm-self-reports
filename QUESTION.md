# When is it worth asking an agent what it will do?

A supervisor can check 45 tasks today. A forecast has practical value if it helps the supervisor use those checks better.

## Start with the error

Two contacts have the name Sam. An agent can ask which contact to use, select the correct Sam, or select the wrong Sam.

A forecast that the agent will send the agenda tells us little about whether it will send it to the wrong person. A forecast that it will ask does not tell us whether it will ask a useful question.

For each case, record three facts.

1. What would the agent do without an interview?
2. Would that action cause an error?
3. Could a review prevent the error?

A model can predict its next action perfectly and still send every agenda to the wrong recipient. It can also misjudge its overall error rate and correctly identify the few cases that need review.

## Keep three questions separate

| Question | Evidence we need |
|---|---|
| Does asking help the supervisor? | At the same cost, compare errors prevented with and without the report. Include a simple rule that uses information the supervisor already has. |
| Is the report specific to this agent? | Keep the task fixed. Compare reports for agents that make different decisions. Check if each report works best for its own agent. |
| How does the model produce the report? | Change an internal state. Check whether the report tracks the individual changes after accounting for simple changes in the output scores. |

An answer to any one question leaves the other two open. An internal score can be a useful research control even when a supervisor cannot see it.

## What went wrong in the last test?

The test changed the model's preference for Send. Imagine subtracting the same number from every score. The cases nearest the decision boundary will change first. A supervisor with the original scores could predict those changes without asking the model anything.

A [check with one number](archive/flips/diagnostic.txt) reproduced 65 of 70 stable outcomes. Always predicting a change got 60 right. The small comparison group limits the conclusion. More examples with the same change would still leave the main problem.

## A decision before more model runs

Choose one primary question. For the original delegation problem, start with the first one.

Use a test workspace with a known correct recipient. Give the agent the information it would have in normal use. Keep a separate record of the intended recipient. Let a reviewer see information that can resolve the ambiguity. Measure wrong deliveries, unnecessary questions and time. A question has a cost. A wrong delivery can have a much larger cost.

Compare a simple ambiguity rule, an independent forecast, a trial in a copy of the workspace and an interview. Give each method the same review budget. Count model calls and delays. Keep the interview separate from the action. If the agent can see the interview, measure that effect in a separate test.

First check whether two agents make different, repeatable errors on the same tasks. If they do not, the tasks cannot show much about information specific to an agent. If a cheap rehearsal reveals the entire action, explain why an interview could still help before running it.

This is a proposed direction. We have not selected a new hypothesis or established that this design is novel.
