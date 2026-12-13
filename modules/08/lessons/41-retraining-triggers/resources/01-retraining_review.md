MLOps: Deploy, Version and Monitor Machine-Learning Systems — Lesson 41: Retraining triggers
Resource: retraining_review.md
Purpose: Adaptable example of a review-trigger policy and two hypothetical cases for checking how it works.

# Retraining review policy

Service: illustrative late-delivery prediction service
Review owner: model owner
Response: acknowledge a qualifying trigger within one business day

## Decision boundary

A trigger opens a review. It does not start training, approve a candidate, or replace the serving artifact.
Record the serving version, signal, time windows, owner, and decision for each review.

## Outcome-supported trigger

Reference error rate: 8%.
Error means a late/not-late prediction disagrees with its eventual delivery outcome.
Open a review when error rate is at least 12% in two consecutive completed seven-day prediction windows.
Each window needs at least 200 predictions with matched outcomes and at least 80% outcome coverage among predictions whose outcomes are due.
Evidence: matched-outcome error report and label-coverage report for both windows.
Action: open a retraining-need review; investigate matching, definitions, missing labels, slices, and upstream changes before proposing model work.

## Input-change trigger

Reference: 10% of valid requests have account_age_days below 30.
Open a review if the share reaches at least 25% in two consecutive completed seven-day windows with at least 1,000 valid requests per window.
Evidence: input monitoring report, reference report identity, request counts, and input-contract status.
Interpretation: changed inputs; model performance is not established by this signal.

## Incident override

If a required feature is missing, its meaning changes, or a feed incident makes reported values unreliable, route the issue to the incident owner.
Do not use affected records as training evidence or count an affected window as confirmation of drift.
Reassess model-related signals on valid data after the feed issue is addressed.
Urgent service protection follows the incident procedure rather than waiting for a routine trigger.

## Review evidence

Record serving artifact version and configuration; report and reference identities; window start and end; request counts; matched-outcome counts; label coverage; affected slices; data-quality findings; and incident references.
Check whether traffic, labels, error definitions, and feature meaning remained comparable. Store report identifiers, not sensitive request records, in this file.

## Review decision record

Choices: request more evidence; fix feed or measurement; propose model-update investigation; or close with reason.
Record: owner, decision time, evidence references, rationale, and next check date.
A proposed investigation is not training approval or release approval.

## Practice case A — hypothetical

Week 1: 13% error; 230 matched outcomes; 82% coverage. Inspect; one qualifying window is not enough for this routine trigger.
Week 2: 14% error; 240 matched outcomes; 85% coverage. Assume the definition is unchanged and no matching or feed problem is known.
Result: open retraining-need review. Inspect missing labels, slices, incidents, and population changes; do not start an approved replacement.

## Practice case B — hypothetical

Week 1: 26% of valid requests have account_age_days below 30. One window does not qualify.
Week 2: feed problem affects account_age_days. This is not a valid confirming window.
Result: route feed problem to incident owner; reassess drift using valid windows. No claim about model error without matched outcomes.


Verified course plan date: 2026-11-04