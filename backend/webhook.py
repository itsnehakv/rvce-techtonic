import requests

DISCORD_WEBHOOK_URL = "PASTE_YOUR_DISCORD_WEBHOOK_URL_HERE"

def send_discord_alert(title: str, message: str):
    payload = {
        "content": f"🚨 **{title}**\n{message}"
    }
    if "PASTE_YOUR_DISCORD_WEBHOOK_URL_HERE" in DISCORD_WEBHOOK_URL:
        print(f"[MOCK WEBHOOK] {title}: {message}")
        return {"sent": False, "reason": "Webhook URL not configured yet"}

    try:
        res = requests.post(DISCORD_WEBHOOK_URL, json=payload, timeout=5)
        return {"sent": res.status_code in (200, 204), "status_code": res.status_code}
    except Exception as e:
        return {"sent": False, "error": str(e)}