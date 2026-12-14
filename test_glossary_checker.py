import unittest

from glossary_checker import GlossaryEntry, check

GLOSSARY = [
    GlossaryEntry("guild", "gildia", ["cech"]),
    GlossaryEntry("quest", "zadanie", []),
]


class CheckTests(unittest.TestCase):
    def test_correct_translation_has_no_issues(self):
        pairs = [("Join the guild to start the quest.", "Dołącz do gildia, aby rozpocząć zadanie.")]
        self.assertEqual(check(pairs, GLOSSARY), [])

    def test_missing_approved_translation_is_flagged(self):
        pairs = [("Complete the quest.", "Ukończ misję.")]
        issues = check(pairs, GLOSSARY)
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0].issue_type, "approved_translation_missing")
        self.assertEqual(issues[0].row, 2)

    def test_forbidden_translation_is_flagged(self):
        pairs = [("The guild hall is open.", "Sala cech jest otwarta.")]
        types = {issue.issue_type for issue in check(pairs, GLOSSARY)}
        self.assertIn("forbidden_translation_used", types)

    def test_inflected_approved_forms_are_accepted(self):
        glossary = [GlossaryEntry("guild", ["gildia", "gildii"], ["cech"])]
        pairs = [("Join the guild.", "Dołącz do gildii.")]
        self.assertEqual(check(pairs, glossary), [])

    def test_matching_is_case_insensitive(self):
        pairs = [("QUEST completed!", "ZADANIE ukończone!")]
        self.assertEqual(check(pairs, GLOSSARY), [])


if __name__ == "__main__":
    unittest.main()
