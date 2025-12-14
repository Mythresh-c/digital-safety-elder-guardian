from utils.types import RiskAssessment
import datetime

class LiaisonAgent:
    def __init__(self):
        self.name = "Liaison"
        self.logs = []
        
    def log(self, message):
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        formatted = f"[{timestamp}] [{self.name}]: {message}"
        self.logs.append(formatted)
        print(formatted)
        return formatted

    def run(self, risk_assessment: RiskAssessment) -> str:
        self.logs = []
        
        level = risk_assessment.level
        anomalies = risk_assessment.anomalies
        reasoning = risk_assessment.reasoning
        
        message = ""
        
        # A. Learning Mode Messaging
        if reasoning == "System in learning phase.":
            message = "System is currently learning daily routines. Calibration in progress — no alerts will be raised yet."
            self.log(f"Generated Learning Mode message: \"{message}\"")
            return message
        
        # B. Emotion-Aware Messaging
        if level == "Low":
            # Reassurance
            message = "All looks normal today. Mum is active and following her usual routine."
        elif level == "Medium":
            # Gentle Awareness
            reasons_str = ", ".join(anomalies).lower()
            message = f"Just a gentle note: We noticed {reasons_str}. It might be worth a quick check-in to see how she's doing."
        else: # High
            # Clear Call to Action
            reasons_str = ", ".join(anomalies).lower()
            message = f"Alert: We detected {reasons_str}. This is a significant deviation from her norm. Please check in immediately."
            
        self.log(f"Generated message for {level} risk: \"{message}\"")
        return message
