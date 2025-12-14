from utils.types import DailySummary, Profile, RiskAssessment
import datetime

class GuardianAgent:
    def __init__(self):
        self.name = "Guardian"
        self.logs = []
        
    def log(self, message):
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        formatted = f"[{timestamp}] [{self.name}]: {message}"
        self.logs.append(formatted)
        print(formatted)
        return formatted

    def run(self, summary: DailySummary, profile: Profile) -> RiskAssessment:
        self.logs = []
        
        # C. Learning Mode Safety
        if profile.is_learning:
            self.log("System is calibrating (Learning Mode). Anomaly detection suppressed.")
            return RiskAssessment("Low", 0, 0, [], "System in learning phase.", "System is currently building a baseline profile.")
            
        anomalies = []
        risk_level = "Low"
        
        # 1. Activity Z-Score Calculation
        if profile.std_activity > 0:
            z_activity = (summary.activity_count - profile.avg_activity) / profile.std_activity
        else:
            z_activity = 0 
            
        self.log(f"Activity Z-Score: {z_activity:.2f}")
        
        # 2. Start Time Z-Score Calculation
        z_start = 0
        if summary.start_time_minutes is not None:
            if profile.std_start_minutes > 0:
                z_start = (summary.start_time_minutes - profile.avg_start_minutes) / profile.std_start_minutes
            self.log(f"Start Time Z-Score: {z_start:.2f}")
        else:
            self.log("No start time (Silence). Skipping start time Z-score.")

        # A. Statistically Realistic Thresholds
        # Activity Drop Logic
        if z_activity < -2.5:
            anomalies.append("Significant drop in activity")
            risk_level = "High"
        elif z_activity < -1.5:
            anomalies.append("Moderate drop in activity")
            risk_level = "Medium" if risk_level == "Low" else risk_level
            
        # Late Start Logic (Positive Z-score means later)
        if z_start > 2.5:
            anomalies.append("Significantly late start")
            risk_level = "High"
        elif z_start > 1.5:
            anomalies.append("Moderately late start")
            risk_level = "Medium" if risk_level == "Low" else risk_level
            
        # B. "Stopped Early" Intelligence
        # If activity ends before 5:00 PM (17:00), flag anomaly
        # NOTE:
        # End-time anomaly currently uses a safety threshold.
        # Future iteration will profile end_time statistically (Z-score),
        # similar to start_time, once sufficient variance data is available.
        if summary.end_time_minutes is not None:
            if summary.end_time_minutes < 17 * 60:
                anomalies.append("Activity stopped unusually early (before 5 PM)")
                if risk_level == "Low":
                    risk_level = "Medium"
                elif risk_level == "Medium":
                    risk_level = "High"
                self.log(f"Early stop detected at {summary.end_time.strftime('%H:%M')}.")

        # Silence Override (Absolute Rule)
        if summary.activity_count == 0:
            anomalies.append("Total silence detected")
            risk_level = "High"
            
        reasoning = "; ".join(anomalies) if anomalies else "Behavior consistent with profile."
        self.log(f"Risk Classification: {risk_level} ({reasoning})")
        
        # Generate Causal Explanation
        causal_parts = []
        if summary.activity_count == 0:
            causal_parts.append("No activity detected today")
        else:
            # Wake up explanation
            if abs(z_start) > 1.5:
                causal_parts.append(f"Wake-up time deviated by {z_start:+.1f}σ from learned baseline")
            else:
                causal_parts.append("Wake-up time within normal range")
                
            # Activity explanation
            if z_activity < -1.5:
                causal_parts.append(f"Activity volume dropped by {abs(z_activity):.1f}σ")
            else:
                causal_parts.append("Activity volume stable")
                
        causal_explanation = "Why: " + "; ".join(causal_parts) + "."
        
        return RiskAssessment(risk_level, z_activity, z_start, anomalies, reasoning, causal_explanation)
