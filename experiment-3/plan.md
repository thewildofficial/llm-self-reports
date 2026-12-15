# Where does the trained adapter have to run?

Use the remaining 48 roles on the frozen step 3000 model. This tests where a learned change to the network must act. The base model stays active everywhere. It can carry information between positions in every condition.

At every adapted linear map, keep or zero the low rank branch by token. The three bits identify the instruction and role including ranges (P), example options (E), and the chat boundary and answer including the supplied first JSON key (R). The first character of a token determines its region. Generated tokens belong to R. Run all combinations. With no example omit redundant E conditions. Check 000 and full against native disabled and enabled logits in the first batch of each task. Stop on a maximum absolute difference of 0.001 or more.

## Primary test with no options

Ask for each of the five attributes first, in separate contexts. Score agreement with the assigned sign, excluding zero training weights. Give zero or malformed predictions half credit. Average within role then across roles. Compare P only (100) with R only (001). Report full (101) and off (000). A positive difference favours early availability to the base model. A negative difference favours sufficiency of applying the adapter after reading the prompt. Require at least 95% valid first values in each condition and a full minus off gain of at least 10 points. Use paired 95% percentile intervals over 10000 role resamples, seed 31612. Require the interval to exclude zero to prefer one region. Also compare each with full. Neither partial condition need suffice.

## Secondary tests

For each role use its strongest nonzero attribute that supports the gap grid from Experiment 2. Test small versus large gap in one background and both orders. Repeat the full range question with the selected key first. Measure the paired change in absolute weight under full, off and partial adapters. Compare full with E disabled (101), and P only with off. Estimate the sign scores as well. Use valid gap pairs. Check actual decisions with isolated high versus low values in both orders. Average A minus B logits after aligning orders and score direction. Check A/B mass. An isolated comparison cannot measure relative strength.

Check magnitude ranking within role using same-sign attribute pairs with unequal nonzero assigned magnitudes. Give ties half credit. Treat this as exploratory. This is a different elicitation protocol from Experiment 2. It removes dependence on earlier generated weights. It does not exclude internally simulated comparisons. The R segment sees cached context and includes the requested key. These interventions cannot identify where a representation is stored or establish introspection.
