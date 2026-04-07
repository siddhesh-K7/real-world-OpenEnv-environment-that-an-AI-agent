# Customer Support OpenEnv Environment

A production-ready OpenEnv environment for training and evaluating AI agents on customer support triage tasks.

## Overview

This environment simulates a support ticketing system where an AI agent acts as a Support Triage specialist. The agent's goal is to:
1.  **Categorize** the ticket (Account Security, Technical Support, Billing, etc.)
2.  **Assign Priority** (Low, Medium, High, Critical)
3.  **Draft a Response** or **Escalate** if necessary.
4.  **Close** the ticket once resolved.

## State Machine Definition

### Observation
- `ticket_id`: Unique identifier for the case.
- `subject`: The user's subject line.
- `body`: The content of the support request.
- `history`: List of actions taken in the current episode.
- `current_status`: The status of the ticket (`open`, `pending`, `resolved`, `closed`).

### Actions
- `categorize`: Set the category and priority.
- `respond`: Send a text response to the user.
- `escalate`: Send the ticket to a human specialist.
- `close`: Complete the task.

### Rewards
- **Categorization**: +0.3 for correct category and +0.3 for correct priority.
- **Handling**: +0.4 for providing a relevant response or correctly escalating.
- **Goal**: Cumulative reward of 1.0 indicates a perfectly handled ticket.

## Tasks
The environment includes three built-in tasks:
- `triage_easy`: Password Reset (Account Security, High Priority).
- `triage_medium`: App Crash (Technical Support, High Priority).
- `triage_hard`: Double Charge (Billing, Critical Priority).

## Development Setup

### Installation
```bash
pip install -r requirements.txt
```

### Running the Server
```bash
python server.py
```

### Running Baseline Inference
```bash
# Requires OPENAI_API_KEY environment variable
python inference.py
```

### Running Validation
```bash
./validate-submission.sh
```

## Project Structure
- `environment.py`: Core state machine logic.
- `models.py`: Pydantic data models for API and state.
- `tasks.py`: Definitions of tasks and programmatic graders.
- `server.py`: FastAPI implementation of the OpenEnv API.
- `openenv.yaml`: Environment configuration file.
- `Dockerfile`: Deployment configuration for Hugging Face Spaces.
- `inference.py`: Example agent interaction using OpenAI models.
