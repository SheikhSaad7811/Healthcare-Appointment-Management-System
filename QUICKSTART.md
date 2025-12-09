# Quick Start Guide
## Healthcare Appointment Management System v2.0.0

Get the system running in under 5 minutes!

---

## Prerequisites

✅ Docker Desktop installed and running  
✅ PowerShell 5.1 or higher  
✅ 4GB RAM available  
✅ 2GB disk space

---

## Step 1: Start Services (1 minute)

```powershell
# Navigate to the docker directory
cd "c:\Users\DELL\Downloads\Vss project\docker"

# Start all services
docker-compose up -d
```

**Wait for services to start** (~30-60 seconds)

---

## Step 2: Verify Services (30 seconds)

```powershell
# Check running containers
docker-compose ps

# Should see all 4 services running:
# - patient-service
# - appointment-service
# - notification-service
# - analytics-service
```

---

## Step 3: Test Services (30 seconds)

```powershell
# Run automated tests
cd ..
.\scripts\test-services.ps1
```

**Expected Output:** All tests should pass ✓

---

## Step 4: Try the APIs (2 minutes)

### Create a Patient
```powershell
$patient = @{
    first_name = "Alice"
    last_name = "Johnson"
    email = "alice@example.com"
    phone = "+1234567890"
    date_of_birth = "1985-03-20"
    telemedicine_enabled = $true
} | ConvertTo-Json

$newPatient = Invoke-RestMethod -Uri "http://localhost:5001/api/v2/patients" `
    -Method Post -Body $patient -ContentType "application/json"

Write-Host "Created Patient ID: $($newPatient.data.id)" -ForegroundColor Green
```

### Schedule an Appointment
```powershell
$appointment = @{
    patient_id = $newPatient.data.id
    doctor_id = 101
    appointment_time = "2025-12-15T10:00:00Z"
    duration = 30
    reason = "Annual checkup"
    type = "in-person"
} | ConvertTo-Json

$newAppointment = Invoke-RestMethod -Uri "http://localhost:5002/api/v2/appointments" `
    -Method Post -Body $appointment -ContentType "application/json"

Write-Host "Created Appointment ID: $($newAppointment.data.id)" -ForegroundColor Green
```

### Send a Notification
```powershell
$notification = @{
    user_id = $newPatient.data.id
    channel = "email"
    type = "appointment_confirmation"
    subject = "Appointment Confirmed"
    content = "Your appointment is confirmed for Dec 15 at 10:00 AM"
    recipient_email = "alice@example.com"
} | ConvertTo-Json

$sentNotification = Invoke-RestMethod -Uri "http://localhost:5003/api/v2/notifications/send" `
    -Method Post -Body $notification -ContentType "application/json"

Write-Host "Sent Notification ID: $($sentNotification.data.id)" -ForegroundColor Green
```

### View Analytics Dashboard
```powershell
$analytics = Invoke-RestMethod -Uri "http://localhost:5004/api/v2/analytics/dashboard"

Write-Host "Dashboard Stats:" -ForegroundColor Cyan
Write-Host "  Total Appointments Today: $($analytics.data.overview.total_appointments_today)"
Write-Host "  Total Patients: $($analytics.data.overview.total_patients)"
Write-Host "  Telemedicine Appointments: $($analytics.data.overview.telemedicine_appointments)"
```

---

## Service URLs

Open these in your browser or use them with API clients:

- **Patient Service**: http://localhost:5001/health
- **Appointment Service**: http://localhost:5002/health
- **Notification Service**: http://localhost:5003/health
- **Analytics Service**: http://localhost:5004/health

---

## View Logs

```powershell
# View all logs
cd docker
docker-compose logs -f

# View specific service logs
docker-compose logs -f patient-service
docker-compose logs -f appointment-service
docker-compose logs -f notification-service
docker-compose logs -f analytics-service
```

---

## Stop Services

```powershell
# Stop all services
docker-compose down

# Stop and remove volumes
docker-compose down -v
```

---

## Common Issues

### Issue: Port already in use
**Solution**: 
```powershell
# Check what's using the port
netstat -ano | findstr :5001

# Stop the process or change ports in docker-compose.yml
```

### Issue: Services won't start
**Solution**:
```powershell
# Rebuild images
docker-compose build --no-cache

# Start again
docker-compose up -d
```

### Issue: Cannot connect to services
**Solution**:
```powershell
# Check Docker is running
docker ps

# Restart Docker Desktop
# Then restart services
docker-compose restart
```

---

## Next Steps

1. ✅ **Explore the API** - See `docs/API.md` for all endpoints
2. ✅ **Read Full Documentation** - Check `docs/DEPLOYMENT.md`
3. ✅ **Deploy to Azure** - Use `scripts/deploy-azure.ps1`
4. ✅ **Customize** - Modify services in `services/` directory
5. ✅ **Scale** - Deploy to Kubernetes for production

---

## Complete Example Workflow

```powershell
# 1. Start services
cd "c:\Users\DELL\Downloads\Vss project\docker"
docker-compose up -d

# 2. Wait 30 seconds for services to be ready
Start-Sleep -Seconds 30

# 3. Create a patient
cd ..
$patient = @{
    first_name = "Bob"
    last_name = "Smith"
    email = "bob@example.com"
    phone = "+1987654321"
    date_of_birth = "1992-07-15"
    telemedicine_enabled = $true
} | ConvertTo-Json

$p = Invoke-RestMethod -Uri "http://localhost:5001/api/v2/patients" `
    -Method Post -Body $patient -ContentType "application/json"

# 4. Create telemedicine appointment
$apt = @{
    patient_id = $p.data.id
    doctor_id = 202
    appointment_time = "2025-12-20T14:30:00Z"
    duration = 45
    reason = "Virtual consultation"
    type = "telemedicine"
    telemedicine_link = "https://meet.example.com/xyz789"
} | ConvertTo-Json

$a = Invoke-RestMethod -Uri "http://localhost:5002/api/v2/appointments" `
    -Method Post -Body $apt -ContentType "application/json"

# 5. Send appointment confirmation
$notif = @{
    user_id = $p.data.id
    channel = "email"
    type = "telemedicine_link"
    subject = "Your Telemedicine Link"
    content = "Join your appointment: https://meet.example.com/xyz789"
    recipient_email = $p.data.email
} | ConvertTo-Json

$n = Invoke-RestMethod -Uri "http://localhost:5003/api/v2/notifications/send" `
    -Method Post -Body $notif -ContentType "application/json"

# 6. View results
Write-Host "`n✓ Patient Created: ID $($p.data.id)" -ForegroundColor Green
Write-Host "✓ Appointment Created: ID $($a.data.id)" -ForegroundColor Green
Write-Host "✓ Notification Sent: ID $($n.data.id)" -ForegroundColor Green
Write-Host "`nView analytics at: http://localhost:5004/api/v2/analytics/dashboard" -ForegroundColor Cyan
```

---

## Success! 🎉

You now have a fully functional healthcare appointment management system running locally!

**What You've Deployed:**
- ✅ 4 microservices running in Docker
- ✅ RESTful APIs ready for use
- ✅ Telemedicine support enabled
- ✅ Multi-channel notifications configured
- ✅ Real-time analytics dashboard

**For More Information:**
- Full API Documentation: `docs/API.md`
- Deployment Guide: `docs/DEPLOYMENT.md`
- Updates & Changes: `docs/UPDATES.md`
- Project Summary: `PROJECT_SUMMARY.md`

---

*Quick Start Guide v2.0.0 - Last Updated: December 8, 2025*
