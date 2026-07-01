# VACP & AgentKit

**Verifiable AI Compute Protocol (VACP) & AgentKit**: 一个基于乐观博弈与零知识证明的链上AI智能体协作框架

> 让任何AI模型都能以可验证、抗审查的方式在区块链上运行

## ✨ 核心特性

- 🔐 **可验证计算**：通过乐观博弈和随机陪审团机制验证AI结果
- 🛠️ **开发友好**：AgentKit提供简单的CLI和SDK，三步启动AI任务
- ⚡ **高性能**：相比ZKML，延迟降低百倍以上
- 💰 **经济安全**：通过质押和奖惩机制防止恶意行为
- 🎯 **实用场景**：内容审核、游戏AI裁判、DeFi预言机等

## 📋 项目结构

```
.
├── contracts/              # Solidity智能合约
│   ├── VACPRegistry.sol      # 任务注册合约
│   ├── VACPJudge.sol         # 挑战与裁决合约
│   ├── script/               # 部署脚本
│   └── test/                 # 测试文件
├── agentkit/              # Python SDK和CLI工具
│   ├── client.py             # 区块链交互客户端
│   ├── agent_runner.py       # AI任务执行器
│   ├── challenge_handler.py  # 挑战处理器
│   └── cli.py                # 命令行工具
├── backend/               # Flask后端API
│   ├── app.py                # API服务器
│   └── data/                 # 数据存储
├── demo/                   # 演示脚本和可视化
│   ├── demo.py               # 完整演示场景
│   └── dashboard/            # React可视化仪表盘
└── docs/                   # 文档
```

## 🚀 快速开始

### 前置要求

- **WSL** (Windows Subsystem for Linux) - 用于运行Foundry工具
- **Python 3.8+** - 用于后端和AgentKit
- **Node.js 16+** - 用于前端
- **Foundry** - 用于智能合约开发（在WSL中安装）

### 1. 安装依赖

#### 智能合约开发（在WSL终端）：
```bash
cd contracts
forge install foundry-rs/forge-std
```

#### Python后端和AgentKit：
```bash
pip install -r backend/requirements.txt
pip install -r agentkit/requirements.txt
```

#### 前端仪表盘：
```bash
cd demo/dashboard
npm install
```

### 2. 启动Anvil本地节点（终端1）

在WSL或PowerShell中运行：
```bash
anvil
```

Anvil将在 `http://localhost:8545` 启动，并提供10个测试账户，每个账户有10000 ETH。

### 3. 部署智能合约（终端2，WSL）

**重要**：必须在WSL终端中运行，不能在PowerShell中直接运行。

```bash
cd contracts
forge build
forge script script/Deploy.s.sol \
  --rpc-url http://localhost:8545 \
  --broadcast \
  --private-key 0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80 \
  --sender 0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266
```

**默认合约地址**（Anvil使用固定账户，地址通常固定）：
- **Registry**: `0x5FbDB2315678afecb367f032d93F642f64180aa3`
- **Judge**: `0xe7f1725E7734CE288F8367e1Bb143E90bb3F0512`

这些地址已经在 `backend/app.py` 中配置好了。

**注意**：如果看到 `Error: You seem to be using Foundry's default sender` 警告，可以忽略。合约已经成功部署。

### 4. 启动后端API服务器（终端3）

```bash
cd backend
python app.py
```

后端将在 `http://localhost:5000` 运行。

**数据存储**：
- 任务输入文本：`backend/data/task_inputs.json`
- 用户会话：`backend/data/user_sessions.json`
- 用户账户：`backend/data/user_accounts.json`

### 5. 启动前端仪表盘（终端4）

```bash
cd demo/dashboard
npm start
```

前端将在 `http://localhost:3000` 运行。

### 6. 使用Web应用

1. **打开浏览器**：访问 `http://localhost:3000`

2. **登录**：使用Anvil测试账户的私钥登录
   - 测试账户1: `0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80`
   - 测试账户2: `0x59c6995e998f97a5a0044966f0945389dc9e86dae88c7a8412f4603b6b78690d`
   - 测试账户3: `0x5de4111afa1a4b94908f83103eb1f1706367c2e68ca870fc3fb9a804cdab365a`

3. **功能使用**：
   - **注册节点**：成为陪审团候选人（需要质押0.01 ETH）
   - **注册任务**：创建AI任务（需要质押1 ETH）
   - **提交结果**：执行AI任务并提交结果
   - **创建挑战**：质疑提交的结果（需要质押0.1 ETH）
   - **投票**：作为陪审团对挑战投票
   - **充值ETH**：为账户充值ETH（用于支付Gas费用）

## 📱 完整工作流程示例

1. **用户A登录** → 注册节点 → 注册任务（输入文本："今天天气真好"）
2. **用户B登录** → 选择任务 → 运行AI分析 → 提交结果
3. **用户C登录** → 选择任务 → 运行AI分析 → 创建挑战（如果结果不同）
4. **系统自动选择3个陪审团** → 用户A、B、C投票
5. **调用结算函数** → 根据投票结果分配质押金

## ⚠️ 重要提示

1. **Anvil重启后需要重新部署合约**：Anvil每次重启都会重置状态
2. **使用WSL部署合约**：`forge` 命令只能在WSL中运行
3. **质押金额**：由平台统一设置，用户无法自定义
   - 任务注册：1 ETH
   - 陪审团注册：0.01 ETH
   - 创建挑战：0.1 ETH
4. **挑战期**：结果提交后有7天挑战期，无人挑战可退回质押金
5. **投票和结算分离**：所有陪审团投票后，需要手动调用 `settleChallenge` 函数来结算

## 🔧 开发

### 运行测试

```bash
cd contracts
forge test
```

### 编译合约

```bash
cd contracts
forge build
```

### 重启后端服务器

如果修改了后端代码，需要重启：
```bash
# 停止当前进程（Ctrl+C）
cd backend
python app.py
```

### 检查合约部署状态

如果前端显示合约未部署错误，检查合约是否已部署：
```powershell
# PowerShell中运行
$body = '{"jsonrpc":"2.0","method":"eth_getCode","params":["0x5FbDB2315678afecb367f032d93F642f64180aa3","latest"],"id":1}'
Invoke-RestMethod -Uri "http://localhost:8545" -Method POST -Body $body -ContentType "application/json"
# 如果返回的result不是"0x"，说明合约已部署
```

## 🐛 故障排除

### 后端无法启动
- 检查Python依赖：`pip install -r backend/requirements.txt`
- 检查端口5000是否被占用
- 检查Anvil是否运行在 `http://localhost:8545`

### 前端无法连接后端
- 检查后端是否运行在 `http://localhost:5000`
- 检查浏览器控制台的错误信息
- 检查CORS设置

### 合约未部署错误
- 确保Anvil正在运行
- 在WSL中重新部署合约（见步骤3）
- 检查合约地址是否正确

### 交易失败
- 检查账户余额是否足够（需要ETH支付Gas费用）
- 检查是否已注册为节点（投票需要）
- 检查任务状态是否正确

## 📖 文档

- [VACP流程说明](./VACP流程说明.md) - VACP协议完整流程详解
- [开发需求与拓展](./开发需求与拓展.md) - 项目开发需求和可拓展点

## 📝 许可证

MIT License
