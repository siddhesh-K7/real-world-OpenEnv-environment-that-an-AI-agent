import httpx
import asyncio
import sys
import os

# Ensure we can import from the current directory
sys.path.append(os.getcwd())

API_URL = "http://localhost:7860"

async def test_state_machine():
    print("--- Starting State Machine Verification ---")
    
    async with httpx.AsyncClient() as client:
        # 1. Reset (Initializes random state)
        print("\n[Action] Resetting environment...")
        try:
            resp = await client.post(f"{API_URL}/reset")
            res = resp.json()
            print(f"[Status] Initial Observation: {res['observation']['subject']}")
            print(f"[Status] Ticket ID: {res['observation']['ticket_id']}")
        except Exception as e:
            print(f"[Error] Failed to connect to server: {e}")
            print("Make sure the server is running (python server.py)")
            return

        # 2. Get State
        print("\n[Action] Getting current internal state...")
        resp = await client.get(f"{API_URL}/state")
        state = resp.json()
        print(f"[Status] Task ID: {state['task_id']}")
        print(f"[Status] Step count: {state['step_count']}")

        # 3. Step (Update state via user input)
        print("\n[Action] Sending 'categorize' action...")
        action = {
            "action_type": "categorize",
            "category": "Account Security",
            "priority": "high"
        }
        resp = await client.post(f"{API_URL}/step", json=action)
        res = resp.json()
        print(f"[Status] Updated Observation history: {res['observation']['history']}")
        print(f"[Status] Reward: {res['reward']}")
        
        # 4. Get State again
        print("\n[Action] Verifying state update...")
        resp = await client.get(f"{API_URL}/state")
        state = resp.json()
        print(f"[Status] New Step count: {state['step_count']}")
        print(f"[Status] Metadata: {state['metadata']}")

    print("\n--- Verification Complete ---")

if __name__ == "__main__":
    asyncio.run(test_state_machine())
