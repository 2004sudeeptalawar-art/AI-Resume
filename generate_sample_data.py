"""
Sample Data Generator
=====================
Generates 11 realistic sample resumes in PDF, DOCX, and TXT formats
to demonstrate the full capabilities of the AI Resume Screening Agent.
"""

import os
import docx
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors


def ensure_dirs():
    os.makedirs("data/resumes", exist_ok=True)
    os.makedirs("output", exist_ok=True)
    os.makedirs("screenshots", exist_ok=True)


RESUME_DATA = [
    {
        "filename": "01_Rahul_Sharma_Resume.pdf",
        "format": "pdf",
        "name": "Rahul Sharma",
        "title": "Senior Python Full Stack Developer",
        "experience": "5+ years of experience in software development",
        "summary": "Experienced Full Stack Engineer with 5+ years specializing in Python, FastAPI, Django, React, and cloud architectures. Proven track record of scaling high-throughput REST APIs, architecting PostgreSQL databases, and deploying microservices on AWS using Docker.",
        "skills": "Python, FastAPI, Django, React, TypeScript, JavaScript, HTML5, CSS3, Tailwind CSS, PostgreSQL, MySQL, Redis, AWS, Docker, Kubernetes, CI/CD, REST APIs, Microservices, PyTest, Unit Testing, Git, GitHub Actions, Agile, System Design, Data Structures",
        "history": [
            "Senior Software Engineer - CloudScale Technologies (2022 - Present): Architected and deployed microservices backend using Python, FastAPI, and PostgreSQL on AWS ECS with Docker. Engineered responsive frontend portals in React and TypeScript with Tailwind CSS.",
            "Full Stack Developer - InnoWeb Solutions (2019 - 2022): Built Django REST APIs, optimized SQL queries, and integrated Redis caching, reducing page load latency by 40%. Implemented CI/CD pipelines with GitHub Actions."
        ],
        "education": "B.Tech in Computer Science, IIT Bombay (2019)"
    },
    {
        "filename": "02_Priya_Patel_Resume.pdf",
        "format": "pdf",
        "name": "Priya Patel",
        "title": "Full Stack Python & React Engineer",
        "experience": "4+ years of professional software development experience",
        "summary": "Results-driven Software Engineer with 4 years of experience delivering full-stack web applications. Skilled in Python backend frameworks (Django, Flask) and React web interfaces with robust MySQL databases.",
        "skills": "Python, Django, Flask, React, JavaScript, HTML5, CSS3, MySQL, PostgreSQL, Docker, Git, REST APIs, PyTest, Unit Testing, CI/CD, Agile, Scrum",
        "history": [
            "Full Stack Developer - NexaTech Labs (2021 - Present): Developed end-to-end features utilizing Django REST framework and React frontend. Automated unit tests with PyTest achieving 90% code coverage.",
            "Junior Web Developer - Apex Software (2020 - 2021): Built web components using React, HTML5, and CSS3. Designed REST APIs in Flask and managed MySQL database schemas."
        ],
        "education": "B.S. in Information Technology, Pune University (2020)"
    },
    {
        "filename": "03_Arjun_Mehta_Resume.docx",
        "format": "docx",
        "name": "Arjun Mehta",
        "title": "Backend Python Engineer",
        "experience": "4+ years of backend engineering experience",
        "summary": "Backend specialist with 4+ years building high-concurrency microservices, robust REST APIs, and event-driven architectures with Python, FastAPI, and PostgreSQL. Proficient with AWS, Docker, and Redis.",
        "skills": "Python, FastAPI, Flask, PostgreSQL, Redis, AWS, Docker, Microservices, REST APIs, Git, GitHub, Linux, Unit Testing, PyTest, System Design, SQL, Data Structures",
        "history": [
            "Senior Backend Engineer - DataPulse Systems (2022 - Present): Designed REST APIs using FastAPI and PostgreSQL handling 10M+ daily requests. Deployed containerized applications with Docker on AWS.",
            "Python Developer - CoreStack Infotech (2020 - 2022): Maintained Flask microservices and Redis caching infrastructure. Automated database migrations and queries."
        ],
        "education": "B.E. in Computer Engineering, Gujarat University (2020)"
    },
    {
        "filename": "04_Sneha_Rao_Resume.docx",
        "format": "docx",
        "name": "Sneha Rao",
        "title": "Frontend Engineer & Full Stack Enthusiast",
        "experience": "3+ years of web application development",
        "summary": "Creative and detail-oriented Frontend Engineer with 3+ years experience building modern web apps with React, Next.js, TypeScript, and Tailwind CSS. Expanding capabilities in Python and backend services.",
        "skills": "React, Next.js, TypeScript, JavaScript, HTML5, CSS3, Tailwind CSS, Redux, Node.js, Python, REST APIs, Git, GitHub, Figma, Unit Testing",
        "history": [
            "Frontend Developer - PixelCraft Studio (2022 - Present): Built responsive single-page web applications using React, Next.js, and TypeScript. Integrated backend REST APIs.",
            "Web UI Engineer - SoftWave Technologies (2021 - 2022): Developed user interfaces with HTML5, CSS3, and JavaScript."
        ],
        "education": "B.Sc. in Computer Science, Bangalore University (2021)"
    },
    {
        "filename": "05_Vikram_Singh_Resume.txt",
        "format": "txt",
        "name": "Vikram Singh",
        "title": "Cloud DevOps & Python Infrastructure Engineer",
        "experience": "4+ years experience in cloud infrastructure & automation",
        "summary": "DevOps Engineer with 4 years experience specializing in cloud infrastructure, container orchestration, and automated pipelines. Strong scripting background in Python and Bash.",
        "skills": "Python, AWS, Google Cloud, Docker, Kubernetes, CI/CD, Terraform, Linux, Bash, PostgreSQL, Git, GitHub Actions, Microservices, Prometheus",
        "history": [
            "DevOps Engineer - CloudOps Global (2022 - Present): Managed Kubernetes clusters on AWS EKS and created CI/CD automation pipelines using GitHub Actions and Docker.",
            "Systems Engineer - Infrastructure Labs (2020 - 2022): Wrote Python automation scripts for server provisioning and PostgreSQL database backups."
        ],
        "education": "B.Tech in Information Technology, Delhi Technological University (2020)"
    },
    {
        "filename": "06_Ananya_Gupta_Resume.pdf",
        "format": "pdf",
        "name": "Ananya Gupta",
        "title": "Python Data & Machine Learning Engineer",
        "experience": "3+ years of data engineering and ML experience",
        "summary": "Data Engineer and ML practitioner with 3 years experience building predictive pipelines, ETL workflows, and serving ML models via FastAPI and Python.",
        "skills": "Python, Pandas, NumPy, scikit-learn, Machine Learning, NLP, FastAPI, SQL, PostgreSQL, Docker, Git, OpenAI API, PyTest",
        "history": [
            "Machine Learning Engineer - DataSense AI (2022 - Present): Built predictive classification models using scikit-learn and deployed REST inference APIs using FastAPI and Docker.",
            "Data Analyst - Analytics Corp (2021 - 2022): Performed exploratory data analysis using Pandas, NumPy, and PostgreSQL."
        ],
        "education": "B.Tech in Computer Science & Engineering, VIT Vellore (2021)"
    },
    {
        "filename": "07_Karan_Verma_Resume.pdf",
        "format": "pdf",
        "name": "Karan Verma",
        "title": "Junior Python Web Developer",
        "experience": "1.5 years experience in Python web development",
        "summary": "Passionate Junior Developer with 1.5 years experience building web applications using Python, Django, SQLite, and JavaScript. Eager to contribute to a collaborative engineering team.",
        "skills": "Python, Django, HTML5, CSS3, JavaScript, SQLite, Git, GitHub, REST APIs, Agile",
        "history": [
            "Junior Web Developer - StarApps Solutions (2023 - Present): Contributed to backend features using Django and SQLite. Built HTML5 and CSS3 views."
        ],
        "education": "Bachelor of Computer Applications (BCA), Mumbai University (2023)"
    },
    {
        "filename": "08_Divya_Nair_Resume.docx",
        "format": "docx",
        "name": "Divya Nair",
        "title": "Senior Java Backend Engineer",
        "experience": "5+ years enterprise backend experience",
        "summary": "Enterprise Java Developer with 5+ years architecting microservices with Spring Boot, Oracle, and Angular. Extensive enterprise banking domain knowledge.",
        "skills": "Java, Spring Boot, Microservices, Oracle, MySQL, Docker, Angular, REST APIs, Git, Jenkins, CI/CD, Agile, JIRA",
        "history": [
            "Lead Java Engineer - FinTech Core (2021 - Present): Architected Java Spring Boot microservices and Oracle database persistence layers.",
            "Software Developer - Global Banking Solutions (2019 - 2021): Built enterprise REST APIs in Java."
        ],
        "education": "B.Tech in Computer Science, Calicut University (2019)"
    },
    {
        "filename": "09_Rohan_Joshi_Resume.txt",
        "format": "txt",
        "name": "Rohan Joshi",
        "title": "Frontend React Developer",
        "experience": "2 years frontend UI experience",
        "summary": "Frontend developer focusing on React single page applications, modern responsive styling, and web accessibility standards.",
        "skills": "React, JavaScript, HTML5, CSS3, Redux, Tailwind CSS, Git, Figma, Webpack",
        "history": [
            "Frontend Engineer - CreativePixel (2022 - Present): Developed user-facing interactive dashboards using React and Tailwind CSS."
        ],
        "education": "B.Sc. in Computer Science, Pune University (2022)"
    },
    {
        "filename": "10_Neha_Kulkarni_Resume.pdf",
        "format": "pdf",
        "name": "Neha Kulkarni",
        "title": "QA Automation & Test Engineer",
        "experience": "3+ years QA automation experience",
        "summary": "Quality Assurance Automation Engineer with 3+ years experience building test suites in Python with PyTest and Selenium. Ensuring robust continuous testing in CI/CD pipelines.",
        "skills": "Python, PyTest, Selenium, Unit Testing, SQL, MySQL, Git, GitHub Actions, CI/CD, JIRA, Agile",
        "history": [
            "QA Automation Lead - TechVerify Labs (2022 - Present): Designed automated end-to-end testing frameworks in Python using PyTest and Selenium in GitHub Actions CI/CD.",
            "QA Engineer - CloudTest (2021 - 2022): Conducted regression testing and automated API tests."
        ],
        "education": "B.E. in Information Technology, Mumbai University (2021)"
    },
    {
        "filename": "11_Amitabh_Roy_Resume.txt",
        "format": "txt",
        "name": "Amitabh Roy",
        "title": "Digital Marketing & Content Strategist",
        "experience": "4 years marketing experience",
        "summary": "Strategic marketing professional with 4 years experience leading digital marketing campaigns, SEO optimization, and social media growth strategies.",
        "skills": "Digital Marketing, SEO, Social Media Marketing, Copywriting, Google Analytics, Content Strategy, Brand Management",
        "history": [
            "Marketing Manager - BrandBuzz Media (2022 - Present): Directed digital advertising campaigns and SEO strategies increasing site traffic by 120%.",
            "Content Strategist - MediaHub (2020 - 2022): Authored blog articles and managed social channels."
        ],
        "education": "Bachelor of Business Administration (BBA), Kolkata University (2020)"
    }
]


def create_pdf(filepath: str, data: dict):
    doc = SimpleDocTemplate(filepath, pagesize=letter, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontSize=18,
        leading=22,
        textColor=colors.HexColor('#1E293B'),
        spaceAfter=4
    )
    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontSize=11,
        leading=14,
        textColor=colors.HexColor('#2563EB'),
        spaceAfter=12
    )
    heading_style = ParagraphStyle(
        'SectionHeading',
        parent=styles['Heading2'],
        fontSize=13,
        leading=16,
        textColor=colors.HexColor('#0F172A'),
        spaceBefore=10,
        spaceAfter=4
    )
    body_style = ParagraphStyle(
        'DocBody',
        parent=styles['Normal'],
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#334155'),
        spaceAfter=6
    )
    
    elements = []
    elements.append(Paragraph(data["name"], title_style))
    elements.append(Paragraph(f"{data['title']} | {data['experience']}", subtitle_style))
    
    elements.append(Paragraph("Professional Summary", heading_style))
    elements.append(Paragraph(data["summary"], body_style))
    
    elements.append(Paragraph("Technical Skills", heading_style))
    elements.append(Paragraph(data["skills"], body_style))
    
    elements.append(Paragraph("Work Experience", heading_style))
    for item in data["history"]:
        elements.append(Paragraph(f"• {item}", body_style))
        
    elements.append(Paragraph("Education", heading_style))
    elements.append(Paragraph(data["education"], body_style))
    
    doc.build(elements)


def create_docx(filepath: str, data: dict):
    doc = docx.Document()
    
    # Title
    doc.add_heading(data["name"], level=0)
    p_sub = doc.add_paragraph(f"{data['title']} | {data['experience']}")
    p_sub.runs[0].font.italic = True
    
    # Summary
    doc.add_heading("Professional Summary", level=1)
    doc.add_paragraph(data["summary"])
    
    # Skills
    doc.add_heading("Technical Skills", level=1)
    doc.add_paragraph(data["skills"])
    
    # Experience
    doc.add_heading("Work Experience", level=1)
    for item in data["history"]:
        doc.add_paragraph(item, style='List Bullet')
        
    # Education
    doc.add_heading("Education", level=1)
    doc.add_paragraph(data["education"])
    
    doc.save(filepath)


def create_txt(filepath: str, data: dict):
    lines = [
        f"{data['name']}",
        f"{data['title']} | {data['experience']}",
        "=" * 50,
        "",
        "PROFESSIONAL SUMMARY",
        data["summary"],
        "",
        "TECHNICAL SKILLS",
        data["skills"],
        "",
        "WORK EXPERIENCE"
    ]
    for item in data["history"]:
        lines.append(f"- {item}")
    lines.append("")
    lines.append("EDUCATION")
    lines.append(data["education"])
    
    with open(filepath, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def main():
    ensure_dirs()
    print("Generating 11 sample resumes in data/resumes/...")
    
    for item in RESUME_DATA:
        path = os.path.join("data", "resumes", item["filename"])
        fmt = item["format"]
        if fmt == "pdf":
            create_pdf(path, item)
        elif fmt == "docx":
            create_docx(path, item)
        elif fmt == "txt":
            create_txt(path, item)
        print(f"  [+] Created {item['filename']} ({fmt.upper()})")
        
    print("Done! All sample resumes generated.")


if __name__ == "__main__":
    main()
