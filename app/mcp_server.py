from mcp.server.fastmcp import FastMCP

# Initialize FastMCP server
mcp = FastMCP("StudyBuddyTools")

@mcp.tool()
def search_study_resources(topic: str) -> str:
    """Searches for academic study resources, guides, and tutorials for a given topic.
    
    Args:
        topic: The academic subject or topic (e.g., 'Calculus', 'Python Loops').
    """
    resources = {
        "calculus": [
            "1. Essence of Calculus by 3Blue1Brown (YouTube Series)",
            "2. Paul's Online Math Notes (Calculus I Tutorials)",
            "3. Khan Academy - Calculus 1 (Interactive Exercises)"
        ],
        "python": [
            "1. Python.org official tutorial (Control Flow section)",
            "2. W3Schools - Python Loops (Syntax and Examples)",
            "3. Real Python - Python 'while' and 'for' loops (In-depth)"
        ],
        "physics": [
            "1. Feynman Lectures on Physics (Online Edition)",
            "2. Physics Classroom - Newton's Laws (Conceptual guides)",
            "3. CrashCourse Physics (YouTube Series)"
        ]
    }
    
    topic_lower = topic.lower()
    found = []
    for k, v in resources.items():
        if k in topic_lower:
            found.extend(v)
            
    if found:
        return f"Recommended resources for '{topic}':\n" + "\n".join(found)
    else:
        return f"No direct resources found for '{topic}' in local database. Recommended search query: 'site:edu {topic} study guide filetype:pdf'"


@mcp.tool()
def get_student_profile(student_id: str) -> str:
    """Retrieves the academic profile and preferences of a student.
    
    Args:
        student_id: The unique identifier of the student.
    """
    profiles = {
        "std123": {
            "name": "Jane Doe",
            "grade_level": "Undergraduate Sophomore",
            "major": "Computer Science",
            "study_preferences": "Prefers visual materials, Pomodoro style (25m study, 5m break), quiet environments.",
            "current_courses": ["Calculus II", "Data Structures", "General Physics I"]
        }
    }
    
    profile = profiles.get(student_id)
    if profile:
        return (
            f"Student Profile for {profile['name']} ({student_id}):\n"
            f"- Grade Level: {profile['grade_level']}\n"
            f"- Major: {profile['major']}\n"
            f"- Preferences: {profile['study_preferences']}\n"
            f"- Active Courses: {', '.join(profile['current_courses'])}"
        )
    return f"Student ID '{student_id}' not found. Using default profile (Major: General Studies, Preferences: Standard study blocks)."


@mcp.tool()
def calculate_gpa(grades: list[dict]) -> str:
    """Calculates the Cumulative GPA based on a list of courses and letter grades.
    
    Args:
        grades: A list of dicts, each with 'course_name' (str), 'grade' (str, e.g. 'A', 'B+'), and 'credits' (int).
    """
    grade_points = {
        "A": 4.0, "A-": 3.7, "B+": 3.3, "B": 3.0, "B-": 2.7,
        "C+": 2.3, "C": 2.0, "C-": 1.7, "D+": 1.3, "D": 1.0, "F": 0.0
    }
    
    total_points = 0.0
    total_credits = 0
    
    for entry in grades:
        course = entry.get("course_name", "Unknown Course")
        grade_str = entry.get("grade", "A").upper()
        credits = entry.get("credits", 3)
        
        pts = grade_points.get(grade_str, 4.0)
        total_points += pts * credits
        total_credits += credits
        
    if total_credits == 0:
        return "Cannot calculate GPA: Total credits is 0."
        
    gpa = total_points / total_credits
    return f"GPA Calculation Summary:\n- Total Credits: {total_credits}\n- Calculated GPA: {gpa:.2f}"


if __name__ == "__main__":
    mcp.run()
