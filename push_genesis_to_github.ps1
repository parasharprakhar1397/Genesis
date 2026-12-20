param(
    [string]$ZipPath = (Join-Path $PSScriptRoot "Genesis Latest Fosore.zip"),
    [string]$Repository = "https://github.com/parasharprakhar1397/Genesis.git",
    [string]$Branch = "main"
)

$ErrorActionPreference = "Stop"

function Invoke-Git {
    param([string[]]$GitArgs)
    & git @GitArgs
    if ($LASTEXITCODE -ne 0) {
        throw "Git command failed: git $($GitArgs -join ' ')"
    }
}

if (-not (Test-Path $ZipPath)) {
    throw "ZIP not found: $ZipPath`nPass its full path with -ZipPath."
}

if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    throw "Git is not installed or is not available on PATH."
}

$work = Join-Path $env:TEMP ("genesis-github-push-" + [guid]::NewGuid().ToString("N"))
$extract = Join-Path $work "source"
$clone = Join-Path $work "repo"
New-Item -ItemType Directory -Path $extract -Force | Out-Null

try {
    Write-Host "`n[1/7] Extracting latest GENESIS ZIP..."
    Expand-Archive -LiteralPath (Resolve-Path $ZipPath) -DestinationPath $extract

    Write-Host "[2/7] Cloning existing GitHub repository (history preserved)..."
    Invoke-Git @("clone", "--branch", $Branch, $Repository, $clone)

    # Locate the project root inside the archive.
    $projectRoot = Get-ChildItem -LiteralPath $extract -Directory -Recurse |
        Where-Object {
            (Test-Path (Join-Path $_.FullName "genesis")) -and
            (Test-Path (Join-Path $_.FullName "run.py"))
        } | Select-Object -First 1

    if ($projectRoot) {
        $sourceRoot = $projectRoot.FullName
    } elseif ((Test-Path (Join-Path $extract "genesis")) -and (Test-Path (Join-Path $extract "run.py"))) {
        $sourceRoot = $extract
    } else {
        throw "Could not locate the GENESIS project root (expected genesis/ and run.py)."
    }

    Write-Host "[3/7] Copying source, tests, and project documentation..."
    foreach ($file in @("README.md", "requirements.txt", "run.py")) {
        $src = Join-Path $sourceRoot $file
        if (Test-Path $src) {
            Copy-Item -LiteralPath $src -Destination (Join-Path $clone $file) -Force
        }
    }

    foreach ($folder in @("genesis", "tests")) {
        $srcDir = Join-Path $sourceRoot $folder
        if (-not (Test-Path $srcDir)) { throw "Required folder missing from ZIP: $folder" }
        $dstDir = Join-Path $clone $folder
        New-Item -ItemType Directory -Path $dstDir -Force | Out-Null

        Get-ChildItem -LiteralPath $srcDir -File -Recurse |
            Where-Object { $_.Extension -eq ".py" } |
            ForEach-Object {
                $relative = $_.FullName.Substring($srcDir.Length).TrimStart('\','/')
                $destination = Join-Path $dstDir $relative
                New-Item -ItemType Directory -Path (Split-Path $destination) -Force | Out-Null
                Copy-Item -LiteralPath $_.FullName -Destination $destination -Force
            }
    }

    Write-Host "[4/7] Applying repository .gitignore..."
    @'
# Python
__pycache__/
*.py[cod]
*$py.class

# Test and tooling caches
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

# Generated simulation output (kept locally, not committed)
output/*
!output/.gitkeep

# OS/editor files
.DS_Store
Thumbs.db
.vscode/
.idea/
'@ | Set-Content -LiteralPath (Join-Path $clone ".gitignore") -Encoding utf8

    # Keep the output directory available in a fresh clone without committing run data.
    $outputDir = Join-Path $clone "output"
    New-Item -ItemType Directory -Path $outputDir -Force | Out-Null
    Set-Content -LiteralPath (Join-Path $outputDir ".gitkeep") -Value "" -Encoding ascii

    Write-Host "[5/7] Running tests from the prepared repository..."
    Push-Location $clone
    try {
        if (Get-Command python -ErrorAction SilentlyContinue) {
            & python -m pytest -v
            if ($LASTEXITCODE -ne 0) {
                throw "Pytest failed. Nothing has been committed or pushed."
            }
        } else {
            Write-Warning "Python not found; skipping local test run."
        }

        Write-Host "`nFiles staged for commit:"
        Invoke-Git @("add", "-A")
        Invoke-Git @("status", "--short")

        $changes = & git status --porcelain
        if (-not $changes) {
            Write-Host "No changes to push. GitHub already matches this ZIP."
            return
        }

        Write-Host "[6/7] Creating commit..."
        Invoke-Git @("commit", "-m", "Add GENESIS simulation analysis and expand test coverage")

        Write-Host "[7/7] Pushing to origin/$Branch..."
        Invoke-Git @("push", "origin", $Branch)

        Write-Host "`nSUCCESS: GENESIS has been pushed to GitHub."
        Write-Host "Repository: https://github.com/parasharprakhar1397/Genesis"
        Invoke-Git @("log", "-1", "--oneline")
    }
    finally {
        Pop-Location
    }
}
finally {
    # Keep the temporary clone if a failure occurs so the user can inspect it.
    if ($LASTEXITCODE -eq 0 -and (Test-Path $work)) {
        Remove-Item -LiteralPath $work -Recurse -Force -ErrorAction SilentlyContinue
    } else {
        Write-Host "`nTemporary working copy retained for inspection: $work"
    }
}
