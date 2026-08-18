"""
AI Explanation & Recommendation Module
=======================================
This module uses LLMs (Groq or OpenAI) to generate structured recruiter evaluations,
including recommendations, strengths, skill gaps, and hiring justifications.
Includes an intelligent explainable fallback engine for offline / network scenarios.
"""

import json
import os
import re
from typing import Dict, List, Any, Optional, Tuple
from dotenv import load_dotenv

# Load local environment variables from .env
load_dotenv()

# Initialize OpenAI SDK client conditionally
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False


def is_valid_api_key(api_key: Optional[str]) -> bool:
    """Checks if an API key is non-empty, valid format, and not a placeholder."""
    if not api_key:
        return False
    key_clean = api_key.strip()
    if not key_clean or "your_openai_api_key" in key_clean.lower() or "your_api_key" in key_clean.lower() or len(key_clean) < 15:
        return False
    return True


# Backward compatibility alias
is_valid_openai_key = is_valid_api_key


def resolve_llm_config(api_key: str) -> Tuple[List[str], Optional[str], str]:
    """
    Resolves client base_url, candidate models, and engine label based on API key prefix.
    
    Returns:
        (candidate_models_list, base_url, engine_label)
    """
    key = api_key.strip()
    if key.startswith("gsk_"):
        # Groq Cloud API Key
        return ["groq/compound-mini", "qwen/qwen3.6-27b", "groq/compound"], "https://api.groq.com/openai/v1", "Groq AI (Live LPU Engine)"
    else:
        # Standard OpenAI Key
        return ["gpt-4o-mini", "gpt-3.5-turbo"], None, "OpenAI (GPT-4o-mini)"


def generate_fallback_evaluation(
    jd_text: str,
    resume_text: str,
    final_score: float,
    nlp_similarity: float,
    skill_score: float,
    matched_skills: List[str],
    missing_skills: List[str],
    candidate_name: str = "Candidate"
) -> Dict[str, Any]:
    """
    Generates a structured, explainable hiring evaluation using rule-based heuristics
    when an API key is unavailable, invalid, or hits network limits.
    """
    # 1. Recommendation tier based on composite score
    if final_score >= 80.0:
        recommendation = "Strong Shortlist"
        rec_badge = "success"
    elif final_score >= 65.0:
        recommendation = "Shortlist"
        rec_badge = "primary"
    elif final_score >= 45.0:
        recommendation = "Review / Borderline"
        rec_badge = "warning"
    else:
        recommendation = "Not Recommended"
        rec_badge = "danger"

    # 2. Derive Strengths
    strengths = []
    if matched_skills:
        top_skills = ", ".join(matched_skills[:5])
        strengths.append(f"Demonstrated core competency in key required technologies: {top_skills}.")
    if nlp_similarity >= 60.0:
        strengths.append(f"High contextual domain alignment ({nlp_similarity:.1f}% NLP text similarity) with the job responsibilities.")
    elif skill_score >= 60.0:
        strengths.append(f"Good match on required technical skillset ({skill_score:.1f}% skills overlap).")
    if len(matched_skills) >= 4:
        strengths.append(f"Broad technical stack coverage with {len(matched_skills)} verified required skills.")
    if not strengths:
        strengths.append("Foundational technical background with transferable software engineering concepts.")

    # 3. Derive Gaps / Weaknesses
    gaps = []
    if missing_skills:
        top_missing = ", ".join(missing_skills[:4])
        gaps.append(f"Missing explicit mentions of required tools/skills: {top_missing}.")
    if nlp_similarity < 40.0:
        gaps.append(f"Lower overall semantic similarity ({nlp_similarity:.1f}%), suggesting different project or industry domain experience.")
    if skill_score < 40.0:
        gaps.append("Substantial gap in required tech stack requirements.")
    if not gaps:
        gaps.append("No critical skill deficiencies detected against the target job description.")

    # 4. Synthesize recruiter explanation
    if final_score >= 80.0:
        explanation = (
            f"{candidate_name} is a high-conviction candidate with a {final_score:.1f}% composite match. "
            f"Their profile demonstrates strong alignment with core requirements, covering {len(matched_skills)} essential skills "
            f"({', '.join(matched_skills[:4])}). Recommended for priority interview scheduling."
        )
    elif final_score >= 65.0:
        explanation = (
            f"{candidate_name} exhibits solid potential with a {final_score:.1f}% match score. "
            f"While strong in key areas ({', '.join(matched_skills[:3]) if matched_skills else 'general development'}), "
            f"they could be assessed on {', '.join(missing_skills[:2]) if missing_skills else 'deeper system design'} during a technical screening."
        )
    elif final_score >= 45.0:
        explanation = (
            f"{candidate_name} scored {final_score:.1f}%. The candidate possesses some relevant capabilities "
            f"({', '.join(matched_skills[:2]) if matched_skills else 'foundational concepts'}), but has noticeable gaps in "
            f"{', '.join(missing_skills[:3]) if missing_skills else 'core stack'}. Suitable for alternative or junior roles."
        )
    else:
        explanation = (
            f"{candidate_name} scored {final_score:.1f}% and does not meet the primary criteria specified in the job description. "
            f"Significant divergence in tech stack and experience domain. Candidate is not recommended for this specific requisition."
        )

    return {
        "recommendation": recommendation,
        "recommendation_badge": rec_badge,
        "strengths": strengths,
        "gaps": gaps,
        "explanation": explanation,
        "source": "Rule-Based Explainable AI Engine (Offline Fallback)"
    }


def sanitize_string(text: Any) -> Any:
    """Sanitizes unicode punctuation (hyphens, smart quotes, bullets) for cross-platform terminal compatibility."""
    if isinstance(text, str):
        # Normalize various unicode dashes/hyphens to ASCII hyphen
        text = re.sub(r"[\u2010\u2011\u2012\u2013\u2014\u2015]", "-", text)
        # Normalize smart quotes
        text = re.sub(r"[\u2018\u2019\u201a\u201b]", "'", text)
        text = re.sub(r"[\u201c\u201d\u201e\u201f]", '"', text)
        # Normalize bullets
        text = re.sub(r"[\u2022\u2023\u25e6\u2043\u2219]", "*", text)
        return text
    elif isinstance(text, list):
        return [sanitize_string(item) for item in text]
    elif isinstance(text, dict):
        return {k: sanitize_string(v) for k, v in text.items()}
    return text


def parse_json_response(content: str) -> Optional[Dict[str, Any]]:
    """Extracts JSON object from LLM string output, even if wrapped in markdown code blocks."""
    if not content:
        return None
    content_clean = content.strip()
    parsed_obj = None
    try:
        parsed_obj = json.loads(content_clean)
    except Exception:
        pass
        
    if not parsed_obj:
        # Search for ```json { ... } ```
        match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", content, re.DOTALL)
        if match:
            try:
                parsed_obj = json.loads(match.group(1))
            except Exception:
                pass
                
    if not parsed_obj:
        # Search for first { to last }
        match_raw = re.search(r"(\{.*\})", content, re.DOTALL)
        if match_raw:
            try:
                parsed_obj = json.loads(match_raw.group(1))
            except Exception:
                pass
                
    if parsed_obj and isinstance(parsed_obj, dict):
        return sanitize_string(parsed_obj)
    return None


def generate_candidate_evaluation(
    jd_text: str,
    resume_text: str,
    score_data: Dict[str, Any],
    api_key: Optional[str] = None
) -> Dict[str, Any]:
    """
    Generates a live AI evaluation for a candidate using Groq / OpenAI LLM.
    Falls back gracefully to the rule engine on connection timeout or missing credentials.
    """
    candidate_name = score_data.get("candidate_name", "Candidate")
    final_score = score_data.get("final_score", 0.0)
    nlp_similarity = score_data.get("nlp_similarity", 0.0)
    skill_score = score_data.get("skill_score", 0.0)
    matched_skills = score_data.get("matched_skills", [])
    missing_skills = score_data.get("missing_skills", [])

    # Resolve active API key
    active_key = api_key or os.getenv("GROQ_API_KEY", "") or os.getenv("OPENAI_API_KEY", "")

    # Fallback immediately if SDK is unavailable or key is absent/placeholder
    if not OPENAI_AVAILABLE or not is_valid_api_key(active_key):
        return generate_fallback_evaluation(
            jd_text=jd_text,
            resume_text=resume_text,
            final_score=final_score,
            nlp_similarity=nlp_similarity,
            skill_score=skill_score,
            matched_skills=matched_skills,
            missing_skills=missing_skills,
            candidate_name=candidate_name
        )

    candidate_models, base_url, engine_label = resolve_llm_config(active_key)

    try:
        client_kwargs = {
            "api_key": active_key.strip(),
            "timeout": 15.0
        }
        if base_url:
            client_kwargs["base_url"] = base_url
            
        client = OpenAI(**client_kwargs)
        
        truncated_jd = jd_text[:1200]
        truncated_resume = resume_text[:1600]
        
        system_prompt = (
            "You are an expert technical talent screening AI. "
            "Analyze the candidate's fit for the Job Description. "
            "You MUST respond ONLY in valid JSON matching this schema:\n"
            "{\n"
            '  "recommendation": "Strong Shortlist" | "Shortlist" | "Review / Borderline" | "Not Recommended",\n'
            '  "strengths": ["bullet point 1", "bullet point 2"],\n'
            '  "gaps": ["bullet point 1", "bullet point 2"],\n'
            '  "explanation": "concise 2 sentence hiring justification"\n'
            "}"
        )
        
        user_prompt = (
            f"Candidate Name: {candidate_name}\n"
            f"Composite Match Score: {final_score}/100\n"
            f"NLP Semantic Similarity: {nlp_similarity}/100\n"
            f"Skill Match Score: {skill_score}/100\n"
            f"Matched Skills: {', '.join(matched_skills) if matched_skills else 'None'}\n"
            f"Missing Skills: {', '.join(missing_skills) if missing_skills else 'None'}\n\n"
            f"JOB DESCRIPTION:\n{truncated_jd}\n\n"
            f"RESUME:\n{truncated_resume}\n\n"
            "Output the JSON evaluation now:"
        )

        last_error = None
        for model in candidate_models:
            try:
                response = client.chat.completions.create(
                    model=model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    temperature=0.2,
                    max_tokens=400
                )
                
                content = response.choices[0].message.content
                parsed = parse_json_response(content)
                
                if parsed and isinstance(parsed, dict) and "recommendation" in parsed:
                    rec = parsed.get("recommendation", "Review / Borderline")
                    if "strong" in rec.lower():
                        badge = "success"
                    elif "shortlist" in rec.lower():
                        badge = "primary"
                    elif "review" in rec.lower() or "borderline" in rec.lower():
                        badge = "warning"
                    else:
                        badge = "danger"
                        
                    return {
                        "recommendation": rec,
                        "recommendation_badge": badge,
                        "strengths": parsed.get("strengths", ["Demonstrated role-relevant capabilities"]),
                        "gaps": parsed.get("gaps", ["Some missing qualifications"]),
                        "explanation": parsed.get("explanation", f"{candidate_name} evaluated against role requirements."),
                        "source": f"{engine_label} ({model})"
                    }
            except Exception as model_err:
                last_error = model_err
                continue
                
        if last_error:
            raise last_error

    except Exception as e:
        print(f"[Notice] LLM API call fallback triggered ({e}). Using rule-based explanation engine.")
        fallback = generate_fallback_evaluation(
            jd_text=jd_text,
            resume_text=resume_text,
            final_score=final_score,
            nlp_similarity=nlp_similarity,
            skill_score=skill_score,
            matched_skills=matched_skills,
            missing_skills=missing_skills,
            candidate_name=candidate_name
        )
        fallback["source"] = f"Rule-Based Engine (Fallback: {str(e)[:35]}...)"
        return fallback
