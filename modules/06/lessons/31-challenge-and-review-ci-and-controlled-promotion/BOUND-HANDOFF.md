# L31 follow-on: Challenge the bound handoff

Use the [L30–31 bound route lab](../30-guided-build-ci-and-controlled-promotion/bound-route/README.md)
after the original held-rejection exercise. The saved L31 fixtures each
isolate one failure under a **fixed minimum**; keep those reports separate.
The follow-on applies the L30 **candidate-versus-baseline** rule and verifies
that the staging consumer independently refuses failed evidence and an
out-of-context review. Do not carry L31's score thresholds into L30.

Record the individual rejected input, the first failing rule, the local exit,
and the unchanged baseline fingerprint. For a passing comparison, explain why
a matched dry-run still does not establish authorization or staging success.
In the hosted columns of the original worksheet write **NOT RUN** for workflow,
staging job, and default-branch history. The reference solutions and exact
expected outcomes are in the linked lab. Never activate a workflow or write a
staging record to complete this follow-on.
