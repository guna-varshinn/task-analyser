from django.test import TestCase
from .scoring import compute_scores, detect_cycles
from datetime import date, timedelta

class ScoringTests(TestCase):
    def test_urgency_and_importance_affect_score(self):
        today = date.today()
        tasks = [
            {'id':1,'title':'A','due_date':str(today + timedelta(days=1)),'estimated_hours':5,'importance':9,'dependencies':[]},
            {'id':2,'title':'B','due_date':str(today + timedelta(days=10)),'estimated_hours':2,'importance':5,'dependencies':[]},
        ]
        results, meta = compute_scores(tasks,'smart', now=today)
        self.assertGreater(results[0]['score'], results[1]['score'])

    def test_past_due_boosts_score(self):
        today = date.today()
        tasks = [
            {'id':1,'title':'Late','due_date':str(today - timedelta(days=3)),'estimated_hours':6,'importance':5,'dependencies':[]},
            {'id':2,'title':'Future','due_date':str(today + timedelta(days=10)),'estimated_hours':2,'importance':7,'dependencies':[]},
        ]
        results, meta = compute_scores(tasks,'smart', now=today)
        self.assertEqual(results[0]['title'],'Late')

    def test_detects_cycle(self):
        tasks = [{'id':1,'dependencies':[2]},{'id':2,'dependencies':[1]}]
        has_cycle, cycles = detect_cycles(tasks)
        self.assertTrue(has_cycle)
        self.assertTrue(len(cycles) >= 1)
