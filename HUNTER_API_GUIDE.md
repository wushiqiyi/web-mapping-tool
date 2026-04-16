# 奇安信 Hunter API 自动化提取工具 - 使用指南

## 快速开始

### 1. 获取 Hunter API Key

1. 访问 [奇安信鹰图平台](https://hunter.qianxin.com/)
2. 注册/登录账号
3. 进入个人中心 → API 管理
4. 创建或查看你的 API Key

### 2. 安装依赖

```bash
pip install requests
```

### 3. 配置脚本

打开 `web_scraper.py`，修改配置区域：

```python
# 启用 Hunter API 模式
USE_API = True

# 填入你的 Hunter API Key
HUNTER_API_KEY = "你的API密钥"

# 搜索语法（保持不变或根据需要修改）
SEARCH_QUERY = 'web.body="hm.src"&&web.title="反差"'

# 获取页数（每页最多 100 条，注意 API 配额）
PAGE_SIZE = 100
MAX_PAGES = 1  # 建议先设置为 1 测试
```

### 4. 运行脚本

```bash
python web_scraper.py
```

### 5. 查看结果

脚本会生成 `baidu_stat_results.csv` 文件，包含：
- URL：网站地址
- baidu_stat_id：提取的百度统计 ID
- status：提取状态

## Hunter API 说明

### API 端点
```
https://hunter.qianxin.com/openApi/search
```

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| api-key | string | 是 | API 密钥 |
| search | string | 是 | 搜索语法 |
| page | int | 否 | 页码（从 1 开始，默认 1） |
| page_size | int | 否 | 每页数量（最大 100，默认 10） |
| is_web | int | 否 | 资产类型（1=web资产，3=全部） |

### 搜索语法示例

```python
# 基础搜索
'web.body="hm.src"'

# 组合搜索
'web.body="hm.src"&&web.title="反差"'

# 更多条件
'web.body="hm.src"&&web.title="反差"&&port="80"'

# IP 段搜索
'ip="1.1.1.1/24"&&web.body="hm.src"'

# 域名搜索
'domain="example.com"&&web.body="hm.src"'
```

### 响应格式

```json
{
  "code": 200,
  "message": "成功",
  "data": {
    "total": 1234,
    "rest_quota": 9876,
    "arr": [
      {
        "url": "http://example.com",
        "domain": "example.com",
        "ip": "1.2.3.4",
        "port": 80,
        "web_title": "网站标题",
        "status_code": 200
      }
    ]
  }
}
```

## 配额管理

### 查看剩余配额

脚本运行时会自动显示剩余配额：
```
总结果数: 1234, 剩余配额: 9876
```

### 配额消耗规则

- 每次搜索请求消耗配额
- 不同账号类型配额不同
- 建议先用小范围测试

### 节省配额技巧

1. **精确搜索语法**：使用更精确的条件减少无关结果
2. **分批处理**：先获取少量数据测试，确认无误后再大批量
3. **本地缓存**：已获取的 URL 保存到 `urls.txt`，后续直接读取文件

## 使用场景

### 场景 1：小批量测试

```python
USE_API = True
MAX_PAGES = 1  # 只获取第 1 页（最多 100 条）
PAGE_SIZE = 10  # 每页只要 10 条
```

### 场景 2：大批量采集

```python
USE_API = True
MAX_PAGES = 10  # 获取 10 页（最多 1000 条）
PAGE_SIZE = 100
DELAY = 2  # 增加延迟，避免请求过快
```

### 场景 3：混合模式

1. 第一次运行：从 API 获取 URL 列表
2. 手动检查 `baidu_stat_results.csv`
3. 将需要重新提取的 URL 复制到 `urls.txt`
4. 设置 `USE_API = False`，重新运行

## 常见问题

### Q1: API 返回 401 错误

**原因**：API Key 无效或过期

**解决**：
1. 检查 API Key 是否正确复制
2. 登录 Hunter 平台确认 API Key 状态
3. 重新生成 API Key

### Q2: API 返回 403 错误

**原因**：配额不足或权限不够

**解决**：
1. 检查账号剩余配额
2. 升级账号或购买配额
3. 等待配额重置（通常按月重置）

### Q3: 返回结果为空

**原因**：搜索语法不匹配或结果确实为空

**解决**：
1. 在 Hunter 网页端测试搜索语法
2. 简化搜索条件，逐步添加
3. 检查语法格式是否正确

### Q4: 提取不到百度统计 ID

**可能原因**：
- 网站使用了代码混淆
- 统计代码是动态加载的
- 网站访问需要登录或验证

**解决方案**：
1. 手动访问几个网站确认是否真的有 hm.src
2. 查看网页源代码中的实际格式
3. 如需处理动态加载，可以使用 Selenium（需要额外配置）

### Q5: 请求速度太慢

**优化方案**：
1. 减少 `DELAY` 参数（但注意不要太快被封）
2. 使用多线程（需要修改代码）
3. 分批处理，多次运行

## 进阶功能

### 导出 URL 列表（不提取统计 ID）

如果只想先获取 URL 列表，可以修改脚本：

```python
# 在 main() 函数中，获取 URL 后直接保存
if USE_API:
    urls = []
    for page in range(1, MAX_PAGES + 1):
        page_urls = scraper.fetch_from_hunter_api(...)
        urls.extend(page_urls)

    # 保存到文件
    with open('hunter_urls.txt', 'w', encoding='utf-8') as f:
        f.write('\n'.join(urls))

    logger.info(f"已保存 {len(urls)} 个 URL 到 hunter_urls.txt")
    return  # 直接返回，不继续提取
```

### 添加更多提取字段

除了百度统计 ID，还可以提取其他信息：

```python
# 在 extract_baidu_stat_id 方法后添加新方法
def extract_other_info(self, html: str) -> dict:
    """提取其他信息"""
    return {
        'google_analytics': self.extract_ga_id(html),
        'cnzz_stat': self.extract_cnzz_id(html),
        # 添加更多...
    }
```

## 注意事项

⚠️ **重要提醒**：

1. **合法使用**：仅用于授权的安全测试和研究
2. **遵守协议**：遵守 Hunter 平台使用条款
3. **配额管理**：注意 API 配额消耗
4. **请求频率**：合理控制请求速度
5. **数据安全**：妥善保管 API Key，不要泄露

## 技术支持

- Hunter 官方文档：https://hunter.qianxin.com/home/helpCenter
- 脚本问题：检查日志输出，查看具体错误信息
- API 问题：联系 Hunter 官方客服
