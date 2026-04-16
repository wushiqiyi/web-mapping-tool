# 网络测绘工具 (Web Mapping Tool)

一个功能强大的网络测绘工具，专门用于提取网站的百度统计 ID 和进行网站源代码分析。支持多个网络测绘平台的 API 集成，提供现代化的 Web 界面。

## ✨ 功能特点

- 🌐 **多平台支持**: 集成奇安信 Hunter、FOFA、ZoomEye 等主流测绘平台
- 📊 **百度统计提取**: 自动识别和提取网站中的百度统计 ID
- 🔍 **源代码分析**: 深度分析网站技术栈、第三方服务和安全问题
- 💾 **智能缓存**: 避免重复 API 调用，节省配额
- 📈 **实时进度**: 可视化显示任务执行进度
- 📁 **多格式导出**: 支持 CSV、JSON 格式导出结果
- 🎨 **现代界面**: 基于 Vue.js 3 和 Tailwind CSS 的响应式设计

## 🚀 快速开始

### 环境要求

- Python 3.7+
- 现代浏览器 (Chrome, Firefox, Safari, Edge)

### 安装依赖

```bash
pip install -r requirements.txt
```

### 配置 API

1. 复制配置文件模板：
```bash
cp config.json.example config.json
```

2. 编辑 `config.json`，填入你的 API 密钥：
```json
{
  "platforms": {
    "hunter": {
      "api_key": "your_hunter_api_key",
      "enabled": true
    },
    "fofa": {
      "api_key": "your_fofa_api_key",
      "email": "your_fofa_email",
      "enabled": false
    }
  }
}
```

### 启动应用

```bash
python app.py
```

访问 http://localhost:5000 开始使用。

## 📖 使用指南

### 基本操作

1. **选择测绘平台**: 从下拉菜单中选择要使用的平台
2. **输入搜索语法**: 根据平台语法输入搜索条件
3. **开始提取**: 点击"开始提取"按钮启动任务
4. **查看结果**: 实时查看提取进度和结果

### 搜索语法示例

#### Hunter 平台
```
web.body="hm.src"&&web.title="关键词"
domain="example.com"&&web.body="hm.src"
```

#### FOFA 平台
```
body="hm.baidu.com" && title="关键词"
domain="example.com" && body="hm.baidu.com"
```

### 高级功能

- **源代码分析**: 对成功提取的网站进行深度技术分析
- **缓存管理**: 查看和清理 API 调用缓存
- **批量导出**: 将结果导出为 CSV 或 JSON 格式

## 🏗️ 项目结构

```
web-mapping-tool/
├── app.py                 # Flask 主应用
├── web_analyzer.py        # 网站源代码分析器
├── batch_analyzer.py      # 批量分析工具
├── web_scraper.py         # 网络爬虫核心
├── create_tunnel.py       # 隧道创建工具
├── requirements.txt       # Python 依赖
├── config.json           # 配置文件
├── templates/
│   └── index.html        # 主页面模板
├── static/
│   └── js/
│       └── app.js        # 前端 JavaScript
└── results/              # 结果输出目录
```

## 🔧 API 配置

### 奇安信 Hunter

1. 访问 [Hunter 官网](https://hunter.qianxin.com/)
2. 注册账号并获取 API Key
3. 在配置文件中填入 API Key

### FOFA

1. 访问 [FOFA 官网](https://fofa.info/)
2. 注册账号并获取 API Key 和 Email
3. 在配置文件中填入相关信息

### ZoomEye

1. 访问 [ZoomEye 官网](https://www.zoomeye.org/)
2. 注册账号并获取 API Key
3. 在配置文件中填入 API Key

## 📊 功能模块

### 百度统计提取器

- 支持多种百度统计代码格式识别
- 自动去重和数据清洗
- 提取网站标题和图标信息

### 网站分析器

- **技术栈检测**: 识别使用的框架和库
- **第三方服务**: 检测集成的外部服务
- **安全分析**: 发现潜在的安全问题
- **结构分析**: 分析页面结构和链接

### 缓存系统

- 基于查询条件的智能缓存
- 避免重复 API 调用
- 支持缓存清理和管理

## 🛠️ 开发

### 本地开发

```bash
# 克隆仓库
git clone https://github.com/wushiqiyi/web-mapping-tool.git
cd web-mapping-tool

# 安装依赖
pip install -r requirements.txt

# 启动开发服务器
python app.py
```

### 技术栈

- **后端**: Flask, BeautifulSoup4, Requests
- **前端**: Vue.js 3, Tailwind CSS, Font Awesome
- **数据处理**: Pandas, JSON
- **网络**: HTTP/HTTPS, API 集成

## 📝 更新日志

### v1.2.0 (2024-04-15)
- 新增网站源代码分析功能
- 优化缓存机制
- 改进用户界面

### v1.1.0 (2024-04-01)
- 添加 FOFA 和 ZoomEye 平台支持
- 实现智能缓存系统
- 新增批量导出功能

### v1.0.0 (2024-03-31)
- 初始版本发布
- 支持 Hunter 平台
- 基础百度统计提取功能

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## ⚠️ 免责声明

本工具仅供安全研究和教育目的使用。使用者应遵守相关法律法规，不得用于非法用途。作者不承担因使用本工具而产生的任何法律责任。

## 📞 联系方式

- GitHub: [@wushiqiyi](https://github.com/wushiqiyi)
- 项目地址: https://github.com/wushiqiyi/web-mapping-tool

---

如果这个项目对你有帮助，请给个 ⭐ Star 支持一下！