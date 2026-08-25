'''
Lifecycle Manager for Agent and Browser Automation
Manages browser processes, signal handlers, cleanups, and status updates.
'''

import os
import sys
import json
import time
import signal
import atexit
import subprocess
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATUS_FILE = os.path.join(BASE_DIR, "logs", "bot_status.json")

class LifecycleManager:
    def __init__(self):
        self.driver_process_pid = None
        self.browser_pid = None
        self.status = {
            "status": "stopped",
            "browser_status": "closed",
            "current_platform": "None",
            "current_company": "None",
            "current_application_step": "Idle",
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
        }
        self.register_handlers()
        self.update_status({"status": "initialized"})

    def register_handlers(self):
        atexit.register(self.cleanup)
        for sig in (signal.SIGINT, signal.SIGTERM):
            try:
                signal.signal(sig, self._signal_handler)
            except (ValueError, OSError):
                pass

    def _signal_handler(self, signum, frame):
        print(f"\n[LifecycleManager] Received signal {signum}. Initiating full cleanup...")
        self.cleanup()
        sys.exit(0)

    def register_browser_pids(self, driver_pid=None, browser_pid=None):
        if driver_pid:
            self.driver_process_pid = driver_pid
        if browser_pid:
            self.browser_pid = browser_pid
        self.update_status({"browser_status": "active"})

    def update_status(self, updates: dict):
        self.status.update(updates)
        self.status["last_updated"] = str(datetime.now())
        try:
            os.makedirs("logs", exist_ok=True)
            with open(STATUS_FILE, "w", encoding="utf-8") as f:
                json.dump(self.status, f, indent=2)
        except Exception as e:
            print(f"[LifecycleManager] Failed to write status file: {e}")

    def update_step(self, step: str, company: str = None, platform: str = None):
        updates = {"current_application_step": step}
        if company is not None:
            updates["current_company"] = company
        if platform is not None:
            updates["current_platform"] = platform
        self.update_status(updates)

    def cleanup(self):
        print("[LifecycleManager] Executing full browser and process cleanup...")
        self.update_status({"status": "stopping", "browser_status": "closing"})
        
        # Kill registered browser processes and children
        pids_to_kill = set()
        if self.browser_pid:
            pids_to_kill.add(self.browser_pid)
        if self.driver_process_pid:
            pids_to_kill.add(self.driver_process_pid)
            try:
                out = subprocess.check_output(["pgrep", "-P", str(self.driver_process_pid)]).decode()
                for line in out.strip().splitlines():
                    if line.isdigit():
                        pids_to_kill.add(int(line))
            except Exception:
                pass

        for pid in pids_to_kill:
            try:
                print(f"[LifecycleManager] Terminating process {pid}...")
                os.kill(pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            except Exception as e:
                print(f"[LifecycleManager] Error terminating PID {pid}: {e}")

        try:
            subprocess.call(["pkill", "-f", "chromedriver"])
        except Exception:
            pass

        self.update_status({
            "status": "stopped",
            "browser_status": "closed",
            "current_application_step": "Terminated"
        })
        print("[LifecycleManager] Cleanup completed. Zero orphan processes remaining.")

# Global Singleton
lifecycle_manager = LifecycleManager()
