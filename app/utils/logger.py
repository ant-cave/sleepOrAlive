import os
import logging
from datetime import datetime

class DateRotatingLogger:
    """按日期分文件的日志类"""
    
    def __init__(self, log_dir="logs"):
        self.log_dir = log_dir
        os.makedirs(self.log_dir, exist_ok=True)
        self.logger = self._setup_logger()
    
    def _setup_logger(self):
        """设置日志记录器"""
        logger = logging.getLogger("sleepOrAlive")
        logger.setLevel(logging.INFO)
        
        # 清除现有处理器
        for handler in logger.handlers[:]:
            logger.removeHandler(handler)
        
        # 创建按日期命名的日志文件
        today = datetime.now().strftime("%Y-%m-%d")
        log_file = os.path.join(self.log_dir, f"{today}.log")
        
        # 添加文件处理器
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(logging.INFO)
        
        # 设置日志格式
        formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(formatter)
        
        logger.addHandler(file_handler)
        return logger
    
    def info(self, message):
        """记录信息日志"""
        # 每次记录前检查是否需要切换日志文件
        self.logger = self._setup_logger()
        self.logger.info(message)
    
    def error(self, message):
        """记录错误日志"""
        self.logger = self._setup_logger()
        self.logger.error(message)

# 创建全局日志实例
logger = DateRotatingLogger()
