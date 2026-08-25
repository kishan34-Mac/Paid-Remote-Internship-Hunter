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


# Imports
import os
import csv
import re
import time
import pyautogui

# Set CSV field size limit to prevent field size errors
csv.field_size_limit(1000000)  # Set to 1MB instead of default 131KB

from random import choice, shuffle, randint
from datetime import datetime, timedelta

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support.select import Select
from selenium.webdriver.remote.webelement import WebElement
from selenium.common.exceptions import NoSuchElementException, ElementClickInterceptedException, NoSuchWindowException, ElementNotInteractableException, WebDriverException

from config.personals import *
from config.questions import *
from config.search import *
from config.secrets import use_AI, username, password, ai_provider
from config.settings import *

from modules.open_chrome import *
from modules.helpers import *
from modules.clickers_and_finders import *
from modules.validator import validate_config
from modules.lifecycle import lifecycle_manager

if use_AI:
    from modules.ai.openaiConnections import ai_create_openai_client, ai_extract_skills, ai_answer_question, ai_close_openai_client
    from modules.ai.deepseekConnections import deepseek_create_client, deepseek_extract_skills, deepseek_answer_question
    from modules.ai.geminiConnections import gemini_create_client, gemini_extract_skills, gemini_answer_question

from modules.resumes.generator import generate_tailored_resume

from typing import Literal


pyautogui.FAILSAFE = False

def terminal_alert(text: str, title: str = "", button: str = "OK") -> str:
    print_lg(f"{title}: {text}" if title else text)
    return button

def terminal_confirm(text: str, title: str = "", buttons: list[str] | tuple[str, ...] = ("OK", "Cancel")) -> str:
    print_lg(f"{title}: {text}" if title else text)
    if "You submitted the application" in str(text):
        return "No"
    return buttons[-1] if buttons else "OK"

pyautogui.alert = terminal_alert
pyautogui.confirm = terminal_confirm
# if use_resume_generator:    from resume_generator import is_logged_in_GPT, login_GPT, open_resume_chat, create_custom_resume


#< Global Variables and logics

if run_in_background == True:
    pause_at_failed_question = False
    pause_before_submit = False
    run_non_stop = False

first_name = first_name.strip()
middle_name = middle_name.strip()
last_name = last_name.strip()
full_name = first_name + " " + middle_name + " " + last_name if middle_name else first_name + " " + last_name

useNewResume = True
randomly_answered_questions = set()

tabs_count = 1
easy_applied_count = 0
external_jobs_count = 0
failed_count = 0
skip_count = 0
internships_applied_count = 0
jobs_applied_count = 0
remote_applied_count = 0
hybrid_applied_count = 0
onsite_applied_count = 0
dailyEasyApplyLimitReached = False

re_experience = re.compile(r'[(]?\s*(\d+)\s*[)]?\s*[-to]*\s*\d*[+]*\s*year[s]?', re.IGNORECASE)

desired_salary_lakhs = str(round(desired_salary / 100000, 2))
desired_salary_monthly = str(round(desired_salary/12, 2))
desired_salary = str(desired_salary)

current_ctc_lakhs = str(round(current_ctc / 100000, 2))
current_ctc_monthly = str(round(current_ctc/12, 2))
current_ctc = str(current_ctc)

notice_period_months = str(notice_period//30)
notice_period_weeks = str(notice_period//7)
notice_period = str(notice_period)

aiClient = None
##> ------ Dheeraj Deshwal : dheeraj9811 Email:dheeraj20194@iiitd.ac.in/dheerajdeshwal9811@gmail.com - Feature ------
about_company_for_ai = None # TODO extract about company for AI
##<

#>


#< Login Functions
def is_logged_in_LN() -> bool:
    '''
    Function to check if user is logged-in in LinkedIn
    * Returns: `True` if user is logged-in or `False` if not
    '''
    current_url = driver.current_url.lower()
    if "linkedin.com/feed" in current_url or "linkedin.com/jobs" in current_url: return True
    if any(path in current_url for path in ["/login", "/signup", "/checkpoint", "/uas/login"]): return False
    if try_linkText(driver, "Sign in"): return False
    if try_xp(driver, '//button[@type="submit" and contains(translate(., "ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz"), "sign in")]'):  return False
    if try_linkText(driver, "Join now"): return False
    return False


def login_LN() -> None:
    '''
    Function to login for LinkedIn
    * Tries to login using given `username` and `password` from `secrets.py`
    * If failed, tries to login using saved LinkedIn profile button if available
    * If both failed, asks user to login manually
    '''
    # Find the username and password fields and fill them with user credentials
    driver.get("https://www.linkedin.com/login")
    if username == "username@example.com" and password == "example_password":
        pyautogui.alert("User did not configure username and password in secrets.py, hence can't login automatically! Please login manually!", "Login Manually","Okay")
        print_lg("User did not configure username and password in secrets.py, hence can't login automatically! Please login manually!")
        manual_login_retry(is_logged_in_LN, 2)
        return
    try:
        login_wait = WebDriverWait(driver, 25)
        try:
            username_field = login_wait.until(lambda d: d.execute_script("return [...document.querySelectorAll('input[type=\"email\"], input[type=\"text\"]')].find(i => { const r = i.getBoundingClientRect(); return r.width > 0 && r.height > 0; })"))
            username_field.click()
            username_field.send_keys(Keys.COMMAND + "a")
            username_field.send_keys(username)
        except Exception as e:
            print_lg("Couldn't find username field.")
            print_lg(f"LinkedIn login page state: URL={driver.current_url}, TITLE={driver.title}")
            try:
                print_lg("Login page text preview:", driver.find_element(By.TAG_NAME, "body").text[:500])
                print_lg("Login inputs:", driver.execute_script("return [...document.querySelectorAll('input')].map((i, n) => [n, i.id, i.name, i.type, i.autocomplete, i.offsetParent !== null, i.getBoundingClientRect().width, i.getBoundingClientRect().height])"), pretty=True)
            except Exception:
                pass
            print_lg(type(e).__name__, e)
        try:
            password_field = login_wait.until(lambda d: d.execute_script("return [...document.querySelectorAll('input[type=\"password\"], input[autocomplete*=\"current-password\"]')].find(i => { const r = i.getBoundingClientRect(); return r.width > 0 && r.height > 0; })"))
            password_field.click()
            password_field.send_keys(Keys.COMMAND + "a")
            password_field.send_keys(password)
        except Exception as e:
            print_lg("Couldn't find password field.")
            print_lg(type(e).__name__, e)
        # Find the login submit button and click it
        submit_button = login_wait.until(lambda d: d.execute_script("return [...document.querySelectorAll('button')].find(b => { const r = b.getBoundingClientRect(); return r.width > 0 && r.height > 0 && b.innerText.trim().toLowerCase() === 'sign in'; })"))
        submit_button.click()
    except Exception as e1:
        try:
            profile_button = find_by_class(driver, "profile__details")
            profile_button.click()
        except Exception as e2:
            print_lg(type(e1).__name__, e1)
            print_lg(type(e2).__name__, e2)
            print_lg("Couldn't Login!")

    for _ in range(6):
        if is_logged_in_LN():
            return print_lg("Login successful!")
        sleep(5)
    print_lg("Login failed or LinkedIn requires verification. Please complete the login/checkpoint in the opened Chrome window.")
    manual_login_retry(is_logged_in_LN, 12)
    if not is_logged_in_LN():
        raise RuntimeError("LinkedIn login was not completed; stopping before applying.")
#>



def get_applied_job_ids() -> set[str]:
    '''
    Function to get a `set` of applied job's Job IDs
    * Returns a set of Job IDs from existing applied jobs history csv file
    '''
    job_ids: set[str] = set()
    try:
        with open(file_name, 'r', encoding='utf-8') as file:
            reader = csv.reader(file)
            for row in reader:
                job_ids.add(row[0])
    except FileNotFoundError:
        print_lg(f"The CSV file '{file_name}' does not exist.")
    return job_ids



def set_search_location() -> None:
    '''
    Function to set search location
    '''
    if search_location.strip():
        try:
            print_lg(f'Setting search location as: "{search_location.strip()}"')
            search_location_ele = try_xp(driver, ".//input[@aria-label='City, state, or zip code'and not(@disabled)]", False) #  and not(@aria-hidden='true')]")
            text_input(actions, search_location_ele, search_location, "Search Location")
        except ElementNotInteractableException:
            try_xp(driver, ".//label[@class='jobs-search-box__input-icon jobs-search-box__keywords-label']")
            actions.send_keys(Keys.TAB, Keys.TAB).perform()
            actions.key_down(Keys.CONTROL).send_keys("a").key_up(Keys.CONTROL).perform()
            actions.send_keys(search_location.strip()).perform()
            sleep(2)
            actions.send_keys(Keys.ENTER).perform()
            try_xp(driver, ".//button[@aria-label='Cancel']")
        except Exception as e:
            try_xp(driver, ".//button[@aria-label='Cancel']")
            print_lg("Failed to update search location, continuing with default location!", e)


def select_workplace_filter(driver: WebDriver, workplace_type: str) -> None:
    '''
    Selects the workplace filter (Hybrid, On-site, Remote) in LinkedIn's filter modal
    if it is not already selected.
    '''
    if not workplace_type:
        return
    try:
        span = driver.find_element(By.XPATH, f'.//span[normalize-space(.)="{workplace_type}"]')
        try:
            container = span.find_element(By.XPATH, './ancestor::label | ./ancestor::div[contains(@class,"checkbox")] | ./ancestor::li')
            checkbox = container.find_element(By.XPATH, './/input[@type="checkbox"]')
            if not checkbox.is_selected():
                scroll_to_view(driver, span)
                span.click()
                buffer(click_gap)
            else:
                print_lg(f"Workplace filter '{workplace_type}' is already selected.")
        except Exception:
            scroll_to_view(driver, span)
            span.click()
            buffer(click_gap)
    except Exception as e:
        print_lg(f"Could not locate workplace filter '{workplace_type}': {e}")


def apply_filters(active_workplace: str = None) -> None:
    '''
    Function to apply job search filters.
    If `active_workplace` is provided ("Hybrid", "On-site", "Remote"), it explicitly enforces that workplace type.
    '''
    set_search_location()

    try:
        recommended_wait = 1 if click_gap < 1 else 0

        wait.until(EC.presence_of_element_located((By.XPATH, '//button[normalize-space()="All filters"]'))).click()
        buffer(recommended_wait)

        wait_span_click(driver, sort_by)
        wait_span_click(driver, date_posted)
        buffer(recommended_wait)

        multi_sel_noWait(driver, experience_level) 
        multi_sel_noWait(driver, companies, actions)
        if experience_level or companies: buffer(recommended_wait)

        multi_sel_noWait(driver, job_type)
        if active_workplace:
            select_workplace_filter(driver, active_workplace)
        else:
            multi_sel_noWait(driver, on_site)
        if job_type or on_site or active_workplace: buffer(recommended_wait)

        if easy_apply_only: boolean_button_click(driver, actions, "Easy Apply")
        
        multi_sel_noWait(driver, location)
        multi_sel_noWait(driver, industry)
        if location or industry: buffer(recommended_wait)

        multi_sel_noWait(driver, job_function)
        multi_sel_noWait(driver, job_titles)
        if job_function or job_titles: buffer(recommended_wait)

        if under_10_applicants: boolean_button_click(driver, actions, "Under 10 applicants")
        if in_your_network: boolean_button_click(driver, actions, "In your network")
        if fair_chance_employer: boolean_button_click(driver, actions, "Fair Chance Employer")

        wait_span_click(driver, salary)
        buffer(recommended_wait)
        
        multi_sel_noWait(driver, benefits)
        multi_sel_noWait(driver, commitments)
        if benefits or commitments: buffer(recommended_wait)

        try:
            show_results_button = driver.find_element(By.XPATH, '//button[contains(translate(@aria-label, "ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz"), "apply current filters to show") or contains(translate(@aria-label, "ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz"), "show") or contains(normalize-space(), "Show results") or contains(normalize-space(), "Apply")]')
            show_results_button.click()
        except Exception:
            try:
                driver.find_element(By.XPATH, '//button[contains(@class, "artdeco-button--primary") and (contains(., "Show") or contains(., "Apply") or contains(., "results"))]').click()
            except Exception:
                pass

        global pause_after_filters
        if pause_after_filters and "Turn off Pause after search" == pyautogui.confirm("These are your configured search results and filter. It is safe to change them while this dialog is open, any changes later could result in errors and skipping this search run.", "Please check your results", ["Turn off Pause after search", "Look's good, Continue"]):
            pause_after_filters = False

    except Exception as e:
        print_lg("Setting the preferences failed, continuing with current search results:", e)
        # print_lg(e)



def get_page_info() -> tuple[WebElement | None, int | None]:
    '''
    Function to get pagination element and current page number
    '''
    try:
        pagination_element = try_find_by_classes(driver, ["jobs-search-pagination__pages", "artdeco-pagination", "artdeco-pagination__pages"])
        scroll_to_view(driver, pagination_element)
        current_page = int(pagination_element.find_element(By.XPATH, "//button[contains(@class, 'active')]").text)
    except Exception as e:
        print_lg("Failed to find Pagination element, hence couldn't scroll till end!")
        pagination_element = None
        current_page = None
        print_lg(e)
    return pagination_element, current_page



def get_job_main_details(job: WebElement, blacklisted_companies: set, rejected_jobs: set) -> tuple[str, str, str, str, str, bool]:
    '''
    # Function to get job main details.
    Returns a tuple of (job_id, title, company, work_location, work_style, skip)
    * job_id: Job ID
    * title: Job title
    * company: Company name
    * work_location: Work location of this job
    * work_style: Work style of this job (Remote, On-site, Hybrid)
    * skip: A boolean flag to skip this job
    '''
    skip = False
    job_details_button = job.find_element(By.TAG_NAME, 'a')  # job.find_element(By.CLASS_NAME, "job-card-list__title")  # Problem in India
    scroll_to_view(driver, job_details_button, True)
    job_id = job.get_dom_attribute('data-occludable-job-id')
    title = job_details_button.text
    title = title[:title.find("\n")]
    title_lower = title.lower()

    # 🚫 Python Field Exclusion (Per User Request)
    python_blocklist = ["python", "django", "flask", "fastapi", "pyspark", "pytorch"]
    if any(pb in title_lower for pb in python_blocklist):
        print_lg(f'Skipping "{title}" because it is in Python field (Python roles excluded). Job ID: {job_id}!')
        skip = True

    allowed_keywords = ["intern", "trainee", "apprentice", "developer", "engineer", "software", "programmer", "analyst", "full stack", "backend", "frontend", "web", "javascript", "typescript", "react", "node", "cloud", "devops", "java", "data", "ai", "ml", "system", "tech"]
    if not skip and not any(kw in title_lower for kw in allowed_keywords):
        print_lg(f'Skipping "{title}" because it does not match target job keywords.')
        skip = True
    # company = job.find_element(By.CLASS_NAME, "job-card-container__primary-description").text
    # work_location = job.find_element(By.CLASS_NAME, "job-card-container__metadata-item").text
    other_details = job.find_element(By.CLASS_NAME, 'artdeco-entity-lockup__subtitle').text
    index = other_details.find(' · ')
    company = other_details[:index]
    work_location = other_details[index+3:]
    work_style = work_location[work_location.rfind('(')+1:work_location.rfind(')')]
    work_location = work_location[:work_location.rfind('(')].strip()
    
    # Skip if previously rejected due to blacklist or already applied
    if company in blacklisted_companies:
        print_lg(f'Skipping "{title} | {company}" job (Blacklisted Company). Job ID: {job_id}!')
        skip = True
    elif job_id in rejected_jobs: 
        print_lg(f'Skipping previously rejected "{title} | {company}" job. Job ID: {job_id}!')
        skip = True
    try:
        if job.find_element(By.CLASS_NAME, "job-card-container__footer-job-state").text == "Applied":
            skip = True
            print_lg(f'Already applied to "{title} | {company}" job. Job ID: {job_id}!')
    except: pass
    try: 
        if not skip: job_details_button.click()
    except Exception as e:
        print_lg(f'Failed to click "{title} | {company}" job on details button, trying JS click. Job ID: {job_id}!') 
        discard_job()
        try:
            driver.execute_script("arguments[0].click();", job_details_button)
        except Exception as e2:
            print_lg(f'JS Click also failed for "{title} | {company}". Skipping job. Job ID: {job_id}!')
            skip = True
    buffer(click_gap)
    return (job_id,title,company,work_location,work_style,skip)


# Function to check for Blacklisted words in About Company
def check_blacklist(rejected_jobs: set, job_id: str, company: str, blacklisted_companies: set) -> tuple[set, set, WebElement] | ValueError:
    jobs_top_card = try_find_by_classes(driver, ["job-details-jobs-unified-top-card__primary-description-container","job-details-jobs-unified-top-card__primary-description","jobs-unified-top-card__primary-description","jobs-details__main-content"])
    about_company_org = find_by_class(driver, "jobs-company__box")
    scroll_to_view(driver, about_company_org)
    about_company_org = about_company_org.text
    about_company = about_company_org.lower()
    skip_checking = False
    for word in about_company_good_words:
        if word.lower() in about_company:
            print_lg(f'Found the word "{word}". So, skipped checking for blacklist words.')
            skip_checking = True
            break
    if not skip_checking:
        for word in about_company_bad_words: 
            if word.lower() in about_company: 
                rejected_jobs.add(job_id)
                blacklisted_companies.add(company)
                raise ValueError(f'\n"{about_company_org}"\n\nContains "{word}".')
    buffer(click_gap)
    scroll_to_view(driver, jobs_top_card)
    return rejected_jobs, blacklisted_companies, jobs_top_card



# Function to extract years of experience required from About Job
def extract_years_of_experience(text: str) -> int:
    # Extract all patterns like '10+ years', '5 years', '3-5 years', etc.
    matches = re.findall(re_experience, text)
    if len(matches) == 0: 
        print_lg(f'\n{text}\n\nCouldn\'t find experience requirement in About the Job!')
        return 0
    return max([int(match) for match in matches if int(match) <= 12])



def get_job_description(
) -> tuple[
    str | Literal['Unknown'],
    int | Literal['Unknown'],
    bool,
    str | None,
    str | None
    ]:
    '''
    # Job Description
    Function to extract job description from About the Job.
    ### Returns:
    - `jobDescription: str | 'Unknown'`
    - `experience_required: int | 'Unknown'`
    - `skip: bool`
    - `skipReason: str | None`
    - `skipMessage: str | None`
    '''
    try:
        ##> ------ Dheeraj Deshwal : dheeraj9811 Email:dheeraj20194@iiitd.ac.in/dheerajdeshwal9811@gmail.com - Feature ------
        jobDescription = "Unknown"
        ##<
        experience_required = "Unknown"
        found_masters = 0
        jobDescription = find_by_class(driver, "jobs-box__html-content").text
        jobDescriptionLow = jobDescription.lower()
        skip = False
        skipReason = None
        skipMessage = None
        for word in bad_words:
            if word.lower() in jobDescriptionLow:
                skipMessage = f'\n{jobDescription}\n\nContains bad word "{word}". Skipping this job!\n'
                skipReason = "Found a Bad Word in About Job"
                skip = True
                break
        if not skip:
            # 🚫 STRICT PAID INTERNSHIP ENFORCEMENT — Reject any unpaid or 0-stipend internships
            unpaid_terms = [
                "unpaid", "un-paid", "without stipend", "no stipend", "zero stipend",
                "0 stipend", "non-paid", "volunteer", "unremunerated", "unpaid internship",
                "free internship", "stipend: none", "stipend: unpaid", "stipend: 0",
                "stipend: nil", "no compensation", "without pay", "unpaid basis"
            ]
            for term in unpaid_terms:
                if term in jobDescriptionLow:
                    skipMessage = f'\n{jobDescription}\n\n⚠️ Detected Unpaid/No-Stipend term "{term}". Skipping unpaid internship (Paid Only Filter)!\n'
                    skipReason = f"Unpaid Internship Detected ('{term}')"
                    skip = True
                    break

        if not skip and security_clearance == False and ('polygraph' in jobDescriptionLow or 'clearance' in jobDescriptionLow or 'secret' in jobDescriptionLow):
            skipMessage = f'\n{jobDescription}\n\nFound "Clearance" or "Polygraph". Skipping this job!\n'
            skipReason = "Asking for Security clearance"
            skip = True
        if not skip:
            if did_masters and 'master' in jobDescriptionLow:
                print_lg(f'Found the word "master" in \n{jobDescription}')
                found_masters = 2
            experience_required = extract_years_of_experience(jobDescription)
            if current_experience > -1 and experience_required > current_experience + found_masters:
                skipMessage = f'\n{jobDescription}\n\nExperience required {experience_required} > Current Experience {current_experience + found_masters}. Skipping this job!\n'
                skipReason = "Required experience is high"
                skip = True
    except Exception as e:
        if jobDescription == "Unknown":    print_lg("Unable to extract job description!")
        else:
            experience_required = "Error in extraction"
            print_lg("Unable to extract years of experience required!")
            # print_lg(e)
    finally:
        return jobDescription, experience_required, skip, skipReason, skipMessage
        


# Function to upload resume
def upload_resume(modal: WebElement, resume: str) -> tuple[bool, str]:
    try:
        abs_path = os.path.abspath(resume)
        base_name = os.path.basename(resume)
        modal.find_element(By.NAME, "file").send_keys(abs_path)
        lifecycle_manager.update_step(f"📄 Uploaded Tailored Resume: {base_name}")
        return True, base_name
    except Exception as e:
        print_lg("Resume upload failed, continuing with previous resume in LinkedIn", e)
        return False, "Previous resume"

# Function to answer common questions for Easy Apply
def answer_common_questions(label: str, answer: str) -> str:
    lbl = label.lower()
    if 'sponsorship' in lbl or 'visa' in lbl: answer = require_visa
    elif any(auth in lbl for auth in ['authorized', 'eligibility', 'eligible to work', 'work authorization']): answer = 'Yes'
    elif any(avail in lbl for avail in ['available', 'availability', 'immediately', 'start immediately', 'start date', 'immediate joiner', 'can you start', 'earliest start']): answer = 'Yes'
    # Strictly reject unpaid willingness
    elif any(unp in lbl for unp in ['agree to unpaid', 'accept unpaid', 'comfortable with unpaid', 'willing to work unpaid', 'without stipend']): answer = 'No'
    # Numeric salary / stipend questions
    elif any(sal in lbl for sal in ['expected salary', 'expected stipend', 'desired salary', 'desired stipend', 'current ctc', 'expected ctc', 'compensation expectation', 'monthly stipend']): answer = str(desired_salary if desired_salary else 20000)
    elif any(paid_q in lbl for paid_q in ['is this paid', 'seeking paid', 'paid internship']): answer = 'Yes'
    elif any(dur in lbl for dur in ['duration', '3 months', '6 months', 'months internship', 'period of internship', '2 months', 'commitment']): answer = 'Yes'
    elif any(status_word in lbl for status_word in ['student', 'pursuing', 'undergraduate', 'bca', 'enrolled', 'college', 'final year', 'current student']): answer = 'Yes'
    elif any(reloc in lbl for reloc in ['relocate', 'relocation', 'remote', 'hybrid', 'wfh', 'travel', 'onsite', 'commute', 'office', 'in-person', 'work from home', 'telecommute', 'virtual']): answer = 'Yes'
    elif any(bg in lbl for bg in ['background check', 'drug test', 'screening', 'agreement', 'terms', 'evaluation', 'assessment', 'nirf', 'ranking', 'acknowledgement', 'agree to terms']): answer = 'Yes'
    elif any(exp_word in lbl for exp_word in ['comfortable', 'willing', 'full-time', 'full time', 'part time', 'internship', 'weekend', 'flexible hours']): answer = 'Yes'
    elif any(deg_kw in lbl for deg_kw in ['degree', 'bachelor', 'btech', 'be', 'bca', 'mca', 'graduate']): answer = 'Yes'
    return answer


# Function to answer the questions for Easy Apply
def answer_questions(modal: WebElement, questions_list: set, work_location: str, job_description: str | None = None ) -> set:
    # Get all questions from the page
     
    all_questions = modal.find_elements(By.XPATH, ".//div[@data-test-form-element]")
    # all_questions = modal.find_elements(By.CLASS_NAME, "jobs-easy-apply-form-element")
    # all_list_questions = modal.find_elements(By.XPATH, ".//div[@data-test-text-entity-list-form-component]")
    # all_single_line_questions = modal.find_elements(By.XPATH, ".//div[@data-test-single-line-text-form-component]")
    # all_questions = all_questions + all_list_questions + all_single_line_questions

    for Question in all_questions:
        # Check if it's a select Question
        select = try_xp(Question, ".//select", False)
        if select:
            label_org = "Unknown"
            try:
                label_ele = Question.find_element(By.TAG_NAME, "label")
                label_org = label_ele.text.strip()
            except Exception:
                try:
                    label_org = Question.text.split("\n")[0].strip()
                except Exception:
                    label_org = "Unknown"
            answer = 'Yes'
            label = label_org.lower()
            select_obj = Select(select)
            selected_option = select_obj.first_selected_option.text
            optionsText = []
            options = '"List of phone country codes"'
            if label != "phone country code":
                optionsText = [option.text for option in select_obj.options]
                options = "".join([f' "{option}",' for option in optionsText])
            prev_answer = selected_option
            if overwrite_previous_answers or selected_option == "Select an option" or answer == "Select an option":
                ##> ------ WINDY_WINDWARD Email:karthik.sarode23@gmail.com - Added fuzzy logic to answer location based questions ------
                if 'email' in label or 'phone' in label: 
                    answer = prev_answer
                elif 'gender' in label or 'sex' in label: 
                    answer = gender
                elif 'disability' in label: 
                    answer = disability_status
                elif 'proficiency' in label or 'level' in label: 
                    answer = 'Professional'
                # Add location handling
                elif any(loc_word in label for loc_word in ['location', 'city', 'state', 'country']):
                    if 'country' in label:
                        answer = country 
                    elif 'state' in label:
                        answer = state
                    elif 'city' in label:
                        answer = current_city if current_city else work_location
                    else:
                        answer = work_location
                elif any(deg_word in label for deg_word in ['degree', 'education', 'highest level']):
                    answer = 'Bachelor\'s Degree'
                else: 
                    answer = answer_common_questions(label,answer)
                try: 
                    select_obj.select_by_visible_text(answer)
                except NoSuchElementException as e:
                    # Define similar phrases for common answers
                    possible_answer_phrases = []
                    if answer == 'Decline':
                        possible_answer_phrases = ["Decline", "not wish", "don't wish", "Prefer not", "not want"]
                    elif 'yes' in answer.lower():
                        possible_answer_phrases = ["Yes", "Agree", "I do", "I have", "Available", "Immediate"]
                    elif 'no' in answer.lower():
                        possible_answer_phrases = ["No", "Disagree", "I don't", "I do not"]
                    elif 'bachelor' in answer.lower():
                        possible_answer_phrases = ["Bachelor", "Undergraduate", "BCA", "Degree", "Associate"]
                    else:
                        possible_answer_phrases = [answer, answer.lower(), answer.upper()]
                        possible_answer_phrases.append(''.join(c for c in answer if c.isalnum()))
                    
                    foundOption = False
                    for phrase in possible_answer_phrases:
                        for option in optionsText:
                            if phrase.lower() in option.lower() or option.lower() in phrase.lower():
                                try:
                                    select_obj.select_by_visible_text(option)
                                    answer = option
                                    foundOption = True
                                    break
                                except Exception:
                                    pass
                        if foundOption: break
                    if not foundOption:
                        print_lg(f'Failed to find an option with text "{answer}" for question labelled "{label_org}", selecting first valid option!')
                        idx_to_select = 1 if len(select_obj.options) > 1 else 0
                        select_obj.select_by_index(idx_to_select)
                        answer = select_obj.first_selected_option.text
                        randomly_answered_questions.add((f'{label_org} [ {options} ]',"select"))
                
                try:
                    driver.execute_script("arguments[0].dispatchEvent(new Event('change', { bubbles: true }));", select)
                except Exception:
                    pass

            questions_list.add((f'{label_org} [ {options} ]', answer, "select", prev_answer))
            continue
        
        # Check if it's a radio Question
        radio = try_xp(Question, './/fieldset[@data-test-form-builder-radio-button-form-component="true"]', False)
        if radio:
            prev_answer = None
            label = try_xp(radio, './/span[@data-test-form-builder-radio-button-form-component__title]', False)
            try: label = find_by_class(label, "visually-hidden", 2.0)
            except: pass
            label_org = label.text if label else "Unknown"
            answer = 'Yes'
            label = label_org.lower()

            label_org += ' [ '
            options = radio.find_elements(By.TAG_NAME, 'input')
            options_labels = []
            
            for option in options:
                id = option.get_attribute("id")
                option_label = try_xp(radio, f'.//label[@for="{id}"]', False)
                options_labels.append( f'"{option_label.text if option_label else "Unknown"}"<{option.get_attribute("value")}>' ) # Saving option as "label <value>"
                if option.is_selected(): prev_answer = options_labels[-1]
                label_org += f' {options_labels[-1]},'

            if overwrite_previous_answers or prev_answer is None:
                if 'citizenship' in label or 'employment eligibility' in label: answer = us_citizenship
                elif 'veteran' in label or 'protected' in label: answer = veteran_status
                elif 'disability' in label or 'handicapped' in label: 
                    answer = disability_status
                else: answer = answer_common_questions(label,answer)
                foundOption = try_xp(radio, f".//label[normalize-space()='{answer}']", False)
                if foundOption: 
                    actions.move_to_element(foundOption).click().perform()
                else:    
                    possible_answer_phrases = ["Decline", "not wish", "don't wish", "Prefer not", "not want"] if answer == 'Decline' else [answer]
                    ele = options[0]
                    answer = options_labels[0]
                    for phrase in possible_answer_phrases:
                        for i, option_label in enumerate(options_labels):
                            if phrase.lower() in option_label.lower():
                                foundOption = options[i]
                                ele = foundOption
                                answer = f'Decline ({option_label})' if len(possible_answer_phrases) > 1 else option_label
                                break
                        if foundOption: break
                    actions.move_to_element(ele).click().perform()
                    if not foundOption: randomly_answered_questions.add((f'{label_org} ]',"radio"))
            else: answer = prev_answer
            questions_list.add((label_org+" ]", answer, "radio", prev_answer))
            continue
        
        # Check if it's a text question
        text = try_xp(Question, ".//input[not(@type='checkbox' or @type='radio' or @type='file' or @type='submit' or @type='hidden' or @type='button')]", False)
        if text: 
            do_actions = False
            label_org = "Unknown"
            try:
                label_ele = Question.find_element(By.TAG_NAME, "label")
                label_org = label_ele.text.strip()
            except Exception:
                try:
                    label_org = Question.text.split("\n")[0].strip()
                except Exception:
                    label_org = "Unknown"
            answer = "" # years_of_experience
            label = label_org.lower()

            prev_answer = text.get_attribute("value")
            if not prev_answer or overwrite_previous_answers:
                if any(count_kw in label for count_kw in ['how many', 'number of', 'total number', 'count of', 'how long']):
                    if 'month' in label: answer = "2"
                    elif any(y_kw in label for y_kw in ['year', 'yr']): answer = years_of_experience
                    else: answer = years_of_experience
                elif 'experience' in label or 'years' in label:
                    if 'month' in label: answer = "2"
                    else: answer = years_of_experience
                elif 'phone' in label or 'mobile' in label: answer = phone_number
                elif 'street' in label: answer = street
                elif 'city' in label or 'location' in label or 'address' in label:
                    answer = current_city if current_city else work_location
                    do_actions = True
                elif 'signature' in label: answer = full_name
                elif 'name' in label:
                    if 'full' in label: answer = full_name
                    elif 'first' in label and 'last' not in label: answer = first_name
                    elif 'middle' in label and 'last' not in label: answer = middle_name
                    elif 'last' in label and 'first' not in label: answer = last_name
                    elif 'employer' in label or 'company' in label: answer = recent_employer
                    elif any(edu_kw in label for edu_kw in ['college', 'university', 'institute', 'school']): answer = "JBKP College"
                    else: answer = full_name
                elif any(edu in label for edu in ['college', 'university', 'institute', 'school']): answer = "JBKP College"
                elif any(deg in label for deg in ['degree', 'qualification', 'major', 'field of study', 'branch', 'stream']): answer = "BCA"
                elif any(grad in label for grad in ['graduation', 'passing', 'passout', 'pass out', 'batch', 'completion']): answer = "2027"
                elif any(gpa_w in label for gpa_w in ['cgpa', 'gpa', 'percentage', 'marks', 'score', 'grade']): answer = "8.56"
                elif 'github' in label or 'git' in label: answer = "https://github.com/kishan34-Mac"
                elif 'portfolio' in label: answer = website
                elif any(start_w in label for start_w in ['when can you start', 'start date', 'earliest start', 'joining']): answer = "Immediately"
                elif 'duration' in label or 'months' in label: answer = "6"
                elif 'hours' in label: answer = "40"
                elif 'notice' in label:
                    if 'month' in label:
                        answer = notice_period_months
                    elif 'week' in label:
                        answer = notice_period_weeks
                    else: answer = notice_period
                elif 'salary' in label or 'compensation' in label or 'ctc' in label or 'pay' in label: 
                    if 'current' in label or 'present' in label:
                        if 'month' in label:
                            answer = current_ctc_monthly
                        elif 'lakh' in label:
                            answer = current_ctc_lakhs
                        else:
                            answer = current_ctc
                    else:
                        if 'month' in label:
                            answer = desired_salary_monthly
                        elif 'lakh' in label:
                            answer = desired_salary_lakhs
                        else:
                            answer = desired_salary
                elif 'linkedin' in label: answer = linkedIn
                elif 'website' in label or 'blog' in label or 'link' in label: answer = website
                elif 'scale of 1-10' in label: answer = confidence_level
                elif 'headline' in label: answer = linkedin_headline
                elif ('hear' in label or 'come across' in label) and 'this' in label and ('job' in label or 'position' in label): answer = "LinkedIn"
                elif 'state' in label or 'province' in label: answer = state
                elif 'zip' in label or 'postal' in label or 'code' in label: answer = zipcode
                elif 'country' in label: answer = country
                else: answer = answer_common_questions(label,answer)
                ##> ------ Yang Li : MARKYangL - Feature ------
                if answer == "":
                    if use_AI and aiClient:
                        try:
                            if ai_provider.lower() == "openai":
                                answer = ai_answer_question(aiClient, label_org, question_type="text", job_description=job_description, user_information_all=user_information_all)
                            elif ai_provider.lower() == "deepseek":
                                answer = deepseek_answer_question(aiClient, label_org, options=None, question_type="text", job_description=job_description, about_company=None, user_information_all=user_information_all)
                            elif ai_provider.lower() == "gemini":
                                answer = gemini_answer_question(aiClient, label_org, options=None, question_type="text", job_description=job_description, about_company=None, user_information_all=user_information_all)
                            else:
                                randomly_answered_questions.add((label_org, "text"))
                                answer = years_of_experience
                            if answer and isinstance(answer, str) and len(answer) > 0:
                                print_lg(f'AI Answered received for question "{label_org}" \nhere is answer: "{answer}"')
                            else:
                                randomly_answered_questions.add((label_org, "text"))
                                answer = years_of_experience
                        except Exception as e:
                            print_lg("Failed to get AI answer!", e)
                            randomly_answered_questions.add((label_org, "text"))
                            answer = years_of_experience
                    else:
                        randomly_answered_questions.add((label_org, "text"))
                        answer = years_of_experience
                ##<
                text.clear()
                text.send_keys(answer)
                if do_actions:
                    sleep(2)
                    actions.send_keys(Keys.ARROW_DOWN)
                    actions.send_keys(Keys.ENTER).perform()
            questions_list.add((label, text.get_attribute("value"), "text", prev_answer))
            continue

        # Check if it's a textarea question
        text_area = try_xp(Question, ".//textarea", False)
        if text_area:
            do_actions = False
            label_org = "Unknown"
            try:
                label_ele = Question.find_element(By.TAG_NAME, "label")
                label_org = label_ele.text.strip()
            except Exception:
                try:
                    label_org = Question.text.split("\n")[0].strip()
                except Exception:
                    label_org = "Unknown"
            label = label_org.lower()
            answer = ""
            prev_answer = text_area.get_attribute("value")
            if not prev_answer or overwrite_previous_answers:
                if 'summary' in label or 'about' in label: answer = linkedin_summary
                elif 'cover' in label: answer = cover_letter
                elif 'why' in label or 'interest' in label or 'describe' in label: answer = linkedin_summary
                if answer == "":
                ##> ------ Yang Li : MARKYangL - Feature ------
                    if use_AI and aiClient:
                        try:
                            if ai_provider.lower() == "openai":
                                answer = ai_answer_question(aiClient, label_org, question_type="textarea", job_description=job_description, user_information_all=user_information_all)
                            elif ai_provider.lower() == "deepseek":
                                answer = deepseek_answer_question(aiClient, label_org, options=None, question_type="textarea", job_description=job_description, about_company=None, user_information_all=user_information_all)
                            elif ai_provider.lower() == "gemini":
                                answer = gemini_answer_question(aiClient, label_org, options=None, question_type="textarea", job_description=job_description, about_company=None, user_information_all=user_information_all)
                            else:
                                randomly_answered_questions.add((label_org, "textarea"))
                                answer = linkedin_summary
                            if answer and isinstance(answer, str) and len(answer) > 0:
                                print_lg(f'AI Answered received for question "{label_org}" \nhere is answer: "{answer}"')
                            else:
                                randomly_answered_questions.add((label_org, "textarea"))
                                answer = linkedin_summary
                        except Exception as e:
                            print_lg("Failed to get AI answer!", e)
                            randomly_answered_questions.add((label_org, "textarea"))
                            answer = linkedin_summary
                    else:
                        randomly_answered_questions.add((label_org, "textarea"))
                        answer = linkedin_summary
            text_area.clear()
            text_area.send_keys(answer)
            if do_actions:
                sleep(2)
                actions.send_keys(Keys.ARROW_DOWN)
                actions.send_keys(Keys.ENTER).perform()
            questions_list.add((label, text_area.get_attribute("value"), "textarea", prev_answer))
            ##<
            continue

        # Check if it's a checkbox question
        checkbox = try_xp(Question, ".//input[@type='checkbox']", False)
        if checkbox:
            label = try_xp(Question, ".//span[@class='visually-hidden']", False)
            label_org = label.text if label else "Unknown"
            label = label_org.lower()
            answer = try_xp(Question, ".//label[@for]", False)  # Sometimes multiple checkboxes are given for 1 question, Not accounted for that yet
            answer = answer.text if answer else "Unknown"
            prev_answer = checkbox.is_selected()
            checked = prev_answer
            if not prev_answer:
                try:
                    actions.move_to_element(checkbox).click().perform()
                    checked = True
                except Exception as e: 
                    print_lg("Checkbox click failed!", e)
                    pass
            questions_list.add((f'{label} ([X] {answer})', checked, "checkbox", prev_answer))
            continue


    # Select todays date
    try_xp(driver, "//button[contains(@aria-label, 'This is today')]")

    # Collect important skills
    # if 'do you have' in label and 'experience' in label and ' in ' in label -> Get word (skill) after ' in ' from label
    # if 'how many years of experience do you have in ' in label -> Get word (skill) after ' in '

    return questions_list




def external_apply(pagination_element: WebElement, job_id: str, job_link: str, resume: str, date_listed, application_link: str, screenshot_name: str) -> tuple[bool, str, int]:
    '''
    Function to open new tab and save external job application links
    '''
    global tabs_count, dailyEasyApplyLimitReached
    if easy_apply_only:
        try:
            if "exceeded the daily application limit" in driver.find_element(By.CLASS_NAME, "artdeco-inline-feedback__message").text: dailyEasyApplyLimitReached = True
        except: pass
        print_lg("Easy apply failed I guess!")
        return True, application_link, tabs_count
    try:
        wait.until(EC.element_to_be_clickable((By.XPATH, ".//button[contains(@class,'jobs-apply-button') and contains(@class, 'artdeco-button--3')]"))).click() # './/button[contains(span, "Apply") and not(span[contains(@class, "disabled")])]'
        wait_span_click(driver, "Continue", 1, True, False)
        windows = driver.window_handles
        tabs_count = len(windows)
        driver.switch_to.window(windows[-1])
        application_link = driver.current_url
        print_lg('Got the external application link "{}"'.format(application_link))
        if close_tabs and driver.current_window_handle != linkedIn_tab: driver.close()
        driver.switch_to.window(linkedIn_tab)
        return False, application_link, tabs_count
    except Exception as e:
        # print_lg(e)
        print_lg("Failed to apply!")
        failed_job(job_id, job_link, resume, date_listed, "Probably didn't find Apply button or unable to switch tabs.", e, application_link, screenshot_name)
        global failed_count
        failed_count += 1
        return True, application_link, tabs_count



def follow_company(modal: WebDriver = driver) -> None:
    '''
    Function to follow or un-follow easy applied companies based om `follow_companies`
    '''
    try:
        follow_checkbox_input = try_xp(modal, ".//input[@id='follow-company-checkbox' and @type='checkbox']", False)
        if follow_checkbox_input and follow_checkbox_input.is_selected() != follow_companies:
            try_xp(modal, ".//label[@for='follow-company-checkbox']")
    except Exception as e:
        print_lg("Failed to update follow companies checkbox!", e)


def send_hr_fast_outreach(driver: WebDriver, hr_name: str, hr_link: str, title: str, company: str) -> str:
    '''
    ⚡ Fast Recruiter Outreach:
    Connects or sends a personalized follow-up note to the hiring manager right after Easy Apply.
    Dramatically increases interview callback and response speed from recruiters.
    '''
    if not hr_name or hr_name == "Unknown":
        return "No HR Listed"
    try:
        first_name = hr_name.split()[0] if hr_name else "Hiring Manager"
        custom_note = f"Hi {first_name}, I just applied for the {title} role at {company}. As a Full Stack developer with strong MERN experience and immediate availability, I'd love to connect! Best, Kishan"
        
        # Check hiring card container on job page
        hirer_card = try_find_by_classes(driver, ["hirer-card__hirer-information", "jobs-poster", "hirer-card"])
        if hirer_card:
            # Check for direct Connect button
            connect_btn = try_xp(hirer_card, ".//button[contains(@aria-label, 'Connect') or contains(., 'Connect')]", False)
            if connect_btn:
                connect_btn.click()
                buffer(1)
                # Check for "Add a note" button in connection modal
                add_note_btn = try_xp(driver, "//button[contains(@aria-label, 'Add a note') or contains(., 'Add a note')]", False)
                if add_note_btn:
                    add_note_btn.click()
                    buffer(0.5)
                    note_input = try_xp(driver, "//textarea[@name='message' or @id='custom-message']", False)
                    if note_input:
                        note_input.send_keys(custom_note[:300])
                        buffer(0.5)
                # Click Send button
                send_btn = try_xp(driver, "//button[contains(@aria-label, 'Send') or contains(., 'Send')]", False)
                if send_btn:
                    send_btn.click()
                    print_lg(f"⚡ Fast Recruiter Outreach note sent to {hr_name} ({company})!")
                    return f"Connected & Noted: {hr_name}"
            else:
                msg_btn = try_xp(hirer_card, ".//button[contains(@aria-label, 'Message') or contains(., 'Message')]", False)
                if msg_btn:
                    return f"Message Available: {hr_name}"
        return f"HR Profile: {hr_link}" if hr_link != "Unknown" else f"HR: {hr_name}"
    except Exception as e:
        print_lg(f"HR outreach note handled: {e}")
        return f"HR: {hr_name}"
    


#< Failed attempts logging
def failed_job(job_id: str, job_link: str, resume: str, date_listed, error: str, exception: Exception, application_link: str, screenshot_name: str) -> None:
    '''
    Function to update failed jobs list in excel
    '''
    try:
        with open(failed_file_name, 'a', newline='', encoding='utf-8') as file:
            fieldnames = ['Job ID', 'Job Link', 'Resume Tried', 'Date listed', 'Date Tried', 'Assumed Reason', 'Stack Trace', 'External Job link', 'Screenshot Name']
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            if file.tell() == 0: writer.writeheader()
            writer.writerow({'Job ID':truncate_for_csv(job_id), 'Job Link':truncate_for_csv(job_link), 'Resume Tried':truncate_for_csv(resume), 'Date listed':truncate_for_csv(date_listed), 'Date Tried':datetime.now(), 'Assumed Reason':truncate_for_csv(error), 'Stack Trace':truncate_for_csv(exception), 'External Job link':truncate_for_csv(application_link), 'Screenshot Name':truncate_for_csv(screenshot_name)})
            file.close()
    except Exception as e:
        print_lg("Failed to update failed jobs list!", e)
        pyautogui.alert("Failed to update the excel of failed jobs!\nProbably because of 1 of the following reasons:\n1. The file is currently open or in use by another program\n2. Permission denied to write to the file\n3. Failed to find the file", "Failed Logging")


def screenshot(driver: WebDriver, job_id: str, failedAt: str) -> str:
    '''
    Function to to take screenshot for debugging
    - Returns screenshot name as String
    '''
    screenshot_name = "{} - {} - {}.png".format( job_id, failedAt, str(datetime.now()) )
    path = logs_folder_path+"/screenshots/"+screenshot_name.replace(":",".")
    # special_chars = {'*', '"', '\\', '<', '>', ':', '|', '?'}
    # for char in special_chars:  path = path.replace(char, '-')
    driver.save_screenshot(path.replace("//","/"))
    return screenshot_name
#>



def submitted_jobs(job_id: str, title: str, company: str, work_location: str, work_style: str, description: str, experience_required: int | Literal['Unknown', 'Error in extraction'], 
                   skills: list[str] | Literal['In Development'], hr_name: str | Literal['Unknown'], hr_link: str | Literal['Unknown'], resume: str, 
                   reposted: bool, date_listed: datetime | Literal['Unknown'], date_applied:  datetime | Literal['Pending'], job_link: str, application_link: str, 
                   questions_list: set | None, connect_request: Literal['In Development']) -> None:
    '''
    Function to create or update the Applied jobs CSV file, once the application is submitted successfully
    '''
    try:
        with open(file_name, mode='a', newline='', encoding='utf-8') as csv_file:
            fieldnames = ['Job ID', 'Title', 'Company', 'Work Location', 'Work Style', 'About Job', 'Experience required', 'Skills required', 'HR Name', 'HR Link', 'Resume', 'Re-posted', 'Date Posted', 'Date Applied', 'Job Link', 'External Job link', 'Questions Found', 'Connect Request']
            writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
            if csv_file.tell() == 0: writer.writeheader()
            writer.writerow({'Job ID':truncate_for_csv(job_id), 'Title':truncate_for_csv(title), 'Company':truncate_for_csv(company), 'Work Location':truncate_for_csv(work_location), 'Work Style':truncate_for_csv(work_style), 
                            'About Job':truncate_for_csv(description), 'Experience required': truncate_for_csv(experience_required), 'Skills required':truncate_for_csv(skills), 
                                'HR Name':truncate_for_csv(hr_name), 'HR Link':truncate_for_csv(hr_link), 'Resume':truncate_for_csv(resume), 'Re-posted':truncate_for_csv(reposted), 
                                'Date Posted':truncate_for_csv(date_listed), 'Date Applied':truncate_for_csv(date_applied), 'Job Link':truncate_for_csv(job_link), 
                                'External Job link':truncate_for_csv(application_link), 'Questions Found':truncate_for_csv(questions_list), 'Connect Request':truncate_for_csv(connect_request)})
            csv_file.flush()
            os.fsync(csv_file.fileno())
        csv_file.close()
    except Exception as e:
        print_lg("Failed to update submitted jobs list!", e)
        pyautogui.alert("Failed to update the excel of applied jobs!\nProbably because of 1 of the following reasons:\n1. The file is currently open or in use by another program\n2. Permission denied to write to the file\n3. Failed to find the file", "Failed Logging")



def handle_confirmation_dialogs(driver: WebDriver) -> bool:
    '''
    Checks for and confirms any modal dialogs like "Remove from your application?".
    Returns True if a confirmation dialog was handled.
    '''
    handled = False
    try:
        confirm_modals = driver.find_elements(By.XPATH, 
            "//div[contains(@class, 'artdeco-modal-overlay') and not(contains(@class, 'jobs-easy-apply-modal')) and (contains(@data-test-modal-id, 'remove-confirmation') or contains(@class, 'artdeco-modal-overlay--layer-confirmation') or .//h2[contains(text(), 'Remove') or contains(text(), 'Discard') or contains(text(), 'Save') or contains(text(), 'Save this')])] "
        )
        visible_modals = [m for m in confirm_modals if m.is_displayed()]
        if visible_modals:
            for c_modal in visible_modals:
                print_lg("Found confirmation dialog (e.g., 'Remove from your application?'). Confirming...")
                confirm_btns = c_modal.find_elements(By.XPATH, 
                    ".//button[contains(@class, 'artdeco-button--primary')] | .//button[@data-test-dialog-primary-btn='true'] | .//button[span[normalize-space(.)='Remove']] | .//button[normalize-space(.)='Remove']"
                )
                visible_btns = [b for b in confirm_btns if b.is_displayed()]
                if visible_btns:
                    btn = visible_btns[0]
                    try:
                        btn.click()
                    except Exception:
                        driver.execute_script("arguments[0].click();", btn)
                    buffer(1)
                    handled = True
                else:
                    global_confirm = driver.find_elements(By.XPATH, "//div[contains(@class, 'artdeco-modal-overlay--is-top-layer')]//button[contains(@class, 'artdeco-button--primary')]")
                    visible_global = [b for b in global_confirm if b.is_displayed()]
                    if visible_global:
                        try:
                            visible_global[0].click()
                        except Exception:
                            driver.execute_script("arguments[0].click();", visible_global[0])
                        buffer(1)
                        handled = True
    except Exception as e:
        print_lg("Error in handle_confirmation_dialogs:", e)
    return handled


def remove_empty_experience_cards(modal: WebElement) -> None:
    try:
        handle_confirmation_dialogs(driver)
        # Find all remove buttons/spans
        remove_elements = modal.find_elements(By.XPATH, './/button[normalize-space(.)="Remove"] | .//span[normalize-space(.)="Remove"] | .//button[contains(normalize-space(.), "Remove")] | .//span[contains(normalize-space(.), "Remove")]')
        for elem in remove_elements:
            try:
                if not elem.is_displayed():
                    continue
                # Find the closest list item or container
                container = None
                for xpath in ['./ancestor::li', './ancestor::div[contains(@class, "experience") or contains(@class, "card")]', '..', '../..']:
                    try:
                        container = elem.find_element(By.XPATH, xpath)
                        if container and len(container.text) > 0:
                            break
                    except Exception:
                        pass
                
                if container:
                    text = container.text.strip()
                    if "Remove" in text and "Edit" in text and len(text) < 60:
                        print_lg(f"Found empty/incomplete experience card: '{text}'. Clicking 'Remove'...")
                        try:
                            elem.click()
                        except Exception:
                            driver.execute_script("arguments[0].click();", elem)
                        buffer(1)
                        handle_confirmation_dialogs(driver)
            except Exception:
                pass
        handle_confirmation_dialogs(driver)
    except Exception as e:
        print_lg("Error removing empty experience cards:", e)


def find_button_by_text(container, text: str) -> WebElement:
    synonyms = [text]
    if text.lower() == "next":
        synonyms.extend(["Continue", "Next step", "Continue to next step", "Next"])
    elif text.lower() == "review":
        synonyms.extend(["Review your application", "Review application", "Review"])
    elif text.lower() in ["submit application", "submit"]:
        synonyms.extend(["Submit application", "Submit", "Submit job application", "Submit application to"])

    # Strategy 1: Check for primary artdeco button if searching for submit
    if text.lower() in ["submit application", "submit"]:
        try:
            btns = container.find_elements(By.XPATH, ".//button[contains(@class, 'artdeco-button--primary')]")
            for b in btns:
                t = b.text.lower()
                aria = (b.get_attribute("aria-label") or "").lower()
                if b.is_displayed() and ("submit" in t or "submit" in aria or "apply" in t or "apply" in aria or not t):
                    return b
        except Exception:
            pass

    # Strategy 2: Match by text or aria-label within container (checking all elements)
    for term in synonyms:
        t_low = term.lower()
        xpath = (
            f'.//button[contains(translate(normalize-space(.), "ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz"), "{t_low}")] | '
            f'.//span[contains(translate(normalize-space(.), "ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz"), "{t_low}")] | '
            f'.//*[(self::button or self::span or self::a) and contains(translate(@aria-label, "ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz"), "{t_low}")]'
        )
        try:
            elems = container.find_elements(By.XPATH, xpath)
            for btn in elems:
                if btn.is_displayed():
                    if btn.tag_name.lower() == 'span':
                        try:
                            p = btn.find_element(By.XPATH, "./ancestor::button")
                            if p and p.is_displayed():
                                return p
                        except Exception:
                            pass
                    return btn
        except Exception:
            pass

    # Strategy 3: Global document search for visible button matching text
    for term in synonyms:
        t_low = term.lower()
        xpath = (
            f'//button[contains(translate(normalize-space(.), "ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz"), "{t_low}")] | '
            f'//*[(self::button or self::a) and contains(translate(@aria-label, "ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz"), "{t_low}")]'
        )
        try:
            elems = driver.find_elements(By.XPATH, xpath)
            for btn in elems:
                if btn.is_displayed():
                    return btn
        except Exception:
            pass

    # Strategy 4: Fallback to primary button inside modal container or document
    for search_root in [container, driver]:
        try:
            primary_btns = search_root.find_elements(By.XPATH, ".//button[contains(@class, 'artdeco-button--primary')]")
            for primary_btn in primary_btns:
                if primary_btn.is_displayed():
                    return primary_btn
        except Exception:
            pass

    raise NoSuchElementException(f"No button found matching text or synonyms for '{text}'")


# Function to discard the job application
def discard_job() -> None:
    '''
    Function to discard the job application and close all open modals / confirm dialogs.
    '''
    for _ in range(6):
        # Step 1: Handle active confirmation dialog ("Save this application? -> Discard")
        try:
            discard_btns = driver.find_elements(By.XPATH, "//button[@data-test-dialog-secondary-btn] | //button[span[normalize-space(.)='Discard']] | //button[normalize-space(.)='Discard'] | //button[contains(@data-control-name, 'discard')]")
            visible_discard = [b for b in discard_btns if b.is_displayed()]
            if visible_discard:
                for btn in visible_discard:
                    try:
                        btn.click()
                    except Exception:
                        driver.execute_script("arguments[0].click();", btn)
                    buffer(1)
                continue
        except Exception:
            pass

        # Step 2: Click Dismiss (X) icon if main modal is present
        try:
            dismiss_btns = driver.find_elements(By.XPATH, "//button[contains(@class, 'artdeco-modal__dismiss') or @aria-label='Dismiss' or @aria-label='Close']")
            visible_dismiss = [b for b in dismiss_btns if b.is_displayed()]
            if visible_dismiss:
                for btn in visible_dismiss:
                    try:
                        btn.click()
                    except Exception:
                        driver.execute_script("arguments[0].click();", btn)
                    buffer(1)
                continue
        except Exception:
            pass

        # Step 3: Send ESC key
        try:
            actions.send_keys(Keys.ESCAPE).perform()
            buffer(1)
        except Exception:
            pass

        # Step 4: Stop if no visible modals remain
        try:
            modals = driver.find_elements(By.XPATH, "//div[contains(@class, 'jobs-easy-apply-modal') or contains(@class, 'artdeco-modal')]")
            visible_modals = [m for m in modals if m.is_displayed()]
            if not visible_modals:
                break
        except Exception:
            break






# Function to pause when LinkedIn temporarily blocks Easy Apply for high pace
def handle_fast_pace_pause(context: str = "") -> bool:
    try:
        page_text = driver.page_source.lower()
        if "applying at a fast pace" in page_text or "briefly paused easy apply" in page_text:
            cooldown = randint(900, 1200)
            context_msg = f" during {context}" if context else ""
            print_lg(f"LinkedIn Easy Apply pace safeguard detected{context_msg}. Cooling down for {round(cooldown / 60)} minutes before continuing.")
            sleep(cooldown)
            return True
    except Exception as e:
        print_lg("Could not check LinkedIn pace safeguard state", e)
    return False



# Function to apply to jobs
def apply_to_jobs(search_terms_list: list[str] = None) -> None:
    applied_jobs = get_applied_job_ids()
    rejected_jobs = set()
    blacklisted_companies = set()
    global current_city, failed_count, skip_count, easy_applied_count, external_jobs_count, tabs_count, pause_before_submit, pause_at_failed_question, useNewResume, dailyEasyApplyLimitReached, internships_applied_count, jobs_applied_count, remote_applied_count, hybrid_applied_count, onsite_applied_count
    current_city = current_city.strip()

    # Quota targets
    target_hybrid_limit = globals().get('target_hybrid', 5)
    target_onsite_limit = globals().get('target_onsite', 5)
    target_remote_limit = globals().get('target_remote', 5)
    target_total_limit = globals().get('target_applications', 15)

    # 5 Structured Domains (Python excluded)
    domains_dict = globals().get('domain_search_terms', {})
    if not domains_dict:
        domains_dict = {
            "Full Stack / MERN": [
                "Full Stack Developer Intern",
                "MERN Stack Developer Intern",
                "Full Stack Engineer Intern",
                "MERN Stack Intern",
                "Web Developer Intern",
            ],
            "Frontend": [
                "Frontend Developer Intern",
                "React Developer Intern",
                "React.js Intern",
                "Next.js Developer Intern",
                "Frontend Engineer Intern",
                "UI Developer Intern",
            ],
            "Backend": [
                "Backend Developer Intern",
                "Node.js Developer Intern",
                "Node.js Intern",
                "Backend Engineer Intern",
                "Express.js Intern",
                "API Developer Intern",
            ],
            "DevOps & Cloud": [
                "DevOps Intern",
                "Cloud Engineer Intern",
                "Platform Engineer Intern",
                "Site Reliability Intern",
                "Infrastructure Intern",
            ],
            "Software Engineering": [
                "Software Engineer Intern",
                "Software Developer Intern",
                "JavaScript Developer Intern",
                "TypeScript Developer Intern",
                "Junior Software Developer Intern",
            ],
        }

    domain_applied_counts = {d: 0 for d in domains_dict}

    # Workplace modes: (Name, Target, LinkedIn f_WT parameter code)
    # f_WT: 2 = Remote, 3 = Hybrid, 1 = On-site
    workplace_modes = [
        ("Remote", target_remote_limit, "2"),
        ("Hybrid", target_hybrid_limit, "3"),
        ("On-site", target_onsite_limit, "1"),
    ]

    print_lg("\n" + "="*80)
    print_lg("🚀 STARTING PAID REMOTE INTERNSHIP PIPELINE (TARGET: 15 APPLICATIONS)")
    print_lg(f"🎯 Quota Targets: 🏠 Remote: {target_remote_limit} | 🌐 Hybrid: {target_hybrid_limit} | 🏢 On-site: {target_onsite_limit} (Total: {target_total_limit})")
    print_lg(f"📁 5 Distinct Domains: {', '.join(domains_dict.keys())}")
    print_lg("="*80 + "\n")

    import urllib.parse

    for wp_name, wp_target, f_wt_code in workplace_modes:
        if dailyEasyApplyLimitReached or (easy_applied_count + external_jobs_count) >= target_total_limit:
            break

        def get_current_wp_count():
            if wp_name == "Hybrid": return hybrid_applied_count
            elif wp_name == "On-site": return onsite_applied_count
            elif wp_name == "Remote": return remote_applied_count
            return 0

        if get_current_wp_count() >= wp_target:
            print_lg(f"⏩ Quota for {wp_name} ({get_current_wp_count()}/{wp_target}) already completed! Moving to next category.\n")
            continue

        print_lg("\n" + "#"*80)
        print_lg(f"📍 ACTIVE WORKPLACE TARGET: {wp_name.upper()} ({get_current_wp_count()}/{wp_target} applied)")
        print_lg("#"*80 + "\n")

        domain_names = list(domains_dict.keys())
        if randomize_search_order:
            shuffle(domain_names)

        domain_term_index = {d: 0 for d in domain_names}
        consecutive_no_jobs_loops = 0

        while get_current_wp_count() < wp_target and (easy_applied_count + external_jobs_count) < target_total_limit:
            applications_in_this_cycle = 0

            for domain in domain_names:
                if get_current_wp_count() >= wp_target or (easy_applied_count + external_jobs_count) >= target_total_limit:
                    break

                terms = domains_dict[domain]
                idx = domain_term_index[domain] % len(terms)
                searchTerm = terms[idx]
                domain_term_index[domain] += 1

                print_lg("\n" + "-"*75)
                print_lg(f"🔍 Workplace: [{wp_name}] | Domain: [{domain}] | Query: \"{searchTerm}\"")
                print_lg(f"📊 Live Counts: Hybrid: {hybrid_applied_count}/{target_hybrid_limit} | On-site: {onsite_applied_count}/{target_onsite_limit} | Remote: {remote_applied_count}/{target_remote_limit} | Total: {easy_applied_count + external_jobs_count}/{target_total_limit}")
                print_lg("-"*75 + "\n")

                lifecycle_manager.update_step(
                    f"🔍 Searching: '{searchTerm}' [{wp_name}]",
                    company=domain,
                    platform=f"LinkedIn {wp_name}"
                )

                kw_encoded = urllib.parse.quote_plus(searchTerm)
                loc_encoded = urllib.parse.quote_plus(search_location) if search_location else "India"
                search_url = f"https://www.linkedin.com/jobs/search/?keywords={kw_encoded}&location={loc_encoded}&f_WT={f_wt_code}&f_AL=true"
                if sort_by == "Most recent":
                    search_url += "&sortBy=DD"
                if date_posted == "Past week":
                    search_url += "&f_TPR=r604800"
                elif date_posted == "Past 24 hours":
                    search_url += "&f_TPR=r86400"
                elif date_posted == "Past month":
                    search_url += "&f_TPR=r2592000"

                driver.get(search_url)
                apply_filters(active_workplace=wp_name)

                current_count = 0
                wp_count_before_search = get_current_wp_count()

                try:
                    while current_count < switch_number and get_current_wp_count() < wp_target:
                        try:
                            wait.until(EC.presence_of_all_elements_located((By.XPATH, "//li[@data-occludable-job-id]")))
                        except Exception:
                            print_lg(f"No job elements found for '{searchTerm}' [{wp_name}].")
                            break

                        pagination_element, current_page = get_page_info()
                        buffer(3)
                        job_listings = driver.find_elements(By.XPATH, "//li[@data-occludable-job-id]")
                        job_ids_list = []
                        for j in job_listings:
                            try:
                                jid = j.get_attribute("data-occludable-job-id")
                                if jid and jid not in job_ids_list:
                                    job_ids_list.append(jid)
                            except Exception:
                                pass

                        if not job_ids_list:
                            print_lg(f"No job IDs extracted for '{searchTerm}' [{wp_name}].")
                            break

                        applied_in_this_domain = False

                        for jid in job_ids_list:
                            if current_count >= switch_number or get_current_wp_count() >= wp_target:
                                break
                            if (easy_applied_count + external_jobs_count) >= target_total_limit:
                                break

                            print_lg("\n-@-\n")
                            if handle_fast_pace_pause("job scan"):
                                try: actions.send_keys(Keys.ESCAPE).perform()
                                except Exception: pass

                            try:
                                job = driver.find_element(By.XPATH, f"//li[@data-occludable-job-id='{jid}']")
                                job_id, title, company, work_location, work_style, skip = get_job_main_details(job, blacklisted_companies, rejected_jobs)
                            except Exception as e:
                                print_lg(f"Failed to read details for job element due to: {e}. Skipping this element.")
                                continue

                            if skip: continue

                            lifecycle_manager.update_step(
                                f"📄 Scanning: {title} @ {company}",
                                company=company
                            )

                            # Redundant fail safe check for applied jobs
                            try:
                                if job_id in applied_jobs or find_by_class(driver, "jobs-s-apply__application-link", 2):
                                    print_lg(f'Already applied to "{title} | {company}" job. Job ID: {job_id}!')
                                    continue
                            except Exception as e:
                                print_lg(f'Trying to Apply to "{title} | {company}" job. Job ID: {job_id}')

                            job_link = "https://www.linkedin.com/jobs/view/" + job_id
                            application_link = "Easy Applied"
                            date_applied = "Pending"
                            hr_link = "Unknown"
                            hr_name = "Unknown"
                            connect_request = "In Development"
                            date_listed = "Unknown"
                            skills = "Needs an AI"
                            resume = "Pending"
                            reposted = False
                            questions_list = None
                            screenshot_name = "Not Available"

                            jobs_top_card = None
                            try:
                                rejected_jobs, blacklisted_companies, jobs_top_card = check_blacklist(rejected_jobs, job_id, company, blacklisted_companies)
                            except ValueError as e:
                                print_lg(e, 'Skipping this job!\n')
                                failed_job(job_id, job_link, resume, date_listed, "Found Blacklisted words in About Company", e, "Skipped", screenshot_name)
                                skip_count += 1
                                continue
                            except Exception as e:
                                print_lg("Failed to scroll to About Company!")

                            # Hiring Manager info
                            try:
                                hr_info_card = WebDriverWait(driver, 2).until(EC.presence_of_element_located((By.CLASS_NAME, "hirer-card__hirer-information")))
                                hr_link = hr_info_card.find_element(By.TAG_NAME, "a").get_attribute("href")
                                hr_name = hr_info_card.find_element(By.TAG_NAME, "span").text
                            except Exception as e:
                                print_lg(f'HR info was not given for "{title}" with Job ID: {job_id}!')

                            # Calculation of date posted
                            try:
                                if jobs_top_card is None:
                                    jobs_top_card = try_find_by_classes(driver, ["job-details-jobs-unified-top-card__primary-description-container","job-details-jobs-unified-top-card__primary-description","jobs-unified-top-card__primary-description","jobs-details__main-content"])
                                time_posted_text = jobs_top_card.find_element(By.XPATH, './/span[contains(normalize-space(), " ago")]').text
                                print("Time Posted: " + time_posted_text)
                                if time_posted_text.__contains__("Reposted"):
                                    reposted = True
                                    time_posted_text = time_posted_text.replace("Reposted", "")
                                date_listed = calculate_date_posted(time_posted_text.strip())
                            except Exception as e:
                                print_lg("Failed to calculate the date posted!", e)

                            # Check if the job was posted within 25 days (25-day cutoff)
                            max_job_age_days = 25
                            if isinstance(date_listed, datetime):
                                if datetime.now() - date_listed > timedelta(days=max_job_age_days):
                                    print_lg(f'Skipping "{title} | {company}" job because it is older than {max_job_age_days} days ({date_listed.strftime("%Y-%m-%d %H:%M:%S")}). Job ID: {job_id}!')
                                    skip_count += 1
                                    continue

                            description, experience_required, skip, reason, message = get_job_description()
                            if skip:
                                print_lg(message)
                                failed_job(job_id, job_link, resume, date_listed, reason, message, "Skipped", screenshot_name)
                                rejected_jobs.add(job_id)
                                skip_count += 1
                                continue

                            if use_AI and description != "Unknown":
                                try:
                                    lifecycle_manager.update_step(
                                        f"🤖 Extracting skills for {title} @ {company}...",
                                        company=company
                                    )
                                    if ai_provider.lower() == "openai":
                                        skills = ai_extract_skills(aiClient, description)
                                    elif ai_provider.lower() == "deepseek":
                                        skills = deepseek_extract_skills(aiClient, description)
                                    elif ai_provider.lower() == "gemini":
                                        skills = gemini_extract_skills(aiClient, description)
                                    else:
                                        skills = "In Development"
                                    print_lg(f"Extracted skills using {ai_provider} AI")
                                except Exception as e:
                                    print_lg("Failed to extract skills:", e)
                                    skills = "Error extracting skills"

                            # ── AI RESUME TAILORING ── Generate a job-specific PDF resume
                            tailored_resume_path = default_resume_path  # fallback
                            if use_AI and aiClient and description != "Unknown":
                                try:
                                    lifecycle_manager.update_step(
                                        f"✍️ AI Tailoring Resume for {company}...",
                                        company=company
                                    )
                                    tailored_resume_path = generate_tailored_resume(
                                        job_description=description,
                                        job_id=job_id,
                                        company=company,
                                        title=title,
                                        ai_client=aiClient,
                                        ai_provider=ai_provider,
                                        output_dir="Resume"
                                    )
                                    print_lg(f"🎯 Using tailored resume: {tailored_resume_path}")
                                except Exception as e:
                                    print_lg(f"⚠️  Resume tailoring failed, using default: {e}")
                                    tailored_resume_path = default_resume_path

                            uploaded = False
                            is_easy_apply = try_xp(driver, ".//button[contains(@class,'jobs-apply-button') and contains(@class, 'artdeco-button--3') and contains(@aria-label, 'Easy')]")
                            if not is_easy_apply:
                                try:
                                    apply_link_el = driver.find_element(By.XPATH, ".//a[contains(@href, 'openSDUIApplyFlow=true')]")
                                    if apply_link_el:
                                        apply_link_el.click()
                                        is_easy_apply = True
                                        print_lg("Detected Easy Apply via URL pattern (openSDUIApplyFlow)")
                                except:
                                    pass

                            if not is_easy_apply:
                                try:
                                    apply_btn = driver.find_element(By.XPATH, ".//button[contains(@class,'jobs-apply-button')]")
                                    if apply_btn:
                                        tabs_before = len(driver.window_handles)
                                        apply_btn.click()
                                        buffer(click_gap)
                                        tabs_after = len(driver.window_handles)
                                        if tabs_after > tabs_before:
                                            driver.switch_to.window(driver.window_handles[-1])
                                            if close_tabs and driver.current_window_handle != linkedIn_tab: driver.close()
                                            driver.switch_to.window(linkedIn_tab)
                                            print_lg("External apply detected via new tab, skipping")
                                        else:
                                            try:
                                                find_by_class(driver, "jobs-easy-apply-modal")
                                                is_easy_apply = True
                                                print_lg("Detected Easy Apply via modal appearance after click")
                                            except:
                                                try: actions.send_keys(Keys.ESCAPE).perform()
                                                except: pass
                                except:
                                    pass

                            if is_easy_apply:
                                try:
                                    lifecycle_manager.update_step(
                                        f"📝 Answering Easy Apply for {title} @ {company}...",
                                        company=company
                                    )
                                    handle_fast_pace_pause("Easy Apply modal")
                                    try:
                                        errored = ""
                                        modal = find_by_class(driver, "jobs-easy-apply-modal")
                                        try:
                                            n_btn = find_button_by_text(modal, "Next")
                                            n_btn.click()
                                        except Exception:
                                            pass

                                        resume = "Previous resume"
                                        next_button = True
                                        questions_list = set()
                                        next_counter = 0
                                        while next_button:
                                            next_counter += 1
                                            if next_counter >= 8:
                                                if pause_at_failed_question:
                                                    screenshot(driver, job_id, "Needed manual intervention for failed question")
                                                    pyautogui.alert("Couldn't answer one or more questions.\nPlease click \"Continue\" once done.\nDO NOT CLICK Back, Next or Review button in LinkedIn.\n\n\n\n\nYou can turn off \"Pause at failed question\" setting in config.py", "Help Needed", "Continue")
                                                    next_counter = 1
                                                    continue
                                                if questions_list: print_lg("Stuck for one or some of the following questions...", questions_list)
                                                screenshot_name = screenshot(driver, job_id, "Failed at questions")
                                                errored = "stuck"
                                                raise Exception("Seems like stuck in a continuous loop of next, probably because of new questions.")

                                            handle_confirmation_dialogs(driver)
                                            remove_empty_experience_cards(modal)
                                            questions_list = answer_questions(modal, questions_list, work_location, job_description=description)
                                            if not uploaded:
                                                uploaded, resume = upload_resume(modal, tailored_resume_path)
                                            handle_confirmation_dialogs(driver)

                                            try:
                                                next_button = find_button_by_text(modal, "Review")
                                            except NoSuchElementException:
                                                try:
                                                    next_button = find_button_by_text(modal, "Next")
                                                except NoSuchElementException:
                                                    try:
                                                        find_button_by_text(modal, "Submit application")
                                                        break
                                                    except NoSuchElementException:
                                                        raise NoSuchElementException("No Next, Review, or Submit button found in modal.")

                                            try:
                                                next_button.click()
                                            except Exception as click_err:
                                                print_lg("Standard Next/Review click failed, attempting JavaScript click...", click_err)
                                                if handle_confirmation_dialogs(driver):
                                                    buffer(1)
                                                try:
                                                    next_button.click()
                                                except Exception as retry_err:
                                                    try:
                                                        driver.execute_script("arguments[0].click();", next_button)
                                                    except Exception as js_err:
                                                        print_lg("JavaScript click failed for Next/Review as well:", js_err)
                                                        break
                                            buffer(click_gap)

                                    except NoSuchElementException: errored = "nose"
                                    finally:
                                        if questions_list and errored != "stuck":
                                            print_lg("Answered the following questions...", questions_list)
                                            print("\n\n" + "\n".join(str(question) for question in questions_list) + "\n\n")
                                        try:
                                            wait_span_click(driver, "Review", 1, scrollTop=True)
                                        except Exception:
                                            pass
                                        cur_pause_before_submit = pause_before_submit
                                        if errored != "stuck" and cur_pause_before_submit:
                                            decision = pyautogui.confirm('1. Please verify your information.\n2. If you edited something, please return to this final screen.\n3. DO NOT CLICK "Submit Application".\n\n\n\n\nYou can turn off "Pause before submit" setting in config.py\nTo TEMPORARILY disable pausing, click "Disable Pause"', "Confirm your information",["Disable Pause", "Discard Application", "Submit Application"])
                                            if decision == "Discard Application": raise Exception("Job application discarded by user!")
                                            pause_before_submit = False if "Disable Pause" == decision else True
                                        follow_company(modal)
                                        handle_fast_pace_pause("final review")

                                        submitted_successfully = False
                                        if errored != "stuck":
                                            handle_confirmation_dialogs(driver)
                                            lifecycle_manager.update_step(
                                                f"🚀 Submitting application to {company}...",
                                                company=company
                                            )
                                            try:
                                                submit_btn = find_button_by_text(modal, "Submit application")
                                                try:
                                                    driver.execute_script("arguments[0].scrollIntoView(true);", submit_btn)
                                                except Exception:
                                                    pass
                                                buffer(1)
                                                try:
                                                    submit_btn.click()
                                                except Exception:
                                                    if handle_confirmation_dialogs(driver):
                                                        buffer(1)
                                                    driver.execute_script("arguments[0].click();", submit_btn)
                                                submitted_successfully = True
                                            except Exception:
                                                if wait_span_click(driver, "Submit application", 2, scrollTop=True) or wait_span_click(driver, "Submit", 2, scrollTop=True):
                                                    submitted_successfully = True

                                        if submitted_successfully:
                                            buffer(1)
                                            date_applied = datetime.now()
                                            try:
                                                done_btn = find_button_by_text(driver, "Done")
                                                done_btn.click()
                                            except Exception:
                                                if not wait_span_click(driver, "Done", 1):
                                                    actions.send_keys(Keys.ESCAPE).perform()

                                            # ⚡ Fast Recruiter Outreach: Connect & Note Hiring Manager for fast response
                                            if hr_name and hr_name != "Unknown":
                                                try:
                                                    connect_request = send_hr_fast_outreach(driver, hr_name, hr_link, title, company)
                                                except Exception as e:
                                                    connect_request = f"HR Profile: {hr_link}"
                                        else:
                                            print_lg("Submit Application button was not found or click failed. Discarding application...")
                                            raise RuntimeError("Submit application button was not successfully clicked.")

                                except Exception as e:
                                    print_lg("Failed to Easy apply!")
                                    critical_error_log("Somewhere in Easy Apply process", e)
                                    failed_job(job_id, job_link, resume, date_listed, "Problem in Easy Applying", e, application_link, screenshot_name)
                                    failed_count += 1
                                    lifecycle_manager.update_status({
                                        "failed_applications": failed_count,
                                        "current_application_step": f"⚠️ Failed Easy Apply: {title} @ {company}"
                                    })
                                    discard_job()
                                    continue
                            else:
                                # Case 2: Apply externally
                                skip, application_link, tabs_count = external_apply(pagination_element, job_id, job_link, resume, date_listed, application_link, screenshot_name)
                                if dailyEasyApplyLimitReached:
                                    print_lg("\n###############  Daily application limit for Easy Apply is reached!  ###############\n")
                                    return
                                if skip: continue

                            submitted_jobs(job_id, title, company, work_location, work_style, description, experience_required, skills, hr_name, hr_link, resume, reposted, date_listed, date_applied, job_link, application_link, questions_list, connect_request)

                            print_lg(f'Successfully saved "{title} | {company}" job. Job ID: {job_id} info')
                            current_count += 1
                            if application_link == "Easy Applied": easy_applied_count += 1
                            else: external_jobs_count += 1
                            applied_jobs.add(job_id)

                            if "intern" in title.lower():
                                internships_applied_count += 1
                            else:
                                jobs_applied_count += 1

                            # Increment workplace counter according to active workplace mode
                            ws_lower = (work_style or "").lower()
                            if wp_name == "Hybrid" or "hybrid" in ws_lower:
                                hybrid_applied_count += 1
                            elif wp_name == "On-site" or "on-site" in ws_lower or "onsite" in ws_lower:
                                onsite_applied_count += 1
                            elif wp_name == "Remote" or "remote" in ws_lower or "work from home" in ws_lower or "wfh" in ws_lower:
                                remote_applied_count += 1
                            else:
                                if wp_name == "Hybrid": hybrid_applied_count += 1
                                elif wp_name == "On-site": onsite_applied_count += 1
                                else: remote_applied_count += 1

                            domain_applied_counts[domain] = domain_applied_counts.get(domain, 0) + 1
                            total_applied_now = easy_applied_count + external_jobs_count
                            applied_in_this_domain = True
                            applications_in_this_cycle += 1

                            # Update real-time progress dashboard metrics
                            lifecycle_manager.update_status({
                                "status": "running",
                                "current_platform": f"LinkedIn ({wp_name})",
                                "current_company": company,
                                "current_application_step": f"✅ Applied & Recruiter outreach ready: {title} @ {company} ({wp_name})",
                                "internships_applied": internships_applied_count,
                                "jobs_applied": jobs_applied_count,
                                "remote_applications": remote_applied_count,
                                "wfh_applications": remote_applied_count,
                                "hybrid_applications": hybrid_applied_count,
                                "onsite_applications": onsite_applied_count,
                                "successful_applications": total_applied_now,
                                "failed_applications": failed_count,
                                "remaining_quota": max(0, target_total_limit - total_applied_now)
                            })

                            print_lg("\n" + "="*75)
                            print_lg("🎯 APPLICATION SUCCESS - LIVE PROGRESS:")
                            print_lg(f"   🌐 Hybrid:   {hybrid_applied_count} / {target_hybrid_limit}")
                            print_lg(f"   🏢 On-site:  {onsite_applied_count} / {target_onsite_limit}")
                            print_lg(f"   🏠 Remote:   {remote_applied_count} / {target_remote_limit}")
                            print_lg(f"   📊 Total:    {total_applied_now} / {target_total_limit}")
                            print_lg(f"   📁 Domains:  {domain_applied_counts}")
                            print_lg("="*75 + "\n")

                            if total_applied_now >= target_total_limit:
                                print_lg(f"\n###############  Total Target application limit ({target_total_limit}) reached!  ###############\n")
                                dailyEasyApplyLimitReached = True
                                return

                            cooldown = randint(1, 2)
                            print_lg(f"Fast rotation ({cooldown}s) before proceeding to next domain.")
                            sleep(cooldown)

                            # Rotate to next domain to ensure diversity across domains for this workplace category
                            break

                        if applied_in_this_domain:
                            break

                        # Switching to next page if not yet applied in this domain
                        if pagination_element == None:
                            print_lg("Couldn't find pagination element, probably at the end page of results!")
                            break
                        try:
                            discard_job()
                            next_page_btn = pagination_element.find_element(By.XPATH, f"//button[@aria-label='Page {current_page+1}']")
                            try:
                                next_page_btn.click()
                            except Exception:
                                driver.execute_script("arguments[0].click();", next_page_btn)
                            print_lg(f"\n>-> Now on Page {current_page+1} \n")
                        except NoSuchElementException:
                            print_lg(f"\n>-> Didn't find Page {current_page+1}. Probably at the end page of results!\n")
                            break
                        except Exception as pag_err:
                            print_lg(f"Error navigating to Page {current_page+1}: {pag_err}")
                            break

                except Exception as e:
                    browser_dead = False
                    try:
                        _ = driver.window_handles
                    except Exception:
                        browser_dead = True

                    if browser_dead:
                        print_lg("Browser window closed or session is invalid. Ending application process.", e)
                        raise e
                    else:
                        print_lg("Recoverable error in job listing loop, proceeding to next domain:", e)

            if applications_in_this_cycle == 0:
                consecutive_no_jobs_loops += 1
                if consecutive_no_jobs_loops >= 3:
                    print_lg(f"⚠️ Exhausted available search listings for {wp_name} in target location. Moving to next workplace category.")
                    break
            else:
                consecutive_no_jobs_loops = 0

    print_lg("\n" + "="*80)
    print_lg("🎉 WORKPLACE & MULTI-DOMAIN APPLICATION RUN FINISHED!")
    print_lg(f"   🌐 Hybrid:   {hybrid_applied_count} / {target_hybrid_limit}")
    print_lg(f"   🏢 On-site:  {onsite_applied_count} / {target_onsite_limit}")
    print_lg(f"   🏠 Remote:   {remote_applied_count} / {target_remote_limit}")
    print_lg(f"   📊 Total:    {easy_applied_count + external_jobs_count} / {target_total_limit}")
    print_lg(f"   📁 Domains:  {domain_applied_counts}")
    print_lg("="*80 + "\n")


def run(total_runs: int) -> int:
    if dailyEasyApplyLimitReached:
        return total_runs
    print_lg("\n########################################################################################################################\n")
    print_lg(f"Date and Time: {datetime.now()}")
    print_lg(f"Cycle number: {total_runs}")
    print_lg(f"Currently looking for jobs posted within '{date_posted}' and sorting them by '{sort_by}'")
    apply_to_jobs()
    print_lg("########################################################################################################################\n")
    if not dailyEasyApplyLimitReached:
        print_lg("Sleeping for 10 min...")
        sleep(300)
        print_lg("Few more min... Gonna start with in next 5 min...")
        sleep(300)
    buffer(3)
    return total_runs + 1



chatGPT_tab = False
linkedIn_tab = False

def main() -> None:
    pyautogui.alert("Please consider sponsoring this project at:\n\nhttps://github.com/sponsors/GodsScion\n\n", "Support the project", "Okay")
    total_runs = 1
    try:
        global linkedIn_tab, tabs_count, useNewResume, aiClient
        alert_title = "Error Occurred. Closing Browser!"
        validate_config()
        
        if not os.path.exists(default_resume_path):
            pyautogui.alert(text='Your default resume "{}" is missing! Please update it\'s folder path "default_resume_path" in config.py\n\nOR\n\nAdd a resume with exact name and path (check for spelling mistakes including cases).\n\n\nFor now the bot will continue using your previous upload from LinkedIn!'.format(default_resume_path), title="Missing Resume", button="OK")
            useNewResume = False
        
        # Login to LinkedIn
        lifecycle_manager.update_step("🔐 Navigating to LinkedIn login...", platform="LinkedIn")
        tabs_count = len(driver.window_handles)
        driver.get("https://www.linkedin.com/login")
        if not is_logged_in_LN():
            lifecycle_manager.update_step("🔐 Logging into LinkedIn account...", platform="LinkedIn")
            login_LN()
        
        lifecycle_manager.update_step("✅ Logged into LinkedIn successfully!", platform="LinkedIn")
        linkedIn_tab = driver.current_window_handle

        if use_AI:
            lifecycle_manager.update_step(f"🤖 Initializing {ai_provider.upper()} AI Client...", platform="AI Engine")
            if ai_provider == "openai":
                aiClient = ai_create_openai_client()
            ##> ------ Yang Li : MARKYangL - Feature ------
            # Create DeepSeek client
            elif ai_provider == "deepseek":
                aiClient = deepseek_create_client()
            elif ai_provider == "gemini":
                aiClient = gemini_create_client()
            ##<

            lifecycle_manager.update_step(f"🤖 Connected to {ai_provider.upper()} AI & Ready to Hunt!", platform="LinkedIn Remote")

            try:
                about_company_for_ai = " ".join([word for word in (first_name+" "+last_name).split() if len(word) > 3])
                print_lg(f"Extracted about company info for AI: '{about_company_for_ai}'")
            except Exception as e:
                print_lg("Failed to extract about company info!", e)
        
        # Start applying to jobs
        driver.switch_to.window(linkedIn_tab)
        total_runs = run(total_runs)
        while(run_non_stop):
            if cycle_date_posted:
                date_options = ["Past month", "Past week", "Past 24 hours"]
                global date_posted
                idx = date_options.index(date_posted) if date_posted in date_options else 0
                date_posted = date_options[(idx + 1) % len(date_options)]
            if alternate_sortby:
                global sort_by
                sort_by = "Most recent" if sort_by == "Most relevant" else "Most relevant"
                total_runs = run(total_runs)
                sort_by = "Most recent" if sort_by == "Most relevant" else "Most relevant"
            total_runs = run(total_runs)
            if dailyEasyApplyLimitReached:
                break
        

    except (NoSuchWindowException, WebDriverException) as e:
        print_lg("Browser window closed or session is invalid. Exiting.", e)
    except Exception as e:
        critical_error_log("In Applier Main", e)
        pyautogui.alert(e,alert_title)
    finally:
        summary = "Total runs: {}\nJobs Easy Applied: {}\nExternal job links collected: {}\nTotal applied or collected: {}\nFailed jobs: {}\nIrrelevant jobs skipped: {}\n".format(total_runs,easy_applied_count,external_jobs_count,easy_applied_count + external_jobs_count,failed_count,skip_count)
        print_lg(summary)
        print_lg("\n\nTotal runs:                     {}".format(total_runs))
        print_lg("Jobs Easy Applied:              {}".format(easy_applied_count))
        print_lg("External job links collected:   {}".format(external_jobs_count))
        print_lg("                              ----------")
        print_lg("Total applied or collected:     {}".format(easy_applied_count + external_jobs_count))
        print_lg("\nFailed jobs:                    {}".format(failed_count))
        print_lg("Irrelevant jobs skipped:        {}\n".format(skip_count))
        if randomly_answered_questions: print_lg("\n\nQuestions randomly answered:\n  {}  \n\n".format(";\n".join(str(question) for question in randomly_answered_questions)))
        quotes = choice([
            "Never quit. You're one step closer than before. - Sai Vignesh Golla", 
            "All the best with your future interviews, you've got this. - Sai Vignesh Golla", 
            "Keep up with the progress. You got this. - Sai Vignesh Golla", 
            "If you're tired, learn to take rest but never give up. - Sai Vignesh Golla",
            "Success is not final, failure is not fatal, It is the courage to continue that counts. - Winston Churchill (Not a sponsor)",
            "Believe in yourself and all that you are. Know that there is something inside you that is greater than any obstacle. - Christian D. Larson (Not a sponsor)",
            "Every job is a self-portrait of the person who does it. Autograph your work with excellence. - Jessica Guidobono (Not a sponsor)",
            "The only way to do great work is to love what you do. If you haven't found it yet, keep looking. Don't settle. - Steve Jobs (Not a sponsor)",
            "Opportunities don't happen, you create them. - Chris Grosser (Not a sponsor)",
            "The road to success and the road to failure are almost exactly the same. The difference is perseverance. - Colin R. Davis (Not a sponsor)",
            "Obstacles are those frightful things you see when you take your eyes off your goal. - Henry Ford (Not a sponsor)",
            "The only limit to our realization of tomorrow will be our doubts of today. - Franklin D. Roosevelt (Not a sponsor)",
            ])
        sponsors = "Be the first to have your name here!"
        timeSaved = (easy_applied_count * 80) + (external_jobs_count * 20) + (skip_count * 10)
        timeSavedMsg = ""
        if timeSaved > 0:
            timeSaved += 60
            timeSavedMsg = f"In this run, you saved approx {round(timeSaved/60)} mins ({timeSaved} secs), please consider supporting the project."
        msg = f"{quotes}\n\n\n{timeSavedMsg}\nYou can also get your quote and name shown here, or prioritize your bug reports by supporting the project at:\n\nhttps://github.com/sponsors/GodsScion\n\n\nSummary:\n{summary}\n\n\nBest regards,\nSai Vignesh Golla\nhttps://www.linkedin.com/in/saivigneshgolla/\n\nTop Sponsors:\n{sponsors}"
        pyautogui.alert(msg, "Exiting..")
        print_lg(msg,"Closing the browser...")
        if tabs_count >= 10:
            msg = "NOTE: IF YOU HAVE MORE THAN 10 TABS OPENED, PLEASE CLOSE OR BOOKMARK THEM!\n\nOr it's highly likely that application will just open browser and not do anything next time!" 
            pyautogui.alert(msg,"Info")
            print_lg("\n"+msg)
        ##> ------ Yang Li : MARKYangL - Feature ------
        if use_AI and aiClient:
            try:
                if ai_provider.lower() == "openai":
                    ai_close_openai_client(aiClient)
                elif ai_provider.lower() == "deepseek":
                    ai_close_openai_client(aiClient)
                elif ai_provider.lower() == "gemini":
                    pass # Gemini client does not need to be closed
                print_lg(f"Closed {ai_provider} AI client.")
            except Exception as e:
                print_lg("Failed to close AI client:", e)
        ##<
        try:
            if driver:
                driver.quit()
        except WebDriverException as e:
            print_lg("Browser already closed.", e)
        except Exception as e: 
            critical_error_log("When quitting...", e)


if __name__ == "__main__":
    main()
