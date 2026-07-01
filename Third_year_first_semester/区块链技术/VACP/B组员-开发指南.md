# B组员（方红叶）开发指南

## 📋 你的职责

作为B组员，你负责：
1. **AI智能体部署**（阶段1 - 高优先级）
2. **多模型投票**（阶段2 - 中优先级）

---

## 🚀 第一步：配置环境并启动查看前端（现在就可以做）

### 1.1 安装Python依赖

```powershell
# 安装后端依赖
cd E:\Homework\Blockchain\VACP-main\backend
pip install -r requirements.txt

# 安装AgentKit依赖
cd ..\agentkit
pip install -r requirements.txt
```

### 1.2 安装Node.js依赖（前端）

```powershell
cd E:\Homework\Blockchain\VACP-main\demo\dashboard
npm install
```

### 1.3 启动整个系统（需要4个终端）

#### 终端1：启动Anvil（本地区块链）
```powershell
# 在PowerShell或WSL中运行
anvil
```

如果没有安装Foundry，请先安装：
```powershell
# 在WSL中安装Foundry
cd E:\Homework\Blockchain\VACP-main
bash install_foundry.bat
```

#### 终端2：部署智能合约（在WSL中）
```bash
cd /mnt/e/Homework/Blockchain/VACP-main/contracts
forge build
forge script script/Deploy.s.sol \
  --rpc-url http://localhost:8545 \
  --broadcast \
  --private-key 0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80 \
  --sender 0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266
```

#### 终端3：启动后端API
```powershell
cd E:\Homework\Blockchain\VACP-main\backend
python app.py
```

后端将在 `http://localhost:5000` 运行

#### 终端4：启动前端
```powershell
cd E:\Homework\Blockchain\VACP-main\demo\dashboard
npm start
```

前端将在 `http://localhost:3000` 运行

### 1.4 查看前端界面

打开浏览器访问 `http://localhost:3000`，你可以：
1. 使用Anvil测试账户登录（私钥：`0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80`）
2. 查看论坛风格的留言列表
3. 发布留言并手动判断违规状态
4. 查看挑战和投票功能

---

## 📚 第二步：学习和分析现有代码（现在就可以做）

### 2.1 核心文件分析

#### AI运行器：`agentkit/agent_runner.py`
**当前实现**：
- 使用随机数模拟AI判断（不是真实的AI模型）
- 硬编码为文本分类任务
- 固定的判断结果格式

**关键方法**：
```python
class AgentRunner:
    def run(self, input_text, task_type='text-classification', node_id=None):
        """运行AI任务 - 使用随机数模拟"""
        # 根据关键词调整违规概率
        # 返回 {'label': 'NEGATIVE/POSITIVE', 'score': 0.7-0.95}
        
    def compute_result_hash(self, result):
        """计算结果哈希（用于链上验证）"""
        
    def verify_result(self, input_text, expected_result):
        """验证结果"""
```

**你需要改进的地方**：
1. ❌ 不再使用随机数，改为真实的AI模型
2. ❌ 支持多种AI模型（不只是文本分类）
3. ❌ 模型注册机制（允许用户注册新模型）
4. ❌ 模型版本管理
5. ❌ 模型验证和哈希

#### 后端API：`backend/app.py`
**相关端点**：
- `/api/tasks/<int:task_id>/submit` - 提交任务结果（调用AgentRunner）
- `/api/challenges/create` - 创建挑战（调用AgentRunner）
- `/api/challenges/<int:challenge_id>/vote` - 投票（调用AgentRunner）

**你需要添加的端点**：
- `/api/models/register` - 注册AI模型
- `/api/models/list` - 列出可用模型
- `/api/models/<model_id>` - 获取模型详情

#### 前端组件：`demo/dashboard/src/components/`
**相关组件**：
- `CreatePost.js` - 发布留言（调用AI判断）
- `ManualJudgment.js` - 手动判断界面
- `PostDetail.js` - 留言详情

**你需要关注的前端功能**：
- 模型选择界面（用户选择使用哪个AI模型）
- 多模型投票显示（显示多个模型的判断结果）

---

## 🎯 第三步：制定你的开发计划

### 阶段1：AI智能体部署（高优先级）⚠️

**前置条件**：等待C组员完成前端设计和API需求文档

**开发任务**：

#### 1.1 模型注册机制
```python
# 新建文件：agentkit/model_registry.py
class ModelRegistry:
    """AI模型注册和管理系统"""
    
    def register_model(self, model_name, model_hash, task_type, metadata):
        """注册新模型到链上（或本地数据库）"""
        # 验证模型哈希
        # 存储模型元数据
        # 返回模型ID
        
    def get_model(self, model_id):
        """获取模型信息"""
        
    def list_models(self, task_type=None):
        """列出所有可用模型"""
```

#### 1.2 任务类型适配器
```python
# 新建文件：agentkit/task_adapter.py
class TaskAdapter:
    """支持多种任务类型"""
    
    def run_text_classification(self, input_text, model):
        """文本分类任务"""
        
    def run_image_classification(self, image_data, model):
        """图像分类任务（未来扩展）"""
        
    def run_speech_recognition(self, audio_data, model):
        """语音识别任务（未来扩展）"""
```

#### 1.3 真实AI模型集成
**推荐方案**：使用HuggingFace预训练模型

```python
# 更新 agentkit/agent_runner.py
from transformers import pipeline

class AgentRunner:
    def __init__(self, model_name='distilbert-base-uncased-finetuned-sst-2-english'):
        """使用真实的AI模型"""
        self.model_name = model_name
        self.classifier = pipeline('text-classification', model=model_name)
    
    def run(self, input_text, task_type='text-classification', node_id=None):
        """使用真实模型进行判断"""
        result = self.classifier(input_text)
        # 转换为统一格式
        return {
            'label': result[0]['label'],
            'score': result[0]['score'],
            'input': input_text
        }
```

#### 1.4 模型可复现性验证
```python
# 新建文件：agentkit/model_verifier.py
class ModelVerifier:
    """确保模型可复现性"""
    
    def compute_model_hash(self, model_path):
        """计算模型文件哈希"""
        
    def verify_model(self, model_id, model_path):
        """验证模型是否与注册信息一致"""
```

---

### 阶段2：多模型投票（中优先级）⚠️

**前置条件**：完成阶段1

**开发任务**：

#### 2.1 多模型运行器
```python
# 新建文件：agentkit/multi_model_voting.py
class MultiModelVoting:
    """多模型投票系统"""
    
    def verify_with_multiple_models(self, input_text, model_ids):
        """使用多个模型验证"""
        results = []
        for model_id in model_ids:
            model = self.get_model(model_id)
            result = model.run(input_text)
            results.append(result)
        return self.aggregate_results(results)
    
    def aggregate_results(self, results):
        """聚合多个模型的结果"""
        # 加权投票
        # 一致性检查
        # 返回最终结果
```

#### 2.2 模型投票权重
```python
class ModelWeightManager:
    """管理不同模型的投票权重"""
    
    def set_model_weight(self, model_id, weight):
        """设置模型权重"""
        
    def get_model_weight(self, model_id):
        """获取模型权重"""
```

#### 2.3 模型一致性检查
```python
class ConsistencyChecker:
    """检查多个模型输出的一致性"""
    
    def check_consistency(self, results):
        """检查结果一致性"""
        # 计算一致性分数
        # 如果不一致，标记为需要人工审核
```

---

## 📝 技术建议

### AI模型选择

#### 推荐模型（文本分类任务）：
1. **DistilBERT**（轻量级，速度快）
   - `distilbert-base-uncased-finetuned-sst-2-english`
   - 适合情感分析和违规检测

2. **RoBERTa**（准确度高）
   - `roberta-base`
   - 更强的语言理解能力

3. **TinyBERT**（极轻量）
   - `huawei-noah/TinyBERT_General_4L_312D`
   - 适合快速验证

### 违规类型分类模型
你可能需要训练或微调一个多分类模型，支持：
- 广告
- 垃圾信息
- 仇恨言论
- 暴力内容
- 成人内容
- 其他违规

---

## 🔍 当前可以做的准备工作

### 1. 研究现有代码
- [ ] 阅读 `agentkit/agent_runner.py` 理解当前实现
- [ ] 阅读 `backend/app.py` 理解API调用方式
- [ ] 阅读 `demo/dashboard/src/components/CreatePost.js` 理解前端交互

### 2. 研究AI模型
- [ ] 了解HuggingFace Transformers库
- [ ] 测试几个预训练模型（文本分类）
- [ ] 研究如何计算模型哈希

### 3. 设计架构
- [ ] 设计模型注册系统的数据结构
- [ ] 设计多模型投票的算法
- [ ] 设计模型版本管理机制

### 4. 准备开发环境
- [ ] 安装Transformers库：`pip install transformers torch`
- [ ] 测试加载预训练模型
- [ ] 准备测试数据集

---

## 📞 与其他组员的协作

### 与C组员（王天一）协作
- **等待**：前端设计和API需求文档
- **提供**：模型注册和多模型投票的API需求
- **讨论**：模型选择界面的设计

### 与A组员（郝哲逸）协作
- **依赖**：结算系统（用于模型投票结果的奖励分配）
- **讨论**：模型声誉系统（高准确率的模型获得更高权重）

### 与D组员（戴昊晟）协作
- **提供**：模型复杂度信息（用于动态质押）
- **讨论**：模型性能和优先级

---

## 📚 学习资源

### HuggingFace Transformers
- 官方文档：https://huggingface.co/docs/transformers
- Text Classification教程：https://huggingface.co/docs/transformers/tasks/sequence_classification

### 区块链集成
- Web3.py文档：https://web3py.readthedocs.io/
- Solidity文档：https://docs.soliditylang.org/

---

## ⚠️ 重要提示

1. **不要急于开发**：等待C组员完成前端设计和API需求文档
2. **先理解后编码**：充分理解现有系统的架构和设计理念
3. **小步迭代**：先实现基础功能，再逐步扩展
4. **保持沟通**：与其他组员保持紧密沟通，确保接口一致

---

## 🎯 你的下一步行动

### 今天（立即开始）：
1. ✅ 配置环境并启动系统
2. ✅ 查看前端界面，了解用户体验
3. ✅ 阅读现有AI运行器代码
4. ✅ 测试几个HuggingFace预训练模型

### 本周：
1. 等待C组员完成前端设计
2. 研究AI模型集成方案
3. 设计模型注册系统架构
4. 准备开发环境和测试数据

### 下周（C组员完成后）：
1. 根据API需求文档开发模型注册系统
2. 集成真实AI模型
3. 实现模型验证机制
4. 编写单元测试

---

## 📧 联系方式

如有疑问，请联系：
- C组员（王天一）：前端设计和API需求
- A组员（郝哲逸）：结算和声誉系统
- D组员（戴昊晟）：动态质押和优先级

祝开发顺利！🚀

