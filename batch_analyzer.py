#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
网站源代码批量分析脚本
使用示例：从之前提取的结果进行深度分析
"""

import pandas as pd
from web_analyzer import WebCodeAnalyzer
import json
from datetime import datetime

def analyze_from_csv():
    """从 CSV 结果文件进行批量分析"""

    # 读取之前的提取结果
    try:
        df = pd.read_csv('baidu_stat_results.csv')
        success_urls = df[df['status'] == 'success']['url'].tolist()
        print(f"从 baidu_stat_results.csv 读取到 {len(success_urls)} 个成功的 URL")
    except FileNotFoundError:
        print("未找到 baidu_stat_results.csv 文件")
        print("请先运行网络测绘工具获取网站列表")
        return

    if not success_urls:
        print("没有找到成功提取的网站")
        return

    # 限制分析数量（避免时间过长）
    urls_to_analyze = success_urls[:5]  # 只分析前5个
    print(f"将分析前 {len(urls_to_analyze)} 个网站")

    # 创建分析器
    analyzer = WebCodeAnalyzer(timeout=15, delay=2)

    # 执行分析
    print("\n开始深度分析...")
    results = analyzer.analyze_batch(urls_to_analyze)

    # 生成报告
    generate_analysis_report(results)

def generate_analysis_report(results):
    """生成分析报告"""

    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

    # 1. 保存完整 JSON 报告
    json_file = f'website_analysis_{timestamp}.json'
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    print(f"\n=== 分析报告 ===")
    print(f"完整报告: {json_file}")

    # 2. 生成统计摘要
    summary = {
        'total_analyzed': len(results),
        'successful_analysis': sum(1 for r in results if r['success']),
        'technology_stats': {},
        'security_issues': {},
        'third_party_services': {}
    }

    for result in results:
        if not result['success']:
            continue

        # 技术栈统计
        for tech, info in result['technologies'].items():
            if info['confidence'] > 50:
                summary['technology_stats'][tech] = summary['technology_stats'].get(tech, 0) + 1

        # 安全问题统计
        js_analysis = result['javascript_analysis']
        for issue in js_analysis['security_issues']:
            summary['security_issues'][issue] = summary['security_issues'].get(issue, 0) + 1

        # 第三方服务统计
        for service in js_analysis['third_party_services']:
            summary['third_party_services'][service] = summary['third_party_services'].get(service, 0) + 1

    # 3. 打印摘要
    print(f"成功分析: {summary['successful_analysis']}/{summary['total_analyzed']}")

    print(f"\n=== 技术栈分布 ===")
    for tech, count in sorted(summary['technology_stats'].items(), key=lambda x: x[1], reverse=True):
        percentage = (count / summary['successful_analysis']) * 100
        print(f"{tech}: {count} 个网站 ({percentage:.1f}%)")

    if summary['security_issues']:
        print(f"\n=== 安全问题 ===")
        for issue, count in summary['security_issues'].items():
            print(f"{issue}: {count} 个网站")

    if summary['third_party_services']:
        print(f"\n=== 第三方服务 ===")
        for service, count in summary['third_party_services'].items():
            print(f"{service}: {count} 个网站")

    # 4. 生成详细报告
    detailed_report = []
    for result in results:
        if result['success']:
            site_info = {
                'url': result['url'],
                'title': result['structure_analysis']['meta_info'].get('title', ''),
                'technologies': [tech for tech, info in result['technologies'].items() if info['confidence'] > 50],
                'js_files_count': len(result['javascript_analysis']['external_scripts']),
                'forms_count': len(result['structure_analysis']['forms']),
                'security_issues': result['javascript_analysis']['security_issues'],
                'third_party_services': result['javascript_analysis']['third_party_services']
            }
            detailed_report.append(site_info)

    # 保存详细报告
    summary_file = f'analysis_summary_{timestamp}.json'
    with open(summary_file, 'w', encoding='utf-8') as f:
        json.dump({
            'summary': summary,
            'detailed_report': detailed_report
        }, f, indent=2, ensure_ascii=False)

    print(f"摘要报告: {summary_file}")

    # 5. 生成 Excel 报告（如果需要）
    try:
        df_report = pd.DataFrame(detailed_report)
        excel_file = f'analysis_report_{timestamp}.xlsx'
        df_report.to_excel(excel_file, index=False)
        print(f"Excel 报告: {excel_file}")
    except ImportError:
        print("提示: 安装 openpyxl 可生成 Excel 报告: pip install openpyxl")

def main():
    """主函数"""
    print("=== 网站源代码深度分析工具 ===")
    print("此工具将对之前提取的网站进行深度源代码分析")
    print("分析内容包括:")
    print("- JavaScript 代码分析")
    print("- 技术栈识别")
    print("- 网站结构分析")
    print("- 安全问题检测")
    print("- 第三方服务识别")
    print()

    analyze_from_csv()

if __name__ == "__main__":
    main()