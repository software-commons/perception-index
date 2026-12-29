import unittest

from tools.protection import audit, template


class Protection(unittest.TestCase):
    def test_template(self):
        audit(template("Perception validation"), template("Perception validation"))

    def test_reject_drift(self):
        expected = template("Perception validation")
        for mutate in (
            lambda t: t.update(enforcement="evaluate"),
            lambda t: t["bypass_actors"].append({"actor_id": 1}),
            lambda t: t["rules"].pop(0),
            lambda t: t["conditions"]["ref_name"]["exclude"].append("refs/heads/main"),
            lambda t: t["rules"][-1]["parameters"].update(strict_required_status_checks_policy=False),
            lambda t: t["rules"][-1]["parameters"]["required_status_checks"][0].update(integration_id=1),
        ):
            actual = template("Perception validation")
            mutate(actual)
            with self.assertRaises(ValueError):
                audit(actual, expected)
