# Comparison Rule

Written down **before** comparing, so the rule can't be bent to fit the numbers afterwards.

A new prompt is **better** than the old prompt if all three are true:

1. **Every request of the new prompt succeeds.** In `03-test-results`, every case has `"succeeded": true`.
2. **For each of the 4 criteria, the average score over all cases does not drop.**
3. **At least one criterion's average goes up.**

Otherwise the new prompt is **not better**.

## Why averages, and not single cases

Each case runs only once, so a single score can move by ±1 just by chance. One case moving
barely changes the average over 15 cases, so the average is a fairer signal.

## Why each criterion on its own

The 4 criteria are never merged into one number. A drop in one criterion can't hide behind
a rise in another.

## What the other tables are for

The comparison also shows every case, and the averages per language and per difficulty.
They are not used for the verdict. They show **where** things changed, so you know which
judge reasons to read.
