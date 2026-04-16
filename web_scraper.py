#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
网络测绘工具自动化数据提取脚本
功能：批量提取网站中的百度统计代码（hm.src）
"""

import requests
import re
import csv
import time
import base64
from urllib.parse import urlparse
from typing import List, Dict, Optional
import logging

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class WebScraper:
    def __init__(self, timeout=10, delay=1):
        """
        初始化爬虫
        :param timeout: 请求超时时间（秒）
        :param delay: 请求间隔时间（秒），避免请求过快
        """
        self.timeout = timeout
        self.delay = delay
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })

    def fetch_from_hunter_api(self, api_key: str, query: str, page: int = 1, page_size: int = 100) -> List[str]:
        """
        从奇安信 Hunter API 获取搜索结果
        :param api_key: Hunter API 密钥
        :param query: 搜索语法（例如：web.body="hm.src"&&web.title="反差"）
        :param page: 页码（从 1 开始）
        :param page_size: 每页结果数量（最大 100）
        :return: URL 列表
        """
        api_url = "https://hunter.qianxin.com/openApi/search"

        try:
            # Hunter API 要求搜索语法进行 Base64 编码（URL 安全格式）
            search_base64 = base64.urlsafe_b64encode(query.encode('utf-8')).decode('utf-8')

            params = {
                'api-key': api_key,
                'search': search_base64,
                'page': page,
                'page_size': min(page_size, 100),  # Hunter 限制最大 100
                'is_web': 1  # 1=web资产，3=全部资产
            }

            logger.info(f"正在请求 Hunter API (第 {page} 页)...")
            logger.info(f"搜索语法: {query}")
            logger.info(f"Base64编码: {search_base64}")

            response = self.session.get(api_url, params=params, timeout=30)
            response.raise_for_status()

            data = response.json()

            # 调试：打印完整响应
            logger.info(f"API 响应: {data}")

            # 检查返回状态
            if data.get('code') != 200:
                logger.error(f"API 返回错误: {data.get('message', '未知错误')}")
                logger.error(f"完整响应: {data}")
                return []

            # 提取 URL
            # Hunter 返回格式: {"data": {"arr": [{"url": "...", "domain": "...", ...}]}}
            arr = data.get('data', {}).get('arr', [])
            urls = []

            for item in arr:
                # 优先使用 url 字段，如果没有则使用 domain
                url = item.get('url') or item.get('domain')
                if url:
                    # 确保 URL 包含协议
                    if not url.startswith(('http://', 'https://')):
                        url = 'http://' + url
                    urls.append(url)

            logger.info(f"成功获取 {len(urls)} 个 URL")

            # 显示剩余配额（如果 API 返回）
            total = data.get('data', {}).get('total', 0)
            rest_quota = data.get('data', {}).get('rest_quota')
            if rest_quota is not None:
                logger.info(f"总结果数: {total}, 剩余配额: {rest_quota}")

            return urls

        except requests.exceptions.RequestException as e:
            logger.error(f"API 请求失败: {e}")
            return []
        except Exception as e:
            logger.error(f"解析 API 响应失败: {e}")
            return []

    def extract_baidu_stat_id(self, html: str) -> Optional[str]:
        """
        从 HTML 中提取百度统计 ID
        :param html: 网页 HTML 源码
        :return: 百度统计 ID 或 None
        """
        # 匹配 hm.baidu.com/hm.js?xxxxxx 格式
        patterns = [
            r'hm\.baidu\.com/hm\.js\?([a-f0-9]+)',
            r'hm\.src\s*=\s*["\']https?://hm\.baidu\.com/hm\.js\?([a-f0-9]+)["\']',
            r'//hm\.baidu\.com/hm\.js\?([a-f0-9]+)'
        ]

        for pattern in patterns:
            match = re.search(pattern, html, re.IGNORECASE)
            if match:
                return match.group(1)

        return None

    def fetch_page(self, url: str) -> Optional[str]:
        """
        获取网页 HTML 源码
        :param url: 目标 URL
        :return: HTML 源码或 None
        """
        # 确保 URL 包含协议
        if not url.startswith(('http://', 'https://')):
            url = 'http://' + url

        try:
            response = self.session.get(url, timeout=self.timeout, allow_redirects=True)
            response.raise_for_status()
            return response.text

        except requests.exceptions.RequestException as e:
            logger.warning(f"访问失败 {url}: {e}")
            return None

    def process_urls(self, urls: List[str]) -> List[Dict[str, str]]:
        """
        批量处理 URL 列表，提取百度统计 ID
        :param urls: URL 列表
        :return: 结果列表 [{"url": "...", "baidu_stat_id": "...", "status": "..."}]
        """
        results = []
        total = len(urls)

        for idx, url in enumerate(urls, 1):
            logger.info(f"处理进度: {idx}/{total} - {url}")

            html = self.fetch_page(url)

            if html:
                stat_id = self.extract_baidu_stat_id(html)
                results.append({
                    'url': url,
                    'baidu_stat_id': stat_id or 'N/A',
                    'status': 'success' if stat_id else 'no_stat_found'
                })
            else:
                results.append({
                    'url': url,
                    'baidu_stat_id': 'N/A',
                    'status': 'fetch_failed'
                })

            # 延迟，避免请求过快
            if idx < total:
                time.sleep(self.delay)

        return results

    def save_to_csv(self, results: List[Dict[str, str]], output_file: str):
        """
        保存结果到 CSV 文件
        :param results: 结果列表
        :param output_file: 输出文件路径
        """
        try:
            with open(output_file, 'w', newline='', encoding='utf-8-sig') as f:
                writer = csv.DictWriter(f, fieldnames=['url', 'baidu_stat_id', 'status'])
                writer.writeheader()
                writer.writerows(results)

            logger.info(f"结果已保存到: {output_file}")

        except Exception as e:
            logger.error(f"保存文件失败: {e}")


def main():
    """主函数"""
    # ========== 配置区域 ==========

    # 方式1: 从 Hunter API 获取（需要配置 API 信息）
    USE_API = True  # 改为 True 启用 Hunter API 模式
    HUNTER_API_KEY = "c122b7f9deee50df1db6de6a1ec6e28979bc4cab6123d0e2dc8302a89df9be66"  # 替换为你的 Hunter API 密钥
    SEARCH_QUERY = 'web.body="hm.src"&&web.title="反差"'
    PAGE_SIZE = 100  # 每页获取数量（最大 100）
    MAX_PAGES = 1    # 最多获取几页（注意 API 配额限制）

    # 方式2: 从文件读取 URL 列表（每行一个 URL）
    URL_FILE = "urls.txt"  # URL 列表文件路径

    # 输出文件
    OUTPUT_FILE = "baidu_stat_results.csv"

    # 请求配置
    TIMEOUT = 10  # 请求超时时间（秒）
    DELAY = 1     # 请求间隔时间（秒）

    # ========== 执行区域 ==========

    scraper = WebScraper(timeout=TIMEOUT, delay=DELAY)

    # 获取 URL 列表
    if USE_API:
        logger.info("从 Hunter API 获取搜索结果...")
        urls = []
        for page in range(1, MAX_PAGES + 1):
            page_urls = scraper.fetch_from_hunter_api(
                api_key=HUNTER_API_KEY,
                query=SEARCH_QUERY,
                page=page,
                page_size=PAGE_SIZE
            )
            urls.extend(page_urls)

            # 如果返回结果少于 page_size，说明已经是最后一页
            if len(page_urls) < PAGE_SIZE:
                break

            # 多页请求之间延迟
            if page < MAX_PAGES:
                time.sleep(2)
    else:
        logger.info(f"从文件读取 URL 列表: {URL_FILE}")
        try:
            with open(URL_FILE, 'r', encoding='utf-8') as f:
                urls = [line.strip() for line in f if line.strip()]
        except FileNotFoundError:
            logger.error(f"文件不存在: {URL_FILE}")
            return

    if not urls:
        logger.error("未获取到任何 URL")
        return

    logger.info(f"共获取到 {len(urls)} 个 URL")

    # 处理 URL 并提取数据
    results = scraper.process_urls(urls)

    # 保存结果
    scraper.save_to_csv(results, OUTPUT_FILE)

    # 统计信息
    success_count = sum(1 for r in results if r['baidu_stat_id'] != 'N/A')
    logger.info(f"完成！成功提取 {success_count}/{len(results)} 个百度统计 ID")


if __name__ == "__main__":
    main()
