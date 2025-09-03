# client_discovery.py - 客户端服务发现
import socket
import json
import time
import threading
import logging
from typing import List, Dict, Any, Optional

from inference.core.env import BROADCAST_PORT, RESPONSE_PORT

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ServiceDiscoveryClient:
    """服务发现客户端"""

    def __init__(
        self, broadcast_port: int = BROADCAST_PORT, response_port: int = RESPONSE_PORT
    ):
        """
        初始化服务发现客户端

        Args:
            broadcast_port: 发送广播的目标端口
            response_port: 接收响应的本地端口
        """
        self.broadcast_port = broadcast_port
        self.response_port = response_port
        self.discovered_services = []

    def discover_services(
        self,
        service_name: str = "model_conversion",
        timeout: float = 3.0,
        retry_times: int = 2,
    ) -> List[Dict[str, Any]]:
        """
        发现指定的服务

        Args:
            service_name: 要发现的服务名称
            timeout: 等待响应的超时时间
            retry_times: 重试次数

        Returns:
            发现的服务列表
        """
        all_services = []

        for attempt in range(retry_times):
            logger.info(f"Discovery attempt {attempt + 1}/{retry_times}")

            # 清空之前的结果
            self.discovered_services = []

            # 启动响应监听线程
            listener_thread = threading.Thread(
                target=self._listen_for_responses, args=(timeout,)
            )
            listener_thread.start()

            # 等待监听器准备就绪
            time.sleep(0.1)

            # 发送广播请求
            self._send_broadcast_request(service_name)

            # 等待监听完成
            listener_thread.join()

            # 收集本次发现的服务
            all_services.extend(self.discovered_services)

            if all_services:
                break  # 如果已经发现服务，不需要继续重试

            if attempt < retry_times - 1:
                logger.info(f"No services found, retrying in 1 second...")
                time.sleep(1)

        # 去重（基于IP和端口）
        unique_services = []
        seen = set()
        for service in all_services:
            key = (service.get("ip"), service.get("port"))
            if key not in seen:
                seen.add(key)
                unique_services.append(service)

        return unique_services

    def _send_broadcast_request(self, service_name: str):
        """发送广播请求"""
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)

        # 准备请求数据
        request = {
            "type": "service_discovery",
            "service": service_name,
            "response_port": self.response_port,
            "timestamp": time.time(),
        }

        request_data = json.dumps(request).encode("utf-8")

        # 发送到广播地址
        try:
            # 尝试多个广播地址以确保覆盖不同的网络配置
            broadcast_addresses = [
                "<broadcast>",  # 默认广播地址
                "255.255.255.255",  # 全局广播
            ]

            # 获取本地网络的广播地址
            local_broadcast = self._get_local_broadcast_address()
            if local_broadcast:
                broadcast_addresses.append(local_broadcast)

            for broadcast_addr in broadcast_addresses:
                try:
                    sock.sendto(request_data, (broadcast_addr, self.broadcast_port))
                    logger.info(
                        f"Broadcast sent to {broadcast_addr}:{self.broadcast_port}"
                    )
                except Exception as e:
                    logger.warning(f"Failed to send to {broadcast_addr}: {e}")

        finally:
            sock.close()

    def _get_local_broadcast_address(self) -> Optional[str]:
        """获取本地网络的广播地址"""
        try:
            import ipaddress

            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            local_ip = s.getsockname()[0]
            s.close()

            # 计算广播地址（假设是/24网络）
            network = ipaddress.IPv4Network(f"{local_ip}/8", strict=False)
            return str(network.broadcast_address)
        except Exception:
            return None

    def _listen_for_responses(self, timeout: float):
        """监听服务响应"""
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

        try:
            sock.bind(("", self.response_port))
            sock.settimeout(0.5)  # 使用较短的超时以便更频繁地检查

            logger.info(f"Listening for responses on port {self.response_port}")

            start_time = time.time()
            while time.time() - start_time < timeout:
                try:
                    data, addr = sock.recvfrom(4096)
                    response = json.loads(data.decode("utf-8"))

                    # 验证是服务公告
                    if response.get("type") == "service_announcement":
                        response["discovered_from"] = addr[0]
                        self.discovered_services.append(response)
                        logger.info(
                            f"Discovered service at {response.get('ip')}:{response.get('port')}"
                        )

                except socket.timeout:
                    continue
                except Exception as e:
                    logger.error(f"Error processing response: {e}")

        finally:
            sock.close()


def discover_model_service():
    """便捷函数：发现模型转换服务"""
    client = ServiceDiscoveryClient()

    logger.info("Searching for model conversion service...")
    services = client.discover_services(
        service_name="model_conversion", timeout=3.0, retry_times=2
    )

    if services:
        logger.info(f"\nFound {len(services)} model conversion service(s):")
        for idx, service in enumerate(services, 1):
            print(f"\n--- Service {idx} ---")
            print(f"IP: {service.get('ip')}")
            print(f"Port: {service.get('port')}")
            print(f"API Endpoint: {service.get('api_endpoint')}")
            print(f"Health Endpoint: {service.get('health_endpoint')}")

            info = service.get("info", {})
            if info:
                print(f"Version: {info.get('version')}")
                print(f"Capabilities: {info.get('capabilities')}")
                print(f"Max Model Size: {info.get('max_model_size')}")

        return services[0]  # 返回第一个发现的服务
    else:
        logger.warning("No model conversion service found in the network")
        return None


# 使用示例
if __name__ == "__main__":
    # 简单使用
    service = discover_model_service()

    if service:
        # 现在你可以使用发现的服务了
        import requests

        health_url = service.get("health_endpoint")
        try:
            response = requests.get(health_url, timeout=5)
            if response.status_code == 200:
                print(f"\n✓ Service is healthy!")
            else:
                print(f"\n✗ Service returned status code: {response.status_code}")
        except Exception as e:
            print(f"\n✗ Failed to connect to service: {e}")
