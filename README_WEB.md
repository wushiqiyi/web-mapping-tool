# 网络测绘工具 Web UI

一个现代化的 Web 界面，用于自动化提取网站中的百度统计代码。

## 功能特性

✨ **多平台支持**
- 奇安信 Hunter
- FOFA
- ZoomEye（待完善）

🎨 **现代化界面**
- 响应式设计
- 实时进度显示
- 数据可视化

🔧 **强大功能**
- API 配置管理
- 搜索语法编辑器
- 结果筛选和导出
- 多格式导出（CSV、JSON）

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 启动服务

```bash
python app.py
```

### 3. 访问界面

打开浏览器访问：http://localhost:5000

## 使用说明

### 配置 API

1. 点击右上角"设置"按钮
2. 填入对应平台的 API Key
3. 启用需要使用的平台
4. 保存配置

### 开始提取

1. 选择测绘平台
2. 输入搜索语法（或使用快速模板）
3. 点击"开始提取"
4. 实时查看进度和结果
5. 导出结果到本地

## 搜索语法示例

### Hunter 语法

```
# 基础搜索
web.body="hm.src"

# 组合搜索
web.body="hm.src"&&web.title="反差"

# 指定域名
domain="example.com"&&web.body="hm.src"

# IP 段搜索
ip="1.1.1.1/24"&&web.body="hm.src"
```

### FOFA 语法

```
# 基础搜索
body="hm.src"

# 组合搜索
body="hm.src" && title="反差"

# 指定域名
domain="example.com" && body="hm.src"
```

## 高级设置

- **请求超时**: 单个请求的最大等待时间（秒）
- **请求间隔**: 两次请求之间的延迟（秒）
- **每页数量**: 每次 API 调用获取的结果数量
- **最大页数**: 最多获取几页数据

## 目录结构

```
.
├── app.py                 # Flask 后端
├── requirements.txt       # Python 依赖
├── config.json           # 配置文件（自动生成）
├── templates/
│   └── index.html        # 前端页面
├── static/
│   └── js/
│       └── app.js        # Vue.js 应用
└── results/              # 导出结果目录
```

## 技术栈

- **后端**: Flask + Python 3
- **前端**: Vue.js 3 + Tailwind CSS
- **图标**: Font Awesome

## 注意事项

⚠️ **重要提醒**：

1. **API 配额**: 注意各平台的 API 配额限制
2. **请求频率**: 合理设置请求间隔，避免被封禁
3. **数据安全**: API Key 保存在本地 config.json，请妥善保管
4. **合法使用**: 仅用于授权的安全测试和研究

## 常见问题

### Q: API 返回错误怎么办？

A: 检查以下几点：
- API Key 是否正确
- 账号配额是否充足
- 搜索语法是否正确
- 网络连接是否正常

### Q: 提取成功率低怎么办？

A: 可能原因：
- 网站使用了代码混淆
- 统计代码是动态加载的
- 网站访问需要登录

### Q: 如何提高提取速度？

A: 可以：
- 减少请求间隔（注意不要太快）
- 增加每页数量
- 使用更精确的搜索条件

## 更新日志

### v1.0.0 (2026-04-01)

- 初始版本发布
- 支持 Hunter API
- 支持 FOFA API
- 现代化 Web 界面
- 实时进度显示
- 多格式导出

## 许可证

本项目仅供学习和研究使用。

## 技术支持

如有问题，请查看：
- Hunter 官方文档：https://hunter.qianxin.com/home/helpCenter
- FOFA 官方文档：https://fofa.info/api
