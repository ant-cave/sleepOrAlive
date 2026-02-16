from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
from app.api import router
from app.utils import load_services
from app.utils.sleep_monitor import start_sleep_monitor, stop_sleep_monitor

@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用启动时加载服务列表"""
    app.state.services = load_services()
    start_sleep_monitor()
    yield
    stop_sleep_monitor()

templates = Jinja2Templates(directory="app/templates")

app = FastAPI(
    title="服务管理系统",
    description="管理服务上下线、命令执行",
    version="1.0.0",
    lifespan=lifespan
)

# 挂载静态文件
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# 注册 API 路由
app.include_router(router, prefix="/api", tags=["服务管理"])

@app.get("/", summary="首页", description="Web UI 界面")
async def index(request: Request):
    """Web UI 首页"""
    services = request.app.state.services
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "services": services,
            "title": "服务管理系统"
        }
    )

if __name__ == "__main__":
    import uvicorn
    from app.utils import load_config
    
    # 从 config.json 读取服务器配置
    config = load_config()
    server_config = config.get("server", {})
    host = server_config.get("host", "0.0.0.0")
    port = server_config.get("port", 8000)
    
    uvicorn.run(app, host=host, port=port)
