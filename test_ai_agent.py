from ai_agent import generate_candidate_evaluation

job_description = "Senior Python Developer with FastAPI and React"

resume_text = "5 years of Python, FastAPI, React, PostgreSQL"

candidate_data = {
    "candidate_name": "Rahul Sharma",
    "final_score": 91.5,
    "nlp_similarity": 88.0,
    "skill_score": 95.0,
    "matched_skills": ["Python", "FastAPI", "React"],
    "missing_skills": []
}

res = generate_candidate_evaluation(
    job_description,
    resume_text,
    candidate_data
)

print("Success!")
print("Result:")
print(res)
