import abc
from typing import Dict, Any, List, Optional
from models import Action, Observation, ActionType, Priority

class TaskGrader(abc.ABC):
    @abc.abstractmethod
    def score_step(self, action: Action, current_state: Dict[str, Any]) -> float:
        pass
    
    @abc.abstractmethod
    def is_done(self, action: Action, current_state: Dict[str, Any]) -> bool:
        pass

class EasyGrader(TaskGrader):
    def score_step(self, action: Action, current_state: Dict[str, Any]) -> float:
        reward = 0.0
        print(f"[DEBUG] EasyGrader score_step - type: [{action.action_type}], cat: [{action.category}], prio: [{action.priority}]")
        print(f"[DEBUG] Comparing: cat [{action.category}] == [Account Security], prio [{action.priority}] == [{Priority.HIGH}]")
        if action.action_type == ActionType.CATEGORIZE:
            if action.category == "Account Security" and not current_state.get("categorized"):
                print("[DEBUG] Matched category!")
                reward += 0.5
                current_state["categorized"] = True
            if action.priority == Priority.HIGH and not current_state.get("prioritized"):
                print("[DEBUG] Matched priority!")
                reward += 0.5
                current_state["prioritized"] = True
        return reward

    def is_done(self, action: Action, current_state: Dict[str, Any]) -> bool:
        return action.action_type == ActionType.CLOSE or (current_state.get("categorized") and current_state.get("prioritized"))

class MediumGrader(TaskGrader):
    def score_step(self, action: Action, current_state: Dict[str, Any]) -> float:
        reward = 0.0
        if action.action_type == ActionType.CATEGORIZE:
            if action.category == "Technical Support" and not current_state.get("categorized"):
                reward += 0.3
                current_state["categorized"] = True
            if action.priority == Priority.HIGH and not current_state.get("prioritized"):
                reward += 0.3
                current_state["prioritized"] = True
        if action.action_type == ActionType.RESPOND:
            if action.response_text and any(word in action.response_text.lower() for word in ["technical", "investigating", "sorry", "help"]):
                if not current_state.get("responded"):
                    reward += 0.4
                    current_state["responded"] = True
        return reward

    def is_done(self, action: Action, current_state: Dict[str, Any]) -> bool:
        return action.action_type == ActionType.CLOSE or (current_state.get("categorized") and current_state.get("responded"))

class HardGrader(TaskGrader):
    def score_step(self, action: Action, current_state: Dict[str, Any]) -> float:
        reward = 0.0
        if action.action_type == ActionType.CATEGORIZE:
            if action.category == "Billing" and not current_state.get("categorized"):
                reward += 0.2
                current_state["categorized"] = True
            if action.priority == Priority.CRITICAL and not current_state.get("prioritized"):
                reward += 0.2
                current_state["prioritized"] = True
        if action.action_type == ActionType.ESCALATE:
            if not current_state.get("escalated"):
                reward += 0.3
                current_state["escalated"] = True
        if action.action_type == ActionType.RESPOND:
            if action.response_text and any(word in action.response_text.lower() for word in ["refund", "apologize", "billing", "fix"]):
                if not current_state.get("responded"):
                    reward += 0.3
                    current_state["responded"] = True
        return reward

    def is_done(self, action: Action, current_state: Dict[str, Any]) -> bool:
        return action.action_type == ActionType.CLOSE or (current_state.get("categorized") and current_state.get("escalated") and current_state.get("responded"))

TASKS = {
    "triage_easy": {
        "subject": "Password Reset",
        "body": "I forgot my password, can you help? I need to log in to my bank account immediately.",
        "grader": EasyGrader()
    },
    "triage_medium": {
        "subject": "App crashes on login",
        "body": "Whenever I enter my email and hit enter on the login screen, the app closes instantly. Using iPhone 14 Pro Max. Help!",
        "grader": MediumGrader()
    },
    "triage_hard": {
        "subject": "Double charge on my card",
        "body": "I see two charges of $49.99 on my statement for last month. This is unacceptable! I want a refund now and an investigation into why this happened.",
        "grader": HardGrader()
    }
}
