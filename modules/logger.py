import os
import time
from datetime import datetime

class ActivityLogger:
    def __init__(self, log_file="activity_log.txt", debounce_seconds=3):
        self.log_file = log_file
        self.debounce_seconds = debounce_seconds
        self.last_logs = {} # message -> timestamp
        
        # Create directory if it doesn't exist
        log_dir = os.path.dirname(self.log_file)
        if log_dir and not os.path.exists(log_dir):
            os.makedirs(log_dir)

    def log(self, message):
        """
        Log a message with a timestamp if it hasn't been logged recently.
        """
        now = time.time()
        
        # Debounce: Don't log the same message too often
        if message in self.last_logs:
            if now - self.last_logs[message] < self.debounce_seconds:
                return False
        
        self.last_logs[message] = now
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"{timestamp} - {message}\n"
        
        try:
            with open(self.log_file, "a", encoding="utf-8") as f:
                f.write(log_entry)
            print(f"LOG: {log_entry.strip()}")
            return True
        except Exception as e:
            print(f"Error writing to log: {e}")
            return False
