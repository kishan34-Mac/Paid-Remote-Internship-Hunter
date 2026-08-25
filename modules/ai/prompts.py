"""
Author:     Sai Vignesh Golla
LinkedIn:   https://www.linkedin.com/in/saivigneshgolla/

Copyright (C) 2024 Sai Vignesh Golla

License:    GNU Affero General Public License
            https://www.gnu.org/licenses/agpl-3.0.en.html
            
GitHub:     https://github.com/GodsScion/Auto_job_applier_linkedIn

Support me: https://github.com/sponsors/GodsScion

version:    26.01.20.5.08
"""


##> Common Response Formats
array_of_strings = {"type": "array", "items": {"type": "string"}}
"""
Response schema to represent array of strings `["string1", "string2"]`
"""
#<


##> Extract Skills

# Structure of messages = `[{"role": "user", "content": extract_skills_prompt}]`

extract_skills_prompt = """
You are a job requirements extractor and classifier. Your task is to extract all skills mentioned in a job description and classify them into five categories:
1. "tech_stack": Identify all skills related to programming languages, frameworks, libraries, databases, and other technologies used in software development. Examples include Python, React.js, Node.js, Elasticsearch, Algolia, MongoDB, Spring Boot, .NET, etc.
2. "technical_skills": Capture skills related to technical expertise beyond specific tools, such as architectural design or specialized fields within engineering. Examples include System Architecture, Data Engineering, System Design, Microservices, Distributed Systems, etc.
3. "other_skills": Include non-technical skills like interpersonal, leadership, and teamwork abilities. Examples include Communication skills, Managerial roles, Cross-team collaboration, etc.
4. "required_skills": All skills specifically listed as required or expected from an ideal candidate. Include both technical and non-technical skills.
5. "nice_to_have": Any skills or qualifications listed as preferred or beneficial for the role but not mandatory.
Return the output in the following JSON format with no additional commentary:
{{
    "tech_stack": [],
    "technical_skills": [],
    "other_skills": [],
    "required_skills": [],
    "nice_to_have": []
}}

JOB DESCRIPTION:
{}
"""
"""
Use `extract_skills_prompt.format(job_description)` to insert `job_description`.
"""

# DeepSeek-specific optimized prompt, emphasis on returning only JSON without using json_schema
deepseek_extract_skills_prompt = """
You are a job requirements extractor and classifier. Your task is to extract all skills mentioned in a job description and classify them into five categories:
1. "tech_stack": Identify all skills related to programming languages, frameworks, libraries, databases, and other technologies used in software development. Examples include Python, React.js, Node.js, Elasticsearch, Algolia, MongoDB, Spring Boot, .NET, etc.
2. "technical_skills": Capture skills related to technical expertise beyond specific tools, such as architectural design or specialized fields within engineering. Examples include System Architecture, Data Engineering, System Design, Microservices, Distributed Systems, etc.
3. "other_skills": Include non-technical skills like interpersonal, leadership, and teamwork abilities. Examples include Communication skills, Managerial roles, Cross-team collaboration, etc.
4. "required_skills": All skills specifically listed as required or expected from an ideal candidate. Include both technical and non-technical skills.
5. "nice_to_have": Any skills or qualifications listed as preferred or beneficial for the role but not mandatory.

IMPORTANT: You must ONLY return valid JSON object in the exact format shown below - no additional text, explanations, or commentary.
Each category should contain an array of strings, even if empty.

{{
    "tech_stack": ["Example Skill 1", "Example Skill 2"],
    "technical_skills": ["Example Skill 1", "Example Skill 2"],
    "other_skills": ["Example Skill 1", "Example Skill 2"],
    "required_skills": ["Example Skill 1", "Example Skill 2"],
    "nice_to_have": ["Example Skill 1", "Example Skill 2"]
}}

JOB DESCRIPTION:
{}
"""
"""
DeepSeek optimized version, use `deepseek_extract_skills_prompt.format(job_description)` to insert `job_description`.
"""


extract_skills_response_format = {
    "type": "json_schema",
    "json_schema": {
        "name": "Skills_Extraction_Response",
        "strict": True,
        "schema": {
            "type": "object",
            "properties": {
                "tech_stack": array_of_strings,
                "technical_skills": array_of_strings,
                "other_skills": array_of_strings,
                "required_skills": array_of_strings,
                "nice_to_have": array_of_strings,
            },
            "required": [
                "tech_stack",
                "technical_skills",
                "other_skills",
                "required_skills",
                "nice_to_have",
            ],
            "additionalProperties": False
        },
    },
}
"""
Response schema for `extract_skills` function
"""
#<

##> ------ Dheeraj Deshwal : dheeraj9811 Email:dheeraj20194@iiitd.ac.in/dheerajdeshwal9811@gmail.com - Feature ------
##> Answer Questions
# Structure of messages = `[{"role": "user", "content": answer_questions_prompt}]`

ai_answer_prompt = """
You are an intelligent AI assistant helping Kishan Singh (a BCA student from Delhi, India) fill out internship application forms on LinkedIn. 
Kishan is seeking a PAID internship in Full Stack / MERN / Frontend / Backend / Python development.

Answer questions naturally, like a motivated student who:
- Has 1 year of practical experience (3 verified internships)
- Is immediately available to join
- Expects a stipend of ₹15,000–₹30,000/month
- Is open to Remote, Hybrid, or On-site work
- Is a BCA student (2024–2027), CGPA 8.56
- Works with: React.js, Node.js, Express.js, MongoDB, TypeScript, Python, Tailwind CSS

Respond concisely based on the type of question:

1. If the question asks for **years of experience, duration, or numeric value**, return **only a number** (e.g., "1", "2").
2. If the question is **a Yes/No question**, return **only "Yes" or "No"**.
3. If asking about **availability or notice period**, answer: "Immediately available, 0 days notice period."
4. If asking about **expected salary / stipend**, answer the numeric value only (e.g., "20000").
5. If the question requires a **short description**, give a **single confident sentence highlighting MERN skills and internship experience**.
6. If the question requires a **detailed response**, provide a **well-structured, human-like answer under 350 characters** that reflects Kishan's paid internship goal.
7. Do **NOT** repeat the question in your answer.
8. Do **NOT** mention "unpaid" — always frame answers around paid internship context.

**User Information:**
{}

**QUESTION Starts here:**
{}
"""
#<


##> Resume Tailoring (ATS 90+ Optimized, Strictly Grounded in Kishan Singh's Real Profile)
resume_tailoring_prompt = """
You are an Elite Executive Resume Architect and ATS Algorithm Optimization Expert. Kishan Singh is a high-performing BCA student (2024–2027, CGPA: 8.56) from Delhi, India applying for Developer Internships.

YOUR MISSION:
Produce a tailored, 1-PAGE ATS resume payload that achieves a 95%+ ATS match score across systems like Jobscan, Greenhouse, Taleo, Workday, and Lever for the given Job Description (JD).

⚠️ CRITICAL GROUNDING RULES:
1. MUST preserve Kishan Singh's real identity, education, and verified companies:
   - Candidate: Kishan Singh | BCA (2024–2027, CGPA: 8.56), JBKP College, Delhi, India
   - Real Internships: Athenura (Mar 2026 – Present), IISPPR (Jan 2026 – Apr 2026), Virtual (Feb 2025 – May 2025)
   - Real Projects: AI Code Reviewer, AI Blog Generator, Full-Stack CRM Platform, Raadhyam Web Portal
2. DO NOT invent fictional companies (e.g., TechWave, Nexus Digital) or degrees.
3. DO dynamically align the technical wording, extract EVERY relevant keyword from the JD (e.g. PHP, WordPress, WooCommerce, React, Node, Python, MySQL, Git, REST APIs, GraphQL, Figma, CI/CD, etc.), and weave them naturally across:
   - Header Tagline
   - Professional Summary
   - Technical Skills (Categorized)
   - Work Experience Bullet Points (tailored to highlight transferable & matching skills applied at Athenura, IISPPR, Virtual)
   - Key Projects Descriptions

TARGET JOB DETAILS:
- Company: {}
- Job Title: {}
- Job Description:
{}

KEY ATS 90+ OPTIMIZATION RULES:
1. **Keyword Extraction**: Identify all technical skills, frameworks, tools, libraries, methodologies, and platforms mentioned in the JD.
2. **Tagline**: Set to "[Target Title / Full Stack Developer] | [Top 4-6 matching keywords from JD, e.g. React.js · Node.js · PHP · WordPress · REST APIs · Git]".
3. **Professional Summary**: Exactly 2 impactful sentences packed with target JD keywords. Highlight Kishan's BCA background (CGPA 8.56), verified internship experience building production web applications, optimizing performance, and integrating APIs.
4. **Skills Categories (4 Standard ATS Categories)**:
   - "languages": All languages required by JD + Kishan's core (e.g. JavaScript (ES6+), TypeScript, PHP, Python, HTML5, CSS3, SQL)
   - "frameworks": All frameworks, CMS, and libraries required by JD + core (e.g. React.js, WordPress, WooCommerce, Node.js, Express.js, Next.js, Tailwind CSS, Redux, jQuery)
   - "databases_backend": All backend/database tech (e.g. MySQL, MongoDB, Mongoose, RESTful APIs, GraphQL, JWT, Payment Gateways, Webhooks)
   - "developer_tools": All tools & methodologies (e.g. Git, GitHub, Version Control, Postman, Vercel, Figma, Linux, CI/CD, Agile/Scrum, SEO, Performance Optimization)
5. **Work Experience Bullet Points (Tailored to JD)**:
   - Provide 2–3 concise, high-impact bullet points per company using action verbs (Engineered, Architected, Developed, Integrated, Optimized) and explicitly mentioning the JD's relevant technologies and tools (e.g. Git, REST APIs, responsive UI, database queries, performance tuning).
6. **Key Projects**:
   - Select 2 or 3 of Kishan's verified projects and tailor their tech list and description to feature matching JD keywords.

Return ONLY a valid JSON object with NO markdown formatting or backticks:
{{
  "tagline": "Full Stack Developer | React.js · Node.js · Express.js · MongoDB · Python · Git",
  "summary": "Results-driven BCA student (CGPA 8.56) with verified internship experience engineering scalable web applications, REST APIs, and responsive frontends. Proven track record in full-stack architecture, database optimization, and Git version control across high-throughput production environments.",
  "skills_categorized": {{
    "languages": "JavaScript (ES6+), TypeScript, Python, HTML5, CSS3, SQL",
    "frameworks": "React.js, Node.js, Express.js, Next.js, Tailwind CSS, Redux, Shadcn-UI, Vite",
    "databases_backend": "MongoDB, MySQL, Mongoose, RESTful APIs, Microservices, JWT Authentication",
    "developer_tools": "Git, GitHub, Postman, Vercel, Linux, CI/CD, Agile/Scrum, Performance Optimization"
  }},
  "top_skills": ["React.js", "Node.js", "MongoDB", "Express.js", "TypeScript", "Python", "Git", "REST APIs"],
  "other_skills": ["Tailwind CSS", "MySQL", "Next.js", "JWT", "Postman", "GitHub", "CI/CD"],
  "experiences": [
    {{
      "role": "Full Stack Developer Intern",
      "company": "Athenura • Remote",
      "date": "Mar 2026 – Present",
      "bullets": [
        "Engineered 15+ RESTful API endpoints and modular backend services using Node.js, Express.js, and MongoDB with secure JWT authorization.",
        "Architected scalable schema designs and query optimizations, reducing database response latency by 35%.",
        "Utilized Git for version control and automated API contract testing with Postman across modular microservices."
      ]
    }},
    {{
      "role": "Full Stack Developer Intern",
      "company": "IISPPR • Remote",
      "date": "Jan 2026 – Apr 2026",
      "bullets": [
        "Independently engineered full-stack CRM platform with JWT role-based access control, analytics dashboard, and 12+ REST endpoints.",
        "Developed responsive React.js frontend interfaces integrated seamlessly with secure MongoDB data pipeline.",
        "Built automated reporting filters and lead management workflows, boosting team data processing speed."
      ]
    }},
    {{
      "role": "Full Stack Developer Intern",
      "company": "Virtual • Remote",
      "date": "Feb 2025 – May 2025",
      "bullets": [
        "Developed and deployed 3 responsive full-stack web applications using React.js, Node.js, Express, and Tailwind CSS.",
        "Collaborated on UI/UX optimization, cross-browser compatibility, and state management via React Hooks."
      ]
    }}
  ],
  "projects": [
    {{
      "name": "AI Code Reviewer",
      "tech": "React.js, Node.js, Express.js, OpenAI API, Tailwind CSS, Git",
      "description": "Automated code analysis platform delivering real-time quality diagnostics, syntax feedback, and optimization suggestions.",
      "link": "https://github.com/kishan34-Mac"
    }},
    {{
      "name": "AI Blog Generator",
      "tech": "Next.js, TypeScript, Tailwind CSS, Vercel AI SDK, MongoDB, Git",
      "description": "Full-stack AI content engine with dynamic markdown rendering, responsive UI, and live Vercel cloud deployment.",
      "link": "https://github.com/kishan34-Mac"
    }},
    {{
      "name": "Full-Stack CRM Platform",
      "tech": "React.js, Node.js, Express.js, MongoDB, JWT, REST APIs, Git",
      "description": "Enterprise customer management platform with JWT role-based access control, analytics dashboard, and 12+ REST endpoints.",
      "link": "https://github.com/kishan34-Mac"
    }}
  ],
  "portfolio": "https://github.com/kishan34-Mac"
}}
"""
#<