import unittest

from app import app
import Jamii


class AppTests(unittest.TestCase):
    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()

    def test_index_contains_kjsea_subjects(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"KJSEA grade entry", response.data)
        self.assertIn(b"Integrated Science", response.data)

    def test_recommend_api_returns_category(self):
        grades = {subject: "EE1" for subject in Jamii.KJSEA_SUBJECTS}
        response = self.client.post(
            "/api/recommend",
            json={"grades": grades, "constituency": "Westlands"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["category"], "C1")
        self.assertEqual(response.get_json()["total"], 72)

    def test_recommend_api_rejects_missing_grades(self):
        response = self.client.post("/api/recommend", json={"grades": {}})
        self.assertEqual(response.status_code, 400)
        self.assertIn("Missing KJSEA grades", response.get_json()["error"])

    def test_course_api_accepts_constituency(self):
        response = self.client.get(
            "/api/course/Aviation?constituency=Westlands"
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["constituency"], "Westlands")
        self.assertIn("C1", response.get_json()["senior_schools"])

    def test_recommend_api_accepts_intended_course(self):
        grades = {subject: "EE1" for subject in Jamii.KJSEA_SUBJECTS}
        response = self.client.post(
            "/api/recommend",
            json={
                "grades": grades,
                "constituency": "Westlands",
                "intended_course": "Aviation",
            },
        )
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data["intended_course"], "Aviation")
        self.assertEqual(len(data["recommendations"]), 1)
        self.assertIn(
            "ranked_subject_combinations",
            data["recommendations"][0],
        )


if __name__ == "__main__":
    unittest.main()
