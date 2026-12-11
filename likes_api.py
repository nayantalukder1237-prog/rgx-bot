import httpx
from config import API_URL, API_KEY

async def send_likes(uid: str, region: str):
    """
    Returns: dict with before, after, status
    Tomar API onujayi URL / params change korte hobe
    """
    try:
        async with httpx.AsyncClient(timeout=60) as client:
            res = await client.get(API_URL, params={
                "uid": uid,
                "region": region,
                "key": API_KEY
            })
            data = res.json()
            # Example API response: {"before": 100, "after": 200, "status": "success"}
            return {
                "before": data.get("before", 0),
                "after": data.get("after", 0),
                "status": "Success" if data.get("status") in ["success", "ok", True] else "Failed",
                "raw": data
            }
    except Exception as e:
        return {"before": 0, "after": 0, "status": "Failed", "raw": str(e)}