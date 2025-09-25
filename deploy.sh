#!/bin/bash

# deploy.sh
# Скрипт для деплоя task-service в Kubernetes

echo "🚀 Starting deployment of task-service..."

# --- 1. Применяем манифесты для task-service ---
echo "📦 Applying task-service manifests..."
kubectl apply -f k8s/task-service/

# --- 2. (Опционально) Применяем манифесты для других сервисов ---
# echo "📦 Applying MongoDB manifests..."
# kubectl apply -f k8s/mongodb/
# echo "📦 Applying Keycloak manifests..."
# kubectl apply -f k8s/keycloak/

# --- 3. Проверяем статус подов ---
echo "🔍 Checking pod status..."
kubectl get pods -l app=task-service

# --- 4. (Опционально) Ждем, пока поды будут готовы ---
# echo "⏳ Waiting for pods to be ready..."
# kubectl wait --for=condition=ready pod -l app=task-service --timeout=300s

# --- 5. Проверяем статус сервисов ---
echo "🌐 Checking service status..."
kubectl get svc task-service

# --- 6. Проверяем статус ingress ---
echo "🔗 Checking ingress status..."
kubectl get ingress task-service-ingress

echo "✅ Deployment process finished."

# --- 7. (Опционально) Получаем логи последнего пода ---
# echo "📋 Getting logs from the latest task-service pod..."
# LATEST_POD=$(kubectl get pods -l app=task-service -o jsonpath='{.items[0].metadata.name}')
# kubectl logs $LATEST_POD

# --- 8. (Опционально) Port-forward для локального тестирования ---
# echo "🔌 Setting up port-forward to localhost:8000..."
# kubectl port-forward service/task-service 8000:80


# chmod +x deploy.sh
# ./deploy.sh    - команда запуска деплоя