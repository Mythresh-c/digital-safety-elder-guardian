import datetime
import numpy as np
from utils.types import Profile
import datetime

class ProfilerAgent:
    def __init__(self):
        self.name = "Profiler"
        self.logs = []
        
    def log(self, message):
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        formatted = f"[{timestamp}] [{self.name}]: {message}"
        self.logs.append(formatted)
        print(formatted)
        return formatted

    def run(self, history_data) -> Profile:
        self.logs = []
        
        valid_days = [d for d in history_data if d]
        num_days = len(history_data)
        
        # Explicit Learning Mode Support
        if num_days < 3:
            self.log(f"Insufficient data for robust profiling (History: {num_days} days). Learning mode active.")
            return Profile(0, 0, 0, 0, num_days, True)
            
        # Activity Stats
        counts = [len(d) for d in history_data]
        avg_count = np.mean(counts)
        raw_std_count = np.std(counts)
        
        # Enforce Minimum Standard Deviation (Robustness)
        # Prevents division by zero and hypersensitivity to small variations
        std_count = max(raw_std_count, 5.0)
        
        if raw_std_count < 5.0:
            self.log(f"Activity variance too low ({raw_std_count:.2f}). Enforcing minimum std dev of 5.0 for robustness.")
        
        # Start Time Stats
        start_minutes = []
        for day in history_data:
            if day:
                st_time = datetime.datetime.strptime(day[0]['timestamp'], "%Y-%m-%d %H:%M:%S")
                start_minutes.append(st_time.hour * 60 + st_time.minute)
        
        if start_minutes:
            avg_start = np.mean(start_minutes)
            raw_std_start = np.std(start_minutes)
            
            # Enforce Minimum Standard Deviation for Time
            std_start = max(raw_std_start, 15.0)
            
            if raw_std_start < 15.0:
                self.log(f"Start time variance too low ({raw_std_start:.2f}m). Enforcing minimum std dev of 15.0m.")
        else:
            avg_start = 0
            std_start = 15.0 # Default safe value
            
        self.log(f"Profile built from {num_days} days of history.")
        self.log(f"Baseline Activity: {avg_count:.1f} ± {std_count:.1f}")
        
        avg_time_str = (datetime.datetime.min + datetime.timedelta(minutes=int(avg_start))).strftime('%H:%M')
        self.log(f"Baseline Start Time: {avg_time_str} ± {std_start:.1f} min")
        
        return Profile(
            avg_activity=avg_count,
            std_activity=std_count,
            avg_start_minutes=avg_start,
            std_start_minutes=std_start,
            valid_days=num_days,
            is_learning=False
        )
