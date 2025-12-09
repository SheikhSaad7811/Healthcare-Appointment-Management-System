# Deployment Guide

## Healthcare Appointment Management System v2.0.0

This guide provides comprehensive instructions for deploying the Healthcare Appointment Management System across different platforms including Docker, Azure, and VMware environments.

---

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Local Development Deployment](#local-development-deployment)
3. [Docker Deployment](#docker-deployment)
4. [Azure Deployment](#azure-deployment)
5. [Kubernetes Deployment](#kubernetes-deployment)
6. [VMware Deployment](#vmware-deployment)
7. [Environment Configuration](#environment-configuration)
8. [Health Checks & Monitoring](#health-checks--monitoring)
9. [Troubleshooting](#troubleshooting)

---

## Prerequisites

### Software Requirements
- **Docker**: Version 20.10 or higher
- **Docker Compose**: Version 2.0 or higher
- **Azure CLI**: Version 2.40 or higher (for Azure deployment)
- **kubectl**: Version 1.24 or higher (for Kubernetes deployment)
- **PowerShell**: Version 5.1 or higher (Windows)
- **Git**: For cloning the repository

### Azure Requirements
- Active Azure subscription
- Azure Container Registry (ACR)
- Resource group created
- Sufficient quota for Container Instances or AKS

### VMware Requirements
- VMware vSphere or Workstation
- Ubuntu Server 22.04 LTS or similar
- Docker installed on VM
- Network connectivity configured

---

## Local Development Deployment

### Quick Start

1. **Clone the Repository**
   ```powershell
   git clone <repository-url>
   cd "Vss project"
   ```

2. **Configure Environment**
   ```powershell
   Copy-Item docker\.env.example docker\.env
   # Edit docker\.env with your configuration
   ```

3. **Build and Run Services**
   ```powershell
   cd docker
   docker-compose up -d
   ```

4. **Verify Deployment**
   ```powershell
   # Check running containers
   docker-compose ps
   
   # Check logs
   docker-compose logs -f
   ```

5. **Test Services**
   ```powershell
   # Patient Service
   Invoke-WebRequest http://localhost:5001/health
   
   # Appointment Service
   Invoke-WebRequest http://localhost:5002/health
   
   # Notification Service
   Invoke-WebRequest http://localhost:5003/health
   
   # Analytics Service
   Invoke-WebRequest http://localhost:5004/health
   ```

### Service URLs
- Patient Service: http://localhost:5001
- Appointment Service: http://localhost:5002
- Notification Service: http://localhost:5003
- Analytics Service: http://localhost:5004

---

## Docker Deployment

### Building Images

Use the provided build script:

```powershell
.\scripts\build-images.ps1
```

Or manually build each service:

```powershell
# Patient Service
docker build -t healthcare/patient-service:2.0.0 .\services\patient-service\

# Appointment Service
docker build -t healthcare/appointment-service:2.0.0 .\services\appointment-service\

# Notification Service
docker build -t healthcare/notification-service:2.0.0 .\services\notification-service\

# Analytics Service
docker build -t healthcare/analytics-service:2.0.0 .\services\analytics-service\
```

### Running with Docker Compose

**Development Environment:**
```powershell
cd docker
docker-compose up -d
```

**Production Environment:**
```powershell
cd docker
docker-compose -f docker-compose.prod.yml up -d
```

### Managing Services

```powershell
# View logs
docker-compose logs -f [service-name]

# Restart a service
docker-compose restart [service-name]

# Stop all services
docker-compose down

# Remove volumes
docker-compose down -v
```

### Image Versioning

Images are tagged with semantic versioning:
- `2.0.0` - Specific version
- `2.0` - Minor version
- `2` - Major version
- `latest` - Most recent build

---

## Azure Deployment

### Option 1: Azure Container Instances (ACI)

#### Setup Azure Resources

```powershell
# Login to Azure
az login

# Set subscription
az account set --subscription "<subscription-id>"

# Create resource group
az group create --name healthcare-rg --location eastus

# Create Azure Container Registry
az acr create --resource-group healthcare-rg --name healthcareacr --sku Basic
```

#### Push Images to ACR

```powershell
# Login to ACR
az acr login --name healthcareacr

# Tag images
docker tag healthcare/patient-service:2.0.0 healthcareacr.azurecr.io/healthcare/patient-service:2.0.0
docker tag healthcare/appointment-service:2.0.0 healthcareacr.azurecr.io/healthcare/appointment-service:2.0.0
docker tag healthcare/notification-service:2.0.0 healthcareacr.azurecr.io/healthcare/notification-service:2.0.0
docker tag healthcare/analytics-service:2.0.0 healthcareacr.azurecr.io/healthcare/analytics-service:2.0.0

# Push images
docker push healthcareacr.azurecr.io/healthcare/patient-service:2.0.0
docker push healthcareacr.azurecr.io/healthcare/appointment-service:2.0.0
docker push healthcareacr.azurecr.io/healthcare/notification-service:2.0.0
docker push healthcareacr.azurecr.io/healthcare/analytics-service:2.0.0
```

#### Deploy to ACI

```powershell
# Deploy using ARM template
az deployment group create `
  --resource-group healthcare-rg `
  --template-file .\azure\aci-deployment.json `
  --parameters location=eastus containerRegistryName=healthcareacr
```

#### Get Service URLs

```powershell
# Patient Service
az container show --resource-group healthcare-rg --name patient-service-aci --query ipAddress.fqdn

# Appointment Service
az container show --resource-group healthcare-rg --name appointment-service-aci --query ipAddress.fqdn

# Notification Service
az container show --resource-group healthcare-rg --name notification-service-aci --query ipAddress.fqdn

# Analytics Service
az container show --resource-group healthcare-rg --name analytics-service-aci --query ipAddress.fqdn
```

### Option 2: Azure Kubernetes Service (AKS)

#### Create AKS Cluster

```powershell
# Create AKS cluster
az aks create `
  --resource-group healthcare-rg `
  --name healthcare-aks `
  --node-count 3 `
  --enable-managed-identity `
  --generate-ssh-keys

# Get credentials
az aks get-credentials --resource-group healthcare-rg --name healthcare-aks

# Attach ACR to AKS
az aks update --resource-group healthcare-rg --name healthcare-aks --attach-acr healthcareacr
```

#### Deploy to AKS

```powershell
# Create namespace
kubectl apply -f .\kubernetes\namespace.yaml

# Deploy services
kubectl apply -f .\kubernetes\deployments\

# Deploy ingress
kubectl apply -f .\kubernetes\ingress\
```

---

## Kubernetes Deployment

### Prerequisites

- Kubernetes cluster (AKS, EKS, GKE, or on-premise)
- kubectl configured
- Ingress controller installed (NGINX recommended)

### Deployment Steps

1. **Create Namespace and Resources**
   ```powershell
   kubectl apply -f .\kubernetes\namespace.yaml
   ```

2. **Update Image References**
   
   Edit the deployment files in `kubernetes/deployments/` and replace:
   ```yaml
   image: yourregistry.azurecr.io/healthcare/[service]:2.0.0
   ```
   
   With your actual registry URL.

3. **Deploy Services**
   ```powershell
   kubectl apply -f .\kubernetes\deployments\patient-service.yaml
   kubectl apply -f .\kubernetes\deployments\appointment-service.yaml
   kubectl apply -f .\kubernetes\deployments\notification-service.yaml
   kubectl apply -f .\kubernetes\deployments\analytics-service.yaml
   ```

4. **Configure Ingress**
   ```powershell
   # Install NGINX Ingress Controller (if not already installed)
   kubectl apply -f https://raw.githubusercontent.com/kubernetes/ingress-nginx/controller-v1.8.1/deploy/static/provider/cloud/deploy.yaml
   
   # Apply ingress configuration
   kubectl apply -f .\kubernetes\ingress\ingress.yaml
   ```

5. **Verify Deployment**
   ```powershell
   # Check pods
   kubectl get pods -n healthcare
   
   # Check services
   kubectl get services -n healthcare
   
   # Check ingress
   kubectl get ingress -n healthcare
   ```

### Scaling Services

```powershell
# Scale a deployment
kubectl scale deployment patient-service --replicas=3 -n healthcare

# Auto-scaling
kubectl autoscale deployment patient-service --min=2 --max=10 --cpu-percent=80 -n healthcare
```

---

## VMware Deployment

### Option 1: Docker on VMware VM

1. **Prepare Ubuntu VM**
   - Create Ubuntu Server 22.04 LTS VM
   - Allocate: 4 CPU, 8GB RAM, 50GB disk
   - Configure network (bridged or NAT)

2. **Install Docker**
   ```bash
   # Update system
   sudo apt update && sudo apt upgrade -y
   
   # Install Docker
   curl -fsSL https://get.docker.com -o get-docker.sh
   sudo sh get-docker.sh
   
   # Install Docker Compose
   sudo apt install docker-compose -y
   
   # Add user to docker group
   sudo usermod -aG docker $USER
   ```

3. **Deploy Application**
   ```bash
   # Clone repository
   git clone <repository-url>
   cd "Vss project"
   
   # Configure environment
   cp docker/.env.example docker/.env
   nano docker/.env
   
   # Start services
   cd docker
   docker-compose up -d
   ```

4. **Configure Firewall**
   ```bash
   sudo ufw allow 5001:5004/tcp
   sudo ufw enable
   ```

### Option 2: Kubernetes on VMware

1. **Deploy Kubernetes Cluster**
   - Use VMware Tanzu, kubeadm, or k3s
   - Minimum 3 nodes: 1 control plane, 2 workers

2. **Follow Kubernetes Deployment Steps** (See above)

---

## Environment Configuration

### Required Environment Variables

Create a `.env` file in the `docker/` directory:

```env
# Azure Configuration
AZURE_REGISTRY=yourregistry.azurecr.io
AZURE_SUBSCRIPTION_ID=your-subscription-id
AZURE_RESOURCE_GROUP=healthcare-rg
AZURE_LOCATION=eastus

# Service Configuration
ENVIRONMENT=production
LOG_LEVEL=info
VERSION=2.0.0

# Notification Service
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@example.com
SMTP_PASSWORD=your-app-password

TWILIO_ACCOUNT_SID=your-account-sid
TWILIO_AUTH_TOKEN=your-auth-token
TWILIO_PHONE_NUMBER=+1234567890

# Security
JWT_SECRET_KEY=your-secret-key
API_KEY=your-api-key
```

---

## Health Checks & Monitoring

### Health Check Endpoints

Each service exposes a health check endpoint:

```powershell
# Check all services
Invoke-WebRequest http://localhost:5001/health | ConvertFrom-Json
Invoke-WebRequest http://localhost:5002/health | ConvertFrom-Json
Invoke-WebRequest http://localhost:5003/health | ConvertFrom-Json
Invoke-WebRequest http://localhost:5004/health | ConvertFrom-Json
```

### Docker Health Checks

```powershell
# View health status
docker ps

# Check specific container health
docker inspect --format='{{.State.Health.Status}}' patient-service
```

### Kubernetes Health Checks

```powershell
# Check pod health
kubectl get pods -n healthcare

# Describe pod for details
kubectl describe pod <pod-name> -n healthcare
```

### Monitoring with Analytics Service

Access real-time metrics:
```powershell
# Performance metrics
Invoke-WebRequest http://localhost:5004/api/v2/analytics/performance | ConvertFrom-Json

# Dashboard
Invoke-WebRequest http://localhost:5004/api/v2/analytics/dashboard | ConvertFrom-Json
```

---

## Troubleshooting

### Common Issues

#### Issue: Container fails to start

**Solution:**
```powershell
# Check logs
docker-compose logs [service-name]

# Check container status
docker ps -a

# Restart service
docker-compose restart [service-name]
```

#### Issue: Port already in use

**Solution:**
```powershell
# Find process using port
netstat -ano | findstr :5001

# Stop process or change port in docker-compose.yml
```

#### Issue: Services can't communicate

**Solution:**
```powershell
# Check network
docker network ls
docker network inspect healthcare-network

# Recreate network
docker-compose down
docker-compose up -d
```

#### Issue: Azure deployment fails

**Solution:**
```powershell
# Check Azure login
az account show

# Verify resource group
az group show --name healthcare-rg

# Check deployment logs
az deployment group show --resource-group healthcare-rg --name <deployment-name>
```

### Logs

```powershell
# Docker logs
docker-compose logs -f --tail=100

# Kubernetes logs
kubectl logs -f deployment/patient-service -n healthcare

# Azure Container Instances logs
az container logs --resource-group healthcare-rg --name patient-service-aci
```

### Performance Issues

```powershell
# Check resource usage
docker stats

# Kubernetes resource usage
kubectl top pods -n healthcare
kubectl top nodes
```

---

## Backup & Recovery

### Backing Up Configuration

```powershell
# Backup environment files
Copy-Item docker\.env docker\.env.backup

# Backup Docker volumes (if using)
docker run --rm -v healthcare_data:/data -v ${PWD}:/backup ubuntu tar czf /backup/data-backup.tar.gz /data
```

### Disaster Recovery

```powershell
# Stop services
docker-compose down

# Restore configuration
Copy-Item docker\.env.backup docker\.env

# Restore volumes
docker run --rm -v healthcare_data:/data -v ${PWD}:/backup ubuntu tar xzf /backup/data-backup.tar.gz -C /

# Restart services
docker-compose up -d
```

---

## Security Best Practices

1. **Use HTTPS in production** - Configure SSL/TLS certificates
2. **Secure secrets** - Use Azure Key Vault or Kubernetes Secrets
3. **Network isolation** - Use private networks for inter-service communication
4. **Regular updates** - Keep Docker images and dependencies updated
5. **Access control** - Implement authentication and authorization
6. **Monitoring** - Set up logging and alerting

---

## Next Steps

After deployment:

1. ✅ Verify all health checks pass
2. ✅ Test each service endpoint
3. ✅ Configure monitoring and alerts
4. ✅ Set up backup procedures
5. ✅ Document any customizations
6. ✅ Train team on operations

---

## Support

For issues or questions:
- Check the troubleshooting section
- Review service logs
- Consult the API documentation
- Contact the development team

---

*Deployment Guide v2.0.0 - Updated December 8, 2025*
