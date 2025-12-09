# PowerShell Script to Build All Docker Images
# Healthcare Appointment Management System v2.0.0

param(
    [string]$Version = "2.0.0",
    [string]$Registry = "",
    [switch]$Push = $false,
    [switch]$NoCa che = $false
)

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Healthcare System - Image Builder" -ForegroundColor Cyan
Write-Host "Version: $Version" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Set error action preference
$ErrorActionPreference = "Stop"

# Define services
$services = @(
    @{Name = "patient-service"; Path = "services\patient-service"},
    @{Name = "appointment-service"; Path = "services\appointment-service"},
    @{Name = "notification-service"; Path = "services\notification-service"},
    @{Name = "analytics-service"; Path = "services\analytics-service"}
)

# Get script directory
$scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path
$projectRoot = Split-Path -Parent $scriptPath

Write-Host "Project Root: $projectRoot" -ForegroundColor Yellow
Write-Host ""

# Change to project root
Set-Location $projectRoot

# Build each service
$successCount = 0
$failedServices = @()

foreach ($service in $services) {
    $serviceName = $service.Name
    $servicePath = $service.Path
    
    Write-Host "Building: $serviceName" -ForegroundColor Green
    Write-Host "Path: $servicePath" -ForegroundColor Gray
    
    # Determine image name
    if ($Registry) {
        $imageName = "$Registry/healthcare/${serviceName}:$Version"
        $imageNameLatest = "$Registry/healthcare/${serviceName}:latest"
    } else {
        $imageName = "healthcare/${serviceName}:$Version"
        $imageNameLatest = "healthcare/${serviceName}:latest"
    }
    
    try {
        # Build arguments
        $buildArgs = @(
            "build",
            "-t", $imageName,
            "-t", $imageNameLatest,
            "-f", "$servicePath\Dockerfile"
        )
        
        if ($NoCache) {
            $buildArgs += "--no-cache"
        }
        
        $buildArgs += $servicePath
        
        # Build image
        Write-Host "  Building image: $imageName" -ForegroundColor Cyan
        & docker $buildArgs
        
        if ($LASTEXITCODE -eq 0) {
            Write-Host "  ✓ Build successful" -ForegroundColor Green
            $successCount++
            
            # Push if requested
            if ($Push -and $Registry) {
                Write-Host "  Pushing to registry..." -ForegroundColor Cyan
                docker push $imageName
                docker push $imageNameLatest
                
                if ($LASTEXITCODE -eq 0) {
                    Write-Host "  ✓ Push successful" -ForegroundColor Green
                } else {
                    Write-Host "  ✗ Push failed" -ForegroundColor Red
                }
            }
        } else {
            throw "Build failed"
        }
    }
    catch {
        Write-Host "  ✗ Build failed: $_" -ForegroundColor Red
        $failedServices += $serviceName
    }
    
    Write-Host ""
}

# Summary
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Build Summary" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Total Services: $($services.Count)" -ForegroundColor White
Write-Host "Successful: $successCount" -ForegroundColor Green
Write-Host "Failed: $($services.Count - $successCount)" -ForegroundColor $(if ($failedServices.Count -gt 0) { "Red" } else { "Green" })

if ($failedServices.Count -gt 0) {
    Write-Host ""
    Write-Host "Failed Services:" -ForegroundColor Red
    foreach ($service in $failedServices) {
        Write-Host "  - $service" -ForegroundColor Red
    }
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan

# List built images
Write-Host ""
Write-Host "Built Images:" -ForegroundColor Yellow
docker images --filter "reference=healthcare/*:$Version" --format "table {{.Repository}}\t{{.Tag}}\t{{.Size}}\t{{.CreatedAt}}"

Write-Host ""
Write-Host "Build completed!" -ForegroundColor Green
