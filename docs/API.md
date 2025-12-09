# API Documentation

## Healthcare Appointment Management System v2.0.0

This document provides comprehensive API documentation for all microservices in the Healthcare Appointment Management System.

---

## Base URLs

**Local Development:**
- Patient Service: `http://localhost:5001`
- Appointment Service: `http://localhost:5002`
- Notification Service: `http://localhost:5003`
- Analytics Service: `http://localhost:5004`

**Production:**
- Update with your deployed URLs

---

## Authentication

Currently, the API does not require authentication (suitable for internal use). For production deployment, implement JWT-based authentication.

**Future Implementation:**
```
Authorization: Bearer <jwt-token>
```

---

## Common Response Format

### Success Response
```json
{
  "success": true,
  "data": { ... },
  "message": "Optional message"
}
```

### Error Response
```json
{
  "success": false,
  "error": "Error message description"
}
```

---

## Patient Service API

Base URL: `/api/v2/patients`

### 1. Health Check

**GET** `/health`

Check service health status.

**Response:**
```json
{
  "status": "healthy",
  "service": "patient-service",
  "version": "2.0.0",
  "timestamp": "2025-12-08T10:30:00.000Z"
}
```

### 2. Get All Patients

**GET** `/api/v2/patients`

Retrieve all patient records.

**Response:**
```json
{
  "success": true,
  "data": [
    {
      "id": 1,
      "first_name": "John",
      "last_name": "Doe",
      "email": "john.doe@example.com",
      "phone": "+1234567890",
      "date_of_birth": "1990-01-15",
      "address": "123 Main St, City, State",
      "medical_history": ["Diabetes", "Hypertension"],
      "telemedicine_enabled": true,
      "created_at": "2025-12-01T09:00:00.000Z",
      "updated_at": "2025-12-01T09:00:00.000Z"
    }
  ],
  "count": 1
}
```

### 3. Get Patient by ID

**GET** `/api/v2/patients/{patient_id}`

Retrieve a specific patient.

**Parameters:**
- `patient_id` (path, required): Patient ID

**Response:**
```json
{
  "success": true,
  "data": {
    "id": 1,
    "first_name": "John",
    "last_name": "Doe",
    "email": "john.doe@example.com",
    "phone": "+1234567890",
    "date_of_birth": "1990-01-15",
    "telemedicine_enabled": true
  }
}
```

### 4. Create Patient

**POST** `/api/v2/patients`

Create a new patient record.

**Request Body:**
```json
{
  "first_name": "Jane",
  "last_name": "Smith",
  "email": "jane.smith@example.com",
  "phone": "+1987654321",
  "date_of_birth": "1985-05-20",
  "address": "456 Oak Ave, City, State",
  "medical_history": ["Asthma"],
  "telemedicine_enabled": true
}
```

**Response:** (201 Created)
```json
{
  "success": true,
  "data": { ... },
  "message": "Patient created successfully"
}
```

### 5. Update Patient

**PUT** `/api/v2/patients/{patient_id}`

Update patient information.

**Request Body:**
```json
{
  "phone": "+1555555555",
  "address": "New Address",
  "telemedicine_enabled": false
}
```

**Response:**
```json
{
  "success": true,
  "data": { ... },
  "message": "Patient updated successfully"
}
```

### 6. Delete Patient

**DELETE** `/api/v2/patients/{patient_id}`

Delete a patient record.

**Response:**
```json
{
  "success": true,
  "message": "Patient deleted successfully"
}
```

### 7. Check Telemedicine Eligibility (NEW in v2.0)

**GET** `/api/v2/patients/{patient_id}/telemedicine`

Check if patient is eligible for telemedicine.

**Response:**
```json
{
  "success": true,
  "patient_id": 1,
  "telemedicine_enabled": true,
  "email_verified": true,
  "eligible": true
}
```

---

## Appointment Service API

Base URL: `/api/v2/appointments`

### 1. Health Check

**GET** `/health`

**Response:**
```json
{
  "status": "healthy",
  "service": "appointment-service",
  "version": "2.0.0",
  "timestamp": "2025-12-08T10:30:00.000Z"
}
```

### 2. Get All Appointments

**GET** `/api/v2/appointments`

Retrieve appointments with optional filters.

**Query Parameters:**
- `patient_id` (optional): Filter by patient
- `doctor_id` (optional): Filter by doctor
- `status` (optional): Filter by status (scheduled, completed, cancelled)
- `type` (optional): Filter by type (in-person, telemedicine, emergency)

**Response:**
```json
{
  "success": true,
  "data": [
    {
      "id": 1,
      "patient_id": 1,
      "doctor_id": 5,
      "appointment_time": "2025-12-10T14:00:00.000Z",
      "duration": 30,
      "reason": "Regular checkup",
      "type": "in-person",
      "telemedicine_link": "",
      "status": "scheduled",
      "notes": "",
      "created_at": "2025-12-01T10:00:00.000Z",
      "updated_at": "2025-12-01T10:00:00.000Z"
    }
  ],
  "count": 1
}
```

### 3. Get Appointment by ID

**GET** `/api/v2/appointments/{appointment_id}`

**Response:**
```json
{
  "success": true,
  "data": { ... }
}
```

### 4. Create Appointment

**POST** `/api/v2/appointments`

Create a new appointment.

**Request Body:**
```json
{
  "patient_id": 1,
  "doctor_id": 5,
  "appointment_time": "2025-12-10T14:00:00.000Z",
  "duration": 30,
  "reason": "Follow-up consultation",
  "type": "telemedicine",
  "telemedicine_link": "https://meet.example.com/abc123",
  "notes": "Patient prefers video call"
}
```

**Appointment Types:**
- `in-person`: Physical visit
- `telemedicine`: Virtual consultation
- `emergency`: Urgent care

**Response:** (201 Created)
```json
{
  "success": true,
  "data": { ... },
  "message": "Appointment created successfully"
}
```

**Error Response (Conflict):** (409)
```json
{
  "success": false,
  "error": "Scheduling conflict detected",
  "conflict_with": 5,
  "message": "This time slot overlaps with an existing appointment"
}
```

### 5. Update Appointment

**PUT** `/api/v2/appointments/{appointment_id}`

Update appointment details.

**Request Body:**
```json
{
  "appointment_time": "2025-12-10T15:00:00.000Z",
  "duration": 45,
  "status": "scheduled"
}
```

**Response:**
```json
{
  "success": true,
  "data": { ... },
  "message": "Appointment updated successfully"
}
```

### 6. Cancel Appointment

**POST** `/api/v2/appointments/{appointment_id}/cancel`

Cancel an appointment.

**Response:**
```json
{
  "success": true,
  "data": { ... },
  "message": "Appointment cancelled successfully"
}
```

### 7. Check Scheduling Conflicts (NEW in v2.0)

**POST** `/api/v2/appointments/check-conflicts`

Check for scheduling conflicts before booking.

**Request Body:**
```json
{
  "doctor_id": 5,
  "appointment_time": "2025-12-10T14:00:00.000Z",
  "duration": 30
}
```

**Response:**
```json
{
  "success": true,
  "has_conflict": false,
  "conflict_appointment_id": null,
  "available": true
}
```

---

## Notification Service API

Base URL: `/api/v2/notifications`

### 1. Health Check

**GET** `/health`

**Response:**
```json
{
  "status": "healthy",
  "service": "notification-service",
  "version": "2.0.0",
  "timestamp": "2025-12-08T10:30:00.000Z"
}
```

### 2. Get All Notifications

**GET** `/api/v2/notifications`

**Query Parameters:**
- `user_id` (optional): Filter by user
- `channel` (optional): email, sms, push
- `status` (optional): delivered, failed

**Response:**
```json
{
  "success": true,
  "data": [ ... ],
  "count": 10
}
```

### 3. Get Notification by ID

**GET** `/api/v2/notifications/{notification_id}`

**Response:**
```json
{
  "success": true,
  "data": {
    "id": 1,
    "user_id": 1,
    "channel": "email",
    "type": "appointment_reminder",
    "content": "Your appointment is scheduled for tomorrow.",
    "status": "delivered",
    "created_at": "2025-12-08T09:00:00.000Z"
  }
}
```

### 4. Send Notification

**POST** `/api/v2/notifications/send`

Send a notification through a specific channel.

**Request Body (Email):**
```json
{
  "user_id": 1,
  "channel": "email",
  "type": "appointment_reminder",
  "subject": "Appointment Reminder",
  "content": "Your appointment is tomorrow at 2 PM.",
  "recipient_email": "patient@example.com"
}
```

**Request Body (SMS):**
```json
{
  "user_id": 1,
  "channel": "sms",
  "type": "appointment_confirmation",
  "content": "Your appointment is confirmed for Dec 10 at 2 PM.",
  "recipient_phone": "+1234567890"
}
```

**Request Body (Push):**
```json
{
  "user_id": 1,
  "channel": "push",
  "type": "telemedicine_link",
  "title": "Your Telemedicine Link",
  "content": "Click here to join: https://meet.example.com/abc"
}
```

**Notification Types:**
- `appointment_reminder`
- `appointment_confirmation`
- `appointment_cancellation`
- `telemedicine_link`
- `general`

**Response:** (201 Created)
```json
{
  "success": true,
  "data": {
    "id": 1,
    "status": "delivered",
    "delivery_result": {
      "success": true,
      "message_id": "email_1234567890",
      "delivered_at": "2025-12-08T10:00:00.000Z"
    }
  },
  "message": "Notification sent via email"
}
```

### 5. Send Batch Notifications (NEW in v2.0)

**POST** `/api/v2/notifications/send-batch`

Send multiple notifications at once.

**Request Body:**
```json
{
  "notifications": [
    {
      "user_id": 1,
      "channel": "email",
      "type": "appointment_reminder",
      "content": "Reminder 1",
      "recipient_email": "user1@example.com"
    },
    {
      "user_id": 2,
      "channel": "sms",
      "type": "appointment_reminder",
      "content": "Reminder 2",
      "recipient_phone": "+1234567890"
    }
  ]
}
```

**Response:**
```json
{
  "success": true,
  "total": 2,
  "successful": 2,
  "failed": 0,
  "results": [ ... ]
}
```

### 6. Retry Failed Notification (NEW in v2.0)

**POST** `/api/v2/notifications/{notification_id}/retry`

Retry a failed notification delivery.

**Response:**
```json
{
  "success": true,
  "data": { ... },
  "message": "Retry attempt 1 completed"
}
```

### 7. Get Notification Statistics (NEW in v2.0)

**GET** `/api/v2/notifications/stats`

Get notification delivery statistics.

**Response:**
```json
{
  "success": true,
  "stats": {
    "total": 100,
    "delivered": 95,
    "failed": 5,
    "delivery_rate": 95.0,
    "by_channel": {
      "email": 50,
      "sms": 30,
      "push": 20
    }
  }
}
```

---

## Analytics Service API

Base URL: `/api/v2/analytics`

### 1. Health Check

**GET** `/health`

**Response:**
```json
{
  "status": "healthy",
  "service": "analytics-service",
  "version": "2.0.0",
  "timestamp": "2025-12-08T10:30:00.000Z"
}
```

### 2. Get Dashboard Analytics (NEW in v2.0)

**GET** `/api/v2/analytics/dashboard`

Get comprehensive dashboard statistics.

**Response:**
```json
{
  "success": true,
  "data": {
    "overview": {
      "total_appointments_today": 35,
      "total_patients": 750,
      "total_doctors": 18,
      "telemedicine_appointments": 12,
      "in_person_appointments": 20,
      "cancelled_appointments": 3
    },
    "appointment_trends": {
      "last_7_days": [
        {"date": "2025-12-02", "count": 28},
        {"date": "2025-12-03", "count": 32}
      ]
    },
    "appointment_types": {
      "in-person": 70,
      "telemedicine": 25,
      "emergency": 5
    },
    "notification_delivery": { ... },
    "peak_hours": [ ... ],
    "generated_at": "2025-12-08T10:30:00.000Z"
  }
}
```

### 3. Get Appointment Analytics

**GET** `/api/v2/analytics/appointments`

**Query Parameters:**
- `period` (optional): day, week, month, year (default: week)

**Response:**
```json
{
  "success": true,
  "data": {
    "period": "week",
    "total_appointments": 250,
    "completed": 200,
    "cancelled": 15,
    "no_show": 8,
    "rescheduled": 27,
    "by_department": {
      "General Medicine": 80,
      "Cardiology": 45,
      "Pediatrics": 60
    },
    "average_duration_minutes": 32,
    "telemedicine_adoption_rate": 28.5
  }
}
```

### 4. Get Patient Analytics

**GET** `/api/v2/analytics/patients`

**Response:**
```json
{
  "success": true,
  "data": {
    "total_patients": 1250,
    "new_patients_this_month": 45,
    "active_patients": 890,
    "telemedicine_enabled": 650,
    "age_distribution": { ... },
    "by_location": { ... }
  }
}
```

### 5. Get Notification Analytics (NEW in v2.0)

**GET** `/api/v2/analytics/notifications`

**Query Parameters:**
- `period` (optional): day, week, month, year

**Response:**
```json
{
  "success": true,
  "data": {
    "period": "week",
    "total_sent": 1250,
    "total_delivered": 1198,
    "total_failed": 52,
    "delivery_rate": 95.84,
    "by_channel": {
      "email": {
        "sent": 500,
        "delivered": 475,
        "delivery_rate": 95.0
      },
      "sms": { ... },
      "push": { ... }
    },
    "average_delivery_time_seconds": 2.3
  }
}
```

### 6. Get Telemedicine Analytics (NEW in v2.0)

**GET** `/api/v2/analytics/telemedicine`

**Response:**
```json
{
  "success": true,
  "data": {
    "total_telemedicine_appointments": 285,
    "adoption_rate": 32.5,
    "average_session_duration_minutes": 22,
    "patient_satisfaction_score": 4.6,
    "technical_issues_reported": 12,
    "by_specialty": { ... },
    "time_saved_hours": 450
  }
}
```

### 7. Get Performance Metrics (NEW in v2.0)

**GET** `/api/v2/analytics/performance`

Get system performance metrics.

**Response:**
```json
{
  "success": true,
  "data": {
    "services": {
      "patient-service": {
        "status": "healthy",
        "response_time_ms": 85.2,
        "uptime_percentage": 99.95,
        "requests_per_minute": 25
      },
      "appointment-service": { ... }
    },
    "database": { ... },
    "cache": { ... }
  }
}
```

### 8. Export Analytics Report (NEW in v2.0)

**POST** `/api/v2/analytics/export`

Generate and export analytics report.

**Request Body:**
```json
{
  "type": "summary",
  "format": "json",
  "period": "month"
}
```

**Report Types:**
- `summary`: Overview report
- `detailed`: Comprehensive report
- `custom`: Custom metrics

**Format Types:**
- `json`: JSON format
- `csv`: CSV format
- `pdf`: PDF format (future)

**Response:**
```json
{
  "success": true,
  "data": {
    "report_id": "report_1702034567",
    "type": "summary",
    "format": "json",
    "period": "month",
    "generated_at": "2025-12-08T10:30:00.000Z",
    "download_url": "/api/v2/analytics/reports/report_1702034567.json",
    "expires_at": "2025-12-09T10:30:00.000Z"
  },
  "message": "Report generated successfully"
}
```

---

## Error Codes

| Code | Description |
|------|-------------|
| 200 | Success |
| 201 | Created |
| 400 | Bad Request - Invalid parameters |
| 404 | Not Found - Resource doesn't exist |
| 409 | Conflict - Scheduling conflict |
| 500 | Internal Server Error |

---

## Rate Limiting

Currently not implemented. For production, consider:
- 100 requests per minute per IP
- 1000 requests per hour per user

---

## Webhooks (Future Feature)

Webhook support for real-time notifications will be added in v2.1.0.

---

## SDKs & Client Libraries

Currently not available. Use standard HTTP clients:
- PowerShell: `Invoke-RestMethod`
- Python: `requests`
- JavaScript: `fetch` or `axios`
- C#: `HttpClient`

---

## Examples

### PowerShell Examples

```powershell
# Create a patient
$patient = @{
    first_name = "John"
    last_name = "Doe"
    email = "john@example.com"
    phone = "+1234567890"
    date_of_birth = "1990-01-15"
    telemedicine_enabled = $true
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:5001/api/v2/patients" `
    -Method Post `
    -Body $patient `
    -ContentType "application/json"

# Create an appointment
$appointment = @{
    patient_id = 1
    doctor_id = 5
    appointment_time = "2025-12-10T14:00:00Z"
    duration = 30
    reason = "Checkup"
    type = "telemedicine"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:5002/api/v2/appointments" `
    -Method Post `
    -Body $appointment `
    -ContentType "application/json"

# Send notification
$notification = @{
    user_id = 1
    channel = "email"
    type = "appointment_confirmation"
    subject = "Appointment Confirmed"
    content = "Your appointment is confirmed"
    recipient_email = "john@example.com"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:5003/api/v2/notifications/send" `
    -Method Post `
    -Body $notification `
    -ContentType "application/json"

# Get analytics dashboard
Invoke-RestMethod -Uri "http://localhost:5004/api/v2/analytics/dashboard"
```

---

## Versioning

API uses URI versioning: `/api/v2/*`

**Version History:**
- v2.0.0 (Current) - Added telemedicine, analytics, enhanced notifications
- v1.0.0 (Legacy) - Initial release

---

## Support

For API support:
- Check this documentation
- Review service logs
- Contact development team

---

*API Documentation v2.0.0 - Updated December 8, 2025*
