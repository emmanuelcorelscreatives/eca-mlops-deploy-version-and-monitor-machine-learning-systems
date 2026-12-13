# Additional L30–31 bound-route implementation

The earlier L29–31 held-promotion materials are unchanged. This additive
implementation closes a specific missing local interface: version-bound
evaluation evidence, external run-specific review context and exact-package
consumption at the staging boundary. It supplies no hosted transport.

- [L30–31 setup, inputs, exercises, solutions and integration boundary](modules/06/lessons/30-guided-build-ci-and-controlled-promotion/bound-route/README.md)
- [L31 separate rejection worksheet guidance](modules/06/lessons/31-challenge-and-review-ci-and-controlled-promotion/BOUND-HANDOFF.md)

Run only the new tests from the repository root:

```text
python -B -m unittest discover -s tests -p test_bound_route.py -v
```

This is an unprivileged file-only dry-run. A passing receipt is not an
approval or a staging success. Hosted environment, review authentication,
artifact transport, policy enforcement and job outcomes remain unverified;
they require a separately authorized implementation and observed execution.
