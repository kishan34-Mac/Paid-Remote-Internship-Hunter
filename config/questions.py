'''
Author:     Sai Vignesh Golla
LinkedIn:   https://www.linkedin.com/in/saivigneshgolla/

Copyright (C) 2024 Sai Vignesh Golla

License:    GNU Affero General Public License
            https://www.gnu.org/licenses/agpl-3.0.en.html
            
GitHub:     https://github.com/GodsScion/Auto_job_applier_linkedIn

Support me: https://github.com/sponsors/GodsScion

version:    26.01.20.5.08
'''


###################################################### APPLICATION INPUTS ######################################################


# >>>>>>>>>>> Easy Apply Questions & Inputs <<<<<<<<<<<

# Give an relative path of your default resume to be uploaded. If file in not found, will continue using your previously uploaded resume in LinkedIn.
default_resume_path = "all resumes/default/resume.pdf"      # (In Development)

# What do you want to answer for questions that ask about years of experience you have, this is different from current_experience? 
years_of_experience = "1"          # A number in quotes Eg: "0","1","2","3","4", etc.

# Do you need visa sponsorship now or in future?
require_visa = "No"               # "Yes" or "No"

# What is the link to your portfolio website, leave it empty as "", if you want to leave this question unanswered
website = "https://github.com/kishan34-Mac"                        # "www.example.bio" or "" and so on....

# Please provide the link to your LinkedIn profile.
linkedIn = "https://www.linkedin.com/in/kishan-singh-a28364215/"       # "https://www.linkedin.com/in/example" or "" and so on...

# What is the status of your citizenship?
us_citizenship = "Other"



## SOME ANNOYING QUESTIONS BY COMPANIES 🫠 ##

# What to enter in your desired salary / stipend question (Paid internship expectation)
desired_salary = 20000          # Expected Monthly Stipend (₹20,000/month). Do NOT use quotes

# What is your current CTC?
current_ctc = 0                 # 0 for student. Do NOT use quotes

# What is your notice period in days?
notice_period = 0               # Immediate availability

# Your LinkedIn headline in quotes
linkedin_headline = "BCA Student | Full Stack Developer | MERN Stack | Backend Developer (Node.js, Express, MongoDB, REST APIs) | Seeking Paid Remote Internship"

# Your summary in quotes
linkedin_summary = """
Dedicated BCA student (2024–2027, CGPA 8.56) actively seeking Paid Internship opportunities in Full Stack Developer, MERN Stack Developer, and Backend Developer roles.
Proven track record with 3 internships delivering 15+ RESTful API endpoints, full-stack CRM systems, and scalable MERN architectures.
Proficient in React.js, Node.js, Express.js, MongoDB, TypeScript, and REST API development.
Available immediately | 100% Remote / Hybrid / On-site | Full-time / Part-time commitment | Expected Stipend: ₹15,000–₹30,000/month.
"""

# Your cover letter in quotes
cover_letter = """
Dear Hiring Manager,

I am Kishan Singh, a BCA student (2024–2027, CGPA 8.56) from Delhi, actively seeking a Paid Internship opportunity as a Full Stack Developer, MERN Stack Developer, or Backend Developer. I bring hands-on production experience across the MERN stack (React.js, Node.js, Express.js, MongoDB), TypeScript, RESTful API design, and scalable backend architecture.

In my recent internships at Athenura and IISPPR, I engineered 15+ RESTful API endpoints for client platforms, designed scalable MongoDB schemas, and independently built a full-stack CRM system with JWT role-based authentication. Additionally, I have developed and deployed AI-integrated web applications (AI Code Reviewer, AI Blog Generator) live on Vercel.

I am immediately available (0 days notice) for a duration of 3–6 months and fully equipped for Remote, Hybrid, or On-site roles. I am excited to bring my technical skills and strong problem-solving mindset to contribute directly to your product goals.

Thank you for your time and consideration. I look forward to discussing how I can add value to your team.

Sincerely,
Kishan Singh
Delhi, India | +91 9696255795 | kiishansingh3@gmail.com
GitHub: https://github.com/kishan34-Mac | LinkedIn: https://www.linkedin.com/in/kishan-singh-a28364215/
"""

# Your user_information_all for AI assistant integration
user_information_all = """
NAME: Kishan Singh
ROLE: Full Stack Developer / MERN Stack Developer / Backend Developer Intern
LOCATION: Delhi, India
PHONE: +91 9696255795
EMAIL: kiishansingh3@gmail.com
GITHUB: https://github.com/kishan34-Mac
LINKEDIN: https://www.linkedin.com/in/kishan-singh-a28364215/
CITIZENSHIP: Indian (Authorized to work, open to remote worldwide)
VISA SPONSORSHIP REQUIRED: No

EDUCATION:
- Bachelor of Computer Applications (BCA), CGPA: 8.56, Duration: 2024 - Present (Expected 2027), JBKP College, Delhi, India
- Class 12th: 66.83% (2024)
- Class 10th: 73.56% (2022)

TECHNICAL SKILLS:
- Programming Languages: JavaScript (ES6+), TypeScript, Python, HTML5, CSS3
- Frontend: React.js, Next.js, Tailwind CSS, Shadcn-UI, React Hooks, React Router, Context API, Bootstrap
- Backend: Node.js, Express.js, RESTful API Design, JWT Authentication, Middleware, CORS, Mongoose, MVC Architecture
- Databases: MongoDB, MySQL, Schema Design, CRUD Operations, PostgreSQL, Supabase
- Cloud, DevOps & Tools: Git, GitHub, Postman, Vercel, npm, Axios, Vite
- AI Integration: OpenAI API, Gemini API, Vercel AI SDK, LLM-based tooling

WORK EXPERIENCE:
1. Full Stack Developer Intern — Athenura (Remote, Mar 2026 – Present)
   - Engineered 15+ RESTful API endpoints for Raadhyam using Node.js, Express.js, Mongoose.
   - Designed scalable schema structures and query optimization reducing response latency by 35%.
2. Full Stack Developer Intern — IISPPR (Remote, Jan 2026 – Apr 2026)
   - Built full-stack CRM system from scratch with JWT role-based authentication and 12 REST endpoints.
   - Developed dynamic React.js frontend interfaces integrated with secure MongoDB data pipeline.
3. Full Stack Developer Intern — Virtual (Remote, Feb 2025 – May 2025)
   - Built 3 responsive web apps with React, Node.js, Express, and Tailwind CSS.

KEY PROJECTS:
1. AI Code Reviewer (React.js, Node.js, Express.js, OpenAI API / Gemini API, Tailwind CSS)
   - Real-time automated code analysis platform providing intelligent code quality diagnostics, syntax error detection, and optimization suggestions.
2. AI Blog Generator (Next.js, TypeScript, Tailwind CSS, Vercel AI SDK, MongoDB)
   - Full-stack AI-driven content generation application with dynamic markdown rendering and live cloud deployment on Vercel.
3. Full-Stack CRM Platform (React.js, Node.js, Express.js, MongoDB, JWT)
   - Comprehensive customer relationship management system featuring lead tracking, role-based auth, analytics dashboards, and REST API integration.
4. Raadhyam Web Portal / API Suite (Node.js, Express.js, MongoDB, Mongoose, REST APIs)
   - Scalable backend architecture supporting multiple client web portals with secure authentication and high-throughput data processing.

AVAILABILITY & PREFERENCES:
- Notice Period: Immediate (0 days)
- Availability: Available IMMEDIATELY for Paid Internship (3–6 months)
- Internship Type: PAID INTERNSHIP ONLY (Target Stipend: ₹15,000–₹30,000/month)
- Desired Stipend: ₹20,000/month
- Comfort with Unpaid: NO, strictly seeking PAID internship roles
- Remote / Hybrid / On-site: 100% available and equipped for Remote / Hybrid / On-site
"""

# Name of your most recent employer
recent_employer = "Athenura"

# Confidence level (1-10)
confidence_level = "9"


# >>>>>>>>>>> RELATED SETTINGS <<<<<<<<<<<

# Should the tool pause before every submit application during easy apply?
pause_before_submit = False        # Set to False for automatic submission

# Should the tool pause if it needs help in answering questions during easy apply?
pause_at_failed_question = False    # Set to False for automated continuous flow

# Do you want to overwrite previous answers?
overwrite_previous_answers = False


############################################################################################################
'''
THANK YOU for using my tool 😊! Wishing you the best in your job hunt 🙌🏻!
'''
############################################################################################################