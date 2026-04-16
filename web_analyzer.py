#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
网页源代码分析工具
功能：对获取到的网站进行深度源代码分析
"""

import requests
import re
import json
import time
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
import hashlib
from datetime import datetime
from typing import Dict, List, Set
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class WebCodeAnalyzer:
    """网页源代码分析器"""

    def __init__(self, timeout=10, delay=1):
        self.timeout = timeout
        self.delay = delay
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })

        # 技术栈特征库
        self.tech_signatures = {
            # JavaScript 框架
            'vue': [r'Vue\.js', r'vue\.js', r'__vue__', r'v-if', r'v-for'],
            'react': [r'React', r'react\.js', r'ReactDOM', r'jsx'],
            'angular': [r'Angular', r'angular\.js', r'ng-app', r'ng-controller'],
            'jquery': [r'jQuery', r'jquery', r'\$\(', r'\.jquery'],

            # CSS 框架
            'bootstrap': [r'bootstrap', r'Bootstrap', r'btn-primary', r'container-fluid'],
            'tailwind': [r'tailwind', r'Tailwind', r'bg-blue-', r'text-center'],
            'bulma': [r'bulma', r'Bulma', r'is-primary', r'column'],

            # 后端技术
            'php': [r'\.php', r'<?php', r'PHP/', r'X-Powered-By.*PHP'],
            'asp': [r'\.asp', r'ASP\.NET', r'__VIEWSTATE', r'X-AspNet-Version'],
            'jsp': [r'\.jsp', r'jsessionid', r'Java/', r'X-Powered-By.*Servlet'],
            'nodejs': [r'Express', r'X-Powered-By.*Express', r'node\.js'],

            # CMS 系统
            'wordpress': [r'wp-content', r'wp-includes', r'WordPress', r'/wp-json/'],
            'drupal': [r'Drupal', r'sites/default', r'/node/', r'drupal\.js'],
            'joomla': [r'Joomla', r'/components/', r'/modules/', r'joomla\.js'],

            # 统计分析
            'google_analytics': [r'google-analytics', r'gtag\(', r'ga\(', r'GoogleAnalyticsObject'],
            'baidu_tongji': [r'hm\.baidu\.com', r'hm\.js', r'_hmt\.push'],
            'cnzz': [r'cnzz\.com', r'z_stat_icon', r'cnzz_protocol'],

            # CDN 服务
            'cloudflare': [r'cloudflare', r'cf-ray', r'__cfduid'],
            'jsdelivr': [r'jsdelivr', r'cdn\.jsdelivr\.net'],
            'unpkg': [r'unpkg\.com', r'unpkg'],

            # 其他服务
            'recaptcha': [r'recaptcha', r'g-recaptcha', r'grecaptcha'],
            'stripe': [r'stripe', r'Stripe', r'stripe\.js'],
            'paypal': [r'paypal', r'PayPal', r'paypal\.js']
        }

    def fetch_page(self, url: str) -> Dict:
        """获取网页内容"""
        try:
            if not url.startswith(('http://', 'https://')):
                url = 'http://' + url

            response = self.session.get(url, timeout=self.timeout, allow_redirects=True, verify=False)
            response.raise_for_status()

            return {
                'success': True,
                'url': response.url,  # 最终 URL（处理重定向）
                'status_code': response.status_code,
                'headers': dict(response.headers),
                'html': response.text,
                'encoding': response.encoding
            }

        except Exception as e:
            logger.warning(f"获取页面失败 {url}: {e}")
            return {
                'success': False,
                'url': url,
                'error': str(e)
            }

    def analyze_javascript(self, html: str, base_url: str) -> Dict:
        """分析 JavaScript 代码"""
        soup = BeautifulSoup(html, 'html.parser')
        js_analysis = {
            'external_scripts': [],
            'inline_scripts': [],
            'event_handlers': [],
            'third_party_services': [],
            'security_issues': []
        }

        # 外部 JavaScript 文件
        for script in soup.find_all('script', src=True):
            src = script.get('src')
            if src:
                full_url = urljoin(base_url, src)
                js_analysis['external_scripts'].append({
                    'url': full_url,
                    'async': script.has_attr('async'),
                    'defer': script.has_attr('defer'),
                    'integrity': script.get('integrity'),
                    'crossorigin': script.get('crossorigin')
                })

        # 内联 JavaScript
        for script in soup.find_all('script', src=False):
            if script.string:
                content = script.string.strip()
                if content:
                    js_analysis['inline_scripts'].append({
                        'content_hash': hashlib.md5(content.encode()).hexdigest()[:16],
                        'length': len(content),
                        'contains_eval': 'eval(' in content,
                        'contains_document_write': 'document.write' in content,
                        'contains_innerhtml': 'innerHTML' in content
                    })

        # 事件处理器
        for element in soup.find_all():
            if element.attrs:
                for attr, value in element.attrs.items():
                    if attr.startswith('on') and value and isinstance(value, str):
                        js_analysis['event_handlers'].append({
                            'element': element.name,
                            'event': attr,
                            'handler_hash': hashlib.md5(str(value).encode()).hexdigest()[:16]
                        })

        # 第三方服务检测
        all_text = html.lower()
        services = []

        # 常见第三方服务
        service_patterns = {
            'google_analytics': [r'google-analytics\.com', r'googletagmanager\.com'],
            'facebook_pixel': [r'facebook\.net/tr', r'fbevents\.js'],
            'hotjar': [r'hotjar\.com', r'hj\('],
            'intercom': [r'intercom\.io', r'intercomSettings'],
            'zendesk': [r'zendesk\.com', r'zE\('],
            'crisp': [r'crisp\.chat', r'\$crisp'],
            'tawk': [r'tawk\.to', r'Tawk_API']
        }

        for service, patterns in service_patterns.items():
            for pattern in patterns:
                if re.search(pattern, all_text):
                    services.append(service)
                    break

        js_analysis['third_party_services'] = list(set(services))

        # 安全问题检测
        security_issues = []
        if 'eval(' in all_text:
            security_issues.append('使用了 eval() 函数')
        if 'document.write' in all_text:
            security_issues.append('使用了 document.write')
        if re.search(r'http://[^"\']*\.js', html):
            security_issues.append('加载了非 HTTPS 的 JavaScript 文件')

        js_analysis['security_issues'] = security_issues

        return js_analysis

    def identify_technologies(self, html: str, headers: Dict) -> Dict:
        """识别技术栈"""
        technologies = {}
        all_content = html.lower() + str(headers).lower()

        for tech, patterns in self.tech_signatures.items():
            confidence = 0
            matched_patterns = []

            for pattern in patterns:
                matches = len(re.findall(pattern.lower(), all_content))
                if matches > 0:
                    confidence += matches
                    matched_patterns.append(pattern)

            if confidence > 0:
                technologies[tech] = {
                    'confidence': min(confidence * 10, 100),  # 转换为百分比
                    'matched_patterns': matched_patterns[:3]  # 只保留前3个匹配
                }

        # 从 HTTP 头部获取额外信息
        server = headers.get('server', '').lower()
        powered_by = headers.get('x-powered-by', '').lower()

        if server:
            if 'nginx' in server:
                technologies['nginx'] = {'confidence': 90, 'source': 'server_header'}
            elif 'apache' in server:
                technologies['apache'] = {'confidence': 90, 'source': 'server_header'}
            elif 'iis' in server:
                technologies['iis'] = {'confidence': 90, 'source': 'server_header'}

        if powered_by:
            if 'php' in powered_by:
                technologies['php'] = {'confidence': 95, 'source': 'powered_by_header'}
            elif 'asp.net' in powered_by:
                technologies['asp'] = {'confidence': 95, 'source': 'powered_by_header'}

        return technologies

    def analyze_structure(self, html: str, base_url: str) -> Dict:
        """分析网站结构"""
        soup = BeautifulSoup(html, 'html.parser')

        structure = {
            'meta_info': {},
            'links': {
                'internal': [],
                'external': [],
                'resources': []
            },
            'forms': [],
            'images': [],
            'seo_info': {}
        }

        # Meta 信息
        title = soup.find('title')
        structure['meta_info']['title'] = title.get_text().strip() if title else ''

        for meta in soup.find_all('meta'):
            name = meta.get('name') or meta.get('property') or meta.get('http-equiv')
            content = meta.get('content')
            if name and content:
                structure['meta_info'][name.lower()] = content

        # 链接分析
        domain = urlparse(base_url).netloc

        for link in soup.find_all('a', href=True):
            href = link.get('href')
            if href:
                full_url = urljoin(base_url, href)
                link_domain = urlparse(full_url).netloc

                link_info = {
                    'url': full_url,
                    'text': link.get_text().strip()[:100],  # 限制长度
                    'title': link.get('title', ''),
                    'rel': link.get('rel', [])
                }

                if link_domain == domain:
                    structure['links']['internal'].append(link_info)
                else:
                    structure['links']['external'].append(link_info)

        # 资源链接
        for tag, attr in [('link', 'href'), ('script', 'src'), ('img', 'src')]:
            for element in soup.find_all(tag, **{attr: True}):
                src = element.get(attr)
                if src:
                    full_url = urljoin(base_url, src)
                    structure['links']['resources'].append({
                        'type': tag,
                        'url': full_url,
                        'rel': element.get('rel', []) if tag == 'link' else None
                    })

        # 表单分析
        for form in soup.find_all('form'):
            form_info = {
                'action': urljoin(base_url, form.get('action', '')),
                'method': form.get('method', 'get').upper(),
                'inputs': []
            }

            for input_elem in form.find_all(['input', 'textarea', 'select']):
                input_info = {
                    'type': input_elem.get('type', 'text'),
                    'name': input_elem.get('name', ''),
                    'required': input_elem.has_attr('required')
                }
                form_info['inputs'].append(input_info)

            structure['forms'].append(form_info)

        # 图片分析
        for img in soup.find_all('img', src=True):
            img_info = {
                'src': urljoin(base_url, img.get('src')),
                'alt': img.get('alt', ''),
                'width': img.get('width'),
                'height': img.get('height'),
                'loading': img.get('loading')
            }
            structure['images'].append(img_info)

        # SEO 信息
        structure['seo_info'] = {
            'h1_count': len(soup.find_all('h1')),
            'h2_count': len(soup.find_all('h2')),
            'h3_count': len(soup.find_all('h3')),
            'img_without_alt': len([img for img in soup.find_all('img') if not img.get('alt')]),
            'links_without_title': len([a for a in soup.find_all('a') if not a.get('title')]),
            'meta_description_length': len(structure['meta_info'].get('description', '')),
            'title_length': len(structure['meta_info']['title'])
        }

        return structure

    def analyze_website(self, url: str) -> Dict:
        """完整分析单个网站"""
        logger.info(f"开始分析: {url}")

        # 获取页面内容
        page_data = self.fetch_page(url)

        if not page_data['success']:
            return {
                'url': url,
                'success': False,
                'error': page_data['error'],
                'timestamp': datetime.now().isoformat()
            }

        html = page_data['html']
        headers = page_data['headers']
        final_url = page_data['url']

        # 执行各项分析
        analysis_result = {
            'url': url,
            'final_url': final_url,
            'success': True,
            'timestamp': datetime.now().isoformat(),
            'page_info': {
                'status_code': page_data['status_code'],
                'encoding': page_data['encoding'],
                'content_length': len(html),
                'content_type': headers.get('content-type', ''),
                'server': headers.get('server', ''),
                'x_powered_by': headers.get('x-powered-by', '')
            },
            'javascript_analysis': self.analyze_javascript(html, final_url),
            'technologies': self.identify_technologies(html, headers),
            'structure_analysis': self.analyze_structure(html, final_url)
        }

        return analysis_result

    def analyze_batch(self, urls: List[str], output_file: str = None) -> List[Dict]:
        """批量分析网站"""
        results = []
        total = len(urls)

        for idx, url in enumerate(urls, 1):
            logger.info(f"进度: {idx}/{total} - {url}")

            result = self.analyze_website(url)
            results.append(result)

            # 延迟避免请求过快
            if idx < total:
                time.sleep(self.delay)

        # 保存结果
        if output_file:
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(results, f, indent=2, ensure_ascii=False)
            logger.info(f"分析结果已保存到: {output_file}")

        return results


def main():
    """主函数 - 示例用法"""
    # 从之前的结果文件读取 URL
    urls = []

    # 方式1: 从 CSV 文件读取
    try:
        import pandas as pd
        df = pd.read_csv('baidu_stat_results.csv')
        urls = df[df['status'] == 'success']['url'].tolist()
        print(f"从 CSV 文件读取到 {len(urls)} 个成功的 URL")
    except:
        # 方式2: 手动指定 URL 列表
        urls = [
            'http://chuchenwang.cn',
            'http://tjwwxm0005.com',
            'http://xinguanren.cn'
        ]
        print(f"使用示例 URL 列表: {len(urls)} 个")

    if not urls:
        print("未找到要分析的 URL")
        return

    # 创建分析器
    analyzer = WebCodeAnalyzer(timeout=15, delay=2)

    # 执行批量分析
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    output_file = f'website_analysis_{timestamp}.json'

    results = analyzer.analyze_batch(urls, output_file)

    # 统计信息
    success_count = sum(1 for r in results if r['success'])
    print(f"\n=== 分析完成 ===")
    print(f"总数: {len(results)}")
    print(f"成功: {success_count}")
    print(f"失败: {len(results) - success_count}")
    print(f"结果文件: {output_file}")

    # 技术栈统计
    tech_stats = {}
    for result in results:
        if result['success']:
            for tech, info in result['technologies'].items():
                if info['confidence'] > 50:  # 只统计高置信度的
                    tech_stats[tech] = tech_stats.get(tech, 0) + 1

    print(f"\n=== 技术栈统计 (置信度>50%) ===")
    for tech, count in sorted(tech_stats.items(), key=lambda x: x[1], reverse=True):
        print(f"{tech}: {count} 个网站")


if __name__ == "__main__":
    main()