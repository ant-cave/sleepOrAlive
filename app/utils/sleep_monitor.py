import time
import threading
from app.utils import execute_command_async, load_config, logger as app_logger

last_check_time = None
sleep_monitor_thread = None
monitor_running = False

def check_system_sleep():
    """检测系统是否从休眠中恢复"""
    global last_check_time, monitor_running
    
    config = load_config()
    sleep_config = config.get("sleep_detection", {})
    
    if not sleep_config.get("enabled", False):
        return
    
    check_interval = sleep_config.get("check_interval", 5)
    threshold = sleep_config.get("threshold", 10)
    on_wake_command = sleep_config.get("on_wake", "")
    
    while monitor_running:
        current_time = time.time()
        
        if last_check_time is not None:
            time_diff = current_time - last_check_time
            
            # 如果时间间隔超过阈值，说明系统休眠过
            if time_diff > threshold:
                sleep_duration = time_diff
                app_logger.info(f"[休眠检测] 系统从休眠中恢复，休眠时长: {sleep_duration:.1f} 秒")
                
                # 执行唤醒命令
                if on_wake_command:
                    execute_command_async(on_wake_command, "bash")
        
        last_check_time = current_time
        time.sleep(check_interval)

def start_sleep_monitor():
    """启动休眠检测线程"""
    global sleep_monitor_thread, monitor_running
    
    config = load_config()
    sleep_config = config.get("sleep_detection", {})
    
    if not sleep_config.get("enabled", False):
        app_logger.info("[休眠检测] 已禁用")
        return
    
    if monitor_running:
        return
    
    monitor_running = True
    sleep_monitor_thread = threading.Thread(target=check_system_sleep, daemon=True)
    sleep_monitor_thread.start()
    app_logger.info("[休眠检测] 已启动")

def stop_sleep_monitor():
    """停止休眠检测线程"""
    global monitor_running
    
    if monitor_running:
        monitor_running = False
        app_logger.info("[休眠检测] 已停止")
