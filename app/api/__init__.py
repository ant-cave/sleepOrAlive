from fastapi import APIRouter, Request
from pydantic import BaseModel
from typing import Optional
import uuid
from app.utils import (
    load_services, save_services, load_config, find_service,
    execute_command_async
)

router = APIRouter()

class NewServiceRequest(BaseModel):
    uuid: Optional[str] = None
    name: str
    on_start: Optional[str] = ""
    on_stop: Optional[str] = ""
    command_type: Optional[str] = "bash"

@router.post("/start/", summary="启动服务", description="将指定服务的状态设置为上线（true），并执行 on_start 命令")
async def start_service(request: Request, data: dict):
    services = request.app.state.services
    identifier = data.get('identifier')
    result = data.get('true')
    
    if result is True:
        service = find_service(services, identifier)
        if service:
            service['status'] = True
            execute_command_async(
                service.get('on_start', ''),
                service.get('command_type', 'bash'),
                service
            )
            
            config = load_config()
            all_online = all(s['status'] for s in services)
            if all_online:
                execute_command_async(
                    config.get('on_all_start', ''),
                    config.get('command_type', 'bash')
                )
            
            save_services(services)
            return True
    return False

@router.post("/stop/", summary="停止服务", description="将指定服务的状态设置为下线（true），并执行 on_stop 命令")
async def stop_service(request: Request, data: dict):
    services = request.app.state.services
    identifier = data.get('identifier')
    result = data.get('true')
    
    if result is True:
        service = find_service(services, identifier)
        if service:
            service['status'] = False
            execute_command_async(
                service.get('on_stop', ''),
                service.get('command_type', 'bash'),
                service
            )
            
            config = load_config()
            all_offline = all(not s['status'] for s in services)
            if all_offline:
                execute_command_async(
                    config.get('on_all_stop', ''),
                    config.get('command_type', 'bash')
                )
            
            save_services(services)
            return True
    return False

@router.post("/set/", summary="设置服务状态", description="将指定服务的状态设置为指定值，状态改变时触发对应命令")
async def set_service(request: Request, data: dict):
    services = request.app.state.services
    identifier = data.get('identifier')
    new_status = data.get('status')
    
    if not isinstance(new_status, bool):
        return False
    
    service = find_service(services, identifier)
    if service:
        old_status = service['status']
        service['status'] = new_status
        
        if new_status and not old_status:
            execute_command_async(
                service.get('on_start', ''),
                service.get('command_type', 'bash'),
                service
            )
        elif not new_status and old_status:
            execute_command_async(
                service.get('on_stop', ''),
                service.get('command_type', 'bash'),
                service
            )
        
        save_services(services)
        return True
    return False

@router.post("/new/", summary="添加新服务", description="创建一个新的服务，需要指定名称，可选指定 uuid、命令和命令类型")
async def new_service(request: Request, request_data: NewServiceRequest):
    services = request.app.state.services
    
    if not request_data.name or not isinstance(request_data.name, str):
        return False
    
    service_uuid = request_data.uuid if request_data.uuid else str(uuid.uuid4())
    
    for service in services:
        if service["name"] == request_data.name or service["uuid"] == service_uuid:
            return False
    
    new_service = {
        "uuid": service_uuid,
        "name": request_data.name,
        "status": False,
        "on_start": request_data.on_start or "",
        "on_stop": request_data.on_stop or "",
        "command_type": request_data.command_type or "bash"
    }
    services.append(new_service)
    save_services(services)
    return True

@router.post("/remove/", summary="删除服务", description="从服务列表中删除指定的服务（按名称或 UUID）")
async def remove_service(request: Request, data: dict):
    services = request.app.state.services
    identifier = data.get('identifier')
    service = find_service(services, identifier)
    
    if service:
        services.remove(service)
        save_services(services)
        return True
    return False

@router.post("/query/", summary="查询服务信息", description="查询指定服务的详细信息，包括 UUID、名称、状态、命令等")
async def query_service(request: Request, data: dict):
    services = request.app.state.services
    identifier = data.get('identifier')
    service = find_service(services, identifier)
    return service if service else None

@router.post("/list/", summary="获取服务列表", description="获取所有服务的列表")
async def list_services(request: Request):
    return request.app.state.services
