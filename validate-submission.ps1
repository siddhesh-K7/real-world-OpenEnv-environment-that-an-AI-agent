# Configuration
$ProjectDir = "."
$EnvYaml = "openenv.yaml"
$Dockerfile = "Dockerfile"

Write-Host "--- Starting OpenEnv Submission Validation ---" -ForegroundColor Cyan

# 1. Check for required files
Write-Host "[1/4] Checking for required files..."
$RequiredFiles = @("$EnvYaml", "$Dockerfile", "requirements.txt", "server.py", "environment.py", "models.py", "tasks.py", "inference.py")

foreach ($file in $RequiredFiles) {
    if (-not (Test-Path "$ProjectDir/$file")) {
        Write-Host "[ERROR] Missing required file: $file" -ForegroundColor Red
        exit 1
    } else {
        Write-Host "[OK] Found $file" -ForegroundColor Green
    }
}

# 2. Validate openenv.yaml
Write-Host "[2/4] Validating $EnvYaml..."
if (Get-Command openenv -ErrorAction SilentlyContinue) {
    openenv validate $EnvYaml
} else {
    Write-Host "[WARN] openenv CLI not found. Performing basic syntax check..." -ForegroundColor Yellow
    try {
        # Simple YAML syntax check using Python (preferring .venv if it exists)
        $PythonExe = if (Test-Path ".venv/Scripts/python.exe") { ".venv/Scripts/python.exe" } else { "python" }
        & $PythonExe -c "import yaml; yaml.safe_load(open('$EnvYaml'))"
        Write-Host "[OK] YAML syntax is valid." -ForegroundColor Green
    } catch {
        Write-Host "[ERROR] Invalid YAML syntax" -ForegroundColor Red
        exit 1
    }
}

# 3. Check for mandatory fields in openenv.yaml
Write-Host "[3/4] Checking mandatory fields in $EnvYaml..."
$MandatoryFields = @("name", "version", "environment_class", "tasks")
$YamlContent = Get-Content $EnvYaml -Raw

foreach ($field in $MandatoryFields) {
    if ($YamlContent -notmatch $field) {
        Write-Host "[ERROR] Mandatory field '$field' missing in $EnvYaml" -ForegroundColor Red
        exit 1
    }
}
Write-Host "[OK] All mandatory fields present." -ForegroundColor Green

# 4. Final summary
Write-Host "[4/4] Validation complete." -ForegroundColor Cyan
Write-Host "--- Submission is ready for evaluation! ---" -ForegroundColor Cyan
