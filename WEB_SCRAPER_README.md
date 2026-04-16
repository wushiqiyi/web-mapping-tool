# 网络测绘自动化提取工具

## 功能说明

自动化提取网站中的百度统计代码（hm.src），支持两种数据源：
1. 通过测绘工具 API 自动获取搜索结果
2. 从本地文件读取 URL 列表

## 安装依赖

```bash
pip install requests
```

## 使用方法

### 方式1：从文件读取 URL（推荐先用这个测试）

1. 编辑 `urls.txt`，每行粘贴一个 URL
2. 运行脚本：
   ```bash
   python web_scraper.py
   ```
3. 查看结果：`baidu_stat_results.csv`

### 方式2：通过 API 自动获取

1. 打开 `web_scraper.py`，修改配置区域：
   ```python
   USE_API = True
   API_URL = "你的测绘工具 API 地址"
   API_KEY = "你的 API 密钥"
   SEARCH_QUERY = 'web.body="hm.src"&&web.title="反差"'
   ```

2. 根据你使用的测绘工具 API 文档，调整 `fetch_from_api` 方法中的请求参数和响应解析逻辑

3. 运行脚本

## 配置说明

在 `web_scraper.py` 的 `main()` 函数中可以调整：

- `TIMEOUT`: 请求超时时间（默认 10 秒）
- `DELAY`: 请求间隔时间（默认 1 秒，避免请求过快）
- `OUTPUT_FILE`: 输出文件名

## 输出格式

CSV 文件包含三列：
- `url`: 网站地址
- `baidu_stat_id`: 提取到的百度统计 ID（hm.js 后面的参数）
- `status`: 状态（success/no_stat_found/fetch_failed）

## 常见问题

### 如何适配我的测绘工具 API？

需要修改 `fetch_from_api` 方法，根据你的 API 文档调整：
- 请求参数格式
- 认证方式（API Key、Token 等）
- 响应数据解析逻辑

常见测绘工具 API 示例：

**FOFA:**
```python
params = {
    'email': 'your_email',
    'key': api_key,
    'qbase64': base64.b64encode(query.encode()).decode(),
    'size': 100
}
```

**ZoomEye:**
```python
headers = {'API-KEY': api_key}
params = {'query': query, 'page': 1}
```

### 提取不到百度统计 ID？

脚本使用了多个正则表达式匹配模式，如果仍然提取不到，可能是：
1. 网站使用了混淆或加密的统计代码
2. 统计代码是动态加载的（需要使用浏览器自动化工具如 Selenium）

### 请求被拒绝或封禁？

- 增加 `DELAY` 参数，降低请求频率
- 修改 User-Agent
- 使用代理 IP（需要在代码中添加代理配置）

## 注意事项

- 请遵守目标网站的 robots.txt 和使用条款
- 合理控制请求频率，避免对目标服务器造成压力
- 仅用于合法的安全测试和研究目的
