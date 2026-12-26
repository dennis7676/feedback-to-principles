import contextlib
from datetime import date
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "plugins/feedback-to-principles/scripts"))
import main
import settings

TODAY = date(2026, 3, 20)


def case(number, label, when="2026-03-01"):
    return {"id": "C%d" % number, "date": when, "said": "made up", "need": "made up", "property": label}


def principle(number, label, **extra):
    row = {"id": "P%d" % number, "property": label, "text": "made up", "status": "active",
           "question": "Can I see it?", "last_review": "2026-03-02"}
    row.update(extra)
    return row


def ledger(cases=(), principles=()):
    return {"cases": list(cases), "principles": list(principles)}


def quiet(call, *args):
    with contextlib.redirect_stdout(io.StringIO()) as out:
        result = call(*args)
    return result, out.getvalue()


class LedgerTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        env = patch.dict(os.environ, {"HOME": str(self.root)}, clear=True)
        env.start()
        self.addCleanup(env.stop)
        self.cfg = settings.load(str(self.root))

    def test_missing_folder_says_what_to_do(self):
        with self.assertRaisesRegex(ValueError, "Run setup --directory"):
            settings.load()
        with self.assertRaisesRegex(ValueError, "Folder not found: .*absent"):
            settings.load(str(self.root / "absent"))

    def put(self, name, data):
        (self.root / (name + ".json")).write_text(json.dumps(data), encoding="utf-8")

    def fixes(self, data, name="one", others=None):
        ledgers = {name: main.verify(data, name)}
        ledgers.update(others or {})
        rows, held, active, problems = main.judge(name, ledgers, self.cfg, TODAY)
        return [fix for _, _, found in rows for fix in found], held, active, problems

    def test_two_cases_with_a_question_and_a_review_pass(self):
        fixes, held, active, problems = self.fixes(ledger([case(1, "undo"), case(2, "undo")], [principle(1, "undo")]))
        self.assertEqual((fixes, held, active, problems), ([], {}, 1, 0))

    def test_one_case_is_not_a_principle(self):
        fixes = self.fixes(ledger([case(1, "undo")], [principle(1, "undo")]))[0]
        self.assertEqual(fixes, ["only 1 case, put it back on hold"])

    def test_question_is_required_and_ends_with_a_question_mark(self):
        cases = [case(1, "undo"), case(2, "undo")]
        for question, expected in (("", ["no yes-or-no question"]), (None, ["no yes-or-no question"]),
                                   ("Feels nice", ["the question does not end with a question mark"]),
                                   ("\ubcf4\uc785\ub2c8\uae4c\uff1f", [])):
            self.assertEqual(self.fixes(ledger(cases, [principle(1, "undo", question=question)]))[0], expected)

    def test_new_case_asks_for_a_whole_product_check(self):
        cases = [case(1, "undo"), case(2, "undo", "2026-03-05")]
        expected = ["check the whole product with its question"]
        self.assertEqual(self.fixes(ledger(cases, [principle(1, "undo")]))[0], expected)
        self.assertEqual(self.fixes(ledger(cases, [principle(1, "undo", last_review=None)]))[0], expected)
        self.assertEqual(self.fixes(ledger(cases, [principle(1, "undo", last_review="2026-03-05")]))[0], [])

    def test_limit_counts_active_principles_only(self):
        labels = ["p%d" % n for n in range(8)]
        cases = [case(2 * n + k, label) for n, label in enumerate(labels) for k in (1, 2)]
        rows = [principle(n, label) for n, label in enumerate(labels)]
        self.assertEqual(self.fixes(ledger(cases, rows))[2:], (8, 1))
        rows[0]["status"] = "archived"
        self.assertEqual(self.fixes(ledger(cases, rows))[2:], (7, 0))

    def test_unused_principle_is_archived_after_ninety_days(self):
        def at(when):
            cases = [case(1, "undo", when), case(2, "undo", when)]
            return self.fixes(ledger(cases, [principle(1, "undo", last_review=when)]))[0]
        self.assertEqual(at("2025-12-20"), [])
        self.assertEqual(at("2025-12-19"), ["unused for 91 days, archive it"])

    def test_archived_principle_comes_back_with_a_new_case(self):
        cases = [case(1, "undo", "2025-01-01"), case(2, "undo", "2025-01-01")]
        row = principle(1, "undo", status="archived", last_review="2025-01-02")
        self.assertEqual(self.fixes(ledger(cases, [row]))[0], [])
        cases.append(case(3, "undo", "2026-03-19"))
        self.assertEqual(self.fixes(ledger(cases, [row]))[0], ["a new case arrived, make it active again"])

    def test_held_cases_are_paired_by_property(self):
        _, held, _, problems = self.fixes(ledger([case(1, "layout"), case(2, "color"), case(3, " Layout ")]))
        self.assertEqual(held, {"layout": ["C1", "C3"], "color": ["C2"]})
        self.assertEqual(problems, 1)

    def test_shared_principle_needs_two_projects_and_a_person(self):
        shared = ledger([], [principle(1, "undo", confirmed="")])
        one = ledger([case(1, "undo"), case(2, "undo")])
        self.assertEqual(self.fixes(shared, "shared", {"one": one})[0],
                         ["cases from 1 project, 2 needed", "a person has to confirm it"])
        shared["principles"][0]["confirmed"] = "2026-03-10"
        two = ledger([case(1, "undo")])
        self.assertEqual(self.fixes(shared, "shared", {"one": one, "two": two})[0], [])
        self.assertEqual(self.fixes(two, "two", {"shared": shared})[1], {})
        moved = ledger([case(1, "undo")], [principle(1, "undo", status="shared")])
        self.assertEqual(self.fixes(moved, "two", {"shared": shared})[0], [])
        self.assertEqual(self.fixes(moved)[0], ["not active in the shared ledger"])

    def test_broken_ledgers_are_rejected(self):
        for data in ([], {"cases": []}, ledger([case(1, "a"), case(1, "a")]), ledger([case(1, "a", "soon")]),
                     ledger([case(1, "")]), ledger([], [principle(1, "a"), principle(2, "A")]),
                     ledger([], [principle(1, "a", status="later")])):
            with self.assertRaises(ValueError):
                main.verify(data, "one")

    def test_add_routes_by_data(self):
        quiet(main.new, self.cfg, "one")

        def send(label):
            return quiet(main.add, self.cfg, "one", "It vanished", "Get it back", label, "2026-03-03")[1]
        self.assertIn("On hold", send("undo"))
        self.assertIn("C1, C2 share undo", send("Undo"))
        path = self.root / "one.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        data["note"] = "kept"
        data["principles"].append(principle(1, "undo"))
        self.put("one", data)
        self.assertIn("P1 should have caught this", send("undo"))
        data = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual([row["id"] for row in data["cases"]], ["C1", "C2", "C3"])
        self.assertEqual(data["note"], "kept")
        self.assertEqual([p.name for p in self.root.iterdir()], ["one.json"])

    def test_property_takes_any_language_but_no_spaces(self):
        self.assertEqual(main.label_of("\ub2e4\uc74c-\ub2e8\uacc4"), "\ub2e4\uc74c-\ub2e8\uacc4")
        with self.assertRaisesRegex(ValueError, "without spaces"):
            main.label_of("next step")

    def test_add_rejects_missing_need_and_shared_ledger(self):
        quiet(main.new, self.cfg, "one")
        before = (self.root / "one.json").read_bytes()
        for args in (("one", "said", " ", "undo"), ("one", "said", "need", ""), ("shared", "said", "need", "undo")):
            with self.assertRaises(ValueError):
                main.add(self.cfg, *args, "2026-03-03")
        self.assertEqual((self.root / "one.json").read_bytes(), before)

    def test_new_does_not_replace_a_ledger(self):
        quiet(main.new, self.cfg, "one")
        with self.assertRaises(OSError):
            main.new(self.cfg, "one")
        with self.assertRaises(ValueError):
            main.new(self.cfg, "../outside")

    def test_listing_shows_candidates_and_unreadable_files(self):
        self.put("one", ledger([case(1, "undo")]))
        self.put("two", ledger([case(1, "undo"), case(2, "color")]))
        (self.root / "bad.json").write_text("{", encoding="utf-8")
        text = quiet(main.listing, self.cfg, TODAY)[1]
        self.assertIn("two | 0 | 2 | 0", text)
        self.assertIn("bad | unreadable", text)
        self.assertIn("Seen in 2 projects: undo (one, two)", text)
        self.assertNotIn("color (", text)

    def test_check_command_returns_one_when_something_is_left(self):
        self.put("one", ledger([case(1, "undo"), case(2, "undo")]))
        with patch.object(sys, "argv", ["main.py", "check", "--directory", str(self.root)]):
            self.assertEqual(quiet(main.main)[0], 1)
        self.put("one", ledger([case(1, "undo")]))
        with patch.object(sys, "argv", ["main.py", "check", "--directory", str(self.root), "--project", "one"]):
            self.assertEqual(quiet(main.main)[0], 0)

    def test_example_shows_three_things_to_fix(self):
        text = quiet(main.example)[1]
        self.assertIn("P1 | Every change can be taken back | 2 | 2026-03-06 | ok", text)
        self.assertIn("Active 3 of 7 | To fix 3", text)


if __name__ == "__main__":
    unittest.main()
