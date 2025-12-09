# PowerShell Script to Update Version
# Healthcare Appointment Management System

param(
    [Parameter(Mandatory=$true)]
    [string]$NewVersion,
    
    [switch]$BuildImages = $false,
    [switch]$TagGit = $false
)

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Healthcare System - Version Updater" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "New Version: $NewVersion" -ForegroundColor Yellow
Write-Host ""

$ErrorActionPreference = "Stop"

# Get script directory
$scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path
$projectRoot = Split-Path -Parent $scriptPath

# Validate version format (semantic versioning)
if ($NewVersion -notmatch '^\d+\.\d+\.\d+$') {
    Write-Host "✗ Invalid version format. Use semantic versioning (e.g., 2.0.1)" -ForegroundColor Red
    exit 1
}

Write-Host "Updating version in files..." -ForegroundColor Cyan

# Files to update
$filesToUpdate = @(
    @{
        Path = "README.md"
        Pattern = "Version: \d+\.\d+\.\d+"
        Replacement = "Version: $NewVersion"
    },
    @{
        Path = "README.md"
        Pattern = "Current Version\*\*: \d+\.\d+\.\d+"
        Replacement = "Current Version**: $NewVersion"
    },
    @{
        Path = "docs\UPDATES.md"
        Pattern = "Current Version\*\*: \d+\.\d+\.\d+"
        Replacement = "Current Version**: $NewVersion"
    },
    @{
        Path = "docs\DEPLOYMENT.md"
        Pattern = "v\d+\.\d+\.\d+"
        Replacement = "v$NewVersion"
    },
    @{
        Path = "docs\API.md"
        Pattern = "v\d+\.\d+\.\d+"
        Replacement = "v$NewVersion"
    },
    @{
        Path = "docker\docker-compose.yml"
        Pattern = ":\d+\.\d+\.\d+"
        Replacement = ":$NewVersion"
    },
    @{
        Path = "docker\docker-compose.prod.yml"
        Pattern = ":\d+\.\d+\.\d+"
        Replacement = ":$NewVersion"
    },
    @{
        Path = "docker\.env.example"
        Pattern = "VERSION=\d+\.\d+\.\d+"
        Replacement = "VERSION=$NewVersion"
    }
)

# Update service files
$services = @("patient-service", "appointment-service", "notification-service", "analytics-service")

foreach ($service in $services) {
    $filesToUpdate += @{
        Path = "services\$service\app.py"
        Pattern = "version.*?[\d\.]+[\d\.]+"
        Replacement = "version': '$NewVersion'"
    }
}

# Update Kubernetes deployments
foreach ($service in $services) {
    $filesToUpdate += @{
        Path = "kubernetes\deployments\$service.yaml"
        Pattern = ":\d+\.\d+\.\d+"
        Replacement = ":$NewVersion"
    }
    $filesToUpdate += @{
        Path = "kubernetes\deployments\$service.yaml"
        Pattern = "v\d+\.\d+\.\d+"
        Replacement = "v$NewVersion"
    }
}

# Update Azure deployment
$filesToUpdate += @{
    Path = "azure\aci-deployment.json"
    Pattern = ":\d+\.\d+\.\d+"
    Replacement = ":$NewVersion"
}

# Perform updates
$updateCount = 0
$errorCount = 0

foreach ($file in $filesToUpdate) {
    $filePath = Join-Path $projectRoot $file.Path
    
    if (Test-Path $filePath) {
        try {
            $content = Get-Content $filePath -Raw
            $newContent = $content -replace $file.Pattern, $file.Replacement
            
            if ($content -ne $newContent) {
                Set-Content -Path $filePath -Value $newContent -NoNewline
                Write-Host "  ✓ Updated: $($file.Path)" -ForegroundColor Green
                $updateCount++
            } else {
                Write-Host "  - Skipped: $($file.Path) (no changes)" -ForegroundColor Gray
            }
        }
        catch {
            Write-Host "  ✗ Error updating: $($file.Path)" -ForegroundColor Red
            Write-Host "    $_" -ForegroundColor Red
            $errorCount++
        }
    } else {
        Write-Host "  ⚠ Not found: $($file.Path)" -ForegroundColor Yellow
    }
}

Write-Host ""
Write-Host "Updated $updateCount files" -ForegroundColor Green

if ($errorCount -gt 0) {
    Write-Host "Errors: $errorCount" -ForegroundColor Red
}

# Build images if requested
if ($BuildImages) {
    Write-Host ""
    Write-Host "Building Docker images with new version..." -ForegroundColor Cyan
    
    $buildScript = Join-Path $scriptPath "build-images.ps1"
    & $buildScript -Version $NewVersion
}

# Tag git if requested
if ($TagGit) {
    Write-Host ""
    Write-Host "Creating Git tag..." -ForegroundColor Cyan
    
    try {
        git tag -a "v$NewVersion" -m "Release version $NewVersion"
        Write-Host "✓ Git tag created: v$NewVersion" -ForegroundColor Green
        Write-Host "  Push with: git push origin v$NewVersion" -ForegroundColor Gray
    }
    catch {
        Write-Host "✗ Failed to create Git tag" -ForegroundColor Red
        Write-Host "  $_" -ForegroundColor Red
    }
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Version Update Completed!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "  1. Review changes: git diff" -ForegroundColor White
Write-Host "  2. Commit changes: git commit -am 'Bump version to $NewVersion'" -ForegroundColor White
Write-Host "  3. Build images: .\scripts\build-images.ps1 -Version $NewVersion" -ForegroundColor White
Write-Host "  4. Tag release: git tag -a v$NewVersion -m 'Release $NewVersion'" -ForegroundColor White
Write-Host "  5. Push changes: git push && git push --tags" -ForegroundColor White
