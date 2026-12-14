import requests
import logging

# 配置日志，让它输出到控制台
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')


class RequestUtil:
    def __init__(self, base_url):
        self.base_url = base_url

    def send_request(self, method, path, **kwargs):
        url = self.base_url + path
        logging.info(f"发送请求: {method} {url}, 参数: {kwargs}")

        # 核心：发送请求
        response = requests.request(method, url, **kwargs)

        logging.info(f"收到响应: 状态码 {response.status_code}, 内容: {response.text}")
        return response


# 实例化一个全局可用的工具，指向你本地跑起来的 5000 端口
api = RequestUtil(base_url="http://127.0.0.1:5000")