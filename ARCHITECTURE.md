# Architecture Diagram
## Healthcare Appointment Management System v2.0.0

---

## System Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────────┐
│                          Client Applications                             │
│                  (Web Browser, Mobile App, API Clients)                  │
└────────────────────────────────┬────────────────────────────────────────┘
                                 │
                                 │ HTTPS/HTTP
                                 ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                        Load Balancer / Ingress                           │
│                     (NGINX, Azure Load Balancer)                         │
└─────┬──────────────┬────────────────┬─────────────────┬─────────────────┘
      │              │                │                 │
      │              │                │                 │
      ▼              ▼                ▼                 ▼
┌──────────┐  ┌──────────────┐  ┌────────────────┐  ┌──────────────┐
│ Patient  │  │ Appointment  │  │ Notification   │  │  Analytics   │
│ Service  │  │   Service    │  │   Service      │  │   Service    │
│  :5001   │  │    :5002     │  │    :5003       │  │    :5004     │
└──────────┘  └──────────────┘  └────────────────┘  └──────────────┘
     │               │                  │                    │
     │               │                  │                    │
     └───────┬───────┴──────────┬───────┴────────────┬──────┘
             │                  │                    │
             │                  │                    │
             ▼                  ▼                    ▼
     ┌──────────────────────────────────────────────────┐
     │           Internal Service Network               │
     │         (healthcare-network bridge)              │
     └──────────────────────────────────────────────────┘
                         │
                         │
                         ▼
              ┌──────────────────┐
              │  Data Storage    │
              │  (Future: DB)    │
              └──────────────────┘
```

---

## Microservices Details

```
┌─────────────────────────────────────────────────────────────────────┐
│                        Patient Service (v2.0.0)                      │
├─────────────────────────────────────────────────────────────────────┤
│  Port: 5001                                                          │
│  Base: Python 3.11 + Flask 3.0                                       │
│                                                                       │
│  Key Features:                                                        │
│  • Patient CRUD operations                                           │
│  • Telemedicine eligibility checking ✨ NEW                         │
│  • Medical history management                                        │
│  • API versioning (v2)                                               │
│                                                                       │
│  Endpoints:                                                           │
│  GET    /health                                                       │
│  GET    /api/v2/patients                                             │
│  POST   /api/v2/patients                                             │
│  GET    /api/v2/patients/{id}/telemedicine ✨ NEW                   │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│                     Appointment Service (v2.0.0)                     │
├─────────────────────────────────────────────────────────────────────┤
│  Port: 5002                                                          │
│  Base: Python 3.11 + Flask 3.0                                       │
│                                                                       │
│  Key Features:                                                        │
│  • Appointment scheduling                                            │
│  • Conflict detection 🐛 FIXED                                      │
│  • Multiple appointment types ✨ NEW                                │
│    - In-person                                                       │
│    - Telemedicine                                                    │
│    - Emergency                                                       │
│  • Duration-aware scheduling                                         │
│                                                                       │
│  Endpoints:                                                           │
│  GET    /health                                                       │
│  GET    /api/v2/appointments                                         │
│  POST   /api/v2/appointments                                         │
│  POST   /api/v2/appointments/check-conflicts ✨ NEW                │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│                    Notification Service (v2.0.0)                     │
├─────────────────────────────────────────────────────────────────────┤
│  Port: 5003                                                          │
│  Base: Python 3.11 + Flask 3.0                                       │
│                                                                       │
│  Key Features:                                                        │
│  • Multi-channel notifications ✨ NEW                               │
│    - Email (SMTP)                                                    │
│    - SMS (Twilio)                                                    │
│    - Push (Firebase)                                                 │
│  • Delivery tracking                                                 │
│  • Retry mechanism ✨ NEW                                           │
│  • Batch processing ✨ NEW                                          │
│                                                                       │
│  Endpoints:                                                           │
│  GET    /health                                                       │
│  POST   /api/v2/notifications/send                                   │
│  POST   /api/v2/notifications/send-batch ✨ NEW                     │
│  POST   /api/v2/notifications/{id}/retry ✨ NEW                     │
│  GET    /api/v2/notifications/stats ✨ NEW                          │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│                     Analytics Service (v2.0.0) ✨ NEW               │
├─────────────────────────────────────────────────────────────────────┤
│  Port: 5004                                                          │
│  Base: Python 3.11 + Flask 3.0                                       │
│                                                                       │
│  Key Features:                                                        │
│  • Real-time dashboard                                               │
│  • Appointment analytics                                             │
│  • Telemedicine metrics                                              │
│  • Notification delivery stats                                       │
│  • Performance monitoring                                            │
│  • Report generation & export                                        │
│                                                                       │
│  Endpoints:                                                           │
│  GET    /health                                                       │
│  GET    /api/v2/analytics/dashboard                                  │
│  GET    /api/v2/analytics/appointments                               │
│  GET    /api/v2/analytics/telemedicine                               │
│  GET    /api/v2/analytics/performance                                │
│  POST   /api/v2/analytics/export                                     │
└─────────────────────────────────────────────────────────────────────┘
```

---

## Deployment Architecture

### Option 1: Local Development (Docker Compose)

```
┌────────────────────────────────────────────────────┐
│              Developer Workstation                  │
│                                                     │
│  ┌──────────────────────────────────────────────┐  │
│  │         Docker Desktop Engine                │  │
│  │                                              │  │
│  │  ┌──────────────────────────────────────┐   │  │
│  │  │   healthcare-network (bridge)        │   │  │
│  │  │                                      │   │  │
│  │  │  [Patient]  [Appointment]           │   │  │
│  │  │  [Notification]  [Analytics]        │   │  │
│  │  │                                      │   │  │
│  │  └──────────────────────────────────────┘   │  │
│  │                                              │  │
│  │  Ports: 5001, 5002, 5003, 5004              │  │
│  └──────────────────────────────────────────────┘  │
│                                                     │
│  Access: http://localhost:500X                     │
└────────────────────────────────────────────────────┘
```

### Option 2: VMware On-Premise

```
┌─────────────────────────────────────────────────────────┐
│                VMware vSphere / ESXi                     │
│                                                          │
│  ┌────────────────────────────────────────────────┐     │
│  │      Ubuntu Server 22.04 LTS VM                │     │
│  │                                                │     │
│  │  ┌──────────────────────────────────────────┐ │     │
│  │  │        Docker Engine                     │ │     │
│  │  │                                          │ │     │
│  │  │  [Patient]  [Appointment]               │ │     │
│  │  │  [Notification]  [Analytics]            │ │     │
│  │  │                                          │ │     │
│  │  └──────────────────────────────────────────┘ │     │
│  │                                                │     │
│  │  Resources:                                    │     │
│  │  • 4 vCPU                                      │     │
│  │  • 8 GB RAM                                    │     │
│  │  • 50 GB Disk                                  │     │
│  └────────────────────────────────────────────────┘     │
│                                                          │
│  Use Case: Data residency, on-premise compliance        │
└─────────────────────────────────────────────────────────┘
```

### Option 3: Azure Container Instances (ACI)

```
┌───────────────────────────────────────────────────────────────┐
│                    Microsoft Azure Cloud                       │
│                                                                │
│  ┌─────────────────────────────────────────────────────────┐  │
│  │            Resource Group: healthcare-rg                │  │
│  │                                                         │  │
│  │  ┌────────────────────────────────────────────────┐    │  │
│  │  │   Azure Container Registry (ACR)               │    │  │
│  │  │   healthcareacr.azurecr.io                    │    │  │
│  │  │                                               │    │  │
│  │  │   • patient-service:2.0.0                     │    │  │
│  │  │   • appointment-service:2.0.0                 │    │  │
│  │  │   • notification-service:2.0.0                │    │  │
│  │  │   • analytics-service:2.0.0                   │    │  │
│  │  └────────────────────────────────────────────────┘    │  │
│  │                         │                              │  │
│  │                         │ pull                         │  │
│  │                         ▼                              │  │
│  │  ┌─────────────────────────────────────────────────┐  │  │
│  │  │   Azure Container Instances                     │  │  │
│  │  │                                                 │  │  │
│  │  │   [patient-service-aci]                        │  │  │
│  │  │   Public IP: xx.xx.xx.xx:5001                  │  │  │
│  │  │                                                 │  │  │
│  │  │   [appointment-service-aci]                    │  │  │
│  │  │   Public IP: xx.xx.xx.xx:5002                  │  │  │
│  │  │                                                 │  │  │
│  │  │   [notification-service-aci]                   │  │  │
│  │  │   Public IP: xx.xx.xx.xx:5003                  │  │  │
│  │  │                                                 │  │  │
│  │  │   [analytics-service-aci]                      │  │  │
│  │  │   Public IP: xx.xx.xx.xx:5004                  │  │  │
│  │  └─────────────────────────────────────────────────┘  │  │
│  │                                                         │  │
│  │  Each Container: 0.5 CPU, 0.5GB RAM                    │  │
│  └─────────────────────────────────────────────────────────┘  │
│                                                                │
│  Benefits: Quick deployment, pay-per-second billing           │
└───────────────────────────────────────────────────────────────┘
```

### Option 4: Azure Kubernetes Service (AKS)

```
┌─────────────────────────────────────────────────────────────────┐
│                      Microsoft Azure Cloud                       │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │         Resource Group: healthcare-rg                    │   │
│  │                                                          │   │
│  │  ┌────────────────────────────────────────────────┐     │   │
│  │  │        Azure Kubernetes Service (AKS)          │     │   │
│  │  │        Cluster: healthcare-aks                 │     │   │
│  │  │                                                │     │   │
│  │  │  ┌──────────────────────────────────────────┐ │     │   │
│  │  │  │  Namespace: healthcare                   │ │     │   │
│  │  │  │                                          │ │     │   │
│  │  │  │  ┌────────────────┐  ┌───────────────┐  │ │     │   │
│  │  │  │  │ Patient Pod x2 │  │ Appt Pod x2   │  │ │     │   │
│  │  │  │  └────────────────┘  └───────────────┘  │ │     │   │
│  │  │  │                                          │ │     │   │
│  │  │  │  ┌────────────────┐  ┌───────────────┐  │ │     │   │
│  │  │  │  │ Notif Pod x2   │  │ Analyt Pod x2 │  │ │     │   │
│  │  │  │  └────────────────┘  └───────────────┘  │ │     │   │
│  │  │  │                                          │ │     │   │
│  │  │  │          ▲                               │ │     │   │
│  │  │  │          │ LoadBalancer                  │ │     │   │
│  │  │  │          │                               │ │     │   │
│  │  │  └──────────┼───────────────────────────────┘ │     │   │
│  │  │             │                                  │     │   │
│  │  └─────────────┼──────────────────────────────────┘     │   │
│  │                │                                         │   │
│  │         ┌──────▼────────┐                               │   │
│  │         │ Ingress NGINX │                               │   │
│  │         │ SSL/TLS Cert  │                               │   │
│  │         └───────────────┘                               │   │
│  │                │                                         │   │
│  │         Public IP / DNS                                 │   │
│  └──────────────────────────────────────────────────────────┘   │
│                                                                  │
│  Features:                                                       │
│  • High Availability (2 replicas)                               │
│  • Auto-scaling                                                 │
│  • Health checks & self-healing                                 │
│  • Rolling updates                                              │
│                                                                  │
│  Node Pool: 3 nodes (Standard_D2s_v3)                           │
└─────────────────────────────────────────────────────────────────┘
```

---

## Data Flow Architecture

### Patient Appointment Booking Flow

```
1. Client Request
   │
   ├─→ [Patient Service]
   │   • Create/Validate patient
   │   • Check telemedicine eligibility
   │   └─→ Return patient ID
   │
   ├─→ [Appointment Service]
   │   • Check doctor availability
   │   • Validate time slot
   │   • Check scheduling conflicts
   │   • Create appointment
   │   └─→ Return appointment ID
   │
   ├─→ [Notification Service]
   │   • Send confirmation email
   │   • Send SMS reminder
   │   • Track delivery status
   │   └─→ Return notification ID
   │
   └─→ [Analytics Service]
       • Log appointment creation
       • Update dashboard metrics
       • Track telemedicine usage
       └─→ Return confirmation

2. Client receives confirmation with all IDs
```

### Telemedicine Appointment Flow (v2.0)

```
┌──────────┐
│  Client  │
└────┬─────┘
     │
     │ 1. Create patient with telemedicine_enabled=true
     ▼
┌────────────────┐
│ Patient Service│
└───────┬────────┘
        │ 2. Return patient_id
        ▼
     Client
        │ 3. Create telemedicine appointment
        ▼
┌─────────────────────┐
│ Appointment Service │
└──────────┬──────────┘
           │ 4. Check conflicts & create
           │    type="telemedicine"
           │    telemedicine_link="..."
           ▼
        Client
           │ 5. Send telemedicine link notification
           ▼
┌──────────────────────┐
│ Notification Service │
└──────────┬───────────┘
           │ 6. Email/SMS with video link
           ▼
        Patient
           │
           │ 7. Join via telemedicine_link
           ▼
    Virtual Meeting
```

---

## Network Architecture

### Docker Network Topology

```
┌────────────────────────────────────────────────────┐
│         healthcare-network (bridge)                 │
│                                                     │
│  ┌──────────────┐       ┌────────────────────┐    │
│  │   patient    │◄─────►│    appointment     │    │
│  │  -service    │       │     -service       │    │
│  │  172.20.0.2  │       │    172.20.0.3      │    │
│  └──────────────┘       └────────────────────┘    │
│         ▲                         ▲                │
│         │                         │                │
│         │                         │                │
│         ▼                         ▼                │
│  ┌──────────────┐       ┌────────────────────┐    │
│  │notification  │◄─────►│    analytics       │    │
│  │  -service    │       │     -service       │    │
│  │  172.20.0.4  │       │    172.20.0.5      │    │
│  └──────────────┘       └────────────────────┘    │
│                                                     │
│  DNS: Service names resolve automatically          │
│  Security: Isolated from host network              │
└────────────────────────────────────────────────────┘
            │
            │ Port Mapping
            ▼
┌────────────────────────────────────────────────────┐
│              Host Network (Windows)                 │
│                                                     │
│  localhost:5001 → patient-service:5001             │
│  localhost:5002 → appointment-service:5002         │
│  localhost:5003 → notification-service:5003        │
│  localhost:5004 → analytics-service:5004           │
└────────────────────────────────────────────────────┘
```

---

## Security Architecture

```
┌────────────────────────────────────────────────────┐
│               Security Layers                       │
├────────────────────────────────────────────────────┤
│                                                     │
│  Layer 1: Network Isolation                        │
│  ├─ Private Docker network                         │
│  ├─ Service-to-service communication only          │
│  └─ No direct external access (except via ports)   │
│                                                     │
│  Layer 2: Container Isolation                      │
│  ├─ Separate containers per service                │
│  ├─ Resource limits (CPU, Memory)                  │
│  └─ Read-only file systems (recommended)           │
│                                                     │
│  Layer 3: Application Security                     │
│  ├─ Input validation on all endpoints              │
│  ├─ Environment-based configuration                │
│  └─ API versioning for compatibility               │
│                                                     │
│  Layer 4: Data Security (Future)                   │
│  ├─ JWT authentication                             │
│  ├─ Role-based access control (RBAC)               │
│  ├─ Encrypted data storage                         │
│  └─ HTTPS/TLS for all communications               │
│                                                     │
│  Layer 5: Infrastructure Security                  │
│  ├─ Azure Key Vault for secrets                    │
│  ├─ Private Container Registry                     │
│  ├─ Network Security Groups (NSG)                  │
│  └─ Azure Active Directory integration             │
└────────────────────────────────────────────────────┘
```

---

## Monitoring & Observability Architecture (Future)

```
┌─────────────────────────────────────────────────────┐
│           Monitoring Stack (Planned v2.1)            │
├─────────────────────────────────────────────────────┤
│                                                      │
│  ┌──────────────┐    ┌───────────────┐             │
│  │ Prometheus   │◄───│  Services     │             │
│  │   Metrics    │    │  /metrics     │             │
│  └──────┬───────┘    └───────────────┘             │
│         │                                            │
│         │                                            │
│         ▼                                            │
│  ┌──────────────┐    ┌───────────────┐             │
│  │   Grafana    │◄───│   AlertMgr    │             │
│  │  Dashboards  │    │               │             │
│  └──────────────┘    └───────────────┘             │
│         │                                            │
│         │                                            │
│         ▼                                            │
│  ┌──────────────┐    ┌───────────────┐             │
│  │     ELK      │◄───│   Services    │             │
│  │   Logging    │    │   Logs        │             │
│  └──────────────┘    └───────────────┘             │
│                                                      │
└─────────────────────────────────────────────────────┘
```

---

## Scalability Model

```
Development (Local)        Production (Azure AKS)
┌──────────────┐          ┌─────────────────────────┐
│ 1 replica    │          │   2-10 replicas         │
│ per service  │   ────►  │   Auto-scaling enabled  │
│              │          │   Load balanced         │
└──────────────┘          └─────────────────────────┘
    ~2GB RAM                   ~8-40GB RAM
    4 containers               8-40 pods

Vertical Scaling          Horizontal Scaling
• Increase RAM            • Add more replicas
• Add CPU cores           • Distribute across nodes
• Larger containers       • Geographic distribution
```

---

*Architecture Documentation v2.0.0*  
*Healthcare Appointment Management System*
