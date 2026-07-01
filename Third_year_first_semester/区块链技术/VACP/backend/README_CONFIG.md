# VACP Backend 配置说明

## 配置文件设置

### 1. 创建配置文件

复制示例配置文件并编辑：

```bash
cd backend
copy .env.example .env
```

### 2. 编辑 `.env` 文件

打开 `backend/.env` 文件，填入你的配置：

```env
# OpenAI API 配置
OPENAI_API_KEY=YOUR_OPENAI_API_KEY
OPENAI_BASE_URL=https://api.chatanywhere.org/v1

# 区块链配置（通常不需要修改）
RPC_URL=http://localhost:8545
REGISTRY_ADDRESS=0x5FbDB2315678afecb367f032d93F642f64180aa3
JUDGE_ADDRESS=0xe7f1725E7734CE288F8367e1Bb143E90bb3F0512
```

### 3. 获取 API Key

#### 方式一：使用 OpenAI 官方 API
1. 访问 https://platform.openai.com/api-keys
2. 登录并创建新的 API Key
3. 将 API Key 填入 `.env` 文件

#### 方式二：使用代理服务（推荐，更便宜）
1. 访问 https://api.chatanywhere.org
2. 注册账号并获取 API Key
3. 将 API Key 填入 `.env` 文件
4. `OPENAI_BASE_URL` 保持为 `https://api.chatanywhere.org/v1`

### 4. 验证配置

启动后端服务器时，会显示配置状态：

```
[CONFIG] OpenAI API: 已配置
   API Base URL: https://api.chatanywhere.org/v1
```

如果显示 `⚠️ 未配置`，请检查 `.env` 文件是否正确设置。

## 配置项说明

| 配置项 | 说明 | 默认值 | 必需 |
|--------|------|--------|------|
| `OPENAI_API_KEY` | OpenAI API 密钥 | - | 是（AI功能必需） |
| `OPENAI_BASE_URL` | API 基础URL | `https://api.chatanywhere.org/v1` | 否 |
| `RPC_URL` | 区块链RPC地址 | `http://localhost:8545` | 是 |
| `REGISTRY_ADDRESS` | Registry合约地址 | `0x5FbDB2315678afecb367f032d93F642f64180aa3` | 是 |
| `JUDGE_ADDRESS` | Judge合约地址 | `0xe7f1725E7734CE288F8367e1Bb143E90bb3F0512` | 是 |
| `AUTO_SETTLE_ENABLED` | 启用自动结算 | `true` | 否 |
| `AUTO_SETTLE_INTERVAL` | 自动结算检查间隔（秒） | `5` | 否 |

## 注意事项

1. **`.env` 文件包含敏感信息，不要提交到 Git**
   - `.env` 已在 `.gitignore` 中忽略
   - `.env.example` 是示例文件，可以提交

2. **如果未配置 API Key**
   - AI 分析功能将不可用
   - 系统会自动降级到规则引擎判断
   - 前端会显示 "AI分析暂不可用，降级判断"

3. **修改配置后需要重启后端服务器**

4. **环境变量优先级**
   - 系统环境变量 > `.env` 文件 > 默认值

## 故障排查

### 问题：显示 "AI分析暂不可用，降级判断"

**原因**：未配置有效的 `OPENAI_API_KEY`

**解决方法**：
1. 检查 `backend/.env` 文件是否存在
2. 确认 `OPENAI_API_KEY` 已正确设置
3. 确认 API Key 格式正确（以 `sk-` 开头）
4. 重启后端服务器

### 问题：API 调用失败

**可能原因**：
1. API Key 无效或已过期
2. API Base URL 不正确
3. 网络连接问题
4. API 额度不足

**解决方法**：
1. 验证 API Key 是否有效
2. 检查网络连接
3. 查看后端日志中的错误信息
4. 尝试使用其他 API 服务

