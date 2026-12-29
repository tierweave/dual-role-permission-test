"""Small, offline separation-of-duties exercise. No database or network access."""
import argparse
import json

# The policy owner supplies the expected result for each set of effective roles.
# Author means an organisation-wide role, regardless of who wrote the message.
CASES = (
    ("neither", (), False),
    ("reviewer", ("Reviewer",), True),
    ("author", ("Author",), False),
    ("overlap", ("Author", "Reviewer"), False),
)


def evaluate(roles):
    return {
        "reviewer": "Reviewer" in roles,
        "person": "Person" in roles,
        "guard": "Reviewer" in roles and "Author" not in roles,
    }


def check():
    rows = []
    for case, roles, expected in CASES:
        effective = ("Person",) + roles
        actual = evaluate(effective)
        rows.append(dict(case=case, roles=effective, expected=expected, actual=actual))
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rule", choices=("reviewer", "person", "guard"),
                        help="Return 1 if this rule disagrees with any expected result.")
    parser.add_argument("--json", action="store_true", help="Print all four cases as JSON.")
    args = parser.parse_args()
    rows = check()
    failed = {rule: [row["case"] for row in rows if row["actual"][rule] != row["expected"]]
              for rule in rows[0]["actual"]}
    if args.json:
        print(json.dumps({"cases": rows, "failures": failed}, indent=2))
    else:
        for rule, cases in failed.items():
            if args.rule is None or rule == args.rule:
                print("{}: mismatches = {} ({})".format(rule, len(cases), ", ".join(cases) or "none"))
    raise SystemExit(1 if args.rule and failed[args.rule] else 0)
