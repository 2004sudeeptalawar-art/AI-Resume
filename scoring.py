"""
NLP Scoring & Skill Matching Module
====================================
This module implements the explainable candidate scoring pipeline:
1. TF-IDF vectorization + Cosine Similarity (60% weight)
2. Domain Skill Extraction & Matching (30% weight)
3. Experience Level Matching (10% weight)
"""

import re
from typing import Dict, List, Set, Tuple, Any
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# Comprehensive catalog of software and technology skills for extraction
TECH_SKILL_CATALOG = [
    # Programming Languages
    "python", "javascript", "typescript", "java", "c++", "c#", "c", "go", "golang",
    "rust", "ruby", "php", "scala", "kotlin", "swift", "dart", "r", "sql", "bash", "shell",
    
    # Web & Frontend Frameworks
    "react", "react.js", "reactjs", "next.js", "nextjs", "vue", "vue.js", "angular",
    "html", "html5", "css", "css3", "sass", "scss", "tailwind", "tailwindcss",
    "bootstrap", "redux", "zustand", "svelte", "jquery", "webpack", "vite",
    
    # Backend Frameworks & APIs
    "django", "fastapi", "flask", "node.js", "nodejs", "express", "express.js",
    "nest.js", "nestjs", "spring", "spring boot", "ruby on rails", "asp.net", ".net",
    "rest", "restful", "rest api", "rest apis", "graphql", "grpc", "microservices", "websockets",
    
    # Databases & Storage
    "postgresql", "postgres", "mysql", "mongodb", "sqlite", "redis", "elasticsearch",
    "dynamodb", "cassandra", "mariadb", "oracle", "firebase", "supabase", "sqlalchemy", "prisma",
    
    # Cloud & DevOps
    "aws", "amazon web services", "azure", "gcp", "google cloud", "docker", "kubernetes",
    "k8s", "terraform", "ansible", "jenkins", "github actions", "gitlab ci", "ci/cd",
    "linux", "nginx", "apache", "serverless", "lambda", "prometheus", "grafana",
    
    # AI / ML & Data Science
    "machine learning", "deep learning", "nlp", "natural language processing",
    "scikit-learn", "sklearn", "tensorflow", "pytorch", "pandas", "numpy",
    "keras", "opencv", "llm", "large language models", "openai", "transformers", "langchain",
    
    # Core Engineering & Practices
    "git", "github", "gitlab", "data structures", "algorithms", "system design",
    "oop", "object oriented programming", "unit testing", "pytest", "jest", "tdd",
    "agile", "scrum", "jira", "oop principles", "design patterns"
]

# Canonical display mapping for cleaner presentation
CANONICAL_SKILL_MAP = {
    "reactjs": "React",
    "react.js": "React",
    "react": "React",
    "nextjs": "Next.js",
    "next.js": "Next.js",
    "vue.js": "Vue.js",
    "vue": "Vue.js",
    "nodejs": "Node.js",
    "node.js": "Node.js",
    "express.js": "Express.js",
    "express": "Express.js",
    "nestjs": "NestJS",
    "nest.js": "NestJS",
    "fastapi": "FastAPI",
    "django": "Django",
    "flask": "Flask",
    "python": "Python",
    "javascript": "JavaScript",
    "typescript": "TypeScript",
    "html": "HTML5",
    "html5": "HTML5",
    "css": "CSS3",
    "css3": "CSS3",
    "tailwind": "Tailwind CSS",
    "tailwindcss": "Tailwind CSS",
    "sql": "SQL",
    "postgresql": "PostgreSQL",
    "postgres": "PostgreSQL",
    "mysql": "MySQL",
    "mongodb": "MongoDB",
    "sqlite": "SQLite",
    "redis": "Redis",
    "aws": "AWS",
    "amazon web services": "AWS",
    "gcp": "Google Cloud (GCP)",
    "google cloud": "Google Cloud (GCP)",
    "azure": "Azure",
    "docker": "Docker",
    "kubernetes": "Kubernetes",
    "k8s": "Kubernetes",
    "ci/cd": "CI/CD",
    "git": "Git",
    "github": "GitHub",
    "github actions": "GitHub Actions",
    "rest": "REST APIs",
    "restful": "REST APIs",
    "rest api": "REST APIs",
    "rest apis": "REST APIs",
    "graphql": "GraphQL",
    "microservices": "Microservices",
    "scikit-learn": "scikit-learn",
    "sklearn": "scikit-learn",
    "pandas": "Pandas",
    "numpy": "NumPy",
    "pytorch": "PyTorch",
    "tensorflow": "TensorFlow",
    "machine learning": "Machine Learning",
    "nlp": "NLP",
    "natural language processing": "NLP",
    "llm": "LLMs",
    "openai": "OpenAI API",
    "agile": "Agile / Scrum",
    "scrum": "Agile / Scrum",
    "unit testing": "Unit Testing",
    "pytest": "PyTest",
    "system design": "System Design",
    "data structures": "Data Structures",
    "algorithms": "Algorithms",
    "linux": "Linux"
}


def build_skill_regex(skill: str) -> str:
    """Builds an accurate regex pattern considering special symbols like C++, C#, .NET."""
    s_lower = skill.lower()
    if s_lower == "c++":
        return r"(?:\b|(?<=\s))c\+\+(?=[,.;:!?\)\s]|$)"
    elif s_lower == "c#":
        return r"(?:\b|(?<=\s))c\#(?=[,.;:!?\)\s]|$)"
    elif s_lower == "c":
        return r"(?:\b|(?<=\s))c(?=[,.;:!?\)\s]|$)"
    elif s_lower == ".net":
        return r"(?:\b|(?<=\s))\.net(?=[,.;:!?\)\s]|$)"
    elif s_lower == "ci/cd":
        return r"(?:\b|(?<=\s))ci/cd(?=[,.;:!?\)\s]|$)"
    else:
        # Standard alphanumeric phrase with word boundaries
        escaped = re.escape(s_lower)
        return rf"\b{escaped}\b"


def extract_skills(text: str) -> Set[str]:
    """
    Extracts recognized technical skills from raw text using regex word boundary matching.
    
    Parameters:
        text: Resume or Job Description text
        
    Returns:
        Set of normalized canonical skill strings
    """
    if not text or not isinstance(text, str):
        return set()
        
    text_lower = text.lower()
    detected_skills = set()
    
    # Sort skills by length descending to match compound terms before sub-tokens
    sorted_skills = sorted(TECH_SKILL_CATALOG, key=len, reverse=True)
    
    for skill in sorted_skills:
        pattern = build_skill_regex(skill)
        if re.search(pattern, text_lower):
            canonical = CANONICAL_SKILL_MAP.get(skill, skill.title())
            detected_skills.add(canonical)
            
    return detected_skills


def compute_tfidf_similarity(jd_text: str, resume_text: str) -> float:
    """
    Calculates TF-IDF Cosine Similarity between Job Description and Resume.
    Applies calibrated domain scaling for recruiter readability.
    
    Parameters:
        jd_text: Cleaned Job Description text
        resume_text: Cleaned Resume text
        
    Returns:
        Similarity score from 0.0 to 100.0
    """
    if not jd_text or not resume_text or not jd_text.strip() or not resume_text.strip():
        return 0.0
        
    try:
        # Using unigram and bigram TF-IDF with English stop words
        vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2),
            sublinear_tf=True,
            max_features=5000
        )
        
        tfidf_matrix = vectorizer.fit_transform([jd_text, resume_text])
        cosine_sim = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
        
        # In resume screening, raw document cosine similarity typically spans [0.05, 0.35].
        # Scale with 0.35 as strong 100% benchmark so top matching resumes reach ~85-95%.
        scaled_sim = float((cosine_sim / 0.35) * 100.0)
        return max(0.0, min(100.0, scaled_sim))
    except Exception as e:
        print(f"[Warning] TF-IDF similarity computation error: {e}")
        return 0.0


def extract_experience_years(text: str) -> float:
    """
    Extracts the highest mention of years of experience in a text (e.g. '5+ years of experience').
    """
    if not text:
        return 0.0
        
    patterns = [
        r"(\d+(?:\.\d+)?)\s*\+?\s*(?:years?|yrs?)(?:\s+of)?\s+(?:experience|exp)",
        r"(?:experience|exp)(?:\s+of)?\s*:\s*(\d+(?:\.\d+)?)\s*\+?\s*(?:years?|yrs?)",
        r"(\d+(?:\.\d+)?)\s*\+?\s*(?:years?|yrs?)\s+working",
        r"(\d+(?:\.\d+)?)\s*\+?\s*(?:years?|yrs?)\s+in"
    ]
    
    max_years = 0.0
    for p in patterns:
        matches = re.findall(p, text, flags=re.IGNORECASE)
        for m in matches:
            try:
                val = float(m)
                if 0.5 <= val <= 35.0:
                    if val > max_years:
                        max_years = val
            except ValueError:
                continue
                
    return max_years


def match_skills(jd_text: str, resume_text: str) -> Tuple[float, List[str], List[str]]:
    """
    Matches candidate skills against job description requirements.
    
    Returns:
        Tuple of:
        - Skill match score (0 to 100)
        - List of matched skills
        - List of missing skills
    """
    if not resume_text or not resume_text.strip():
        jd_skills = extract_skills(jd_text)
        return 0.0, [], sorted(list(jd_skills))
        
    jd_skills = extract_skills(jd_text)
    resume_skills = extract_skills(resume_text)
    
    if not jd_skills:
        matched = sorted(list(resume_skills))
        missing = []
        score = 80.0 if matched else 40.0
        return score, matched, missing
        
    matched_set = jd_skills.intersection(resume_skills)
    missing_set = jd_skills.difference(resume_skills)
    
    matched_list = sorted(list(matched_set))
    missing_list = sorted(list(missing_set))
    
    # Scale skill score based on matching core requisite skills (typically 50-60% of comprehensive list)
    target_count = max(4, int(len(jd_skills) * 0.55))
    match_ratio = len(matched_set) / target_count
    skill_score = min(100.0, match_ratio * 100.0)
    
    return skill_score, matched_list, missing_list


def compute_experience_match(jd_text: str, resume_text: str) -> float:
    """
    Evaluates experience requirement alignment between JD and Resume (0 to 100).
    """
    if not resume_text or not resume_text.strip():
        return 0.0
        
    jd_exp = extract_experience_years(jd_text)
    resume_exp = extract_experience_years(resume_text)
    
    if jd_exp <= 0.0:
        return 90.0 if resume_exp > 0 else 75.0
        
    if resume_exp >= jd_exp:
        return 100.0
    elif resume_exp > 0:
        ratio = resume_exp / jd_exp
        return max(30.0, ratio * 100.0)
    else:
        return 60.0


def score_candidate(jd_text: str, resume_text: str, candidate_name: str = "Candidate") -> Dict[str, Any]:
    """
    Calculates the final composite score and complete breakdown for a candidate.
    
    Scoring Weights:
    - 60% NLP TF-IDF Cosine Similarity
    - 30% Skill Match Percentage
    - 10% Experience Alignment
    """
    # Guard against empty documents
    if not resume_text or not resume_text.strip() or not jd_text or not jd_text.strip():
        jd_skills = extract_skills(jd_text) if jd_text else set()
        return {
            "candidate_name": candidate_name,
            "final_score": 0.0,
            "nlp_similarity": 0.0,
            "skill_score": 0.0,
            "exp_score": 0.0,
            "matched_skills": [],
            "missing_skills": sorted(list(jd_skills)),
            "matched_skills_count": 0,
            "missing_skills_count": len(jd_skills),
            "total_jd_skills": len(jd_skills)
        }

    # 1. NLP Similarity (60%)
    nlp_similarity = compute_tfidf_similarity(jd_text, resume_text)
    
    # 2. Skill Matching (30%)
    skill_score, matched_skills, missing_skills = match_skills(jd_text, resume_text)
    
    # 3. Experience Match (10%)
    exp_score = compute_experience_match(jd_text, resume_text)
    
    # 4. Final Weighted Score
    final_score = (0.60 * nlp_similarity) + (0.30 * skill_score) + (0.10 * exp_score)
    final_score = max(0.0, min(100.0, final_score))
    
    return {
        "candidate_name": candidate_name,
        "final_score": round(final_score, 1),
        "nlp_similarity": round(nlp_similarity, 1),
        "skill_score": round(skill_score, 1),
        "exp_score": round(exp_score, 1),
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "matched_skills_count": len(matched_skills),
        "missing_skills_count": len(missing_skills),
        "total_jd_skills": len(matched_skills) + len(missing_skills)
    }
