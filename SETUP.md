# 🚀 Step-by-Step Setup Guide

Welcome to the **Paid Remote Internship Hunter** setup guide! Follow these simple steps to install, configure, and run the automated application hunter and real-time dashboard on **macOS**, **Windows**, or **Linux**.

---

## 📋 Prerequisites

Before starting, ensure you have the following installed on your system:

1. **Python 3.10 or higher**: [Download Python](https://www.python.org/downloads/) *(make sure to check "Add Python to PATH" during installation on Windows)*.
2. **Google Chrome**: [Download Google Chrome](https://www.google.com/chrome/).
3. **Git**: [Download Git](https://git-scm.com/).
4. **Google Gemini API Key (Recommended - Free Tier Available)**: [Get Gemini API Key](https://aistudio.google.com/) *(or OpenAI / DeepSeek / Local Ollama key)*.

---

## 🛠️ Installation Steps

### Step 1: Clone the Repository

Open your terminal or command prompt and run:

```bash
git clone https://github.com/kishan34-Mac/Paid-Remote-Internship-Hunter.git
cd Paid-Remote-Internship-Hunter
```

---

### Step 2: Create & Activate a Virtual Environment

Creating a virtual environment ensures dependencies don't conflict with your global Python installation.

#### On macOS / Linux:
```bash
python3 -m venv .venv
source .venv/bin/activate
```

#### On Windows (PowerShell):
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

#### On Windows (Command Prompt):
```cmd
python -m venv .venv
.venv\Scripts\activate.bat
```

---

### Step 3: Install Required Dependencies

Upgrade `pip` and install all project dependencies:

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

---

### Step 4: Configure Your Settings & Credentials

The repository includes template files in the `config/` directory. Create your local config files:

#### 1. Configure Secrets & AI Provider (`config/secrets.py`)
Copy the example template:
```bash
# On macOS / Linux
cp config/secrets.py.example config/secrets.py

# On Windows
copy config\secrets.py.example config\secrets.py
```
Open `config/secrets.py` in your text editor:
- **LinkedIn Credentials (Optional)**: Provide your `username` and `password` for automatic login, or leave them blank to log in manually via Chrome.
- **AI Settings**:
  - Set `use_AI = True`
  - Set `ai_provider = "gemini"` (or `"openai"` / `"deepseek"`)
  - Set `llm_api_key = "YOUR_API_KEY_HERE"`
  - Set `llm_model = "gemini-2.5-flash"`

#### 2. Configure Personal Details (`config/personals.py`)
Copy the example template:
```bash
# On macOS / Linux
cp config/personals.py.example config/personals.py

# On Windows
copy config\personals.py.example config\personals.py
```
Open `config/personals.py` to fill in:
- `first_name`, `last_name`
- `phone_number`
- `current_city`, `state`, `zipcode`, `country`
- Equal opportunity preferences (ethnicity, gender, disability status)

#### 3. Review Application Answers (`config/questions.py`)
Open `config/questions.py` and customize:
- `desired_salary`: Expected monthly stipend (e.g., `20000`)
- `years_of_experience`: e.g. `"1"`
- `website`: Portfolio / GitHub URL
- `linkedIn`: Your LinkedIn profile URL
- `linkedin_headline` & `linkedin_summary`: Tailored summary for internship applications

#### 4. Review Search Domains & Filters (`config/search.py`)
Pre-configured for high-yield technical tracks:
- **Full Stack / MERN Remote**
- **Frontend Remote**
- **Backend Remote**
- **JavaScript & TypeScript Remote**
- **Software Engineering Remote**
- **Strict Filters**: Automatically skips unpaid / zero-stipend roles and Python-only jobs (customizable).

#### 5. Review Bot Settings (`config/settings.py`)
- `run_in_background = False` (set `True` for headless mode)
- `safe_mode = True` (runs Chrome with clean session profile)
- `target_remote = 15` (number of remote applications per cycle)

---

### Step 5: (Optional) Add Your Default Resume

Place your PDF resume into:
```
all resumes/default/resume.pdf
```
If not supplied, the bot will use your previously uploaded resume on LinkedIn.

---

## 🏃 Running the Application

You have two convenient ways to run the hunter:

### Option A: Modern Web Dashboard UI (Recommended)

Start the Flask interactive control center:

```bash
python app.py
```

Open your browser and navigate to:
```
http://127.0.0.1:5000
```

From the dashboard you can:
- 🟢 Click **"▶ Start Remote Hunt"** to launch the bot
- 🔴 Click **"⏹ Stop Hunt"** for clean graceful shutdown
- 📊 View real-time application metrics (Total, Internships, Remote %, Live Status)
- 📝 View live terminal logs and real-time step tracker
- 📋 Review history of all applied jobs and companies

---

### Option B: Direct Terminal / CLI Mode

If you prefer running directly from terminal:

```bash
python runAiBot.py
```

---

## 🛠️ Troubleshooting & FAQ

<details>
<summary><b>1. Chrome or ChromeDriver Version Mismatch</b></summary>

The project uses `undetected-chromedriver` and `webdriver-manager` which automatically fetch matching ChromeDriver binaries.
- Ensure your Google Chrome browser is updated to the latest version.
- On macOS, if you get a security prompt for chromedriver:
  ```bash
  xattr -d com.apple.quarantine /path/to/chromedriver
  ```
</details>

<details>
<summary><b>2. LinkedIn 2FA / Security Verification</b></summary>

If LinkedIn prompts for a CAPTCHA or OTP:
- Keep `run_in_background = False`.
- Solve the verification manually in the opened Chrome window.
- The bot will detect successful login and automatically resume.
</details>

<details>
<summary><b>3. AI API Rate Limits / Quotas</b></summary>

- Google Gemini 2.5 Flash provides generous free tier quotas.
- Verify your API key at [Google AI Studio](https://aistudio.google.com/).
- Check your balance or token limits if using OpenAI or DeepSeek.
</details>

<details>
<summary><b>4. Port 5000 Already in Use (macOS AirPlay)</b></summary>

On macOS Monterey and later, AirPlay Receiver might use port 5000:
- Disable AirPlay Receiver: *System Settings > General > AirDrop & AirPlay > AirPlay Receiver (Turn Off)*
- Or modify `port=5000` in `app.py` to `port=5050`.
</details>

---

## 🌟 Best Practices for Maximum Response Rates

1. **Keep Search Location Broad**: The default search is set to `"India"` with the **Remote** workplace filter enabled to capture nationwide remote roles.
2. **Run in 15–20 Application Batches**: Stagger runs across morning and evening for natural activity patterns.
3. **Keep Your LinkedIn Profile Updated**: Ensure your headline and skills match the technical tracks you are applying for.

Happy Hunting! 🎯
