"""Create once or audit a Software Commons index ruleset. No bypass or update path."""
import argparse
import json
import re
import subprocess

ACTIONS = 15368
SCES = "Evidence / SCES validation"


def api(path, body=None):
    args = ["gh", "api", path]
    if body:
        args.extend(["--method", "POST", "--input", "-"])
    return json.loads(subprocess.check_output(args, input=json.dumps(body).encode() if body else None))


def template(domain):
    checks = [SCES, domain]
    if not domain.strip() or domain == SCES:
        raise ValueError("distinct domain check required")
    return dict(name=domain.removesuffix(" validation") + " protected main",
                target="branch", enforcement="active", bypass_actors=[],
                conditions={"ref_name": {"include": ["~DEFAULT_BRANCH"], "exclude": []}},
                rules=[
                    dict(type="deletion"),
                    dict(type="non_fast_forward"),
                    dict(type="pull_request", parameters=dict(
                        allowed_merge_methods=["merge"], dismiss_stale_reviews_on_push=True,
                        require_code_owner_review=False, require_last_push_approval=False,
                        required_approving_review_count=0, required_review_thread_resolution=True)),
                    dict(type="required_status_checks", parameters=dict(
                        strict_required_status_checks_policy=True, do_not_enforce_on_create=False,
                        required_status_checks=[dict(context=c, integration_id=ACTIONS) for c in checks]))
                ])


def audit(actual, expected):
    for key in ("target", "enforcement", "conditions", "bypass_actors"):
        if actual.get(key) != expected[key]:
            raise ValueError("unexpected " + key)
    by_type = {r["type"]: r for r in actual["rules"]}
    for rule in expected["rules"]:
        if rule["type"] not in by_type:
            raise ValueError("missing " + rule["type"])
    pr = by_type["pull_request"]["parameters"]
    if not (pr["dismiss_stale_reviews_on_push"] and pr["required_review_thread_resolution"]):
        raise ValueError("review controls missing")
    gates = by_type["required_status_checks"]["parameters"]
    if not gates["strict_required_status_checks_policy"] or gates["do_not_enforce_on_create"]:
        raise ValueError("checks must be strict")
    for check in expected["rules"][-1]["parameters"]["required_status_checks"]:
        if check not in gates["required_status_checks"]:
            raise ValueError("missing Actions check " + check["context"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repository")
    parser.add_argument("domain_check")
    parser.add_argument("--create-if-empty", action="store_true")
    args = parser.parse_args()
    if not re.fullmatch("software-commons/[a-z0-9-]+-index", args.repository):
        parser.error("expected an index repository")
    root = "repos/" + args.repository
    repo = api(root)
    if repo["full_name"] != args.repository or repo["default_branch"] != "main":
        parser.error("unexpected target")
    expected = template(args.domain_check)
    rules = api(root + "/rulesets?per_page=100")
    if args.create_if_empty and not rules and not api(root + "/branches/main")["protected"]:
        if not api(root + "/actions/permissions")["enabled"]:
            parser.error("Actions disabled")
        created = api(root + "/rulesets", expected)
        rules = [created]
    matches = [r["id"] for r in rules if r["name"] == expected["name"]]
    if len(matches) != 1:
        parser.error("no unique matching ruleset, inspect existing protections manually")
    audit(api(root + "/rulesets/" + str(matches[0])), expected)
    print(args.repository, matches[0], "rules verified")


if __name__ == "__main__":
    main()
