"""Flask web entry point for Jamii."""

from flask import Flask, jsonify, render_template, request

import Jamii


app = Flask(__name__)


@app.get("/")
def index():
    return render_template(
        "index.html",
        courses=sorted(Jamii.COURSES),
        kjsea_subjects=Jamii.KJSEA_SUBJECTS,
        kjsea_grades=Jamii.KJSEA_GRADES,
    )


@app.post("/api/recommend")
def recommend():
    payload = request.get_json(silent=True) or {}
    grades = payload.get("grades", {})
    constituency = payload.get("constituency")
    intended_course = payload.get("intended_course")

    if not isinstance(grades, dict):
        return jsonify({"error": "Grades must be an object."}), 400

    try:
        result = Jamii.recommend_courses(
            grades, constituency, intended_course
        )
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    return jsonify(result)


@app.get("/api/course/<course_name>")
def course(course_name):
    try:
        profile = Jamii.find_course(course_name)
    except ValueError as error:
        return jsonify({"error": str(error)}), 404

    constituency = request.args.get("constituency", "").strip() or None
    senior_schools = {
        category: [
            {
                "name": school.name,
                "constituency": school.constituency,
            }
            for school in Jamii.schools_for_category(category, constituency)
        ]
        for category in Jamii.SCHOOL_CATEGORIES
    }

    return jsonify({
        "name": profile.name,
        "pathway": profile.pathway,
        "subject_combinations": profile.subject_combinations,
        "constituency": constituency,
        "senior_schools": senior_schools,
        "kenya_universities": profile.kenya_universities,
        "abroad_universities": profile.abroad_universities,
    })


if __name__ == "__main__":
    app.run(debug=True)
