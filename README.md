# sleepOrAlive - 服务管理系统

一个基于 FastAPI 的轻量级服务管理工具，支持服务的上下线控制和异步命令执行，带有美观的 Web UI 界面。

## 为什么做这个

之前用其他工具管理服务，要么太重（ docker/k8s ），要么太轻（只能 start/stop ）。想要个刚好能用的，能记住服务状态，还能在上线下线时自动执行命令的那种。

后来又想加个 Web 界面，方便直接操作，同时保持轻量，不搞复杂的框架。

## 功能特性

### 核心功能
- 服务的增删改查，配置持久化到 data.json
- 支持通过服务名称或 UUID 定位服务
- 状态改变时自动触发对应命令（异步执行）
- **status 字段不持久化**，每次重启服务状态重置

### 命令执行
- 异步执行，不阻塞 API 响应
- 支持 bash 和 python 两种执行方式
- 占位符支持：{uuid}、{name}、{time}
- 全局命令：全部服务上线/下线时触发

### 休眠检测（内置事件）
- 通过监测 time.time() 判断系统是否休眠
- 系统唤醒时自动执行配置的命令
- 可配置检测间隔和休眠阈值

### Web UI 界面
- 响应式设计（Bootstrap 5）
- 服务列表卡片视图
- 实时服务状态显示
- 支持添加、启动、停止、删除服务
- 服务详情查看
- 美观的用户体验

### API 设计
所有接口都是 POST，参数通过 JSON Body 传递。没有 GET 查询是为了避免缓存问题，而且这样更统一。

## 快速开始

```bash
# 安装依赖
pip install -r requirements.txt

# 启动服务
python app.py

# Web UI 首页 http://localhost:8000
# API 文档 http://localhost:8000/docs
```

## API 文档

| 接口 | 说明 |
|------|------|
| POST /api/new/ | 添加新服务 |
| POST /api/start/ | 启动服务 |
| POST /api/stop/ | 停止服务 |
| POST /api/set/ | 设置服务状态 |
| POST /api/remove/ | 删除服务 |
| POST /api/query/ | 查询服务信息 |
| POST /api/list/ | 获取所有服务 |

## 文件结构

```
sleepOrAlive/
├── app/                # 主应用目录
│   ├── api/            # API 路由模块
│   ├── utils/          # 工具函数（数据管理、命令执行）
│   ├── templates/      # Web UI 模板
│   └── __init__.py     # 包初始化
├── app.py              # 主入口文件
├── data.json           # 服务数据（不包含状态）
├── config.json         # 全局配置
├── requirements.txt    # 依赖配置
├── README.md           # 项目说明
└── test/               # 测试脚本
```

## data.json 格式

```json
[
  {
    "uuid": "xxx",
    "name": "my_service",
    "on_start": "echo 启动了",
    "on_stop": "echo 停止了",
    "command_type": "bash"
  }
]
```

## config.json 格式

```json
{
  "server": {
    "host": "0.0.0.0",  # 服务器绑定地址
    "port": 8000         # 服务器端口
  },
  "on_all_start": "echo 全部服务已上线",  # 全部服务上线时执行的命令
  "on_all_stop": "echo 全部服务已下线",  # 全部服务下线时执行的命令
  "command_type": "bash",               # 全局命令类型
  "sleep_detection": {                  # 休眠检测配置
    "enabled": true,                    # 是否启用
    "check_interval": 5,                # 检测间隔（秒）
    "threshold": 10,                    # 休眠阈值（秒）
    "on_wake": "echo 系统从休眠中恢复了！"  # 唤醒时执行的命令
  }
}
```

## 使用示例

### 通过 Web UI 操作

1. 访问 http://localhost:8000
2. 点击「添加服务」按钮
3. 填写服务信息和命令
4. 使用卡片上的按钮启动/停止服务

### 通过 API 操作

```python
import requests

# 添加服务
requests.post("http://localhost:8000/api/new/", json={
    "name": "backup_db",
    "on_start": "echo 开始备份数据库",
    "on_stop": "echo 备份完成",
    "command_type": "bash"
})

# 启动服务
requests.post("http://localhost:8000/api/start/", json={
    "identifier": "backup_db",
    "true": True
})

# 查询服务
result = requests.post("http://localhost:8000/api/query/", json={
    "identifier": "backup_db"
}).json()
```

## 技术实现

### 模块化设计
- **app/api/**: 处理 HTTP 请求，路由定义
- **app/utils/**: 核心业务逻辑，数据管理和命令执行
- **app/templates/**: Web UI 前端模板

### 异步命令执行
- 使用 `ThreadPoolExecutor` 实现异步执行
- 命令执行在后台线程，不阻塞 API 响应
- 支持长时间运行的命令

### 日志功能
- 按日期分文件存储日志
- 记录详细的命令执行信息
- 包含服务名称、命令类型、执行结果
- 日志目录：`./logs/`

### 轻量原则
- 只使用必要的依赖
- 无额外重量级框架
- 代码简洁易懂

## 已知问题

1. Python 命令通过临时文件执行，有洁癖的话可以改成 eval 但不太安全，先这样吧。
2. Windows 下 bash 命令实际上走的是 shell=True，PowerShell 和 cmd 都行但行为可能略有差异。

## TODO

- [ ] 命令执行结果可以返回给前端
- [ ] 服务状态历史记录
- [ ] 定时任务支持

## 技术栈

- FastAPI - 选它是因为写起来快，文档自动生成
- Uvicorn - ASGI server
- Jinja2 - 模板引擎
- Bootstrap 5 - 前端样式
- Axios - 前端 HTTP 请求
- Python 3.12+

## 许可证

MIT
