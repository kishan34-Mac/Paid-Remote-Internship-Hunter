'''
Author:     Sai Vignesh Golla & Kishan Singh
GitHub:     https://github.com/kishan34-Mac/Paid-Remote-Internship-Hunter
'''


###################################################### LINKEDIN SEARCH PREFERENCES ######################################################

# These Sentences are Searched in LinkedIn
# 🎯 3 CORE TECHNICAL TRACKS — TUNED EXCLUSIVELY FOR FULL STACK, MERN, AND BACKEND DEVELOPER ROLES
domain_search_terms = {
    "Full Stack Developer Remote": [
        "Full Stack Developer Intern",
        "Full Stack Engineer Intern",
        "Full Stack Web Developer Intern",
        "Full Stack Intern Remote",
        "Junior Full Stack Developer Intern",
        "Full Stack Developer",
        "Full Stack Intern",
        "Full Stack Software Engineer Intern",
    ],
    "MERN Stack Developer Remote": [
        "MERN Stack Developer Intern",
        "MERN Developer Intern",
        "MERN Stack Intern Remote",
        "React Node MERN Developer Intern",
        "MERN Developer",
        "MERN Stack Engineer Intern",
        "MERN Web Developer Intern",
    ],
    "Backend Developer Remote": [
        "Backend Developer Intern",
        "Node.js Developer Intern",
        "Node.js Backend Developer Intern",
        "Backend Engineer Intern",
        "Express.js Developer Intern",
        "API Backend Developer Intern",
        "Node.js Intern Remote",
        "Backend Intern Remote",
        "Backend Developer",
        "Junior Backend Developer Intern",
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
salary = ""                        # Leave empty — unneeded for stipend-based internships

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

# 🚫 SKIPPED KEYWORDS FILTER — STRICTLY SKIP UNPAID / NO-STIPEND & NON-TARGET DOMAINS
bad_words = [
    # 🚫 Non-Target Roles Exclusion (Tuned for Full Stack, MERN, Backend only)
    "graphic designer",
    "ui/ux designer",
    "product designer",
    "sales intern",
    "sales development",
    "marketing intern",
    "digital marketing",
    "business development intern",
    "bda intern",
    "hr intern",
    "human resources",
    "content writer",
    "copywriter",
    "social media intern",
    "qa manual tester",
    "seo intern",
    "data entry",

    # 🚫 Python Field Exclusion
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
