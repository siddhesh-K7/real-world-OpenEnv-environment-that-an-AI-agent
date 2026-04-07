import os
import uvicorn
from openenv_core import create_fastapi_app
from environment import SupportTriageEnv
from models import Action, Observation

_global_env = SupportTriageEnv()

app = create_fastapi_app(
    env=lambda: _global_env,
    action_cls=Action,
    observation_cls=Observation
)

if __name__ == "__main__":
    port = int(os.getenv("PORT", 7860))
    uvicorn.run(app, host="0.0.0.0", port=port)
