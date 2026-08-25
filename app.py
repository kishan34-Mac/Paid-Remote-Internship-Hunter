from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import csv
import json
import os
import signal
import subprocess
from datetime import datetime

app = Flask(__name__)
CORS(app)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(BASE_DIR, 'all excels/')
STATUS_FILE = os.path.join(BASE_DIR, 'logs', 'bot_status.json')
LOG_FILE = os.path.join(BASE_DIR, 'logs', 'log.txt')

bot_process = None

@app.route('/')
def home():
    """Displays the home page of the application."""
    return render_template('index.html')

def compute_csv_stats():
    total = 0
    internships = 0
    fulltime = 0
    remote = 0
    hybrid = 0
    onsite = 0
    csv_file = os.path.join(PATH, 'all_applied_applications_history.csv')
    if os.path.exists(csv_file):
        try:
            with open(csv_file, 'r', encoding='utf-8', errors='ignore') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    title = (row.get('Title') or '').strip()
                    if not title:
                        continue
                    total += 1
                    title_low = title.lower()
                    if 'intern' in title_low:
                        internships += 1
                    else:
                        fulltime += 1
                    ws = (row.get('Work Style') or '').lower()
                    if 'remote' in ws or 'wfh' in ws:
                        remote += 1
                    elif 'hybrid' in ws:
                        hybrid += 1
                    elif ws:
                        onsite += 1
        except Exception:
            pass
    return {
        "total": total,
        "internships": internships,
        "fulltime": fulltime,
        "remote": remote,
        "hybrid": hybrid,
        "onsite": onsite
    }

@app.route('/api/status', methods=['GET'])
def get_status():
    data = None
    if os.path.exists(STATUS_FILE):
        try:
            with open(STATUS_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except Exception:
            data = None

    # Check if process is actually running
    global bot_process
    is_running = bot_process is not None and bot_process.poll() is None

    target_total = 15
    csv_stats = compute_csv_stats()
    defaults = {
        "status": "running" if is_running else "stopped",
        "browser_status": "active" if is_running else "closed",
        "current_platform": "LinkedIn Remote",
        "current_company": "None",
        "current_application_step": "Idle — Click '▶ Start Remote Hunt' to begin",
        "internships_applied": csv_stats["internships"],
        "jobs_applied": csv_stats["total"],
        "remote_applications": csv_stats["remote"] or csv_stats["internships"],
        "wfh_applications": csv_stats["remote"] or csv_stats["internships"],
        "hybrid_applications": csv_stats["hybrid"],
        "onsite_applications": csv_stats["onsite"],
        "successful_applications": csv_stats["total"],
        "failed_applications": 0,
        "remaining_quota": max(0, target_total - (csv_stats["total"] % target_total if csv_stats["total"] else 0)),
        "estimated_completion_time": "N/A",
        "last_updated": str(datetime.now())
    }

    if not data:
        data = defaults
    else:
        # Merge missing default keys
        for k, v in defaults.items():
            if k not in data or data[k] is None:
                data[k] = v

        if is_running:
            data['status'] = 'running'
            if data.get('browser_status') == 'closed':
                data['browser_status'] = 'active'
        else:
            data['status'] = 'stopped'
            data['browser_status'] = 'closed'
            if data.get('current_application_step') in ['Idle', 'Terminated', 'Stopped by user']:
                if csv_stats["total"] > 0 and data.get('successful_applications', 0) == 0:
                    data['internships_applied'] = csv_stats["internships"]
                    data['successful_applications'] = csv_stats["total"]
                    data['remote_applications'] = csv_stats["remote"] or csv_stats["internships"]

    resp = jsonify(data)
    resp.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    resp.headers["Pragma"] = "no-cache"
    resp.headers["Expires"] = "0"
    return resp

@app.route('/api/logs', methods=['GET'])
def get_logs():
    logs_content = "No logs recorded yet."
    if os.path.exists(LOG_FILE):
        try:
            with open(LOG_FILE, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
                logs_content = "".join(lines[-100:])
        except Exception as e:
            return jsonify({"error": str(e)}), 500
    resp = jsonify({"logs": logs_content})
    resp.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    return resp

@app.route('/api/start', methods=['POST'])
def start_bot():
    global bot_process
    if bot_process and bot_process.poll() is None:
        return jsonify({"message": "Bot is already running!", "status": "running"}), 200
    try:
        venv_python = os.path.abspath('.venv/bin/python')
        if not os.path.exists(venv_python):
            venv_python = 'python3'
        
        # Reset or initialize status
        os.makedirs("logs", exist_ok=True)
        csv_stats = compute_csv_stats()
        with open(STATUS_FILE, "w", encoding="utf-8") as f:
            json.dump({
                "status": "running",
                "browser_status": "active",
                "current_platform": "LinkedIn Remote",
                "current_company": "Initializing...",
                "current_application_step": "🚀 Launching Chrome automation & Gemini AI...",
                "internships_applied": 0,
                "jobs_applied": 0,
                "remote_applications": 0,
                "wfh_applications": 0,
                "hybrid_applications": 0,
                "onsite_applications": 0,
                "successful_applications": 0,
                "failed_applications": 0,
                "remaining_quota": 15,
                "estimated_completion_time": "N/A",
                "last_updated": str(datetime.now())
            }, f, indent=2)

        bot_process = subprocess.Popen([venv_python, 'runAiBot.py'], cwd=BASE_DIR)
        return jsonify({"message": "Bot started successfully! Hunting paid remote internships (Target: 15)...", "pid": bot_process.pid}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/stop', methods=['POST'])
def stop_bot():
    global bot_process
    try:
        if bot_process and bot_process.poll() is None:
            bot_process.send_signal(signal.SIGINT)
            try:
                bot_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                bot_process.kill()
            bot_process = None

        # Call pkill chromedriver to be 100% clean
        subprocess.call(["pkill", "-f", "chromedriver"])

        # Update status file
        os.makedirs("logs", exist_ok=True)
        with open(STATUS_FILE, "w", encoding="utf-8") as f:
            json.dump({
                "status": "stopped",
                "browser_status": "closed",
                "current_application_step": "Stopped by user",
                "last_updated": str(datetime.now())
            }, f, indent=2)

        return jsonify({"message": "Bot and browser automation stopped successfully."}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/applied-jobs', methods=['GET'])
def get_applied_jobs():
    try:
        jobs = []
        csv_path = os.path.join(PATH, 'all_applied_applications_history.csv')
        if os.path.exists(csv_path):
            with open(csv_path, 'r', encoding='utf-8', errors='ignore') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    title = (row.get('Title') or '').strip()
                    if not title:
                        continue
                    job_type = 'Internship' if 'intern' in title.lower() else 'Full-Time'
                    jobs.append({
                        'Job_ID': row.get('Job ID', ''),
                        'Title': title,
                        'Company': row.get('Company', ''),
                        'Work_Location': row.get('Work Location', ''),
                        'Work_Style': row.get('Work Style', 'Remote'),
                        'Experience_Required': row.get('Experience required', 'N/A'),
                        'Type': job_type,
                        'Resume': row.get('Resume', 'Tailored Resume'),
                        'HR_Name': row.get('HR Name', ''),
                        'HR_Link': row.get('HR Link', ''),
                        'Connect_Request': row.get('Connect Request', ''),
                        'Job_Link': row.get('Job Link', ''),
                        'External_Job_link': row.get('External Job link', ''),
                        'Date_Posted': row.get('Date Posted', ''),
                        'Date_Applied': row.get('Date Applied', '')
                    })
        # Return newest applied first!
        jobs_reversed = list(reversed(jobs))
        resp = jsonify(jobs_reversed)
        resp.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
        resp.headers["Pragma"] = "no-cache"
        resp.headers["Expires"] = "0"
        return resp
    except FileNotFoundError:
        return jsonify({"error": "No applications history found"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/summary', methods=['GET'])
def get_summary():
    try:
        stats = compute_csv_stats()
        resp = jsonify({
            "total_applications": stats["total"],
            "internships": stats["internships"],
            "full_time_jobs": stats["fulltime"],
            "remote": stats["remote"],
            "hybrid": stats["hybrid"],
            "onsite": stats["onsite"]
        })
        resp.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
        return resp
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/applied-jobs/<job_id>', methods=['PUT'])
def update_applied_date(job_id):
    try:
        data = []
        csvPath = PATH + 'all_applied_applications_history.csv'
        if not os.path.exists(csvPath):
            return jsonify({"error": f"CSV file not found at {csvPath}"}), 404
            
        with open(csvPath, 'r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            fieldNames = reader.fieldnames
            found = False
            for row in reader:
                if row.get('Job ID') == job_id:
                    row['Date Applied'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    found = True
                data.append(row)
        
        if not found:
            return jsonify({"error": f"Job ID {job_id} not found"}), 404

        with open(csvPath, 'w', encoding='utf-8', newline='') as file:
            writer = csv.DictWriter(file, fieldnames=fieldNames)
            writer.writeheader()
            writer.writerows(data)
        
        return jsonify({"message": "Date Applied updated successfully"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5001))
    print(f"Starting Dashboard UI at http://localhost:{port}")
    app.run(debug=True, port=port)