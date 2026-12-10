from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel
from core_agent import chat_with_scammer, history
from url_scanner import analyze_phishing_url

app = FastAPI(title="AI主动反诈蜜罐与情报取证系统")


class ChatRequest(BaseModel):
    message: str
    platform: str = "微信"
    rollback_last: bool = False


@app.get("/")
async def serve_ui():
    return FileResponse("index.html")


@app.post("/api/chat")
async def chat_endpoint(req: ChatRequest):
    agent_resp = chat_with_scammer(
        req.message,
        platform=req.platform,
        rollback_last=req.rollback_last
    )

    url_reports = []
    for u in agent_resp.intel.phishing_urls:
        url_reports.append(analyze_phishing_url(u))

    return {
        "agent": agent_resp.model_dump(),
        "url_reports": url_reports
    }


@app.post("/api/reset")
async def reset_endpoint():
    del history[1:]
    return {"status": "ok"}