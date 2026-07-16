import httpx
import hmac
import hashlib
import json
import asyncio
import os
from dotenv import load_dotenv

load_dotenv()

async def simular_github():
    secret_str = os.getenv("GITHUB_WEBHOOK_SECRET")
    if not secret_str:
        print("❌ Error: No se encontró GITHUB_WEBHOOK_SECRET en el .env")
        return
    
    secret = secret_str.encode('utf-8')

    payload = {
        "action": "closed",
        "pull_request": {
            "merged": True,
            "title": "Integración del módulo y validación",
            "html_url": "https://github.com/tu-equipo/proyecto-uni/pull/1",
            "user": {"login": "CarlosTorres"},
            "base": {"ref": "main"}
        },
        "repository": {"name": "Api_SyncHub"}
    }

    payload_bytes = json.dumps(payload).encode('utf-8')

    signature = "sha256=" + hmac.new(secret, payload_bytes, hashlib.sha256).hexdigest()
    headers = {"X-Hub-Signature-256": signature}

    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                "http://localhost:8000/webhook/github", 
                content=payload_bytes, 
                headers=headers
            )
            print(f"✅ Respuesta de la API (Status {response.status_code}): {response.json()}")
        except Exception as e:
            print(f"❌ Error de conexión: {e}. ¿Está encendido el servidor Uvicorn?")

asyncio.run(simular_github())