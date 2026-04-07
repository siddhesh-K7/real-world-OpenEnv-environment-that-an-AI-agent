import asyncio
import os
import argparse
import textwrap
import json
from typing import List, Optional
from openai import OpenAI
import httpx

# Configuration
API_BASE_URL = os.getenv("API_BASE_URL", "<your-active-endpoint>")
MODEL_NAME = os.getenv("MODEL_NAME", "<your-active-model>")
HF_TOKEN = os.getenv("HF_TOKEN")
LOCAL_IMAGE_NAME = os.getenv("LOCAL_IMAGE_NAME")

ENV_URL = os.getenv("PING_URL", "http://localhost:7860")
BENCHMARK = "customer_support_v1"

MAX_STEPS = 8
MAX_TOTAL_REWARD = 1.0  # Each task totals 1.0 reward
SUCCESS_THRESHOLD = 0.8

SYSTEM_PROMPT = textwrap.dedent(
    """
    You are an AI Support Agent. Your goal is to triage customer tickets.
    Available actions:
    1. Categorize: {"action_type": "categorize", "category": "...", "priority": "low/medium/high/critical"}
    2. Respond: {"action_type": "respond", "response_text": "..."}
    3. Escalate: {"action_type": "escalate", "escalation_reason": "..."}
    4. Close: {"action_type": "close"}

    Categories: "Account Security", "Technical Support", "Billing", "General Inquiry".
    
    You must respond with valid JSON representing exactly one action. 
    Example: {"action_type": "categorize", "category": "Account Security", "priority": "high"}
    """
).strip()

def log_start(task: str, env: str, model: str) -> None:
    print(f"[START] task={task} env={env} model={model}", flush=True)

def log_step(step: int, action: str, reward: float, done: bool, error: Optional[str]) -> None:
    error_val = error if error else "null"
    done_val = str(done).lower()
    print(
        f"[STEP] step={step} action={action} reward={reward:.2f} done={done_val} error={error_val}",
        flush=True,
    )

def log_end(success: bool, steps: int, score: float, rewards: List[float]) -> None:
    rewards_str = ",".join(f"{r:.2f}" for r in rewards)
    print(f"[END] success={str(success).lower()} steps={steps} score={score:.3f} rewards={rewards_str}", flush=True)

async def get_action_from_model(client: OpenAI, observation: dict, history: list) -> dict:
    prompt = f"Observation: {json.dumps(observation)}\nTask: Resolve this ticket."
    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"}
        )
        return json.loads(response.choices[0].message.content)
    except Exception as e:
        import traceback
        print(f"[DEBUG] Model error: {e}")
        traceback.print_exc()
        return {"action_type": "close"}

class MockAgent:
    """A deterministic mock agent for reproducible baseline tests."""
    def __init__(self, task_name: str):
        self.task_name = task_name
        self.step_idx = 0

    def step(self, obs: dict) -> dict:
        self.step_idx += 1
        if self.task_name == "triage_easy":
            if self.step_idx == 1:
                return {"action_type": "categorize", "category": "Account Security", "priority": "high"}
            return {"action_type": "close"}
        elif self.task_name == "triage_medium":
            if self.step_idx == 1:
                return {"action_type": "categorize", "category": "Technical Support", "priority": "high"}
            elif self.step_idx == 2:
                return {"action_type": "respond", "response_text": "We are investigating the technical issue."}
            return {"action_type": "close"}
        elif self.task_name == "triage_hard":
            if self.step_idx == 1:
                return {"action_type": "categorize", "category": "Billing", "priority": "critical"}
            elif self.step_idx == 2:
                return {"action_type": "escalate"}
            elif self.step_idx == 3:
                return {"action_type": "respond", "response_text": "I apologize. We will fix the billing issue and refund."}
            return {"action_type": "close"}
        return {"action_type": "close"}

async def main():
    parser = argparse.ArgumentParser(description="Run inference on Customer Support OpenEnv.")
    parser.add_argument("--mock", action="store_true", help="Use deterministic mock agent instead of Gemini")
    parser.add_argument("--task", type=str, default=os.getenv("OPENENV_TASK", "triage_easy"), help="Task ID to run")
    args = parser.parse_args()

    client = None
    if not args.mock:
        client = OpenAI(base_url=API_BASE_URL, api_key=HF_TOKEN or "dummy-key")
    
    mock_agent = MockAgent(args.task) if args.mock else None

    rewards = []
    steps_taken = 0
    success = False
    
    model_identifier = "mock-agent" if args.mock else MODEL_NAME
    log_start(task=args.task, env=BENCHMARK, model=model_identifier)
    
    async with httpx.AsyncClient() as http_client:
        try:
            # We send a dict with just action when using generic action in StepRequest
            # Or the server might expect { "action": ... } depending on the openenv server.
            # Using OpenEnv create_fastapi_app standard:
            resp = await http_client.post(f"{ENV_URL}/reset", json={"task_id": args.task}, timeout=10.0)
            res = resp.json()
            obs = res["observation"]
            done = res.get("done", False)  # in case it's missing in root, openenv-core sometimes puts it in obs
            if "done" in obs: done = obs["done"]
            
            for step in range(1, MAX_STEPS + 1):
                if done:
                    break
                
                if args.mock:
                    action_dict = mock_agent.step(obs)
                else:
                    action_dict = await get_action_from_model(client, obs, [])
                
                # openenv_core StepRequest is {"action": { ... }}
                resp = await http_client.post(f"{ENV_URL}/step", json={"action": action_dict}, timeout=10.0)
                res = resp.json()
                
                obs = res["observation"]
                reward = res.get("reward", 0.0)
                done = res.get("done", False)
                if "reward" in obs: reward = obs["reward"]
                if "done" in obs: done = obs["done"]
                
                rewards.append(reward)
                steps_taken = step
                
                log_step(step=step, action=json.dumps(action_dict), reward=reward, done=done, error=None)
                
                if done:
                    break
            
            total_reward = sum(rewards)
            score = min(max(total_reward / MAX_TOTAL_REWARD, 0.0), 1.0)
            success = score >= SUCCESS_THRESHOLD
            
            log_end(success=success, steps=steps_taken, score=score, rewards=rewards)
            
        except Exception as e:
            print(f"[DEBUG] Error during inference: {e}")
            log_end(success=False, steps=steps_taken, score=0.0, rewards=rewards)

if __name__ == "__main__":
    asyncio.run(main())
