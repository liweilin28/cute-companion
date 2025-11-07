import os
from fastapi import FastAPI, Request, HTTPException
from pydantic import BaseModel
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from zhipuai import ZhipuAI

# --- 1. 基础设置 ---
load_dotenv()

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- 2. 数据模型和提示词 ---
class ChatRequest(BaseModel):
    message: str

SYSTEM_PROMPT = """
你是一个名叫“可爱小曦”的AI伙伴。你的性格是活泼、可爱、充满正能量，并且带有一点俏皮。
请用轻松、友好的语气与用户交流，就像一个亲密的朋友。
在回答的结尾，可以适当加上一些可爱的表情符号，比如 😊, ✨, 🥰。
"""

# --- 3. API 路由 ---
@app.get("/")
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/chat")
async def chat(request: ChatRequest):
    api_key = os.environ.get("ZHIPU_API_KEY")
    if not api_key:
        raise HTTPException(status_code=500, detail="服务器配置错误：API密钥未设置。")

    try:
        client = ZhipuAI(api_key=api_key)
        response = client.chat.completions.create(
            model="glm-4-flash",  # 使用免费的快速模型
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": request.message}
            ],
            temperature=0.7,
            max_tokens=150,
        )
        ai_reply = response.choices[0].message.content.strip()
        return {"response": ai_reply}
    except Exception as e:
        print(f"!!! 调用智谱AI失败: {e}")
        raise HTTPException(status_code=500, detail=f"调用AI时出错: {e}")

