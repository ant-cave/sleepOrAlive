from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional
import json
import uuid
import os
import subprocess
import tempfile
from datetime import datetime
from contextlib import asynccontextmanager

DATA_FILE = "./data.json"
CONFIG_FILE = "./config.json"
services = []

@asynccontextmanager
async def lifespan(app: FastAPI):
    global services
    services = load_services()
    yield

app = FastAPI(lifespan=lifespan)

def load_services():
    if not os.path.exists(DATA_FILE):
        init_data_file()
        return []
    
    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
            for item in data:
                if 'status' not in item:
                    item['status'] = False
                if 'on_start' not in item:
                    item['on_start'] = ""
                if 'on_stop' not in item:
                    item['on_stop'] = ""
                if 'command_type' not in item:
                    item['command_type'] = "bash"
            return data
    except json.JSONDecodeError:
        return []

def init_data_file():
    example = [
        {
            "uuid": str(uuid.uuid4()),
            "name": "example_service",
            "status": False,
            "on_start": "echo 服务 {name} 已上线",
            "on_stop": "echo 服务 {name} 已下线",
            "command_type": "bash"
        }
    ]
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(example, f, ensure_ascii=False, indent=2)

def init_config_file():
    config = {
        "on_all_start": "echo 全部服务已上线",
        "on_all_stop": "echo 全部服务已下线",
        "command_type": "bash"
    }
    with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
        json.dump(config, f, ensure_ascii=False, indent=2)

def save_services():
    data = []
    for s in services:
        data.append({
            "uuid": s["uuid"],
            "name": s["name"],
            "status": s["status"],
            "on_start": s.get("on_start", ""),
            "on_stop": s.get("on_stop", ""),
            "command_type": s.get("command_type", "bash")
        })
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def load_config():
    if not os.path.exists(CONFIG_FILE):
        init_config_file()
        return {"on_all_start": "", "on_all_stop": "", "command_type": "bash"}
    
    try:
        with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
            if 'command_type' not in data:
                data['command_type'] = "bash"
            return data
    except json.JSONDecodeError:
        return {"on_all_start": "", "on_all_stop": "", "command_type": "bash"}

def execute_command(command: str, command_type: str = "bash", service: dict = None):
    if not command or not command.strip():
        return
    
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cmd = command.replace("{time}", now)
    
    if service:
        cmd = cmd.replace("{uuid}", service["uuid"])
        cmd = cmd.replace("{name}", service["name"])
    
    try:
        if command_type == "python":
            with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False, encoding='utf-8') as f:
                f.write(cmd)
                temp_file = f.name
            subprocess.run(['python', temp_file], check=False)
            os.unlink(temp_file)
        else:
            subprocess.run(cmd, shell=True, check=False)
    except Exception:
        pass

def find_service(identifier):
    for service in services:
        if service["name"] == identifier or service["uuid"] == identifier:
            return service
    return None

class NewServiceRequest(BaseModel):
    uuid: Optional[str] = None
    name: str
    on_start: Optional[str] = ""
    on_stop: Optional[str] = ""
    command_type: Optional[str] = "bash"

@app.post("/start/")
async def start_service(data: dict):
    identifier = data.get('identifier')
    result = data.get('true')
    if result is True:
        service = find_service(identifier)
        if service:
            service['status'] = True
            execute_command(
                service.get('on_start', ''),
                service.get('command_type', 'bash'),
                service
            )
            
            config = load_config()
            all_online = all(s['status'] for s in services)
            if all_online:
                execute_command(
                    config.get('on_all_start', ''),
                    config.get('command_type', 'bash')
                )
            
            return True
    return False

@app.post("/stop/")
async def stop_service(data: dict):
    identifier = data.get('identifier')
    result = data.get('true')
    if result is True:
        service = find_service(identifier)
        if service:
            service['status'] = False
            execute_command(
                service.get('on_stop', ''),
                service.get('command_type', 'bash'),
                service
            )
            
            config = load_config()
            all_offline = all(not s['status'] for s in services)
            if all_offline:
                execute_command(
                    config.get('on_all_stop', ''),
                    config.get('command_type', 'bash')
                )
            
            return True
    return False

@app.post("/set/")
async def set_service(data: dict):
    identifier = data.get('identifier')
    new_status = data.get('status')
    if not isinstance(new_status, bool):
        return False
    
    service = find_service(identifier)
    if service:
        old_status = service['status']
        service['status'] = new_status
        
        if new_status and not old_status:
            execute_command(
                service.get('on_start', ''),
                service.get('command_type', 'bash'),
                service
            )
        elif not new_status and old_status:
            execute_command(
                service.get('on_stop', ''),
                service.get('command_type', 'bash'),
                service
            )
        
        return True
    return False

@app.post("/new/")
async def new_service(request: NewServiceRequest):
    if not request.name or not isinstance(request.name, str):
        return False
    
    service_uuid = request.uuid if request.uuid else str(uuid.uuid4())
    
    for service in services:
        if service["name"] == request.name or service["uuid"] == service_uuid:
            return False
    
    new_service = {
        "uuid": service_uuid,
        "name": request.name,
        "status": False,
        "on_start": request.on_start or "",
        "on_stop": request.on_stop or "",
        "command_type": request.command_type or "bash"
    }
    services.append(new_service)
    save_services()
    return True

@app.post("/remove/")
async def remove_service(data: dict):
    identifier = data.get('identifier')
    service = find_service(identifier)
    if service:
        services.remove(service)
        save_services()
        return True
    return False

@app.post("/query/")
async def query_service(data: dict):
    identifier = data.get('identifier')
    service = find_service(identifier)
    if service:
        return service
    return None

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
