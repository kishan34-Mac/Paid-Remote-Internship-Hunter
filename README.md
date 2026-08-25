# 🎯 Paid Remote Internship Hunter 🤖

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Selenium](https://img.shields.io/badge/Selenium-4.20%2B-43B02A?style=for-the-badge&logo=selenium&logoColor=white)](https://www.selenium.dev/)
[![Flask Dashboard](https://img.shields.io/badge/Flask-Web_UI-000000?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![Google Gemini](https://img.shields.io/badge/AI-Google_Gemini-4285F4?style=for-the-badge&logo=google&logoColor=white)](https://aistudio.google.com/)
[![License: AGPL-3.0](https://img.shields.io/badge/License-AGPL_3.0-orange.svg?style=for-the-badge)](LICENSE)

An intelligent, autonomous LinkedIn bot and real-time web dashboard engineered to hunt and apply for **100% Verified Paid Remote Internships** tuned exclusively for **Full Stack Developer**, **MERN Stack Developer**, and **Backend Developer** roles.

---

## ⚡ Key Highlights & Features

- 🎯 **Laser-Focused Role Targeting**:
  - **Full Stack Developer Remote** (Full Stack Intern, Full Stack Engineer Intern, Full Stack Web Dev)
  - **MERN Stack Developer Remote** (React.js, Node.js, Express.js, MongoDB)
  - **Backend Developer Remote** (Node.js, Express.js, REST APIs, Microservices)
- 🚫 **Negative Keyword & Unpaid Internship Filter**:
  - Automatically screens job descriptions to **skip unpaid, zero-stipend, volunteer, and non-target listings (sales, marketing, designers, python-only, etc.)**.
- 🧠 **AI-Powered Screener & Question Answering**:
  - Powered by **Google Gemini 2.5 Flash**, **OpenAI**, or **DeepSeek** to dynamically answer recruiter questions, calculate experience, and adapt responses.
- 🖥️ **Live Glassmorphism Web Dashboard (`app.py`)**:
  - Modern dark-mode interface with live metric counters (Total Applications, Internships, Remote %, Quotas).
  - 1-Click **▶ Start** and **⏹ Stop** controls with graceful lifecycle management.
  - Real-time live log stream, active step indicator, and full searchable application history table.
- 🛡️ **Anti-Detection & Safe Mode**:
  - Utilizes `undetected-chromedriver`, randomized human-like click intervals, and safe guest profile isolation.
- 🧹 **Robust Lifecycle & Process Cleanup**:
  - Multi-process signal handlers ensure **zero orphaned Chrome processes** upon stop or exit.
- 📊 **Application History & Analytics**:
  - Automatically logs every applied job (title, company, location, URL, work style, timestamp) into CSV history files.

---

## 🏗️ Architecture Overview

```mermaid
graph TD
    A[Web Dashboard - Flask app.py] -->|Start / Stop Commands| B[Bot Controller - runAiBot.py]
    A -->|Poll Status & Logs| C[(Logs & Application CSVs)]
    B -->|Search & Filter Domains| D[LinkedIn Job Engine]
    D -->|Screening & Exclusion Rules| E{Paid Remote Filter}
    E -->|Skip Unpaid / Irrelevant| F[Log Skipped Job]
    E -->|Match Found| G[Easy Apply Flow]
    G -->|Dynamic Questions| H[Gemini / OpenAI / DeepSeek LLM]
    H -->|Smart Answer| G
    G -->|Submit Application| I[Record Applied History CSV]
    I --> C
```

---

## 🖥️ Web Dashboard Preview

The built-in web dashboard provides real-time visibility into every step of your hunt:

- **Live Status & Quota**: Current application stage, company, target progress, and browser status.
- **Dynamic Counters**: Total jobs applied, remote percentage, internships vs full-time breakdown.
- **Log Streamer**: Live output stream directly from the automation engine.
- **Application History**: Filterable table showing applied companies, titles, and timestamps.

---

## 🚀 Quick Start

### 1. Clone & Setup

```bash
# Clone the repository
git clone https://github.com/kishan34-Mac/Paid-Remote-Internship-Hunter.git
cd Paid-Remote-Internship-Hunter

# Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate    # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Your Settings

```bash
# Create configuration files from templates
cp config/secrets.py.example config/secrets.py
cp config/personals.py.example config/personals.py
```

- Edit `config/secrets.py` with your **LinkedIn credentials** (optional) and **Gemini API key**.
- Edit `config/personals.py` with your **name, phone number, and location**.
- Review `config/questions.py` for expected stipend and answers.
- Review `config/search.py` for search domain terms and filters.

> 📖 **For comprehensive step-by-step instructions, see the [SETUP.md](SETUP.md) guide.**

### 3. Launch the Hunter

```bash
# Launch the Web Dashboard
python app.py
```

Open your browser at **`http://127.0.0.1:5000`** and click **"▶ Start Remote Hunt"**!

*(Or run directly via CLI: `python runAiBot.py`)*

---

## ⚙️ Configuration Details

| Config File | Purpose | Key Parameters |
| :--- | :--- | :--- |
| [`config/secrets.py`](config/secrets.py.example) | Credentials & AI Config | `use_AI`, `ai_provider`, `llm_api_key`, `llm_model`, `username`, `password` |
| [`config/personals.py`](config/personals.py.example) | Personal Details | `first_name`, `last_name`, `phone_number`, `current_city`, `ethnicity`, `gender` |
| [`config/questions.py`](config/questions.py) | Application Screener | `desired_salary`, `years_of_experience`, `website`, `linkedIn`, `linkedin_summary` |
| [`config/search.py`](config/search.py) | Search Matrix & Filters | `domain_search_terms`, `on_site = ["Remote"]`, `bad_words` (excludes unpaid) |
| [`config/settings.py`](config/settings.py) | Bot Execution Settings | `run_in_background`, `safe_mode`, `target_remote = 15`, `click_gap = 2` |

---

## 📁 Project Structure

```
Paid-Remote-Internship-Hunter/
├── app.py                     # Flask Web Dashboard & REST API
├── runAiBot.py                # Core LinkedIn Automation Engine
├── requirements.txt           # Python Package Dependencies
├── SETUP.md                   # Detailed Step-by-Step Setup Guide
├── README.md                  # Project Documentation
├── LICENSE                    # AGPL-3.0 License
├── config/                    # Configuration Files
│   ├── personals.py.example   # Personal info template
│   ├── secrets.py.example     # Secrets & AI credentials template
│   ├── questions.py           # Application question responses
│   ├── search.py              # Search domains & negative keyword filters
│   ├── settings.py            # Quotas, timings, and browser settings
│   └── resume.py              # Resume configuration
├── modules/                   # Internal Engine Modules
│   ├── ai/                    # Gemini, OpenAI, and DeepSeek connectors
│   ├── lifecycle.py           # Process cleanup & signal management
│   ├── open_chrome.py         # Undetected ChromeDriver initializer
│   ├── clickers_and_finders.py# DOM interaction helpers
│   ├── validator.py           # Application validator
│   └── helpers.py             # Utility helpers
├── templates/
│   └── index.html             # Real-time Web Dashboard UI
├── all resumes/               # Resume storage folder
├── all excels/                # Applied jobs history CSVs
└── logs/                      # Live execution logs
```

---

## 🛡️ Security & Privacy

- **No Plaintext Passwords Committed**: Sensitive files (`config/secrets.py` and `config/personals.py`) are strictly ignored via `.gitignore`.
- **Local Execution**: All browser interactions, session cookies, and application logs remain strictly local on your machine.
- **Safe Mode**: Chrome launches with isolated profile options to protect your primary browsing data.

---

## 🤝 Contributing

Contributions, issues, and feature requests are welcome! Feel free to check the issues page or submit pull requests.

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📜 License

Distributed under the **GNU Affero General Public License v3.0**. See [`LICENSE`](LICENSE) for more information.

---

## 💡 Acknowledgements & Author

- Built and maintained by [Kishan Singh](https://github.com/kishan34-Mac).
- Original LinkedIn Auto Job Applier core created by [Sai Vignesh Golla](https://github.com/GodsScion/Auto_job_applier_linkedIn).
