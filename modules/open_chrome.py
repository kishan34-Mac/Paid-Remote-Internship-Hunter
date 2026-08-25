'''
Chrome Initialization and Lifecycle Management
'''

import os
from modules.helpers import get_default_temp_profile, make_directories, find_default_profile_directory, critical_error_log, print_lg
from config.settings import run_in_background, stealth_mode, disable_extensions, safe_mode, file_name, failed_file_name, logs_folder_path, generated_resume_path
from config.questions import default_resume_path
from modules.lifecycle import lifecycle_manager

if stealth_mode:
    import undetected_chromedriver as uc
else: 
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.chrome.service import Service

from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import SessionNotCreatedException

options = None
driver = None
actions = None
wait = None

def createChromeSession(isRetry: bool = False):
    make_directories([file_name, failed_file_name, logs_folder_path + "/screenshots", default_resume_path, generated_resume_path])
    
    opts = uc.ChromeOptions() if stealth_mode else Options()
    opts.page_load_strategy = "eager"
    opts.binary_location = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    opts.add_argument("--no-sandbox")
    opts.add_argument("--disable-gpu")
    opts.add_argument("--disable-dev-shm-usage")
    if run_in_background:
        opts.add_argument("--headless")
    if disable_extensions:
        opts.add_argument("--disable-extensions")

    print_lg("IF YOU HAVE MORE THAN 10 TABS OPENED, PLEASE CLOSE OR BOOKMARK THEM!")
    profile_dir = find_default_profile_directory()
    if isRetry:
        print_lg("Will login with a guest profile, browsing history will not be saved in the browser!")
    elif profile_dir and not safe_mode:
        opts.add_argument(f"--user-data-dir={profile_dir}")
    else:
        print_lg("Logging in with a guest profile, Web history will not be saved!")
        temp_prof = get_default_temp_profile()
        if temp_prof.startswith("--user-data-dir="):
            temp_prof = temp_prof.replace("--user-data-dir=", "")
        # Clean stale lock files in temp profile if present
        for lock_file in ["SingletonLock", "SingletonSocket", "SingletonCookie"]:
            lock_path = os.path.join(temp_prof, lock_file)
            if os.path.exists(lock_path) or os.path.islink(lock_path):
                try:
                    os.remove(lock_path)
                except Exception:
                    pass
        opts.add_argument(f"--user-data-dir={temp_prof}")
    
    if stealth_mode:
        print_lg("Downloading Chrome Driver... Undetected mode active.")
        drv = uc.Chrome(options=opts)
        try:
            lifecycle_manager.register_browser_pids(browser_pid=getattr(drv, 'browser_pid', None))
        except Exception:
            pass
    else:
        BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        driver_path = os.path.join(BASE_DIR, ".drivers", "chromedriver-mac-arm64", "chromedriver")
        drv = None
        if os.path.exists(driver_path):
            try:
                service = Service(executable_path=driver_path)
                drv = webdriver.Chrome(options=opts, service=service)
                if hasattr(service, 'process') and service.process:
                    lifecycle_manager.register_browser_pids(driver_pid=service.process.pid)
            except Exception:
                drv = None
        if drv is None:
            drv = webdriver.Chrome(options=opts)

    drv.set_page_load_timeout(180)
    try:
        drv.maximize_window()
    except Exception as e:
        print_lg(f"Warning: Could not maximize window: {e}")
        
    wt = WebDriverWait(drv, 5)
    acts = ActionChains(drv)
    return opts, drv, acts, wt

def init_browser():
    global options, driver, actions, wait
    try:
        options, driver, actions, wait = createChromeSession()
    except SessionNotCreatedException as e:
        critical_error_log("Failed to create Chrome Session, retrying with guest profile", e)
        options, driver, actions, wait = createChromeSession(True)
    except Exception as e:
        msg = 'Error starting Chrome browser.'
        print_lg(msg, e)
        critical_error_log("In Opening Chrome", e)
        close_browser()
        raise e
    return options, driver, actions, wait

def close_browser():
    global driver
    if driver:
        try:
            driver.quit()
        except Exception:
            pass
        driver = None
    lifecycle_manager.cleanup()

# Automatically init on import if requested or fallback for compatibility
init_browser()
