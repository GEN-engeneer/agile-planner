import unittest

from models import Planner


class PlannerTest(unittest.TestCase):
    def setUp(self):
        self.p = Planner()

    def test_backlog_sorted_by_priority(self):
        self.p.add_task("низкий", priority="low")
        self.p.add_task("высокий", priority="high")
        self.assertEqual([t.title for t in self.p.backlog()], ["высокий", "низкий"])

    def test_empty_title_rejected(self):
        with self.assertRaises(ValueError):
            self.p.add_task("   ")

    def test_only_one_active_sprint(self):
        self.p.start_sprint("S1", "2026-12-15", "2026-12-21")
        with self.assertRaises(ValueError):
            self.p.start_sprint("S2", "2026-12-22", "2026-12-28")

    def test_sprint_dates_checked(self):
        with self.assertRaises(ValueError):
            self.p.start_sprint("S1", "2026-12-21", "2026-12-15")

    def test_move_requires_sprint(self):
        t = self.p.add_task("задача")
        with self.assertRaises(ValueError):
            self.p.move(t.id, "done")

    def test_stats_and_finish(self):
        a = self.p.add_task("A", points=3)
        b = self.p.add_task("B", points=2)
        self.p.start_sprint("S1", "2026-12-15", "2026-12-21")
        self.p.plan(a.id)
        self.p.plan(b.id)
        self.p.move(a.id, "done")
        self.assertEqual(self.p.stats(), (3, 5))
        self.p.finish_sprint()
        self.assertIsNone(self.p.active_sprint())
        self.assertEqual([t.id for t in self.p.backlog()], [b.id])

    def test_roundtrip(self):
        self.p.add_task("A", points=5, priority="high")
        self.p.start_sprint("S1", "2026-12-15", "2026-12-21")
        copy = Planner.from_dict(self.p.to_dict())
        self.assertEqual(copy.to_dict(), self.p.to_dict())


if __name__ == "__main__":
    unittest.main()
