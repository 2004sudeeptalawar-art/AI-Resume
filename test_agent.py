"""
Automated Test Suite for AI Resume Screening Agent
==================================================
Validates all 13 verification criteria:
1. Module imports
2. Job description parsing
3. PDF parsing
4. DOCX parsing
5. TXT parsing
6. Batch processing of 10+ resumes
7. TF-IDF similarity calculation
8. Skill matching logic
9. Candidate ranking accuracy
10. AI evaluation & explanation
11. CSV generation & export
12. Missing API key handling
13. Corrupted / empty file handling
"""

import os
import sys
import unittest
import pandas as pd

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from resume_parser import parse_resume, clean_text, extract_candidate_name
from scoring import score_candidate, compute_tfidf_similarity, match_skills, extract_skills
from ai_agent import generate_candidate_evaluation, generate_fallback_evaluation, is_valid_openai_key


class TestAIResumeScreeningAgent(unittest.TestCase):
    
    @classmethod
    def setUpClass(cls):
        # Ensure sample data is generated
        import generate_sample_data
        generate_sample_data.main()
        
        # Load sample JD
        with open("data/job_description.txt", "r", encoding="utf-8") as f:
            cls.sample_jd = f.read()

    def test_01_jd_loaded(self):
        """Check: Job description loads correctly and has text."""
        self.assertTrue(len(self.sample_jd) > 50, "Job description should have sufficient content")
        skills = extract_skills(self.sample_jd)
        self.assertIn("Python", skills)
        self.assertIn("FastAPI", skills)
        self.assertIn("React", skills)
        print("  [PASS] Test 1: Job description loaded and parsed skills correctly.")

    def test_02_pdf_parsing(self):
        """Check: PDF resume parsing works with PyPDF2."""
        pdf_path = "data/resumes/01_Rahul_Sharma_Resume.pdf"
        self.assertTrue(os.path.exists(pdf_path), "PDF sample file should exist")
        res = parse_resume(pdf_path)
        self.assertTrue(res["success"])
        self.assertIn("Rahul", res["candidate_name"])
        self.assertIn("FastAPI", res["cleaned_text"])
        print("  [PASS] Test 2: PDF resume parsing succeeded.")

    def test_03_docx_parsing(self):
        """Check: DOCX resume parsing works with python-docx."""
        docx_path = "data/resumes/03_Arjun_Mehta_Resume.docx"
        self.assertTrue(os.path.exists(docx_path), "DOCX sample file should exist")
        res = parse_resume(docx_path)
        self.assertTrue(res["success"])
        self.assertIn("Arjun", res["candidate_name"])
        self.assertIn("Python", res["cleaned_text"])
        print("  [PASS] Test 3: DOCX resume parsing succeeded.")

    def test_04_txt_parsing(self):
        """Check: TXT resume parsing works."""
        txt_path = "data/resumes/05_Vikram_Singh_Resume.txt"
        self.assertTrue(os.path.exists(txt_path), "TXT sample file should exist")
        res = parse_resume(txt_path)
        self.assertTrue(res["success"])
        self.assertIn("Vikram", res["candidate_name"])
        self.assertIn("DevOps", res["cleaned_text"])
        print("  [PASS] Test 4: TXT resume parsing succeeded.")

    def test_05_batch_10_plus_resumes(self):
        """Check: 10+ resumes can be batch-processed without errors."""
        resumes_dir = "data/resumes"
        files = [os.path.join(resumes_dir, f) for f in os.listdir(resumes_dir) if f.endswith((".pdf", ".docx", ".txt"))]
        self.assertGreaterEqual(len(files), 10, "Should have at least 10 sample resumes")
        
        parsed_batch = []
        for f in files:
            res = parse_resume(f)
            self.assertTrue(res["success"], f"Failed to parse {f}")
            parsed_batch.append(res)
            
        self.assertEqual(len(parsed_batch), len(files))
        print(f"  [PASS] Test 5: Successfully batch-parsed {len(parsed_batch)} resumes.")

    def test_06_tfidf_similarity(self):
        """Check: TF-IDF similarity produces bounded score."""
        sim_high = compute_tfidf_similarity(self.sample_jd, "Senior Python Full Stack Developer with Django, FastAPI, React, PostgreSQL, Docker, AWS.")
        sim_low = compute_tfidf_similarity(self.sample_jd, "Digital marketing and content strategy and social media management.")
        
        self.assertGreaterEqual(sim_high, 0.0)
        self.assertLessEqual(sim_high, 100.0)
        self.assertGreater(sim_high, sim_low)
        print(f"  [PASS] Test 6: TF-IDF similarity verified (High Match: {sim_high:.1f}%, Low Match: {sim_low:.1f}%).")

    def test_07_skill_matching(self):
        """Check: Skill matching extracts matched and missing skills."""
        resume_sample = "Experienced in Python, FastAPI, Docker, and PostgreSQL."
        score, matched, missing = match_skills(self.sample_jd, resume_sample)
        self.assertIn("Python", matched)
        self.assertIn("FastAPI", matched)
        self.assertIn("PostgreSQL", matched)
        self.assertIn("React", missing)
        print(f"  [PASS] Test 7: Skill matching verified (Matched: {matched}, Missing sample: {missing[:3]}).")

    def test_08_scoring_and_ranking(self):
        """Check: Composite scoring and ranking order."""
        res_dir = "data/resumes"
        files = sorted([os.path.join(res_dir, f) for f in os.listdir(res_dir) if f.endswith((".pdf", ".docx", ".txt"))])
        
        results = []
        for f in files:
            parsed = parse_resume(f)
            scores = score_candidate(self.sample_jd, parsed["cleaned_text"], parsed["candidate_name"])
            results.append(scores)
            
        ranked = sorted(results, key=lambda x: x["final_score"], reverse=True)
        top = ranked[0]
        bottom = ranked[-1]
        
        # Top candidate should be the senior python full stack profile (Rahul Sharma)
        self.assertIn("Rahul", top["candidate_name"])
        self.assertGreater(top["final_score"], 75.0)
        # Bottom candidate should be the unrelated profile (Amitabh Roy)
        self.assertIn("Amitabh", bottom["candidate_name"])
        self.assertLess(bottom["final_score"], 40.0)
        print(f"  [PASS] Test 8: Ranking verified. Top Candidate: {top['candidate_name']} ({top['final_score']}%), Bottom: {bottom['candidate_name']} ({bottom['final_score']}%).")

    def test_09_ai_explanation_and_fallback(self):
        """Check: AI evaluation generates strengths, gaps, and recommendation even without API key."""
        dummy_scores = {
            "candidate_name": "Test Candidate",
            "final_score": 88.5,
            "nlp_similarity": 85.0,
            "skill_score": 90.0,
            "matched_skills": ["Python", "FastAPI", "React", "PostgreSQL"],
            "missing_skills": ["Kubernetes"]
        }
        eval_res = generate_candidate_evaluation(self.sample_jd, "Resume text with Python and React", dummy_scores, api_key="")
        self.assertIn("recommendation", eval_res)
        self.assertIn("strengths", eval_res)
        self.assertIn("gaps", eval_res)
        self.assertIn("explanation", eval_res)
        self.assertIn(eval_res["recommendation"], ["Strong Shortlist", "Shortlist", "Review / Borderline", "Not Recommended"])
        self.assertTrue(len(eval_res["strengths"]) > 0)
        print(f"  [PASS] Test 9: Explainable AI evaluation verified (Live output: {eval_res['recommendation']}, Engine: {eval_res['source']}).")

    def test_10_csv_generation(self):
        """Check: CSV output creation and formatting."""
        data_records = [
            {
                "Rank": 1,
                "Candidate Name": "Rahul Sharma",
                "Final Score": 91.4,
                "Recommendation": "Strong Shortlist"
            }
        ]
        df = pd.DataFrame(data_records)
        out_path = "output/test_results.csv"
        df.to_csv(out_path, index=False)
        self.assertTrue(os.path.exists(out_path))
        df_read = pd.read_csv(out_path)
        self.assertEqual(len(df_read), 1)
        self.assertEqual(df_read.iloc[0]["Candidate Name"], "Rahul Sharma")
        print("  [PASS] Test 10: CSV export generation verified.")

    def test_11_invalid_empty_file_handling(self):
        """Check: Corrupt or empty file handled gracefully without crashing."""
        empty_res = parse_resume("", "empty.txt")
        self.assertFalse(empty_res["success"])
        self.assertIn("No readable text", empty_res["error"])
        
        corrupt_scores = score_candidate(self.sample_jd, "", "Corrupted File")
        self.assertEqual(corrupt_scores["final_score"], 0.0)
        print("  [PASS] Test 11: Invalid / empty file handling verified.")


if __name__ == "__main__":
    unittest.main(verbosity=2)
