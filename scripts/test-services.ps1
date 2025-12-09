# PowerShell Script to Test All Services
# Healthcare Appointment Management System v2.0.0

param(
    [string]$BaseUrl = "http://localhost",
    [int]$PatientPort = 5001,
    [int]$AppointmentPort = 5002,
    [int]$NotificationPort = 5003,
    [int]$AnalyticsPort = 5004,
    [switch]$Verbose = $false
)

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Healthcare System - Service Tester" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

$ErrorActionPreference = "Continue"

# Test results
$testResults = @()

function Test-ServiceHealth {
    param(
        [string]$ServiceName,
        [string]$Url
    )
    
    Write-Host "Testing: $ServiceName" -ForegroundColor Yellow
    Write-Host "  URL: $Url" -ForegroundColor Gray
    
    try {
        $response = Invoke-RestMethod -Uri $Url -Method Get -TimeoutSec 5
        
        if ($response.status -eq "healthy") {
            Write-Host "  ✓ Status: Healthy" -ForegroundColor Green
            Write-Host "  ✓ Version: $($response.version)" -ForegroundColor Green
            
            return @{
                Service = $ServiceName
                Status = "Pass"
                Version = $response.version
                ResponseTime = "OK"
            }
        } else {
            Write-Host "  ✗ Status: Unhealthy" -ForegroundColor Red
            return @{
                Service = $ServiceName
                Status = "Fail"
                Version = "Unknown"
                ResponseTime = "N/A"
            }
        }
    }
    catch {
        Write-Host "  ✗ Error: $_" -ForegroundColor Red
        return @{
            Service = $ServiceName
            Status = "Fail"
            Version = "Unknown"
            ResponseTime = "N/A"
        }
    }
}

function Test-ServiceEndpoint {
    param(
        [string]$ServiceName,
        [string]$Url,
        [string]$Method = "GET",
        [object]$Body = $null
    )
    
    if ($Verbose) {
        Write-Host "  Testing endpoint: $Url" -ForegroundColor Gray
    }
    
    try {
        $params = @{
            Uri = $Url
            Method = $Method
            TimeoutSec = 10
        }
        
        if ($Body) {
            $params.Body = ($Body | ConvertTo-Json)
            $params.ContentType = "application/json"
        }
        
        $response = Invoke-RestMethod @params
        
        if ($response.success -eq $true) {
            if ($Verbose) {
                Write-Host "    ✓ Success" -ForegroundColor Green
            }
            return $true
        } else {
            if ($Verbose) {
                Write-Host "    ✗ Failed" -ForegroundColor Red
            }
            return $false
        }
    }
    catch {
        if ($Verbose) {
            Write-Host "    ✗ Error: $_" -ForegroundColor Red
        }
        return $false
    }
}

# Test Health Endpoints
Write-Host "=== Health Check Tests ===" -ForegroundColor Cyan
Write-Host ""

$testResults += Test-ServiceHealth -ServiceName "Patient Service" -Url "${BaseUrl}:${PatientPort}/health"
Write-Host ""

$testResults += Test-ServiceHealth -ServiceName "Appointment Service" -Url "${BaseUrl}:${AppointmentPort}/health"
Write-Host ""

$testResults += Test-ServiceHealth -ServiceName "Notification Service" -Url "${BaseUrl}:${NotificationPort}/health"
Write-Host ""

$testResults += Test-ServiceHealth -ServiceName "Analytics Service" -Url "${BaseUrl}:${AnalyticsPort}/health"
Write-Host ""

# Test API Endpoints
Write-Host "=== API Endpoint Tests ===" -ForegroundColor Cyan
Write-Host ""

# Test Patient Service
Write-Host "Testing Patient Service API..." -ForegroundColor Yellow
$patientTests = @(
    @{Name="Get Patients"; Url="${BaseUrl}:${PatientPort}/api/v2/patients"; Method="GET"}
)

foreach ($test in $patientTests) {
    $result = Test-ServiceEndpoint -ServiceName "Patient Service" -Url $test.Url -Method $test.Method
    if ($result) {
        Write-Host "  ✓ $($test.Name)" -ForegroundColor Green
    } else {
        Write-Host "  ✗ $($test.Name)" -ForegroundColor Red
    }
}
Write-Host ""

# Test Appointment Service
Write-Host "Testing Appointment Service API..." -ForegroundColor Yellow
$appointmentTests = @(
    @{Name="Get Appointments"; Url="${BaseUrl}:${AppointmentPort}/api/v2/appointments"; Method="GET"}
)

foreach ($test in $appointmentTests) {
    $result = Test-ServiceEndpoint -ServiceName "Appointment Service" -Url $test.Url -Method $test.Method
    if ($result) {
        Write-Host "  ✓ $($test.Name)" -ForegroundColor Green
    } else {
        Write-Host "  ✗ $($test.Name)" -ForegroundColor Red
    }
}
Write-Host ""

# Test Notification Service
Write-Host "Testing Notification Service API..." -ForegroundColor Yellow
$notificationTests = @(
    @{Name="Get Notifications"; Url="${BaseUrl}:${NotificationPort}/api/v2/notifications"; Method="GET"},
    @{Name="Get Stats"; Url="${BaseUrl}:${NotificationPort}/api/v2/notifications/stats"; Method="GET"}
)

foreach ($test in $notificationTests) {
    $result = Test-ServiceEndpoint -ServiceName "Notification Service" -Url $test.Url -Method $test.Method
    if ($result) {
        Write-Host "  ✓ $($test.Name)" -ForegroundColor Green
    } else {
        Write-Host "  ✗ $($test.Name)" -ForegroundColor Red
    }
}
Write-Host ""

# Test Analytics Service
Write-Host "Testing Analytics Service API..." -ForegroundColor Yellow
$analyticsTests = @(
    @{Name="Get Dashboard"; Url="${BaseUrl}:${AnalyticsPort}/api/v2/analytics/dashboard"; Method="GET"},
    @{Name="Get Appointment Analytics"; Url="${BaseUrl}:${AnalyticsPort}/api/v2/analytics/appointments"; Method="GET"},
    @{Name="Get Patient Analytics"; Url="${BaseUrl}:${AnalyticsPort}/api/v2/analytics/patients"; Method="GET"},
    @{Name="Get Notification Analytics"; Url="${BaseUrl}:${AnalyticsPort}/api/v2/analytics/notifications"; Method="GET"},
    @{Name="Get Telemedicine Analytics"; Url="${BaseUrl}:${AnalyticsPort}/api/v2/analytics/telemedicine"; Method="GET"},
    @{Name="Get Performance Metrics"; Url="${BaseUrl}:${AnalyticsPort}/api/v2/analytics/performance"; Method="GET"}
)

foreach ($test in $analyticsTests) {
    $result = Test-ServiceEndpoint -ServiceName "Analytics Service" -Url $test.Url -Method $test.Method
    if ($result) {
        Write-Host "  ✓ $($test.Name)" -ForegroundColor Green
    } else {
        Write-Host "  ✗ $($test.Name)" -ForegroundColor Red
    }
}
Write-Host ""

# Summary
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Test Summary" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

$passCount = ($testResults | Where-Object { $_.Status -eq "Pass" }).Count
$failCount = ($testResults | Where-Object { $_.Status -eq "Fail" }).Count

Write-Host "Total Tests: $($testResults.Count)" -ForegroundColor White
Write-Host "Passed: $passCount" -ForegroundColor Green
Write-Host "Failed: $failCount" -ForegroundColor $(if ($failCount -gt 0) { "Red" } else { "Green" })

Write-Host ""
Write-Host "Services Status:" -ForegroundColor Yellow
foreach ($result in $testResults) {
    $color = if ($result.Status -eq "Pass") { "Green" } else { "Red" }
    Write-Host "  $($result.Service): $($result.Status) (v$($result.Version))" -ForegroundColor $color
}

Write-Host ""
if ($failCount -eq 0) {
    Write-Host "All tests passed! ✓" -ForegroundColor Green
} else {
    Write-Host "Some tests failed. Check the logs above for details." -ForegroundColor Red
}
