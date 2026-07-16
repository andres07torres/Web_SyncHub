# 🔗 SyncHub - Webhook de GitHub a Telegram

![Estado](https://img.shields.io/badge/Estado-Completado-success?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.13-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.139-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Container-2496ED?style=for-the-badge&logo=docker&logoColor=white)

API que recibe webhooks de GitHub y envía notificaciones a Telegram cuando se fusiona un Pull Request a las ramas protegidas (`main`, `master`, `pruebas`).

## 🚀 Características Principales

- **Validación Criptográfica**: Verifica la firma HMAC-SHA256 de cada webhook para garantizar que solo GitHub legítimo pueda enviar eventos.
- **Notificaciones en Tiempo Real**: Envía un mensaje formateado a Telegram con detalles del merge (autor, repositorio, ramas origen/destino, enlace al PR).
- **Filtro Inteligente**: Solo notifica merges a las ramas configuradas (`main`, `master`, `pruebas`), ignorando el resto.
- **Procesamiento Asíncrono**: Las tareas se ejecutan en segundo plano para responder inmediatamente a GitHub sin timeouts.

## 🛠️ Stack Tecnológico

- **Lenguaje:** ![Python](https://img.shields.io/badge/-Python-3776AB?style=flat-square&logo=python&logoColor=white) 3.13
- **Framework:** ![FastAPI](https://img.shields.io/badge/-FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)
- **Cliente HTTP:** ![HTTPX](https://img.shields.io/badge/-HTTPX-0CBD4B?style=flat-square)
- **Servidor ASGI:** ![Uvicorn](https://img.shields.io/badge/-Uvicorn-4990E2?style=flat-square)
- **Infraestructura:** ![Docker](https://img.shields.io/badge/-Docker-2496ED?style=flat-square&logo=docker&logoColor=white)

## 📂 Estructura del Proyecto

```text
Api_SyncHub/
├── tests/
│   └── test_webhook.py      # Pruebas unitarias con pytest
├── main.py                  # Punto de entrada de la API
├── Dockerfile               # Configuración del contenedor
├── .env.example             # Template de variables de entorno
├── requirements.txt         # Dependencias del proyecto
└── .gitignore               # Exclusiones del repositorio
```

## ⚙️ Configuración del Entorno (.env)

| Variable | Descripción |
|---|---|
| `GITHUB_WEBHOOK_SECRET` | Secreto configurado en el webhook de GitHub |
| `TELEGRAM_BOT_TOKEN` | Token del bot de Telegram (de @BotFather) |
| `TELEGRAM_CHAT_ID` | ID del chat/grupo donde se enviarán las notificaciones |

## 🐳 Docker

```bash
docker build -t api-synchub .
docker run -d -p 8000:8000 --env-file .env api-synchub
```

## 🧪 Tests

```bash
pytest tests/ -v
```

---
Desarrollado para mantener la visibilidad de los merges en el equipo.
