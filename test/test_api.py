import requests
import json
import time

BASE_URL = "http://localhost:8000"

def print_result(name, response):
    print(f"\n{'='*50}")
    print(f"测试: {name}")
    print(f"返回: {response.text}")
    print(f"状态码: {response.status_code}")

def test_basic_operations():
    print("\n" + "="*60)
    print("测试基本操作功能")
    print("="*60)
    
    print_result("添加 Bash 服务", 
        requests.post(f"{BASE_URL}/new/", json={
            "name": "bash_test_service",
            "on_start": "echo Bash服务上线了！",
            "on_stop": "echo Bash服务下线了！",
            "command_type": "bash"
        }))
    
    print_result("添加 Python 服务",
        requests.post(f"{BASE_URL}/new/", json={
            "name": "python_test_service",
            "on_start": "print(f'Python服务上线了！')",
            "on_stop": "print(f'Python服务下线了！')",
            "command_type": "python"
        }))
    
    print_result("启动 Bash 服务",
        requests.post(f"{BASE_URL}/start/", json={
            "identifier": "bash_test_service",
            "true": True
        }))
    
    print_result("启动 Python 服务",
        requests.post(f"{BASE_URL}/start/", json={
            "identifier": "python_test_service",
            "true": True
        }))
    
    print_result("设置服务状态",
        requests.post(f"{BASE_URL}/set/", json={
            "identifier": "bash_test_service",
            "status": False
        }))
    
    print_result("查询服务",
        requests.post(f"{BASE_URL}/query/", json={
            "identifier": "bash_test_service"
        }))
    
    print_result("使用 UUID 查询",
        requests.post(f"{BASE_URL}/query/", json={
            "identifier": "python_test_service"
        }))
    
    print_result("停止服务",
        requests.post(f"{BASE_URL}/stop/", json={
            "identifier": "python_test_service",
            "true": True
        }))
    
    print_result("删除服务",
        requests.post(f"{BASE_URL}/remove/", json={
            "identifier": "bash_test_service"
        }))
    
    print_result("删除不存在的服务",
        requests.post(f"{BASE_URL}/remove/", json={
            "identifier": "not_exist_service"
        }))
    
    print_result("查询已删除的服务",
        requests.post(f"{BASE_URL}/query/", json={
            "identifier": "bash_test_service"
        }))

def test_all_online_offline():
    print("\n" + "="*60)
    print("测试全局上线/下线功能")
    print("="*60)
    
    requests.post(f"{BASE_URL}/new/", json={"name": "service_1", "on_start": "echo service_1 启动", "command_type": "bash"})
    requests.post(f"{BASE_URL}/new/", json={"name": "service_2", "on_start": "echo service_2 启动", "command_type": "bash"})
    
    print_result("启动所有服务触发全局上线命令",
        requests.post(f"{BASE_URL}/start/", json={"identifier": "service_1", "true": True}))
    
    requests.post(f"{BASE_URL}/start/", json={"identifier": "service_2", "true": True})
    
    print_result("停止所有服务触发全局下线命令",
        requests.post(f"{BASE_URL}/stop/", json={"identifier": "service_1", "true": True}))
    
    requests.post(f"{BASE_URL}/stop/", json={"identifier": "service_2", "true": True})
    
    requests.post(f"{BASE_URL}/remove/", json={"identifier": "service_1"})
    requests.post(f"{BASE_URL}/remove/", json={"identifier": "service_2"})

def test_edge_cases():
    print("\n" + "="*60)
    print("测试边界情况")
    print("="*60)
    
    print_result("添加重复名称服务",
        requests.post(f"{BASE_URL}/new/", json={"name": "test_service"}))
    
    requests.post(f"{BASE_URL}/new/", json={"name": "unique_service"})
    print_result("添加重复名称（应该失败）",
        requests.post(f"{BASE_URL}/new/", json={"name": "unique_service"}))
    
    requests.post(f"{BASE_URL}/remove/", json={"identifier": "unique_service"})
    
    print_result("启动不存在的服务",
        requests.post(f"{BASE_URL}/start/", json={"identifier": "not_exist", "true": True}))
    
    print_result("停止不存在的服务",
        requests.post(f"{BASE_URL}/stop/", json={"identifier": "not_exist", "true": True}))
    
    print_result("设置不存在的服务状态",
        requests.post(f"{BASE_URL}/set/", json={"identifier": "not_exist", "status": True}))
    
    print_result("设置非布尔值状态",
        requests.post(f"{BASE_URL}/set/", json={"identifier": "bash_test_service", "status": "yes"}))

def test_placeholder_replacement():
    print("\n" + "="*60)
    print("测试占位符替换功能")
    print("="*60)
    
    requests.post(f"{BASE_URL}/new/", json={
        "name": "placeholder_service",
        "on_start": "echo UUID={uuid}, Name={name}, Time={time}",
        "command_type": "bash"
    })
    
    print_result("启动服务测试占位符替换（查看控制台输出）",
        requests.post(f"{BASE_URL}/start/", json={"identifier": "placeholder_service", "true": True}))
    
    requests.post(f"{BASE_URL}/remove/", json={"identifier": "placeholder_service"})

def show_final_data():
    print("\n" + "="*60)
    print("最终数据状态")
    print("="*60)
    
    with open("./data.json", "r", encoding='utf-8') as f:
        data = json.load(f)
        print("\ndata.json 内容:")
        print(json.dumps(data, ensure_ascii=False, indent=2))
    
    with open("./config.json", "r", encoding='utf-8') as f:
        config = json.load(f)
        print("\nconfig.json 内容:")
        print(json.dumps(config, ensure_ascii=False, indent=2))

def main():
    print("开始 API 测试...")
    print(f"测试地址: {BASE_URL}")
    
    test_basic_operations()
    test_all_online_offline()
    test_edge_cases()
    test_placeholder_replacement()
    show_final_data()
    
    print("\n" + "="*60)
    print("所有测试完成！")
    print("="*60)

if __name__ == "__main__":
    main()
