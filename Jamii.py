"""Jamii - CBE course, subject, senior-school and university planner.

Examples:
    python Jamii.py "Aviation" --constituency "Westlands"
    python Jamii.py --list
    python Jamii.py --interactive

The C1-C4 lists and point targets are indicative planning examples. They are
not official admission cutoffs, rankings or a complete national school list.
Confirm current subject availability, school category and admission rules with
KNEC, the Ministry of Education, the school and the university.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from difflib import get_close_matches
from typing import Sequence


@dataclass(frozen=True)
class CourseProfile:
    name: str
    pathway: str
    subject_combinations: tuple[str, ...]
    minimum_points: dict[str, int]
    kenya_universities: tuple[str, ...]
    abroad_universities: tuple[str, ...]


@dataclass(frozen=True)
class SeniorSchool:
    name: str
    category: str
    constituency: str


SCHOOL_CATEGORIES = ("C1", "C2", "C3", "C4")

KJSEA_SUBJECTS = (
    "English",
    "Kiswahili",
    "Mathematics",
    "Integrated Science",
    "Social Studies",
    "Agriculture",
    "Pre-Technical Studies",
    "Creative Arts and Sports",
    "CRE/IRE/HRE",
)

KJSEA_GRADES = (
    ("BE2", 1),
    ("BE1", 2),
    ("AE2", 3),
    ("AE1", 4),
    ("ME2", 5),
    ("ME1", 6),
    ("EE2", 7),
    ("EE1", 8),
)
KJSEA_GRADE_POINTS = dict(KJSEA_GRADES)

KJSEA_COURSE_TARGETS = {
    "Medicine and Surgery": 60,
    "Nursing": 55,
    "Pharmacy": 55,
    "Engineering": 55,
    "Civil Engineering": 50,
    "Mechanical Engineering": 50,
    "Electrical Engineering": 50,
    "Mechatronics": 50,
    "Aviation": 50,
    "Power Mechanics": 45,
    "Computer Science": 50,
    "Information Technology": 45,
    "Cybersecurity": 50,
    "Data Science": 50,
    "Architecture": 45,
    "Agriculture": 40,
    "Environmental Science": 40,
    "Law": 45,
    "Business": 40,
    "Economics": 45,
    "Actuarial Science": 55,
    "Journalism": 40,
    "Education": 35,
    "Tourism": 35,
    "Fine Arts": 35,
    "Music": 35,
    "Sports Science": 40,
}

KJSEA_COURSE_STRENGTHS = {
    "Medicine and Surgery": ("Mathematics", "Integrated Science", "English"),
    "Nursing": ("Integrated Science", "Mathematics", "English"),
    "Pharmacy": ("Integrated Science", "Mathematics", "English"),
    "Engineering": ("Mathematics", "Integrated Science", "Pre-Technical Studies"),
    "Civil Engineering": ("Mathematics", "Pre-Technical Studies", "Integrated Science"),
    "Mechanical Engineering": ("Pre-Technical Studies", "Mathematics", "Integrated Science"),
    "Electrical Engineering": ("Pre-Technical Studies", "Mathematics", "Integrated Science"),
    "Mechatronics": ("Pre-Technical Studies", "Mathematics", "Integrated Science"),
    "Aviation": ("Mathematics", "Pre-Technical Studies", "Integrated Science"),
    "Power Mechanics": ("Pre-Technical Studies", "Mathematics", "Integrated Science"),
    "Computer Science": ("Mathematics", "Pre-Technical Studies", "Integrated Science"),
    "Information Technology": ("Mathematics", "Pre-Technical Studies", "English"),
    "Cybersecurity": ("Mathematics", "Pre-Technical Studies", "English"),
    "Data Science": ("Mathematics", "Pre-Technical Studies", "Integrated Science"),
    "Architecture": ("Mathematics", "Pre-Technical Studies", "Creative Arts and Sports"),
    "Agriculture": ("Agriculture", "Integrated Science", "Mathematics"),
    "Environmental Science": ("Integrated Science", "Social Studies", "Agriculture"),
    "Law": ("English", "Kiswahili", "Social Studies"),
    "Business": ("Mathematics", "English", "Social Studies"),
    "Economics": ("Mathematics", "Social Studies", "English"),
    "Actuarial Science": ("Mathematics", "Integrated Science", "English"),
    "Journalism": ("English", "Kiswahili", "Social Studies"),
    "Education": ("English", "Kiswahili", "Social Studies"),
    "Tourism": ("Social Studies", "English", "Creative Arts and Sports"),
    "Fine Arts": ("Creative Arts and Sports", "English", "Social Studies"),
    "Music": ("Creative Arts and Sports", "English", "Kiswahili"),
    "Sports Science": ("Creative Arts and Sports", "Integrated Science", "Mathematics"),
}

KJSEA_TO_SENIOR_SUBJECTS = {
    "English": ("English", "English Literature"),
    "Kiswahili": ("Kiswahili", "Kiswahili Fasihi"),
    "Mathematics": ("Mathematics",),
    "Integrated Science": (
        "Biology", "Chemistry", "Physics", "General Science",
        "Applied Physics", "Applied Chemistry", "Environmental Science",
    ),
    "Social Studies": (
        "History", "Geography", "Government", "Economics",
        "Business Studies", "Accounting", "Entrepreneurship", "Tourism",
    ),
    "Agriculture": ("Agriculture",),
    "Pre-Technical Studies": (
        "Computer Science", "ICT", "Aviation Technology", "Power Mechanics",
        "Electrical Technology", "Mechanical Technology", "Metalwork",
        "Woodwork", "Automotive Technology", "Mechatronics", "Robotics",
        "Data Science", "Building and Construction", "Fashion Design",
    ),
    "Creative Arts and Sports": (
        "Visual Arts", "Music", "Theatre Arts", "Dance",
        "Physical Education", "Sports Science",
    ),
    "CRE/IRE/HRE": ("CRE", "IRE", "HRE", "Hindu Religious Education"),
}

SUBJECTS = (
    "English", "Kiswahili", "Mathematics", "Biology", "Chemistry", "Physics",
    "Computer Science", "ICT", "Aviation Technology", "Power Mechanics",
    "Electrical Technology", "Mechanical Technology", "Metalwork", "Woodwork",
    "Automotive Technology", "Mechatronics", "Robotics", "Data Science",
    "Agriculture", "Home Science", "Geography", "History", "CRE", "IRE",
    "Hindu Religious Education", "Government", "Economics", "Business Studies",
    "Accounting", "Entrepreneurship", "English Literature", "Kiswahili Fasihi",
    "Media Studies", "Visual Arts", "Music", "Theatre Arts", "Dance",
    "Physical Education", "Sports Science", "Health Education",
    "Community Service", "French", "German", "Arabic", "Sign Language",
    "Environmental Science", "Applied Physics", "Applied Chemistry",
    "General Science", "Food and Nutrition", "Fashion Design",
    "Building and Construction", "Tourism", "Hospitality",
)

SENIOR_SCHOOLS = (
    # C1 examples - verify current category and subject availability.
    SeniorSchool("Alliance High School", "C1", "Kikuyu"),
    SeniorSchool("Kenya High School", "C1", "Dagoretti North"),
    SeniorSchool("Mang'u High School", "C1", "Juja"),
    SeniorSchool("Nairobi School", "C1", "Westlands"),
    SeniorSchool("Starehe Boys Centre", "C1", "Starehe"),
    SeniorSchool("Moi Girls High School Eldoret", "C1", "Kapseret"),
    SeniorSchool("Maseno School", "C1", "Kisumu Central"),
    # C2 examples.
    SeniorSchool("Kabarak High School", "C2", "Nakuru Town West"),
    SeniorSchool("Nakuru High School", "C2", "Nakuru Town East"),
    SeniorSchool("Chania Girls High School", "C2", "Kiambaa"),
    SeniorSchool("Kapsabet Boys High School", "C2", "Nandi Hills"),
    SeniorSchool("Nyeri High School", "C2", "Nyeri Town"),
    SeniorSchool("Kericho High School", "C2", "Ainamoi"),
    SeniorSchool("Makueni Boys High School", "C2", "Mbooni"),
    # C3 examples.
    SeniorSchool("Mwiki Secondary School", "C3", "Roysambu"),
    SeniorSchool("Kijabe Boys Secondary School", "C3", "Lari"),
    SeniorSchool("Nyakach Secondary School", "C3", "Nyakach"),
    SeniorSchool("Kipsigis Girls Secondary School", "C3", "Belgut"),
    SeniorSchool("Kiminini Secondary School", "C3", "Saboti"),
    SeniorSchool("Iten Secondary School", "C3", "Keiyo North"),
    SeniorSchool("Mwea Secondary School", "C3", "Mwea"),
    # C4 examples.
    SeniorSchool("Kiambu Day Secondary School", "C4", "Kiambu"),
    SeniorSchool("Thika Day Secondary School", "C4", "Thika Town"),
    SeniorSchool("Makueni Day Secondary School", "C4", "Mbooni"),
    SeniorSchool("Kajiado Day Secondary School", "C4", "Kajiado Central"),
    SeniorSchool("Kisumu Day Secondary School", "C4", "Kisumu Central"),
    SeniorSchool("Eldoret Day Secondary School", "C4", "Kapseret"),
    SeniorSchool("Meru Day Secondary School", "C4", "Imenti Central"),
)


def profile(
    name: str,
    pathway: str,
    combinations: tuple[str, ...],
    points: tuple[int, int, int, int],
    kenya: tuple[str, ...],
    abroad: tuple[str, ...],
) -> CourseProfile:
    return CourseProfile(
        name=name,
        pathway=pathway,
        subject_combinations=combinations,
        minimum_points=dict(zip(SCHOOL_CATEGORIES, points)),
        kenya_universities=kenya,
        abroad_universities=abroad,
    )


COURSES: dict[str, CourseProfile] = {
    "Medicine and Surgery": profile(
        "Medicine and Surgery", "STEM",
        ("Biology, Chemistry and Mathematics", "Biology, Chemistry and Physics"),
        (82, 76, 68, 60),
        ("University of Nairobi", "Kenyatta University", "Moi University"),
        ("Harvard University", "Johns Hopkins University", "University of Oxford"),
    ),
    "Nursing": profile(
        "Nursing", "STEM",
        ("Biology, Chemistry and Mathematics", "Biology, Chemistry and Physics"),
        (78, 72, 64, 56),
        ("Kenyatta University", "Moi University", "Jomo Kenyatta University"),
        ("University of Toronto", "University of Manchester", "University of Sydney"),
    ),
    "Pharmacy": profile(
        "Pharmacy", "STEM",
        ("Biology, Chemistry and Mathematics", "Chemistry, Biology and Physics"),
        (78, 72, 64, 56),
        ("University of Nairobi", "Kenyatta University", "Moi University"),
        ("University of Oxford", "King's College London", "University of Toronto"),
    ),
    "Engineering": profile(
        "Engineering", "STEM",
        ("Mathematics, Physics and Chemistry", "Mathematics, Physics and Computer Science"),
        (80, 74, 66, 58),
        ("Jomo Kenyatta University", "University of Nairobi", "Technical University of Kenya"),
        ("MIT", "Imperial College London", "ETH Zurich"),
    ),
    "Civil Engineering": profile(
        "Civil Engineering", "STEM",
        ("Mathematics, Physics and Building and Construction",
         "Mathematics, Physics and Geography"),
        (78, 72, 64, 56),
        ("Technical University of Kenya", "Jomo Kenyatta University", "University of Nairobi"),
        ("Imperial College London", "University of Toronto", "ETH Zurich"),
    ),
    "Mechanical Engineering": profile(
        "Mechanical Engineering", "STEM",
        ("Mathematics, Physics and Power Mechanics",
         "Mathematics, Physics and Mechanical Technology"),
        (78, 72, 64, 56),
        ("Jomo Kenyatta University", "Technical University of Kenya", "University of Nairobi"),
        ("MIT", "University of Manchester", "TU Munich"),
    ),
    "Electrical Engineering": profile(
        "Electrical Engineering", "STEM",
        ("Mathematics, Physics and Electrical Technology",
         "Mathematics, Physics and Computer Science"),
        (78, 72, 64, 56),
        ("Jomo Kenyatta University", "Technical University of Kenya", "University of Nairobi"),
        ("Imperial College London", "University of Toronto", "ETH Zurich"),
    ),
    "Mechatronics": profile(
        "Mechatronics", "STEM",
        ("Mathematics, Physics and Mechatronics",
         "Mathematics, Computer Science and Robotics"),
        (78, 72, 64, 56),
        ("Jomo Kenyatta University", "Technical University of Kenya", "University of Nairobi"),
        ("University of Oxford", "TU Munich", "University of Toronto"),
    ),
    "Aviation": profile(
        "Aviation", "STEM",
        ("Mathematics, Physics and Aviation Technology",
         "Mathematics, Physics and Computer Science"),
        (78, 72, 64, 56),
        ("Technical University of Kenya", "Embry-Riddle Aeronautical University Kenya",
         "Jomo Kenyatta University"),
        ("Embry-Riddle Aeronautical University", "Purdue University", "University of Glasgow"),
    ),
    "Power Mechanics": profile(
        "Power Mechanics", "STEM",
        ("Mathematics, Physics and Power Mechanics",
         "Mathematics, Automotive Technology and Power Mechanics"),
        (74, 68, 60, 52),
        ("Technical University of Kenya", "Jomo Kenyatta University", "University of Nairobi"),
        ("University of Manchester", "TU Munich", "University of Toronto"),
    ),
    "Computer Science": profile(
        "Computer Science", "STEM",
        ("Mathematics, Physics and Computer Science",
         "Mathematics, Computer Science and Chemistry"),
        (76, 70, 62, 54),
        ("University of Nairobi", "Jomo Kenyatta University", "Strathmore University"),
        ("Stanford University", "University of Oxford", "Carnegie Mellon University"),
    ),
    "Information Technology": profile(
        "Information Technology", "STEM",
        ("Mathematics, ICT and Computer Science",
         "Mathematics, Computer Science and Physics"),
        (74, 68, 60, 52),
        ("Multimedia University", "Jomo Kenyatta University", "KCA University"),
        ("University of Toronto", "University of Melbourne", "University of Manchester"),
    ),
    "Cybersecurity": profile(
        "Cybersecurity", "STEM",
        ("Mathematics, Computer Science and ICT",
         "Mathematics, Computer Science and Physics"),
        (76, 70, 62, 54),
        ("KCA University", "Multimedia University", "Jomo Kenyatta University"),
        ("Carnegie Mellon University", "University of Oxford", "University of Sydney"),
    ),
    "Data Science": profile(
        "Data Science", "STEM",
        ("Mathematics, Computer Science and Data Science",
         "Mathematics, Physics and Computer Science"),
        (76, 70, 62, 54),
        ("University of Nairobi", "Strathmore University", "Jomo Kenyatta University"),
        ("MIT", "University of Oxford", "University of Toronto"),
    ),
    "Architecture": profile(
        "Architecture", "STEM",
        ("Mathematics, Physics and Geography",
         "Mathematics, Visual Arts and Physics"),
        (74, 68, 60, 52),
        ("University of Nairobi", "Jomo Kenyatta University", "Technical University of Kenya"),
        ("University College London", "Harvard University", "ETH Zurich"),
    ),
    "Agriculture": profile(
        "Agriculture", "STEM",
        ("Biology, Chemistry and Agriculture",
         "Mathematics, Biology and Agriculture"),
        (70, 64, 56, 48),
        ("University of Nairobi", "Kenyatta University", "Egerton University"),
        ("Wageningen University", "University of Reading", "University of Queensland"),
    ),
    "Environmental Science": profile(
        "Environmental Science", "STEM",
        ("Biology, Chemistry and Environmental Science",
         "Geography, Biology and Chemistry"),
        (72, 66, 58, 50),
        ("Kenyatta University", "University of Nairobi", "Moi University"),
        ("University of Oxford", "University of British Columbia", "University of Melbourne"),
    ),
    "Law": profile(
        "Law", "Social Sciences",
        ("English, History and CRE/IRE", "English, Literature and Government"),
        (78, 72, 64, 56),
        ("University of Nairobi", "Strathmore University", "Kenyatta University"),
        ("University of Oxford", "Harvard University", "University of Cambridge"),
    ),
    "Business": profile(
        "Business", "Social Sciences",
        ("Mathematics, Business Studies and English",
         "Mathematics, Economics and Business Studies"),
        (72, 66, 58, 50),
        ("University of Nairobi", "Strathmore University", "KCA University"),
        ("University of Oxford", "London School of Economics", "Harvard University"),
    ),
    "Economics": profile(
        "Economics", "Social Sciences",
        ("Mathematics, Economics and Geography",
         "Mathematics, Economics and Business Studies"),
        (74, 68, 60, 52),
        ("University of Nairobi", "Kenyatta University", "Strathmore University"),
        ("London School of Economics", "Harvard University", "University of Cambridge"),
    ),
    "Actuarial Science": profile(
        "Actuarial Science", "Social Sciences",
        ("Mathematics, Economics and Business Studies",
         "Mathematics, Economics and Computer Science"),
        (78, 72, 64, 56),
        ("University of Nairobi", "Strathmore University", "Kenyatta University"),
        ("University of Oxford", "University of Waterloo", "University of Melbourne"),
    ),
    "Journalism": profile(
        "Journalism", "Social Sciences",
        ("English, Kiswahili and Literature", "English, Media Studies and History"),
        (70, 64, 56, 48),
        ("Multimedia University", "Kenyatta University", "University of Nairobi"),
        ("Columbia University", "University of Westminster", "University of Melbourne"),
    ),
    "Education": profile(
        "Education", "Social Sciences",
        ("English, History and Geography", "Mathematics, English and Physics"),
        (68, 62, 54, 46),
        ("Kenyatta University", "University of Nairobi", "Moi University"),
        ("University of Oxford", "University of Toronto", "University of Melbourne"),
    ),
    "Tourism": profile(
        "Tourism", "Social Sciences",
        ("Geography, Business Studies and English",
         "Geography, Tourism and Hospitality"),
        (68, 62, 54, 46),
        ("Technical University of Kenya", "Kenyatta University", "Moi University"),
        ("University of Surrey", "University of Queensland", "Glion Institute"),
    ),
    "Fine Arts": profile(
        "Fine Arts", "Arts and Sports",
        ("Visual Arts, Music and English", "Visual Arts, Theatre Arts and English"),
        (66, 60, 52, 44),
        ("Kenyatta University", "University of Nairobi", "Technical University of Kenya"),
        ("Royal College of Art", "Rhode Island School of Design", "University of the Arts London"),
    ),
    "Music": profile(
        "Music", "Arts and Sports",
        ("Music, English and Theatre Arts", "Music, English and Kiswahili"),
        (66, 60, 52, 44),
        ("Kenyatta University", "University of Nairobi", "Moi University"),
        ("Royal College of Music", "Juilliard School", "University of Melbourne"),
    ),
    "Sports Science": profile(
        "Sports Science", "Arts and Sports",
        ("Physical Education, Biology and Chemistry",
         "Physical Education, Biology and Mathematics"),
        (68, 62, 54, 46),
        ("Kenyatta University", "Moi University", "University of Nairobi"),
        ("Loughborough University", "University of Bath", "University of Queensland"),
    ),
}


def normalize(value: str) -> str:
    return " ".join(value.lower().replace("-", " ").replace("_", " ").split())


def calculate_kjsea_total(grades: dict[str, str]) -> int:
    """Convert all nine KJSEA grades into a total out of 72."""
    missing = [subject for subject in KJSEA_SUBJECTS if subject not in grades]
    if missing:
        raise ValueError(f"Missing KJSEA grades: {', '.join(missing)}")

    total = 0
    for subject in KJSEA_SUBJECTS:
        grade = str(grades[subject]).strip().upper()
        if grade not in KJSEA_GRADE_POINTS:
            raise ValueError(
                f"Invalid grade for {subject}: {grades[subject]}. "
                f"Use one of: {', '.join(KJSEA_GRADE_POINTS)}"
            )
        total += KJSEA_GRADE_POINTS[grade]
    return total


def kjsea_category(total: int) -> str:
    """Return the C1-C4 category for a KJSEA total out of 72."""
    if not isinstance(total, int) or isinstance(total, bool):
        raise ValueError("KJSEA total must be an integer.")
    if total < 0 or total > 72:
        raise ValueError("KJSEA total must be between 0 and 72.")
    if total >= 60:
        return "C1"
    if total >= 45:
        return "C2"
    if total >= 30:
        return "C3"
    return "C4"


def recommend_courses(
    grades: dict[str, str],
    constituency: str | None = None,
    intended_course: str | None = None,
) -> dict[str, object]:
    """Rank courses using the KJSEA total and relevant subject strength."""
    total = calculate_kjsea_total(grades)
    category = kjsea_category(total)
    points = {
        subject: KJSEA_GRADE_POINTS[str(grades[subject]).strip().upper()]
        for subject in KJSEA_SUBJECTS
    }

    selected_course = None
    if intended_course:
        selected_course = find_course(intended_course).name

    recommendations = []
    for course_name, profile_ in COURSES.items():
        if selected_course and course_name != selected_course:
            continue
        strengths = KJSEA_COURSE_STRENGTHS.get(course_name, ())
        strength_average = (
            sum(points[subject] for subject in strengths) / len(strengths)
            if strengths else 0
        )
        target = KJSEA_COURSE_TARGETS.get(course_name, 30)
        if total >= target:
            status = "Comfortable"
        elif total >= max(0, target - 10):
            status = "Stretch"
        else:
            status = "Explore"

        ranked_combinations = rank_subject_combinations(
            profile_.subject_combinations, points
        )

        recommendations.append({
            "course": course_name,
            "pathway": profile_.pathway,
            "status": status,
            "target": target,
            "strength_average": round(strength_average, 1),
            "subject_combinations": profile_.subject_combinations,
            "ranked_subject_combinations": ranked_combinations,
            "senior_schools": [
                {
                    "name": school.name,
                    "category": school.category,
                    "constituency": school.constituency,
                }
                for school in schools_for_category(category, constituency)
            ],
            "kenya_universities": profile_.kenya_universities,
            "abroad_universities": profile_.abroad_universities,
        })

    recommendations.sort(
        key=lambda item: (
            {"Comfortable": 0, "Stretch": 1, "Explore": 2}[item["status"]],
            -item["strength_average"],
            item["course"],
        )
    )
    return {
        "total": total,
        "maximum": 72,
        "category": category,
        "category_range": {
            "C1": "60-72",
            "C2": "45-59",
            "C3": "30-44",
            "C4": "Below 30",
        }[category],
        "constituency": constituency,
        "intended_course": selected_course,
        "recommendations": recommendations,
    }


def rank_subject_combinations(
    combinations: tuple[str, ...],
    points: dict[str, int],
) -> list[dict[str, object]]:
    """Rank senior-school combinations by the learner's KJSEA strengths."""
    ranked = []
    for combination in combinations:
        component_scores = []
        strongest_subjects = []
        for component in combination.split(","):
            senior_subject = component.strip()
            matches = []
            for kjsea_subject, senior_subjects in KJSEA_TO_SENIOR_SUBJECTS.items():
                if any(
                    normalize(senior_subject) == normalize(mapped_subject)
                    or normalize(senior_subject).startswith(
                        normalize(mapped_subject)
                    )
                    for mapped_subject in senior_subjects
                ):
                    matches.append(kjsea_subject)

            score = max((points[subject] for subject in matches), default=0)
            component_scores.append(score)
            if matches:
                strongest_subjects.append(
                    max(matches, key=lambda subject: points[subject])
                )

        ranked.append({
            "combination": combination,
            "strength_score": round(sum(component_scores) / len(component_scores), 1),
            "strongest_kjsea_subjects": list(dict.fromkeys(strongest_subjects)),
        })

    ranked.sort(
        key=lambda item: (
            -item["strength_score"],
            item["combination"],
        )
    )
    return ranked


def find_course(query: str) -> CourseProfile:
    normalized_query = normalize(query)
    names = {normalize(name): name for name in COURSES}
    if normalized_query in names:
        return COURSES[names[normalized_query]]

    aliases = {
        "medicine": "Medicine and Surgery",
        "doctor": "Medicine and Surgery",
        "software": "Computer Science",
        "computing": "Computer Science",
        "it": "Information Technology",
        "civil engineering": "Civil Engineering",
        "mechanical": "Mechanical Engineering",
        "electrical": "Electrical Engineering",
        "aircraft": "Aviation",
        "pilot": "Aviation",
        "power mechanics": "Power Mechanics",
        "automotive": "Power Mechanics",
        "architect": "Architecture",
        "art": "Fine Arts",
        "sports": "Sports Science",
    }
    if normalized_query in aliases:
        return COURSES[aliases[normalized_query]]

    close = get_close_matches(normalized_query, names, n=1, cutoff=0.65)
    if close:
        return COURSES[names[close[0]]]

    available = ", ".join(sorted(COURSES))
    raise ValueError(f"Course '{query}' was not found. Available courses: {available}")


def schools_for_category(category: str, constituency: str | None = None) -> list[SeniorSchool]:
    schools = [school for school in SENIOR_SCHOOLS if school.category == category]
    if constituency:
        normalized_constituency = normalize(constituency)
        schools.sort(
            key=lambda school: normalize(school.constituency) != normalized_constituency
        )
    return schools


def format_profile(profile_: CourseProfile, constituency: str | None = None) -> str:
    lines = [
        f"\nCOURSE: {profile_.name}",
        f"PATHWAY: {profile_.pathway}",
        f"CONSTITUENCY: {constituency or 'Not specified'}",
        "",
        "SUBJECT COMBINATIONS:",
    ]
    lines.extend(f"  - {combination}" for combination in profile_.subject_combinations)

    lines.extend(["", "INDICATIVE MINIMUM POINTS BY C1-C4 CATEGORY:"])
    for category in SCHOOL_CATEGORIES:
        lines.append(f"  - {category}: {profile_.minimum_points[category]} / 100")

    lines.extend(["", "SENIOR SCHOOL OPTIONS (C1-C4):"])
    for category in SCHOOL_CATEGORIES:
        lines.append(f"\n  {category} schools:")
        for school in schools_for_category(category, constituency):
            local = " [LOCAL CONSTITUENCY]" if constituency and normalize(
                school.constituency
            ) == normalize(constituency) else ""
            lines.append(
                f"    - {school.name} - {school.constituency} constituency{local}"
            )

    lines.extend(["", "RECOMMENDED UNIVERSITIES IN KENYA:"])
    lines.extend(f"  - {university}" for university in profile_.kenya_universities)
    lines.extend(["", "RECOMMENDED UNIVERSITIES ABROAD:"])
    lines.extend(f"  - {university}" for university in profile_.abroad_universities)
    lines.extend(["", "SUBJECT LIBRARY USED BY JAMII:", ", ".join(SUBJECTS)])
    lines.extend([
        "",
        "NOTE: C1-C4 school lists, point targets and institution lists are",
        "indicative planning examples, not official cutoffs or rankings. Confirm",
        "the school's current category, subject availability, constituency and",
        "admission requirements with official sources before deciding.",
    ])
    return "\n".join(lines)


def list_courses() -> str:
    return "Supported courses:\n" + "\n".join(
        f"  - {name}" for name in sorted(COURSES)
    )


def interactive() -> None:
    print("\nJamii CBE course planner")
    print("Type 'list' to see courses or 'exit' to quit.")
    while True:
        try:
            query = input("\nEnter a course: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if not query:
            continue
        if query.lower() in {"exit", "quit", "q"}:
            return
        if query.lower() == "list":
            print(list_courses())
            continue
        try:
            constituency = input("Enter your constituency (or press Enter): ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return
        try:
            print(format_profile(find_course(query), constituency or None))
        except ValueError as error:
            print(f"Error: {error}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Generate CBE subject combinations and planning guidance."
    )
    parser.add_argument("course", nargs="*", help="Course name, for example 'Aviation'")
    parser.add_argument("--list", action="store_true", help="List supported courses")
    parser.add_argument("--interactive", action="store_true", help="Start interactive mode")
    parser.add_argument(
        "--constituency",
        help="Your constituency, for example 'Westlands'",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.interactive:
        interactive()
        return 0
    if args.list:
        print(list_courses())
        return 0
    if args.course:
        query = " ".join(args.course)
        try:
            print(format_profile(find_course(query), args.constituency))
        except ValueError as error:
            print(f"Error: {error}")
            return 2
        return 0
    interactive()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
