import json
import random
import datetime
import os

def generate_synthetic_data(filepath="activity_data.json"):
    data = {}
    base_date = datetime.date(2023, 1, 1)
    
    for day_num in range(1, 31):
        date_str = (base_date + datetime.timedelta(days=day_num-1)).strftime("%Y-%m-%d")
        activities = []
        
        if day_num <= 27:
            wake_hour = 8
            wake_minute = random.randint(0, 15)
            num_activities = random.randint(8, 12)
        elif day_num == 28:
            wake_hour = 10
            wake_minute = random.randint(30, 59)
            num_activities = random.randint(3, 5)
        elif day_num == 29:
            wake_hour = None
            num_activities = 0
        else:
            wake_hour = 9
            wake_minute = random.randint(0, 30)
            num_activities = random.randint(4, 6)
            
        if num_activities > 0:
            current_time = datetime.datetime.strptime(f"{date_str} {wake_hour:02d}:{wake_minute:02d}", "%Y-%m-%d %H:%M")
            activities.append({
                "timestamp": current_time.strftime("%Y-%m-%d %H:%M:%S"),
                "event": "Wake up"
            })
            
            possible_events = ["Kettle on", "TV usage", "Phone activity", "Door sensor", "Kitchen light"]
            
            for _ in range(num_activities - 1):
                gap = random.randint(30, 120)
                current_time += datetime.timedelta(minutes=gap)
                if current_time.date() > datetime.datetime.strptime(date_str, "%Y-%m-%d").date():
                    break
                
                activities.append({
                    "timestamp": current_time.strftime("%Y-%m-%d %H:%M:%S"),
                    "event": random.choice(possible_events)
                })
                
        data[str(day_num)] = activities
        
    if os.path.dirname(filepath):
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, "w") as f:
        json.dump(data, f, indent=2)

if __name__ == "__main__":
    generate_synthetic_data()
