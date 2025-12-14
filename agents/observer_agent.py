import datetime
from utils.types import DailySummary
import datetime

class ObserverAgent:
    def __init__(self):
        self.name = "Observer"
        self.logs = []
        
    def log(self, message):
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        formatted = f"[{timestamp}] [{self.name}]: {message}"
        self.logs.append(formatted)
        print(formatted)
        return formatted

    def run(self, day_data, day_id="Unknown") -> DailySummary:
        self.logs = [] # Clear logs for new run
        
        if not day_data:
            self.log("No activity detected today (Silence).")
            return DailySummary(
                day_id=day_id, 
                activity_count=0, 
                start_time=None, 
                end_time=None, 
                start_time_minutes=None,
                end_time_minutes=None
            )
            
        count = len(day_data)
        first_event = day_data[0]
        last_event = day_data[-1]
        
        start_time = datetime.datetime.strptime(first_event['timestamp'], "%Y-%m-%d %H:%M:%S")
        end_time = datetime.datetime.strptime(last_event['timestamp'], "%Y-%m-%d %H:%M:%S")
        
        start_minutes = start_time.hour * 60 + start_time.minute
        end_minutes = end_time.hour * 60 + end_time.minute
        
        self.log(f"Processed {count} raw events for Day {day_id}.")
        self.log(f"First activity: {start_time.strftime('%H:%M')}, Last activity: {end_time.strftime('%H:%M')}.")
        
        return DailySummary(
            day_id=day_id,
            activity_count=count,
            start_time=start_time,
            end_time=end_time,
            start_time_minutes=start_minutes,
            end_time_minutes=end_minutes
        )
