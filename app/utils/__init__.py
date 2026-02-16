import json
import uuid
import os
import subprocess
import tempfile
from datetime import datetime
import concurrent.futures
from app.utils.logger import logger

DATA_FILE = "./data.json"
CONFIG_FILE = "./config.json"

# 线程池执行器，用于异步命令执行
executor = concurrent.futures.ThreadPoolExecutor(max_workers=5)

def load_services():
    """加载服务列表"""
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
    """初始化 data.json 文件"""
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
    """初始化 config.json 文件"""
    config = {
        "on_all_start": "echo 全部服务已上线",
        "on_all_stop": "echo 全部服务已下线",
        "command_type": "bash"
    }
    with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
        json.dump(config, f, ensure_ascii=False, indent=2)

def save_services(services):
    """保存服务列表到 data.json（不包含 status）"""
    data = []
    for s in services:
        data.append({
            "uuid": s["uuid"],
            "name": s["name"],
            "on_start": s.get("on_start", ""),
            "on_stop": s.get("on_stop", ""),
            "command_type": s.get("command_type", "bash")
        })
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def load_config():
    """加载全局配置"""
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

def find_service(services, identifier):
    """根据名称或 UUID 查找服务"""
    for service in services:
        if service["name"] == identifier or service["uuid"] == identifier:
            return service
    return None

def execute_command_sync(command, command_type="bash", service=None):
    """同步执行命令（内部使用）"""
    if not command or not command.strip():
        return
    
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cmd = command.replace("{time}", now)
    
    service_name = "全局命令"
    if service:
        cmd = cmd.replace("{uuid}", service["uuid"])
        cmd = cmd.replace("{name}", service["name"])
        service_name = service["name"]
    
    # 记录命令执行开始
    log_message = f"[服务: {service_name}] 开始执行 {command_type} 命令: {cmd}"
    print(f"[执行命令] {command_type}: {cmd}")
    logger.info(log_message)
    
    try:
        if command_type == "python":
            with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False, encoding='utf-8') as f:
                f.write(cmd)
                temp_file = f.name
            result = subprocess.run(['python', temp_file], check=False, capture_output=True, text=True)
            output = result.stdout.strip()
            error = result.stderr.strip()
            os.unlink(temp_file)
        else:
            result = subprocess.run(cmd, shell=True, check=False, capture_output=True, text=True)
            output = result.stdout.strip()
            error = result.stderr.strip()
        
        # 记录命令执行结果
        if output:
            print(f"[输出] {output}")
            logger.info(f"[服务: {service_name}] 命令输出: {output}")
        if error:
            print(f"[错误] {error}")
            logger.error(f"[服务: {service_name}] 命令错误: {error}")
        
        logger.info(f"[服务: {service_name}] 命令执行完成")
    except Exception as e:
        error_message = f"[服务: {service_name}] 命令执行失败: {e}"
        print(f"[命令执行失败] {e}")
        logger.error(error_message)
        # 忽略执行错误，保持服务稳定

def execute_command_async(command, command_type="bash", service=None):
    """异步执行命令（线程池）"""
    executor.submit(execute_command_sync, command, command_type, service)
