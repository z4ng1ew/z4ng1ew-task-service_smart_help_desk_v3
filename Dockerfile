# web-dashboard/Dockerfile
# Используем официальный образ Node.js как базовый
FROM node:18-alpine AS builder

# Устанавливаем рабочую директорию
WORKDIR /app

# Копируем package.json и package-lock.json (если есть)
# Это позволяет использовать кэш Docker слоев для зависимостей
COPY package*.json ./

# Устанавливаем зависимости
RUN npm ci --only=production && npm cache clean --force

# Копируем исходный код приложения
COPY . .

# Собираем приложение для production
# VITE_API_BASE_URL будет передан во время сборки или через env в runtime (см. ниже)
RUN npm run build

# --- Финальный этап ---
FROM nginx:alpine

# Копируем собранные файлы из этапа builder в папку по умолчанию для Nginx
COPY --from=builder /app/dist /usr/share/nginx/html

# Копируем кастомный конфиг Nginx (опционально, но рекомендуется)
# COPY nginx.conf /etc/nginx/nginx.conf

# Открываем порт 80
EXPOSE 80

# Запускаем Nginx в foreground режиме
CMD ["nginx", "-g", "daemon off;"]
