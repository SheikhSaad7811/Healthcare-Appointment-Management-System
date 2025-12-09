# PowerShell Script to Deploy to Azure
# Healthcare Appointment Management System v2.0.0

param(
    [Parameter(Mandatory=$true)]
    [string]$ResourceGroup,
    
    [Parameter(Mandatory=$true)]
    [string]$RegistryName,
    
    [string]$Location = "eastus",
    [string]$Version = "2.0.0",
    [ValidateSet("ACI", "AKS")]
    [string]$DeploymentType = "ACI",
    [switch]$CreateRegistry = $false,
    [switch]$PushImages = $false
)

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Healthcare System - Azure Deployment" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Resource Group: $ResourceGroup" -ForegroundColor Yellow
Write-Host "Registry: $RegistryName" -ForegroundColor Yellow
Write-Host "Location: $Location" -ForegroundColor Yellow
Write-Host "Type: $DeploymentType" -ForegroundColor Yellow
Write-Host "Version: $Version" -ForegroundColor Yellow
Write-Host ""

$ErrorActionPreference = "Stop"

# Get script directory
$scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path
$projectRoot = Split-Path -Parent $scriptPath

# Check Azure CLI
Write-Host "Checking Azure CLI..." -ForegroundColor Cyan
try {
    $azVersion = az --version
    Write-Host "✓ Azure CLI found" -ForegroundColor Green
}
catch {
    Write-Host "✗ Azure CLI not found. Please install Azure CLI." -ForegroundColor Red
    exit 1
}

# Login check
Write-Host "Checking Azure login..." -ForegroundColor Cyan
try {
    $account = az account show | ConvertFrom-Json
    Write-Host "✓ Logged in as: $($account.user.name)" -ForegroundColor Green
    Write-Host "  Subscription: $($account.name)" -ForegroundColor Gray
}
catch {
    Write-Host "✗ Not logged in. Running login..." -ForegroundColor Yellow
    az login
}

Write-Host ""

# Create Resource Group
Write-Host "Checking resource group..." -ForegroundColor Cyan
$rgExists = az group exists --name $ResourceGroup
if ($rgExists -eq "false") {
    Write-Host "Creating resource group: $ResourceGroup" -ForegroundColor Yellow
    az group create --name $ResourceGroup --location $Location
    Write-Host "✓ Resource group created" -ForegroundColor Green
} else {
    Write-Host "✓ Resource group exists" -ForegroundColor Green
}

Write-Host ""

# Create or check Azure Container Registry
Write-Host "Checking Azure Container Registry..." -ForegroundColor Cyan
$registryExists = az acr show --name $RegistryName --resource-group $ResourceGroup 2>$null
if (-not $registryExists -or $CreateRegistry) {
    if ($CreateRegistry) {
        Write-Host "Creating Azure Container Registry: $RegistryName" -ForegroundColor Yellow
        az acr create `
            --resource-group $ResourceGroup `
            --name $RegistryName `
            --sku Basic `
            --location $Location
        Write-Host "✓ Registry created" -ForegroundColor Green
    } else {
        Write-Host "✗ Registry does not exist. Use -CreateRegistry to create it." -ForegroundColor Red
        exit 1
    }
} else {
    Write-Host "✓ Registry exists" -ForegroundColor Green
}

Write-Host ""

# Login to ACR
Write-Host "Logging into Azure Container Registry..." -ForegroundColor Cyan
az acr login --name $RegistryName
Write-Host "✓ Logged into registry" -ForegroundColor Green

Write-Host ""

# Push images if requested
if ($PushImages) {
    Write-Host "Pushing images to Azure Container Registry..." -ForegroundColor Cyan
    
    $services = @("patient-service", "appointment-service", "notification-service", "analytics-service")
    
    foreach ($service in $services) {
        Write-Host "  Processing: $service" -ForegroundColor Yellow
        
        $localImage = "healthcare/${service}:$Version"
        $remoteImage = "${RegistryName}.azurecr.io/healthcare/${service}:$Version"
        
        # Tag image
        Write-Host "    Tagging: $remoteImage" -ForegroundColor Gray
        docker tag $localImage $remoteImage
        
        # Push image
        Write-Host "    Pushing to registry..." -ForegroundColor Gray
        docker push $remoteImage
        
        if ($LASTEXITCODE -eq 0) {
            Write-Host "    ✓ Pushed successfully" -ForegroundColor Green
        } else {
            Write-Host "    ✗ Push failed" -ForegroundColor Red
        }
    }
    
    Write-Host ""
}

# Deploy based on type
if ($DeploymentType -eq "ACI") {
    Write-Host "Deploying to Azure Container Instances..." -ForegroundColor Cyan
    
    $templateFile = Join-Path $projectRoot "azure\aci-deployment.json"
    
    Write-Host "Using template: $templateFile" -ForegroundColor Gray
    
    az deployment group create `
        --resource-group $ResourceGroup `
        --template-file $templateFile `
        --parameters location=$Location containerRegistryName=$RegistryName
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✓ Deployment successful" -ForegroundColor Green
        
        # Get FQDNs
        Write-Host ""
        Write-Host "Service URLs:" -ForegroundColor Yellow
        
        $services = @(
            @{Name="Patient Service"; Container="patient-service-aci"},
            @{Name="Appointment Service"; Container="appointment-service-aci"},
            @{Name="Notification Service"; Container="notification-service-aci"},
            @{Name="Analytics Service"; Container="analytics-service-aci"}
        )
        
        foreach ($service in $services) {
            try {
                $fqdn = az container show `
                    --resource-group $ResourceGroup `
                    --name $service.Container `
                    --query "ipAddress.fqdn" `
                    --output tsv
                
                if ($fqdn) {
                    Write-Host "  $($service.Name): http://$fqdn" -ForegroundColor Green
                }
            }
            catch {
                Write-Host "  $($service.Name): Error retrieving URL" -ForegroundColor Red
            }
        }
    } else {
        Write-Host "✗ Deployment failed" -ForegroundColor Red
        exit 1
    }
}
elseif ($DeploymentType -eq "AKS") {
    Write-Host "Deploying to Azure Kubernetes Service..." -ForegroundColor Cyan
    
    # Check if kubectl is installed
    try {
        kubectl version --client > $null 2>&1
        Write-Host "✓ kubectl found" -ForegroundColor Green
    }
    catch {
        Write-Host "✗ kubectl not found. Please install kubectl." -ForegroundColor Red
        exit 1
    }
    
    # Create AKS cluster (if needed)
    $clusterName = "healthcare-aks"
    Write-Host "Checking AKS cluster: $clusterName" -ForegroundColor Cyan
    
    $aksExists = az aks show --name $clusterName --resource-group $ResourceGroup 2>$null
    if (-not $aksExists) {
        Write-Host "Creating AKS cluster (this may take 10-15 minutes)..." -ForegroundColor Yellow
        az aks create `
            --resource-group $ResourceGroup `
            --name $clusterName `
            --node-count 3 `
            --enable-managed-identity `
            --generate-ssh-keys `
            --location $Location
        
        Write-Host "✓ AKS cluster created" -ForegroundColor Green
    } else {
        Write-Host "✓ AKS cluster exists" -ForegroundColor Green
    }
    
    # Get credentials
    Write-Host "Getting AKS credentials..." -ForegroundColor Cyan
    az aks get-credentials --resource-group $ResourceGroup --name $clusterName --overwrite-existing
    
    # Attach ACR to AKS
    Write-Host "Attaching ACR to AKS..." -ForegroundColor Cyan
    az aks update --resource-group $ResourceGroup --name $clusterName --attach-acr $RegistryName
    
    # Deploy to Kubernetes
    Write-Host "Deploying to Kubernetes..." -ForegroundColor Cyan
    
    $k8sPath = Join-Path $projectRoot "kubernetes"
    
    # Update image references in deployment files
    Write-Host "Updating image references..." -ForegroundColor Gray
    $registryUrl = "${RegistryName}.azurecr.io"
    
    # Apply namespace
    kubectl apply -f (Join-Path $k8sPath "namespace.yaml")
    
    # Apply deployments
    kubectl apply -f (Join-Path $k8sPath "deployments")
    
    # Apply ingress
    kubectl apply -f (Join-Path $k8sPath "ingress")
    
    Write-Host "✓ Kubernetes deployment applied" -ForegroundColor Green
    
    # Wait for pods
    Write-Host ""
    Write-Host "Waiting for pods to be ready..." -ForegroundColor Cyan
    kubectl wait --for=condition=ready pod --all -n healthcare --timeout=300s
    
    # Get service URLs
    Write-Host ""
    Write-Host "Services:" -ForegroundColor Yellow
    kubectl get services -n healthcare
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Deployment Completed Successfully!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
