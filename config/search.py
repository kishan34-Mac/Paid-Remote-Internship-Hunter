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


###################################################### LINKEDIN SEARCH PREFERENCES ######################################################

# These Sentences are Searched in LinkedIn
# 🎯 5 DISTINCT TECHNICAL DOMAINS — OPTIMIZED FOR PAID REMOTE INTERNSHIPS
# Structured to ensure maximum yield of high-quality paid remote internships across technical tracks
domain_search_terms = {
    "Full Stack / MERN Remote": [
        "Full Stack Developer Intern",
        "MERN Stack Developer Intern",
        "Full Stack Intern Remote",
        "Web Developer Intern Remote",
        "Full Stack Engineer Intern",
        "MERN Stack Intern",
        "Web Development Intern",
    ],
    "Frontend Remote": [
        "Frontend Developer Intern",
        "React Developer Intern",
        "React.js Intern",
        "Next.js Developer Intern",
        "Frontend Engineer Intern Remote",
        "UI Developer Intern",
        "React Intern Remote",
    ],
    "Backend Remote": [
        "Backend Developer Intern",
        "Node.js Developer Intern",
        "Node.js Intern Remote",
        "Backend Engineer Intern",
        "Express.js Intern",
        "API Developer Intern",
        "Backend Intern Remote",
    ],
    "JavaScript & TypeScript Remote": [
        "JavaScript Developer Intern",
        "TypeScript Developer Intern",
        "JavaScript Intern Remote",
        "TypeScript Intern Remote",
        "Node.js TypeScript Intern",
        "Frontend TypeScript Intern",
    ],
    "Software Engineering Remote": [
        "Software Engineer Intern",
        "Software Developer Intern",
        "Junior Web Developer Intern",
        "Software Intern Remote",
        "Junior Software Developer Intern",
    ],
}

# Flattened list of all search terms for standard access
search_terms = [term for terms in domain_search_terms.values() for term in terms]

# Search location — India (with Remote workplace filter active)
search_location = "India"

# Switch to next search term after N applications
switch_number = 10

# Randomize search order for variety
randomize_search_order = True      # True — cycles through all domain terms evenly


# >>>>>>>>>>> Job Search Filters <<<<<<<<<<<
''' 
You could set your preferences or leave them as empty to not select options except for 'True or False' options.
'''

sort_by = "Most recent"            # "Most recent" — fresh listings get seen first by recruiters
date_posted = "Past week"          # "Past week" — fresh posts ensure high visibility and 3x faster recruiter responses
salary = ""                        # Leave empty — unneeded for unpaid internships

easy_apply_only = True             # Only Easy Apply — maximum application velocity

# 🎯 INTERNSHIP ONLY — core filter
experience_level = ["Internship", "Entry level"]

# 🎯 Internship job types
job_type = ["Internship", "Part-time", "Contract", "Full-time"]

# 🏠 100% REMOTE WORKPLACE ONLY
on_site = ["Remote"]

companies = []                     # Apply to all companies
location = ["India"]               # India remote
industry = []
job_function = []
job_titles = []
benefits = []
commitments = []

under_10_applicants = False        # Will apply to all listings
in_your_network = False
fair_chance_employer = False


## >>>>>>>>>>> RELATED SETTING <<<<<<<<<<<

pause_after_filters = False         # True or False, Note: True or False are case-sensitive

##




## >>>>>>>>>>> SKIP IRRELEVANT JOBS <<<<<<<<<<<
 
# Avoid applying to these companies, and companies with these bad words in their 'About Company' section...
about_company_bad_words = ["Crossover"]       # (dynamic multiple search) or leave empty as []. Ex: ["Staffing", "Recruiting", "Name of Company you don't want to apply to"]

# Skip checking for `about_company_bad_words` for these companies if they have these good words in their 'About Company' section...
about_company_good_words = []      # (dynamic multiple search) or leave empty as [].

# 🚫 SKIPPED KEYWORDS FILTER — STRICTLY SKIP UNPAID / NO-STIPEND & PYTHON FIELD JOBS
# All unpaid internships and Python field roles are strictly skipped.
bad_words = [
    # 🚫 Python Field Exclusion (Per User Request: Don't apply in Python field)
    "python developer",
    "python intern",
    "python internship",
    "python software engineer",
    "django developer",
    "django intern",
    "flask developer",
    "flask intern",
    "fastapi developer",
    "python backend developer",
    "ai/ml python",

    # 🚫 Unpaid / Zero Stipend / Volunteer terms (STRICT FILTER)
    "unpaid",
    "un-paid",
    "without stipend",
    "no stipend",
    "zero stipend",
    "0 stipend",
    "non-paid",
    "volunteer",
    "unremunerated",
    "unpaid internship",
    "free internship",
    "stipend: none",
    "stipend: unpaid",
    "stipend: 0",
    "stipend: nil",
    "no compensation",
    "without pay",
    "unpaid basis",
    
    # US-specific clearance / citizenship dealbreakers
    "US Citizen only",
    "USA Citizen only",
    "Security Clearance Required",
    "Active Top Secret",
    "Polygraph Required",
    "No C2C",
    "No Corp2Corp",
    "5+ years of experience required",
    "8+ years of experience required",
    "10+ years of experience",
]                     # (dynamic multiple search) or leave empty as []. Case Insensitive.

# Do you have an active Security Clearance? (True for Yes and False for No)
security_clearance = False         # True or False, Note: True or False are case-sensitive

# Do you have a Masters degree? (True for Yes and False for No).
did_masters = False                 # True or False, Note: True or False are case-sensitive

# Avoid applying to jobs if their required experience is above your current_experience. (Set value as -1 if you want to apply to all ignoring their required experience...)
current_experience = 2             # Integers > -2 (Ex: -1, 0, 1, 2, 3, 4...)
##






############################################################################################################
'''
THANK YOU for using my tool 😊! Wishing you the best in your job hunt 🙌🏻!
'''
############################################################################################################
