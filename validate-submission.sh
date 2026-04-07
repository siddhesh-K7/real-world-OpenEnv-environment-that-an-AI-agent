#!/bin/bash

# Configuration
PROJECT_DIR="."
ENV_YAML="openenv.yaml"
DOCKERFILE="Dockerfile"

echo "--- Starting OpenEnv Submission Validation ---"

# 1. Check for required files
echo "[1/4] Checking for required files..."
REQUIRED_FILES=("$ENV_YAML" "$DOCKERFILE" "requirements.txt" "server.py" "environment.py" "models.py" "tasks.py" "inference.py")

for file in "${REQUIRED_FILES[@]}"; do
    if [ ! -f "$PROJECT_DIR/$file" ]; then
        echo "[ERROR] Missing required file: $file"
        exit 1
    else
        echo "[OK] Found $file"
    fi
done

# 2. Validate openenv.yaml
echo "[2/4] Validating $ENV_YAML..."
# If openenv cli is not installed, we can check basic fields with grep/python
if command -v openenv &> /dev/null; then
    openenv validate $ENV_YAML
else
    echo "[WARN] openenv CLI not found. Performing basic syntax check..."
    python -c "import yaml; yaml.safe_load(open('$ENV_YAML'))" || { echo "[ERROR] Invalid YAML syntax"; exit 1; }
    echo "[OK] YAML syntax is valid."
fi

# 3. Check for mandatory fields in openenv.yaml
echo "[3/4] Checking mandatory fields in $ENV_YAML..."
MANDATORY_FIELDS=("name" "version" "environment_class" "tasks")
for field in "${MANDATORY_FIELDS[@]}"; do
    if ! grep -q "$field" "$ENV_YAML"; then
        echo "[ERROR] Mandatory field '$field' missing in $ENV_YAML"
        exit 1
    fi
done
echo "[OK] All mandatory fields present."

# 4. Final summary
echo "[4/4] Validation complete."
echo "--- Submission is ready for evaluation! ---"
