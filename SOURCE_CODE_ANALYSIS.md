# 网站源代码深度分析功能

## 🎯 功能概述

在成功提取包含 `hm.src` 的网站后，你现在可以对这些网站进行深度的源代码分析，获取更多有价值的信息。

## 🔍 分析内容

### 1. JavaScript 代码分析
- **外部 JS 文件**: 检测所有引用的 JavaScript 文件
- **内联脚本**: 分析页面内的 JavaScript 代码
- **事件处理器**: 识别 onclick、onload 等事件
- **第三方服务**: 自动识别 Google Analytics、Facebook Pixel、Hotjar 等
- **安全问题**: 检测 eval()、document.write 等潜在风险

### 2. 技术栈识别
- **前端框架**: Vue.js、React、Angular、jQuery
- **CSS 框架**: Bootstrap、Tailwind、Bulma
- **后端技术**: PHP、ASP.NET、Node.js、JSP
- **CMS 系统**: WordPress、Drupal、Joomla
- **CDN 服务**: Cloudflare、jsDelivr、unpkg

### 3. 网站结构分析
- **Meta 信息**: 标题、描述、关键词等
- **链接分析**: 内部链接、外部链接、资源链接
- **表单检测**: 表单数量、输入字段、提交方式
- **图片分析**: 图片数量、Alt 标签使用情况
- **SEO 信息**: H1-H3 标签数量、Meta 描述长度等

## 🚀 使用方法

### 方式1: Web 界面（推荐）

1. **完成网站提取**
   - 使用 Hunter API 提取包含 hm.src 的网站
   - 确保有成功提取的结果

2. **点击源代码分析**
   - 在提取结果页面点击 **"源代码分析"** 按钮
   - 系统会自动分析前10个成功提取的网站

3. **查看分析结果**
   - 弹窗显示详细的分析结果
   - 包含技术栈、JS文件、安全问题等信息

### 方式2: 命令行批量分析

```bash
# 运行批量分析脚本
python batch_analyzer.py
```

这会：
- 自动读取 `baidu_stat_results.csv` 文件
- 分析前5个成功提取的网站
- 生成详细的 JSON 和 Excel 报告

## 📊 分析报告

### 生成的文件

1. **完整报告**: `website_analysis_YYYYMMDD_HHMMSS.json`
   - 包含每个网站的完整分析数据
   - 适合程序处理和深度分析

2. **摘要报告**: `analysis_summary_YYYYMMDD_HHMMSS.json`
   - 统计信息和关键发现
   - 便于快速了解整体情况

3. **Excel 报告**: `analysis_report_YYYYMMDD_HHMMSS.xlsx`
   - 表格形式的分析结果
   - 便于数据分析和分享

### 报告内容示例

```json
{
  "url": "http://example.com",
  "success": true,
  "technologies": {
    "vue": {"confidence": 85, "matched_patterns": ["Vue.js", "v-if"]},
    "bootstrap": {"confidence": 90, "matched_patterns": ["bootstrap", "btn-primary"]}
  },
  "javascript_analysis": {
    "external_scripts": [
      {"url": "https://cdn.jsdelivr.net/npm/vue@3/dist/vue.global.js", "async": false}
    ],
    "third_party_services": ["google_analytics", "hotjar"],
    "security_issues": ["使用了 eval() 函数"]
  },
  "structure_analysis": {
    "meta_info": {
      "title": "网站标题",
      "description": "网站描述"
    },
    "forms": [
      {"action": "/login", "method": "POST", "inputs": [...]}
    ]
  }
}
```

## 🎯 实际应用场景

### 1. 安全审计
- 识别潜在的安全风险
- 检测过时的 JavaScript 库
- 发现不安全的代码模式

### 2. 技术调研
- 了解目标网站使用的技术栈
- 分析竞争对手的技术选择
- 识别流行的技术趋势

### 3. SEO 分析
- 检查 Meta 标签使用情况
- 分析页面结构优化程度
- 识别 SEO 改进机会

### 4. 合规检查
- 检测第三方服务使用情况
- 分析数据收集和跟踪代码
- 评估隐私合规性

## ⚡ 性能优化

- **批量处理**: 支持同时分析多个网站
- **智能限制**: 自动限制分析数量避免超时
- **缓存机制**: 避免重复请求相同网站
- **错误处理**: 优雅处理网站访问失败

## 🔧 高级配置

### 自定义分析深度

```python
# 在 web_analyzer.py 中调整参数
analyzer = WebCodeAnalyzer(
    timeout=15,  # 请求超时时间
    delay=2      # 请求间隔时间
)
```

### 添加新的技术特征

```python
# 在 tech_signatures 中添加新的识别规则
'new_framework': [r'NewFramework', r'nf-component', r'new-framework\.js']
```

## 📈 统计信息示例

```
=== 分析报告 ===
成功分析: 5/5

=== 技术栈分布 ===
bulma: 2 个网站 (40.0%)
jquery: 1 个网站 (20.0%)
bootstrap: 1 个网站 (20.0%)

=== 第三方服务 ===
google_analytics: 3 个网站
baidu_tongji: 5 个网站
hotjar: 1 个网站
```

## 🚨 注意事项

1. **请求频率**: 合理设置延迟，避免对目标服务器造成压力
2. **分析数量**: 建议每次分析不超过20个网站
3. **网络环境**: 确保网络连接稳定，避免分析中断
4. **合法使用**: 仅用于授权的安全测试和研究目的

## 🔄 与主功能的集成

源代码分析功能与网站提取功能完美集成：

1. **Hunter API** → 获取网站列表
2. **百度统计提取** → 筛选目标网站  
3. **源代码分析** → 深度技术分析
4. **报告生成** → 完整分析报告

这形成了一个完整的网站情报收集和分析流程！

## 🎉 开始使用

现在访问 **https://web-scraper-tool.loca.lt**，完成网站提取后，点击 **"源代码分析"** 按钮开始深度分析吧！