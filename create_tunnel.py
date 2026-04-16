#!/usr/bin/env python3
"""
简单的公网隧道脚本
使用 serveo.net 服务
"""

import subprocess
import time
import threading

def start_tunnel():
    """启动 SSH 隧道"""
    try:
        print("正在建立公网隧道...")
        # 使用 serveo.net 服务
        cmd = ["ssh", "-R", "80:localhost:5000", "serveo.net"]
        process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

        for line in process.stdout:
            print(line.strip())
            if "https://" in line:
                print(f"\n🌐 公网地址: {line.strip()}")

    except Exception as e:
        print(f"隧道启动失败: {e}")

def main():
    print("=== 网络测绘工具 - 公网隧道 ===")
    print("本脚本将创建公网访问隧道")
    print("本地地址: http://localhost:5000")
    print()

    # 启动隧道
    tunnel_thread = threading.Thread(target=start_tunnel)
    tunnel_thread.daemon = True
    tunnel_thread.start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n隧道已关闭")

if __name__ == "__main__":
    main()