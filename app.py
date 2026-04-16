#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
网络测绘工具 Web UI - Flask 后端
"""

from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS
import json
import os
import base64
import requests
import re
import time
import csv
import logging
import hashlib
from datetime import datetime
from threading import Thread
from web_analyzer import WebCodeAnalyzer

app = Flask(__name__)
CORS(app)

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 配置文件路径
CONFIG_FILE = 'config.json'
RESULTS_DIR = 'results'
CACHE_FILE = 'cache.json'
HISTORY_FILE = 'search_history.json'

# 确保结果目录存在
os.makedirs(RESULTS_DIR, exist_ok=True)

# 全局任务状态
task_status = {
    'running': False,
    'progress': 0,
    'total': 0,
    'current_url': '',
    'success_count': 0,
    'fail_count': 0,
    'results': [],
    'message': '',
    'cached_count': 0,
    'new_count': 0
}


def load_cache():
    """加载缓存数据"""
    if os.path.exists(CACHE_FILE):
        try:
            with open(CACHE_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {}
    return {}


def save_cache(cache_data):
    """保存缓存数据"""
    with open(CACHE_FILE, 'w', encoding='utf-8') as f:
        json.dump(cache_data, f, indent=2, ensure_ascii=False)


def load_search_history():
    """加载搜索历史"""
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return []
    return []


def save_search_history(history):
    """保存搜索历史"""
    with open(HISTORY_FILE, 'w', encoding='utf-8') as f:
        json.dump(history, f, indent=2, ensure_ascii=False)


def add_to_history(platform, query, result_count, api_quota_used):
    """添加搜索记录到历史"""
    history = load_search_history()

    record = {
        'timestamp': datetime.now().isoformat(),
        'platform': platform,
        'query': query,
        'result_count': result_count,
        'api_quota_used': api_quota_used,
        'query_hash': hashlib.md5(f"{platform}:{query}".encode()).hexdigest()
    }

    history.append(record)

    # 只保留最近100条记录
    if len(history) > 100:
        history = history[-100:]

    save_search_history(history)
    return record


def get_cache_key(platform, query, page=1):
    """生成缓存键"""
    import hashlib
    key_string = f"{platform}:{query}:page{page}"
    return hashlib.md5(key_string.encode()).hexdigest()


def is_duplicate_url(url, existing_results):
    """检查 URL 是否重复"""
    return any(result['url'] == url for result in existing_results)


def merge_results_with_cache(new_results, platform, query):
    """合并新结果与缓存，去重并统计"""
    cache = load_cache()
    cache_key = get_cache_key(platform, query)

    # 获取缓存的结果
    cached_results = cache.get(cache_key, {}).get('results', [])

    # 合并所有已知结果
    all_existing_results = cached_results + task_status.get('results', [])

    # 去重新结果
    unique_new_results = []
    duplicate_count = 0

    for result in new_results:
        if not is_duplicate_url(result['url'], all_existing_results + unique_new_results):
            unique_new_results.append(result)
        else:
            duplicate_count += 1

    # 更新缓存
    all_results = cached_results + unique_new_results
    cache[cache_key] = {
        'platform': platform,
        'query': query,
        'timestamp': datetime.now().isoformat(),
        'results': all_results,
        'total_count': len(all_results)
    }

    save_cache(cache)

    return unique_new_results, duplicate_count, len(cached_results)


class WebScraper:
    """网络爬虫类"""

    def __init__(self, timeout=10, delay=1):
        self.timeout = timeout
        self.delay = delay
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })

    def fetch_from_hunter_api(self, api_key, query, page=1, page_size=100):
        """从 Hunter API 获取数据"""
        api_url = "https://hunter.qianxin.com/openApi/search"

        try:
            search_base64 = base64.urlsafe_b64encode(query.encode('utf-8')).decode('utf-8')

            params = {
                'api-key': api_key,
                'search': search_base64,
                'page': page,
                'page_size': min(page_size, 100),
                'is_web': 1
            }

            response = self.session.get(api_url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()

            if data.get('code') != 200:
                return {'error': data.get('message', '未知错误')}

            arr = data.get('data', {}).get('arr', [])
            urls = []

            for item in arr:
                url = item.get('url') or item.get('domain')
                if url:
                    if not url.startswith(('http://', 'https://')):
                        url = 'http://' + url
                    urls.append(url)

            return {
                'urls': urls,
                'total': data.get('data', {}).get('total', 0),
                'rest_quota': data.get('data', {}).get('rest_quota', 'N/A')
            }

        except Exception as e:
            return {'error': str(e)}

    def fetch_from_fofa_api(self, api_key, email, query, page=1, page_size=100):
        """从 FOFA API 获取数据"""
        api_url = "https://fofa.info/api/v1/search/all"

        try:
            qbase64 = base64.b64encode(query.encode()).decode()

            params = {
                'email': email,
                'key': api_key,
                'qbase64': qbase64,
                'size': page_size,
                'page': page,
                'fields': 'host,ip,port'
            }

            response = self.session.get(api_url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()

            if not data.get('error'):
                results = data.get('results', [])
                urls = [item[0] for item in results if item]
                return {
                    'urls': urls,
                    'total': data.get('size', 0),
                    'rest_quota': 'N/A'
                }
            else:
                return {'error': data.get('errmsg', '未知错误')}

        except Exception as e:
            return {'error': str(e)}

    def extract_baidu_stat_id(self, html):
        """提取百度统计 ID"""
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

    def fetch_page(self, url):
        """获取网页内容"""
        if not url.startswith(('http://', 'https://')):
            url = 'http://' + url

        try:
            response = self.session.get(url, timeout=self.timeout, allow_redirects=True, verify=False)
            response.raise_for_status()
            return response.text
        except Exception as e:
            logger.warning(f"访问失败 {url}: {e}")
            return None

    def extract_website_info(self, html, url):
        """提取网站信息：标题、首页图等"""
        from bs4 import BeautifulSoup

        try:
            soup = BeautifulSoup(html, 'html.parser')

            # 提取网站标题
            title = ''
            title_tag = soup.find('title')
            if title_tag:
                title = title_tag.get_text().strip()

            # 提取首页图 (favicon, logo, og:image 等)
            favicon_url = ''

            # 优先级顺序：og:image > apple-touch-icon > icon > shortcut icon > favicon.ico
            favicon_selectors = [
                'meta[property="og:image"]',
                'meta[name="twitter:image"]',
                'link[rel="apple-touch-icon"]',
                'link[rel="icon"]',
                'link[rel="shortcut icon"]'
            ]

            for selector in favicon_selectors:
                element = soup.select_one(selector)
                if element:
                    if element.name == 'meta':
                        favicon_url = element.get('content', '')
                    else:
                        favicon_url = element.get('href', '')

                    if favicon_url:
                        # 转换为绝对URL
                        if favicon_url.startswith('//'):
                            favicon_url = 'https:' + favicon_url
                        elif favicon_url.startswith('/'):
                            from urllib.parse import urljoin
                            favicon_url = urljoin(url, favicon_url)
                        elif not favicon_url.startswith(('http://', 'https://')):
                            from urllib.parse import urljoin
                            favicon_url = urljoin(url, favicon_url)
                        break

            # 如果没找到，尝试默认的 favicon.ico
            if not favicon_url:
                from urllib.parse import urljoin
                favicon_url = urljoin(url, '/favicon.ico')

            return {
                'title': title[:200] if title else '',  # 限制标题长度
                'favicon_url': favicon_url
            }

        except Exception as e:
            logger.warning(f"提取网站信息失败 {url}: {e}")
            return {
                'title': '',
                'favicon_url': ''
            }


def load_config():
    """加载配置"""
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {
        'platforms': {
            'hunter': {'api_key': '', 'enabled': True},
            'fofa': {'api_key': '', 'email': '', 'enabled': False},
            'zoomeye': {'api_key': '', 'enabled': False}
        },
        'settings': {
            'timeout': 10,
            'delay': 1,
            'page_size': 100,
            'max_pages': 1
        }
    }


def save_config(config):
    """保存配置"""
    with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=2, ensure_ascii=False)


def run_scraping_task(platform, query, config):
    """运行爬取任务（后台线程）- 带缓存和去重功能"""
    global task_status

    task_status['running'] = True
    task_status['progress'] = 0
    task_status['total'] = 0
    task_status['success_count'] = 0
    task_status['fail_count'] = 0
    task_status['results'] = []
    task_status['cached_count'] = 0
    task_status['new_count'] = 0
    task_status['message'] = '正在检查缓存和获取 URL 列表...'

    scraper = WebScraper(
        timeout=config['settings']['timeout'],
        delay=config['settings']['delay']
    )

    # 首先检查缓存
    cache = load_cache()
    cache_key = get_cache_key(platform, query)
    cached_data = cache.get(cache_key, {})

    if cached_data:
        cached_results = cached_data.get('results', [])
        task_status['cached_count'] = len(cached_results)
        task_status['results'] = cached_results.copy()
        task_status['message'] = f'从缓存加载了 {len(cached_results)} 个结果，正在获取新数据...'
        logger.info(f"从缓存加载了 {len(cached_results)} 个结果")

    # 获取新的 URL 列表
    urls = []
    platform_config = config['platforms'][platform]
    api_quota_used = 0

    try:
        if platform == 'hunter':
            result = scraper.fetch_from_hunter_api(
                platform_config['api_key'],
                query,
                page=1,
                page_size=config['settings']['page_size']
            )
            api_quota_used = config['settings']['page_size']  # Hunter 按请求计费
        elif platform == 'fofa':
            result = scraper.fetch_from_fofa_api(
                platform_config['api_key'],
                platform_config['email'],
                query,
                page=1,
                page_size=config['settings']['page_size']
            )
            api_quota_used = config['settings']['page_size']  # FOFA 按结果计费
        else:
            task_status['message'] = f'不支持的平台: {platform}'
            task_status['running'] = False
            return

        if 'error' in result:
            task_status['message'] = f'API 错误: {result["error"]}'
            task_status['running'] = False
            return

        urls = result['urls']

        # 去重：移除已经处理过的 URL
        existing_urls = {r['url'] for r in task_status['results']}
        new_urls = [url for url in urls if url not in existing_urls]

        task_status['total'] = len(task_status['results']) + len(new_urls)
        task_status['new_count'] = len(new_urls)

        if new_urls:
            task_status['message'] = f'发现 {len(new_urls)} 个新 URL（跳过 {len(urls) - len(new_urls)} 个重复），开始提取...'
        else:
            task_status['message'] = f'所有 {len(urls)} 个 URL 都已在缓存中，无需重新提取'
            task_status['running'] = False

            # 记录到历史（即使没有新数据）
            add_to_history(platform, query, len(task_status['results']), 0)
            return

    except Exception as e:
        task_status['message'] = f'获取 URL 失败: {str(e)}'
        task_status['running'] = False
        return

    # 只处理新的 URL
    new_results = []
    for idx, url in enumerate(new_urls, 1):
        if not task_status['running']:
            break

        task_status['progress'] = len(task_status['results']) + idx
        task_status['current_url'] = url

        html = scraper.fetch_page(url)

        if html:
            # 提取百度统计 ID
            stat_id = scraper.extract_baidu_stat_id(html)

            # 提取网站信息（标题、首页图）
            website_info = scraper.extract_website_info(html, url)

            if stat_id:
                task_status['success_count'] += 1
                new_result = {
                    'url': url,
                    'baidu_stat_id': stat_id,
                    'title': website_info['title'],
                    'favicon_url': website_info['favicon_url'],
                    'status': 'success'
                }
                new_results.append(new_result)
                task_status['results'].append(new_result)
            else:
                new_result = {
                    'url': url,
                    'baidu_stat_id': 'N/A',
                    'title': website_info['title'],
                    'favicon_url': website_info['favicon_url'],
                    'status': 'no_stat_found'
                }
                new_results.append(new_result)
                task_status['results'].append(new_result)
        else:
            task_status['fail_count'] += 1
            new_result = {
                'url': url,
                'baidu_stat_id': 'N/A',
                'title': '',
                'favicon_url': '',
                'status': 'fetch_failed'
            }
            new_results.append(new_result)
            task_status['results'].append(new_result)

        time.sleep(scraper.delay)

    # 更新缓存
    if new_results:
        cache[cache_key] = {
            'platform': platform,
            'query': query,
            'timestamp': datetime.now().isoformat(),
            'results': task_status['results'],
            'total_count': len(task_status['results'])
        }
        save_cache(cache)

    # 记录到搜索历史
    add_to_history(platform, query, len(new_results), api_quota_used)

    # 更新最终消息
    total_success = sum(1 for r in task_status['results'] if r['baidu_stat_id'] != 'N/A')
    cache_msg = f"（缓存: {task_status['cached_count']}, 新增: {len(new_results)}）" if task_status['cached_count'] > 0 else ""
    task_status['message'] = f'完成！总共 {len(task_status["results"])} 个URL，成功提取 {total_success} 个统计ID {cache_msg}'
    task_status['running'] = False


# ========== API 路由 ==========

@app.route('/')
def index():
    """首页"""
    return render_template('index.html')


@app.route('/api/config', methods=['GET'])
def get_config():
    """获取配置"""
    return jsonify(load_config())


@app.route('/api/config', methods=['POST'])
def update_config():
    """更新配置"""
    config = request.json
    save_config(config)
    return jsonify({'success': True})


@app.route('/api/start', methods=['POST'])
def start_task():
    """启动任务"""
    global task_status

    if task_status['running']:
        return jsonify({'error': '任务正在运行中'}), 400

    data = request.json
    platform = data.get('platform')
    query = data.get('query')

    if not platform or not query:
        return jsonify({'error': '缺少必要参数'}), 400

    config = load_config()

    # 启动后台线程
    thread = Thread(target=run_scraping_task, args=(platform, query, config))
    thread.daemon = True
    thread.start()

    return jsonify({'success': True})


@app.route('/api/stop', methods=['POST'])
def stop_task():
    """停止任务"""
    global task_status
    task_status['running'] = False
    return jsonify({'success': True})


@app.route('/api/status', methods=['GET'])
def get_status():
    """获取任务状态"""
    return jsonify(task_status)


@app.route('/api/analyze', methods=['POST'])
def analyze_websites():
    """分析网站源代码"""
    data = request.json
    urls = data.get('urls', [])

    if not urls:
        return jsonify({'error': '没有提供要分析的 URL'}), 400

    # 创建分析器
    analyzer = WebCodeAnalyzer(timeout=15, delay=1)

    # 执行分析
    results = []
    for url in urls[:10]:  # 限制最多分析10个网站
        result = analyzer.analyze_website(url)
        results.append(result)

    return jsonify({
        'success': True,
        'results': results,
        'total': len(results),
        'success_count': sum(1 for r in results if r['success'])
    })


@app.route('/api/cache', methods=['GET'])
def get_cache_info():
    """获取缓存信息"""
    cache = load_cache()
    cache_info = []

    for key, data in cache.items():
        cache_info.append({
            'key': key,
            'platform': data.get('platform', ''),
            'query': data.get('query', ''),
            'timestamp': data.get('timestamp', ''),
            'result_count': data.get('total_count', 0)
        })

    return jsonify({
        'cache_entries': cache_info,
        'total_entries': len(cache_info)
    })


@app.route('/api/cache', methods=['DELETE'])
def clear_cache():
    """清空缓存"""
    try:
        if os.path.exists(CACHE_FILE):
            os.remove(CACHE_FILE)
        return jsonify({'success': True, 'message': '缓存已清空'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/history', methods=['GET'])
def get_search_history():
    """获取搜索历史"""
    history = load_search_history()
    return jsonify({
        'history': history[-20:],  # 只返回最近20条
        'total_searches': len(history)
    })


@app.route('/api/export', methods=['POST'])
def export_results():
    """导出结果"""
    data = request.json
    format_type = data.get('format', 'csv')

    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

    if format_type == 'csv':
        filename = f'results_{timestamp}.csv'
        filepath = os.path.join(RESULTS_DIR, filename)

        with open(filepath, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.DictWriter(f, fieldnames=['url', 'baidu_stat_id', 'status'])
            writer.writeheader()
            writer.writerows(task_status['results'])

        return send_file(filepath, as_attachment=True, download_name=filename)

    elif format_type == 'json':
        filename = f'results_{timestamp}.json'
        filepath = os.path.join(RESULTS_DIR, filename)

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(task_status['results'], f, indent=2, ensure_ascii=False)

        return send_file(filepath, as_attachment=True, download_name=filename)

    return jsonify({'error': '不支持的格式'}), 400


if __name__ == '__main__':
    print("=" * 50)
    print("网络测绘工具 Web UI")
    print("访问地址: http://localhost:5000")
    print("=" * 50)
    app.run(debug=True, host='0.0.0.0', port=5000)
