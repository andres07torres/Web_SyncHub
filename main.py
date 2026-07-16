import logging
import os
import hmac
import hashlib
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from dotenv import load_dotenv
from fastapi import FastAPI, Request, Header, HTTPException, BackgroundTasks, Depends
import httpx

load_dotenv()

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("sync_hub")

app = FastAPI()

REQUIRED_ENV_VARS = {
    "GITHUB_WEBHOOK_SECRET": "Secreto del webhook de GitHub",
    "TELEGRAM_BOT_TOKEN": "Token del bot de Telegram",
    "TELEGRAM_CHAT_ID": "ID del chat/grupo de Telegram",
}

missing = [k for k in REQUIRED_ENV_VARS if not os.getenv(k)]
if missing:
    for k in missing:
        logger.error("Variable de entorno faltante: %s - %s", k, REQUIRED_ENV_VARS[k])
    raise SystemExit(1)

GITHUB_SECRET = os.getenv("GITHUB_WEBHOOK_SECRET")
TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

logger.info("SyncHub iniciado correctamente")

async def verify_github_signature(request: Request, x_hub_signature_256: str = Header(None)):
    if not x_hub_signature_256:
        raise HTTPException(status_code=401, detail="Firma no proporcionada.")

    payload_body = await request.body()

    hash_object = hmac.new(
        GITHUB_SECRET.encode('utf-8'),
        msg=payload_body,
        digestmod=hashlib.sha256
    )
    expected_signature = "sha256=" + hash_object.hexdigest()

    if not hmac.compare_digest(expected_signature, x_hub_signature_256):
        raise HTTPException(status_code=403, detail="Firma criptográfica inválida.")


async def process_github_event(payload: dict):
    try:
        if payload.get("action") == "closed" and "pull_request" in payload:
            pr = payload["pull_request"]

            base_branch = pr["base"]["ref"]
            head_branch = pr["head"]["ref"]

            if pr.get("merged") is True and base_branch in ["main", "master", "pruebas"]:

                commit_sha = pr.get("merge_commit_sha") or pr["head"]["sha"]
                commit_short = commit_sha[:7]
                merged_at_raw = pr.get("merged_at", "")
                if merged_at_raw:
                    dt_utc = datetime.fromisoformat(merged_at_raw.replace("Z", "+00:00"))
                    dt_ec = dt_utc.astimezone(ZoneInfo("America/Guayaquil"))
                    merged_at = dt_ec.strftime("%d/%m/%Y %H:%M")
                else:
                    merged_at = ""
                commit_url = f"{pr['html_url'].split('/pull/')[0]}/commit/{commit_sha}"
                mensaje = (
                    f"🚀 <b>Nuevo Merge!</b>\n\n"
                    f"👨‍💻 <b>Autor:</b> {pr['user']['login']}\n"
                    f"📁 <b>Repositorio:</b> {payload['repository']['name']}\n"
                    f"🔀 <b>Ramas:</b> <code>{head_branch}</code> ➔ <code>{base_branch}</code>\n"
                    f"📝 <b>PR:</b> <a href='{pr['html_url']}'>{pr['title']}</a>\n"
                    f"✅ <b>Commit:</b> <a href='{commit_url}'>{commit_short}</a> — {merged_at}"
                )

                url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
                async with httpx.AsyncClient(timeout=10.0) as client:
                    resp = await client.post(url, json={
                        "chat_id": TELEGRAM_CHAT_ID,
                        "text": mensaje,
                        "parse_mode": "HTML",
                        "disable_web_page_preview": True
                    })
                    resp.raise_for_status()
                    logger.info("Notificacion enviada a Telegram para PR #%s", pr["number"])
    except Exception as e:
        logger.error("Error al procesar evento de GitHub: %s", e, exc_info=True)

@app.post("/webhook/github", dependencies=[Depends(verify_github_signature)])
async def github_webhook(request: Request, background_tasks: BackgroundTasks):
    payload = await request.json()
    background_tasks.add_task(process_github_event, payload)
    logger.info("Webhook recibido - evento: %s, accion: %s", request.headers.get("x-github-event"), payload.get("action"))
    return {"status": "ok"}