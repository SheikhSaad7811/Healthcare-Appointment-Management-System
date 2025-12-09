# Healthcare Appointment Management System

## Project Overview

A comprehensive Dockerized healthcare appointment management system deployed across VMware, Azure, and Docker platforms. This system manages patient appointments, notifications, telemedicine, and analytics for a multi-clinic healthcare network.

## Project Update Report
- Full v2.0.0 update details, architecture, fixes, Docker images, and future work are documented in `docs/PROJECT_UPDATE_REPORT.md`.
- Quick link: `docs/PROJECT_UPDATE_REPORT.md`

## Scenario

**Company**: HealthCare Connect - A network of medical clinics across multiple locations

**Current State**: The organization operates a Dockerized application for managing patient appointments with four core microservices:
- Patient Management Service
- Appointment Scheduling Service
- Notification Service
- Analytics Dashboard Service

**Objective**: Update the existing Dockerized application to:
1. Add telemedicine support for virtual consultations
2. Fix scheduling conflict bugs in the appointment system
3. Improve notification delivery with SMS and email integration
4. Add real-time analytics dashboard
5. Optimize Docker images for better performance

## Architecture

### Microservices
1. **Patient Service** (Port 5001) - Manages patient records and profiles
2. **Appointment Service** (Port 5002) - Handles appointment scheduling and conflicts
3. **Notification Service** (Port 5003) - Sends SMS, email, and push notifications
4. **Analytics Service** (Port 5004) - Provides real-time dashboard and reports

### Technology Stack
- **Backend**: Python (Flask)
- **Database**: PostgreSQL, Redis (caching)
- **Containerization**: Docker
- **Orchestration**: Docker Compose, Kubernetes
- **Cloud Platform**: Azure (ACI, AKS)
- **Virtualization**: VMware (for on-premise deployment)

## Project Structure

```
healthcare-appointment-system/
├── services/
│   ├── patient-service/
│   ├── appointment-service/
│   ├── notification-service/
│   └── analytics-service/
├── docker/
│   ├── docker-compose.yml
│   ├── docker-compose.prod.yml
│   └── .env.example
├── kubernetes/
│   ├── deployments/
│   ├── services/
│   └── ingress/
├── azure/
│   ├── aci-deployment.json
│   └── aks-deployment.yaml
├── scripts/
│   ├── build-images.ps1
│   ├── deploy-azure.ps1
│   └── version-update.ps1
├── docs/
│   ├── UPDATES.md
│   ├── DEPLOYMENT.md
│   └── API.md
└── README.md
```

## Quick Start

See [DEPLOYMENT.md](docs/DEPLOYMENT.md) for detailed instructions.

## Version Information

- **Current Version**: 2.0.0
- **Previous Version**: 1.0.0
- **Release Date**: December 2025

## License

MIT License
