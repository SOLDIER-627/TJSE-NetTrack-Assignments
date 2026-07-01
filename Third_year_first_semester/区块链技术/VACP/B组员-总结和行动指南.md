# B组员（方红叶）- 项目总结和行动指南

## 🎯 项目概述

**VACP (Verifiable AI Compute Protocol)** 是一个基于区块链的AI内容审核验证平台。

### 核心流程
```
用户发布论坛留言 
    ↓
AI自动检测是否违规 
    ↓
其他用户可以质疑AI判断 
    ↓
陪审团投票验证 
    ↓
根据投票结果分配质押金
```

---

## 📋 你的职责（B组员）

### 阶段1：AI智能体部署（高优先级）⚠️
**目标**：改进现有的AI运行器，支持真实的AI模型和模型注册机制

**当前问题**：
- ❌ 使用随机数模拟（不是真实AI）
- ❌ 硬编码为文本分类任务
- ❌ 无法注册新模型
- ❌ 不支持多模型

**你需要实现**：
1. 模型注册机制
2. 模型版本管理
3. 任务类型扩展（支持多种AI任务）
4. 模型验证（确保可复现性）
5. 模型选择机制

### 阶段2：多模型投票（中优先级）⚠️
**目标**：支持多个AI模型同时验证，提高判断准确性

**你需要实现**：
1. 多模型运行器
2. 模型投票权重管理
3. 模型一致性检查
4. 投票结果聚合算法

---

## 🚀 现在可以做的事情

### 第一步：配置环境 ✅

#### 1. 安装Python依赖
```powershell
# 进入项目目录
cd E:\Homework\Blockchain\VACP-main

# 安装后端依赖
cd backend
pip install -r requirements.txt

# 安装AgentKit依赖
cd ..\agentkit
pip install -r requirements.txt

# 安装AI模型库（必须！）
pip install transformers torch
```

#### 2. 安装Node.js依赖（前端）
```powershell
cd E:\Homework\Blockchain\VACP-main\demo\dashboard
npm install
```

#### 3. 安装Foundry（区块链工具）
如果还没安装，运行：
```powershell
cd E:\Homework\Blockchain\VACP-main
bash install_foundry.bat
```

---

### 第二步：启动系统查看前端 ✅

**方式1：使用启动脚本**
```powershell
cd E:\Homework\Blockchain\VACP-main
启动系统.bat
```

**方式2：手动启动（需要4个终端）**

#### 终端1：启动Anvil
```powershell
anvil
```

#### 终端2：部署合约（在WSL中）
```bash
cd /mnt/e/Homework/Blockchain/VACP-main/contracts
forge build
forge script script/Deploy.s.sol --rpc-url http://localhost:8545 --broadcast --private-key 0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80 --sender 0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266
```

#### 终端3：启动后端
```powershell
cd E:\Homework\Blockchain\VACP-main\backend
python app.py
```

#### 终端4：启动前端
```powershell
cd E:\Homework\Blockchain\VACP-main\demo\dashboard
npm start
```

**访问**：http://localhost:3000

**测试账户私钥**：`0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80`

---

### 第三步：研究AI模型 ✅

运行AI模型研究工具：
```powershell
cd E:\Homework\Blockchain\VACP-main
python AI模型研究工具.py
```

这个工具帮助你：
1. ✅ 测试不同的HuggingFace模型
2. ✅ 了解模型性能和速度
3. ✅ 设计模型注册系统架构
4. ✅ 设计多模型投票机制

---

### 第四步：阅读现有代码 ✅

#### 关键文件：

**1. AI运行器：`agentkit/agent_runner.py`**
- 当前实现：使用随机数模拟AI判断
- 你需要改进：集成真实的HuggingFace模型

**2. 后端API：`backend/app.py`**
- 相关API：
  - `/api/tasks/<int:task_id>/submit` - 提交任务结果
  - `/api/challenges/create` - 创建挑战
  - `/api/challenges/<int:challenge_id>/vote` - 投票
- 你需要添加：
  - `/api/models/register` - 注册模型
  - `/api/models/list` - 列出模型
  - `/api/models/<model_id>` - 获取模型详情

**3. 前端组件：`demo/dashboard/src/components/CreatePost.js`**
- 当前实现：用户手动选择违规状态
- 你需要关注：模型选择界面的设计

**4. 挑战处理器：`agentkit/challenge_handler.py`**
- 处理挑战和投票逻辑
- 你需要集成：多模型投票机制

---

## 📚 学习资源

### HuggingFace Transformers
- 官方文档：https://huggingface.co/docs/transformers
- Text Classification：https://huggingface.co/docs/transformers/tasks/sequence_classification
- 模型库：https://huggingface.co/models

### 推荐模型（文本分类）
1. **DistilBERT**（轻量级）
   - `distilbert-base-uncased-finetuned-sst-2-english`
   - 速度快，适合实时检测

2. **RoBERTa**（准确度高）
   - `cardiffnlp/twitter-roberta-base-sentiment`
   - 更强的语言理解

3. **BERT Multilingual**（多语言）
   - `nlptown/bert-base-multilingual-uncased-sentiment`
   - 支持中文和多语言

---

## ⏰ 时间计划

### 今天（现在开始）✅
1. [x] 配置环境
2. [ ] 启动系统查看前端
3. [ ] 运行AI模型研究工具
4. [ ] 阅读现有代码
5. [ ] 测试HuggingFace模型

### 本周（等待C组员）⏳
1. [ ] 等待C组员完成前端设计和API需求文档
2. [ ] 研究3-5个不同的AI模型
3. [ ] 设计模型注册系统架构
4. [ ] 准备开发环境和测试数据
5. [ ] 编写模型注册系统的设计文档

### 下周（开始开发）🚀
**前提**：C组员完成前端设计和API需求文档

1. [ ] 创建 `agentkit/model_registry.py`（模型注册）
2. [ ] 创建 `agentkit/task_adapter.py`（任务类型适配）
3. [ ] 更新 `agentkit/agent_runner.py`（集成真实AI模型）
4. [ ] 创建 `agentkit/model_verifier.py`（模型验证）
5. [ ] 在 `backend/app.py` 中添加模型管理API
6. [ ] 编写单元测试

### 两周后（开发多模型投票）🚀
**前提**：完成阶段1

1. [ ] 创建 `agentkit/multi_model_voting.py`
2. [ ] 实现模型投票权重管理
3. [ ] 实现模型一致性检查
4. [ ] 实现投票结果聚合算法
5. [ ] 集成到后端API
6. [ ] 编写单元测试

---

## 🤝 与其他组员协作

### C组员（王天一）- 前端开发
**你需要从他那里获取**：
- ✅ 前端设计和API需求文档
- ✅ 模型选择界面的设计方案

**你需要提供给他**：
- ⏳ 模型注册API的接口定义
- ⏳ 多模型投票的数据格式

### A组员（郝哲逸）- 结算和声誉
**你需要讨论**：
- 模型声誉系统（高准确率的模型获得更高权重）
- 模型奖励分配机制

### D组员（戴昊晟）- 动态质押
**你需要提供**：
- 模型复杂度信息（用于动态质押计算）
- 模型性能指标

---

## 📝 开发建议

### 技术选择
1. **AI框架**：HuggingFace Transformers（已选定）
2. **模型存储**：本地文件系统 + JSON数据库（短期）
3. **未来扩展**：IPFS去中心化存储（长期）

### 开发原则
1. ✅ **先理解后编码**：充分理解现有系统
2. ✅ **小步迭代**：先实现基础功能，再扩展
3. ✅ **保持兼容**：不破坏现有功能
4. ✅ **编写测试**：确保代码质量

### 代码风格
- 遵循Python PEP 8规范
- 添加详细的注释和文档字符串
- 使用类型提示（Type Hints）

---

## ❓ 常见问题

### Q1：为什么要等C组员完成？
**A**：C组员负责前端设计和API需求文档。你需要根据API需求文档开发后端功能，确保前后端接口一致。

### Q2：现在可以做什么？
**A**：
1. 配置环境并启动系统
2. 研究和测试AI模型
3. 阅读现有代码
4. 设计模型注册系统架构
5. 准备开发环境

### Q3：如何测试AI模型？
**A**：运行 `python AI模型研究工具.py`，选择选项2进行模型测试。

### Q4：需要学习区块链知识吗？
**A**：不需要深入学习。现有代码已经封装好了区块链交互，你只需要：
- 理解如何调用 `VACPClient` 类
- 理解结果哈希的计算方式

### Q5：如果遇到问题怎么办？
**A**：
1. 查看 `B组员-开发指南.md`
2. 查看项目README.md
3. 联系其他组员
4. 查看HuggingFace文档

---

## 📞 联系方式

- **C组员（王天一）**：前端设计和API需求
- **A组员（郝哲逸）**：结算和声誉系统
- **D组员（戴昊晟）**：动态质押和优先级

---

## ✅ 今天的行动清单

请按顺序完成以下任务：

- [ ] 1. 安装Python依赖（flask, web3, transformers, torch）
- [ ] 2. 安装Node.js依赖（npm install）
- [ ] 3. 运行 `启动系统.bat` 启动整个系统
- [ ] 4. 访问 http://localhost:3000 查看前端
- [ ] 5. 使用测试账户登录并体验功能
- [ ] 6. 运行 `python AI模型研究工具.py` 测试AI模型
- [ ] 7. 阅读 `agentkit/agent_runner.py` 了解当前实现
- [ ] 8. 阅读 `backend/app.py` 了解API设计
- [ ] 9. 阅读 `B组员-开发指南.md` 了解详细任务
- [ ] 10. 等待C组员完成前端设计（本周）

---

## 🎉 祝你开发顺利！

如有任何问题，请参考：
1. `B组员-开发指南.md` - 详细的开发指南
2. `AI模型研究工具.py` - AI模型研究和测试工具
3. `README.md` - 项目整体说明
4. `开发需求与拓展.md` - 开发任务详情

**记住**：不要急于开发，先理解系统，等待C组员完成前端设计和API需求文档！🚀

