$ErrorActionPreference = "Stop"

$Repository = "https://github.com/parasharprakhar1397/Genesis.git"
$Branch = "main"
$SourceRoot = $PSScriptRoot
$WorkRoot = Join-Path $env:TEMP ("genesis-github-push-" + [guid]::NewGuid().ToString("N"))
$CloneRoot = Join-Path $WorkRoot "repo"

function Invoke-Git {
    param([string[]]$GitArgs)
    & git @GitArgs
    if ($LASTEXITCODE -ne 0) {
        throw "Git command failed: git $($GitArgs -join ' ')"
    }
}

try {
    Write-Host "`nGENESIS source folder: $SourceRoot"
    Write-Host "This script will NOT modify or delete your original project files."

    if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
        throw "Git is not installed or is not available on PATH."
    }

    foreach ($required in @("genesis", "tests", "run.py", "README.md", "requirements.txt")) {
        if (-not (Test-Path (Join-Path $SourceRoot $required))) {
            throw "Required project item is missing: $required"
        }
    }

    Write-Host "`n[1/6] Creating a temporary working directory..."
    New-Item -ItemType Directory -Path $WorkRoot -Force | Out-Null

    Write-Host "[2/6] Cloning your existing GitHub repository..."
    Invoke-Git @("clone", "--branch", $Branch, $Repository, $CloneRoot)

    Write-Host "[3/6] Copying the current project into the temporary clone..."
    foreach ($file in @("README.md", "requirements.txt", "run.py")) {
        Copy-Item -LiteralPath (Join-Path $SourceRoot $file) -Destination (Join-Path $CloneRoot $file) -Force
    }

    foreach ($folder in @("genesis", "tests")) {
        $sourceFolder = Join-Path $SourceRoot $folder
        $targetFolder = Join-Path $CloneRoot $folder
        New-Item -ItemType Directory -Path $targetFolder -Force | Out-Null

        # Copy Python source/tests only; omit __pycache__, pytest caches and other local artifacts.
        Get-ChildItem -LiteralPath $sourceFolder -File -Recurse |
            Where-Object { $_.Extension -eq ".py" -and $_.FullName -notmatch '[\\/]( __pycache__ | \.pytest_cache )[\\/]' } |
            ForEach-Object {
                $relative = $_.FullName.Substring($sourceFolder.Length).TrimStart('\','/')
                $destination = Join-Path $targetFolder $relative
                New-Item -ItemType Directory -Path (Split-Path $destination) -Force | Out-Null
                Copy-Item -LiteralPath $_.FullName -Destination $destination -Force
            }
    }

    Write-Host "[4/6] Writing a sensible .gitignore..."
    @'
# Python bytecode and caches
__pycache__/
*.py[cod]
.pytest_cache/
.mypy_cache/
.ruff_cache/
.coverage
htmlcov/

# Virtual environments
.venv/
venv/
env/

# Secrets and local configuration
.env
.env.*
!.env.example

# Generated simulation output (keep local, do not commit)
output/*
!output/.gitkeep

# OS and editor files
.DS_Store
Thumbs.db
.vscode/
.idea/
'@ | Set-Content -LiteralPath (Join-Path $CloneRoot ".gitignore") -Encoding utf8

    $outputFolder = Join-Path $CloneRoot "output"
    New-Item -ItemType Directory -Path $outputFolder -Force | Out-Null
    Set-Content -LiteralPath (Join-Path $outputFolder ".gitkeep") -Value "" -Encoding ascii

    Write-Host "[5/6] Running pytest in the temporary clone..."
    Push-Location $CloneRoot
    try {
        if (Get-Command python -ErrorAction SilentlyContinue) {
            & python -m pytest -v
            if ($LASTEXITCODE -ne 0) {
                throw "Tests failed. No commit or push was made."
            }
        } else {
            throw "Python was not found. Install Python or activate your environment before running this script."
        }

        Invoke-Git @("add", "-A")
        Write-Host "`nReview of files staged for commit:"
        Invoke-Git @("status", "--short")

        $changes = & git status --porcelain
        if (-not $changes) {
            Write-Host "`nNo changes detected. GitHub already matches this project snapshot."
            exit 0
        }

        Write-Host "`n[6/6] Committing and pushing..."
        Invoke-Git @("commit", "-m", "Update GENESIS MVP with analysis and test coverage")
        Invoke-Git @("push", "origin", $Branch)

        Write-Host "`nSUCCESS: GENESIS was pushed to GitHub."
        Write-Host "Repository: https://github.com/parasharprakhar1397/Genesis"
        Invoke-Git @("log", "-1", "--oneline")
    }
    finally {
        Pop-Location
    }
}
catch {
    Write-Host "`nSTOPPED: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host "No force-push is used. Your original project folder is untouched."
    Write-Host "Temporary working files, if any, are here: $WorkRoot"
    throw
}

Write-Host "`nTemporary clone retained at: $WorkRoot"
Write-Host "You can delete that temporary folder yourself after confirming the GitHub push."
