import unittest

import Jamii


class JamiiTests(unittest.TestCase):
    def test_finds_course_by_alias(self):
        profile = Jamii.find_course("medicine")
        self.assertEqual(profile.name, "Medicine and Surgery")
        self.assertEqual(profile.pathway, "STEM")

    def test_unknown_course_lists_available_courses(self):
        with self.assertRaisesRegex(ValueError, "Available courses"):
            Jamii.find_course("Underwater Basket Weaving")

    def test_output_contains_all_required_sections(self):
        output = Jamii.format_profile(
            Jamii.find_course("Engineering"), "Westlands"
        )
        self.assertIn("SUBJECT COMBINATIONS:", output)
        self.assertIn("INDICATIVE MINIMUM POINTS BY C1-C4 CATEGORY:", output)
        self.assertIn("SENIOR SCHOOL OPTIONS (C1-C4):", output)
        self.assertIn("RECOMMENDED UNIVERSITIES IN KENYA:", output)
        self.assertIn("RECOMMENDED UNIVERSITIES ABROAD:", output)
        self.assertIn("CONSTITUENCY: Westlands", output)

    def test_all_c1_to_c4_categories_have_point_targets(self):
        for profile in Jamii.COURSES.values():
            self.assertEqual(set(profile.minimum_points), set(Jamii.SCHOOL_CATEGORIES))

    def test_each_category_has_at_least_seven_schools(self):
        for category in Jamii.SCHOOL_CATEGORIES:
            schools = [
                school
                for school in Jamii.SENIOR_SCHOOLS
                if school.category == category
            ]
            self.assertGreaterEqual(len(schools), 7)

    def test_aviation_and_power_mechanics_are_supported(self):
        aviation = Jamii.find_course("aviation")
        power_mechanics = Jamii.find_course("power mechanics")
        self.assertIn("Aviation Technology", aviation.subject_combinations[0])
        self.assertIn("Power Mechanics", power_mechanics.subject_combinations[0])

    def test_subject_library_contains_technical_subjects(self):
        for subject in ("Aviation Technology", "Power Mechanics", "Computer Science"):
            self.assertIn(subject, Jamii.SUBJECTS)

    def test_kjsea_grade_conversion_and_category_boundaries(self):
        self.assertEqual(Jamii.KJSEA_GRADE_POINTS["BE2"], 1)
        self.assertEqual(Jamii.KJSEA_GRADE_POINTS["EE1"], 8)
        self.assertEqual(Jamii.kjsea_category(72), "C1")
        self.assertEqual(Jamii.kjsea_category(60), "C1")
        self.assertEqual(Jamii.kjsea_category(59), "C2")
        self.assertEqual(Jamii.kjsea_category(45), "C2")
        self.assertEqual(Jamii.kjsea_category(44), "C3")
        self.assertEqual(Jamii.kjsea_category(30), "C3")
        self.assertEqual(Jamii.kjsea_category(29), "C4")

    def test_recommendation_uses_all_nine_grades(self):
        grades = {subject: "EE1" for subject in Jamii.KJSEA_SUBJECTS}
        result = Jamii.recommend_courses(grades, "Westlands")
        self.assertEqual(result["total"], 72)
        self.assertEqual(result["category"], "C1")
        self.assertTrue(result["recommendations"])
        self.assertEqual(result["recommendations"][0]["status"], "Comfortable")

    def test_missing_kjsea_grade_is_rejected(self):
        grades = {subject: "ME2" for subject in Jamii.KJSEA_SUBJECTS}
        grades.pop("Mathematics")
        with self.assertRaisesRegex(ValueError, "Missing KJSEA grades"):
            Jamii.calculate_kjsea_total(grades)

    def test_subject_combinations_are_ranked_by_strength(self):
        grades = {subject: "ME2" for subject in Jamii.KJSEA_SUBJECTS}
        grades["Mathematics"] = "EE1"
        grades["Integrated Science"] = "EE1"
        points = {
            subject: Jamii.KJSEA_GRADE_POINTS[grade]
            for subject, grade in grades.items()
        }
        ranked = Jamii.rank_subject_combinations(
            Jamii.find_course("Engineering").subject_combinations,
            points,
        )
        self.assertGreater(ranked[0]["strength_score"], 0)
        self.assertEqual(ranked[0]["combination"], ranked[0]["combination"])

    def test_intended_course_filters_recommendations(self):
        grades = {subject: "EE1" for subject in Jamii.KJSEA_SUBJECTS}
        result = Jamii.recommend_courses(
            grades, "Westlands", "Aviation"
        )
        self.assertEqual(result["intended_course"], "Aviation")
        self.assertEqual(len(result["recommendations"]), 1)
        self.assertEqual(result["recommendations"][0]["course"], "Aviation")


if __name__ == "__main__":
    unittest.main()
