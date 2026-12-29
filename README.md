# Test overlapping roles before widening a permission rule

A reviewer can review messages. An author cannot. What happens when one person has **both roles**?

The policy owner says an Author must never review any message, even someone else’s. An AI coding assistant suggests changing the review rule from Reviewer to Person. The original rule already breaks the policy. Testing the two roles separately hides the problem.

[Try the four cases in your browser](https://tierweave.dev/docs/test-overlapping-roles?source=github) or run the offline check with Python 3. No account, packages, database or network connection required for the check.

```sh
python3 check_dual_roles.py
```

| Effective roles beyond Person | Owner expects | Reviewer rule | Person rule | Application guard |
| --- | --- | --- | --- | --- |
| Neither | Deny | Deny | Allow | Deny |
| Reviewer only | Allow | Allow | Allow | Allow |
| Author only | Deny | Deny | Allow | Deny |
| Both | Deny | Allow | Allow | Deny |

Every person has the Person label. The first rule admits everyone with Reviewer. The second admits everyone. The application guard requires Reviewer **and** excludes Author. Rolling back the edit still leaves the overlap. If the owner only forbids reviewing your own work, compare identities on each message instead.

## Use it as a regression test

```sh
python3 check_dual_roles.py --rule reviewer
python3 check_dual_roles.py --rule person
python3 check_dual_roles.py --rule guard
python3 check_dual_roles.py --json
```

The first two commands intentionally exit 1. The guard exits 0. With no rule selected, the script reports every rule and exits 0. [cases.json](cases.json) contains the expected inputs and output. The Python check uses explicit effective roles. It never queries a server, infers other inherited roles or enforces a policy.

**Try changing the policy in a copy.** Set the expected result for overlap to True in CASES. The original rule now matches all four cases, and the guard rejects one legitimate reviewer. The business owner decides which answer is correct.

The supplied JSON and schema suite describe the original policy. To update both in your copy, regenerate the JSON with `python3 check_dual_roles.py --json > cases.json` and change `FORBID overlap` to `REQUIRE overlap` in `roles.model`. The updated Reviewer schema passes all four cases. The Person schema still fails two. Use `--rule` when you need a failing exit code in continuous integration.

## Reproduce the two schema checks in TierWeave

The [0.8.1 prerelease](https://tierweave.com/status.html#evaluation-access) is available by request. The engine is separate. With its CLI available in this directory, run each check individually.

```sh
tierweave check --json reviewer.lg roles.model
tierweave check --json person.lg roles.model
```

With the original policy, both return exit 1 with complete results. The first fails only overlap. The second fails overlap, author and neither. Inspect the failed overlap test’s subject_lineage. The label Both inherits the Reviews relation through Reviewer in the original rule. This example explicitly names Both as a subtype of Author and Reviewer. It does not enumerate every possible label combination.

These tests inspect graph schema coverage. FORBID is an expectation in a test. It does not stop a write. The guard is application logic. TierWeave 0.8.1 gives each accepted server client full access. Use invented data only. Production readiness is unverified.

For a supplier workflow, try replacing Author with BankDetailsEditor and Reviewer with PaymentApprover. First decide whether the exclusion applies across all suppliers or just one supplier. The second case needs an identity and supplier check as well.

[Model checks and counterexamples](https://tierweave.dev/docs/agent-api#counterexamples-and-regression-suites)
