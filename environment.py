import uuid
import random
from typing import Dict, Any, Optional, List
from openenv_core import Environment
from models import Observation, Action, ActionType, Reward, TicketStatus, Priority, EnvState
from tasks import TASKS

class SupportTriageEnv(Environment[Action, Observation, EnvState]):
    def __init__(self):
        super().__init__()
        self.task_id = "triage_easy"
        self.current_step = 0
        self.max_steps = 8
        self.state_data = {}
        self.done = False
        self.ticket_id = ""
        self.last_action_error = None

    def reset(self, seed: Optional[int] = None, episode_id: Optional[str] = None, task_id: Optional[str] = None, **kwargs) -> Observation:
        """Reset the environment to a fresh state for a given task."""
        if task_id and task_id in TASKS:
            self.task_id = task_id
        else:
            # Pick a random task if none provided
            self.task_id = random.choice(list(TASKS.keys()))
        
        task_info = TASKS.get(self.task_id)
        self.ticket_id = f"TKT-{uuid.uuid4().hex[:6].upper()}"
        self.current_step = 0
        self.state_data = {
            "categorized": False,
            "prioritized": False,
            "responded": False,
            "escalated": False,
            "history": []
        }
        self.done = False
        self.last_action_error = None
        
        obs = Observation(
            ticket_id=self.ticket_id,
            subject=task_info["subject"],
            body=task_info["body"],
            history=[],
            current_status=TicketStatus.OPEN,
            reward=0.0,
            done=False
        )
        return obs

    def step(self, action: Action, timeout_s: Optional[float] = None, **kwargs) -> Observation:
        """Execute one step in the environment."""
        if self.done:
            obs = self._get_current_obs()
            obs.reward = 0.0
            obs.done = True
            return obs
            
        self.current_step += 1
        task_info = TASKS.get(self.task_id)
        grader = task_info["grader"]
        
        # Calculate reward for this step
        reward_value = grader.score_step(action, self.state_data)
        
        # Check if task is finished
        self.done = grader.is_done(action, self.state_data) or self.current_step >= self.max_steps
        
        # Update history
        action_desc = f"{action.action_type.value}"
        if action.category: action_desc += f"({action.category})"
        if action.priority: action_desc += f"({action.priority.value})"
        self.state_data["history"].append(action_desc)
        
        obs = self._get_current_obs(action)
        obs.reward = reward_value
        obs.done = self.done
        return obs

    def _get_current_obs(self, action: Optional[Action] = None) -> Observation:
        task_info = TASKS.get(self.task_id)
        return Observation(
            ticket_id=self.ticket_id,
            subject=task_info["subject"],
            body=task_info["body"],
            history=self.state_data.get("history", []),
            current_status=TicketStatus.RESOLVED if self.done else TicketStatus.OPEN,
            current_category=action.category if action and action.category else None,
            current_priority=action.priority if action and action.priority else None,
            last_action_error=self.last_action_error
        )

    @property
    def state(self) -> EnvState:
        """Return the current internal state of the environment."""
        return EnvState(
            task_id=self.task_id,
            step_count=self.current_step,
            ticket_id=self.ticket_id,
            done=self.done,
            metadata=self.state_data
        )

    def close(self):
        """Cleanup resources."""
        pass
