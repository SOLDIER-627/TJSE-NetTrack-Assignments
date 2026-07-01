# A组员API文档：资金结算与声誉系统

## 概述

作为A组员，你的主要职责是实现挑战结算和声誉系统。本文档详细描述了你所需要了解的API接口。

## API接口列表

### 1. 挑战结算接口

#### 1.1 结算挑战 `/api/challenges/{challenge_id}/settle` [POST]

##### 功能描述
结算已完成投票的挑战，根据投票结果分配奖励和惩罚。

##### 请求参数
- Path参数：
  - `challenge_id` (integer): 挑战ID
  
- Headers：
  - `Content-Type: application/json`
  - 需要用户认证（Session）

##### 请求示例
```bash
curl -X POST http://localhost:5000/api/challenges/1/settle \
  -H "Content-Type: application/json" \
  --cookie "vacp_session=xxx"
```

##### 响应格式
成功响应：
```json
{
  "success": true,
  "message": "挑战 #1 结算成功！",
  "tx_hash": "0x..."
}
```

失败响应：
```json
{
  "success": false,
  "error": "错误信息"
}
```

### 2. 声誉系统接口

#### 2.1 获取节点声誉 `/api/reputation/{address}` [GET]

##### 功能描述
获取指定节点的声誉信息。

##### 请求参数
- Path参数：
  - `address` (string): 节点地址

##### 响应格式
```json
{
  "success": true,
  "address": "0x...",
  "reputation": {
    "score": 500,
    "totalVotes": 10,
    "correctVotes": 8,
    "maliciousActions": 0
  }
}
```

#### 2.2 更新节点声誉 `/api/reputation/{address}/update` [POST]

##### 功能描述
根据挑战结算结果更新节点声誉。

##### 请求参数
- Path参数：
  - `address` (string): 节点地址
  
- Body参数：
  ```json
  {
    "challenge_id": 1,
    "vote_correct": true,
    "is_malicious": false
  }
  ```

##### 响应格式
```json
{
  "success": true,
  "message": "声誉更新成功",
  "new_score": 510
}
```

### 3. 陪审员投票追踪接口

#### 3.1 记录陪审员投票 `/api/jurors/votes` [POST]

##### 功能描述
记录陪审员对特定挑战的投票信息，用于后续声誉计算。

##### 请求参数
- Headers：
  - `Content-Type: application/json`
  
- Body参数：
  ```json
  {
    "challenge_id": 1,
    "juror_address": "0x...",
    "vote_hash": "0x..."
  }
  ```

##### 响应格式
```json
{
  "success": true,
  "message": "投票记录成功"
}
```

#### 3.2 获取陪审员投票记录 `/api/jurors/votes/{challenge_id}/{juror_address}` [GET]

##### 功能描述
获取特定陪审员在某个挑战中的投票记录。

##### 请求参数
- Path参数：
  - `challenge_id` (integer): 挑战ID
  - `juror_address` (string): 陪审员地址

##### 响应格式
```json
{
  "success": true,
  "vote": {
    "challenge_id": 1,
    "juror_address": "0x...",
    "vote_hash": "0x...",
    "timestamp": 1234567890
  }
}
```

### 4. 数据存储

#### 4.1 声誉数据存储
- 文件路径：`backend/data/reputations.json`
- 数据结构：
  ```json
  {
    "0xAddress1": {
      "score": 500,
      "totalVotes": 10,
      "correctVotes": 8,
      "maliciousActions": 0,
      "history": [
        {
          "challenge_id": 1,
          "vote_correct": true,
          "timestamp": 1234567890
        }
      ]
    }
  }
  ```

#### 4.2 结算记录存储
- 文件路径：`backend/data/settlements.json`
- 数据结构：
  ```json
  {
    "1": {
      "challenge_id": 1,
      "settled_at": 1234567890,
      "challenger_won": true,
      "transactions": [
        {
          "to": "0xAddress1",
          "amount": "0.8",
          "type": "challenger_reward"
        }
      ]
    }
  }
  ```

#### 4.3 陪审员投票记录存储
- 文件路径：`backend/data/juror_votes.json`
- 数据结构：
  ```json
  {
    "1": {
      "0xJurorAddress": {
        "vote_hash": "0x...",
        "timestamp": 1234567890
      }
    }
  }
  ```

## 智能合约交互

### 1. 结算相关方法

#### 1.1 settleChallenge(uint256 challengeId)
- 合约地址：[VACPJudge](file:///G:/Third_year_first_semester/Blockchain/VACP/contracts/VACPJudge.sol#L16-L410)
- 功能：结算挑战并分配奖励
- 参数：挑战ID
- 返回：无

### 2. 查询相关方法

#### 2.1 getChallenge(uint256 challengeId)
- 功能：获取挑战详细信息
- 返回：
  - taskId: 任务ID
  - challenger: 挑战者地址
  - resultSubmitter: 结果提交者地址
  - status: 挑战状态
  - votesForChallenger: 支持挑战者的票数
  - votesForSubmitter: 支持提交者的票数

#### 2.2 getChallengeJurors(uint256 challengeId)
- 功能：获取挑战的陪审团列表
- 返回：地址数组

#### 2.3 getChallengeDetailed(uint256 challengeId)
- 功能：获取挑战详细信息（包含质押金额）
- 返回：
  - taskId: 任务ID
  - challenger: 挑战者地址
  - resultSubmitter: 结果提交者地址
  - status: 挑战状态
  - votesForChallenger: 支持挑战者的票数
  - votesForSubmitter: 支持提交者的票数
  - challengerStake: 挑战者质押金额
  - taskStakeAmount: 任务质押金额

## 前端组件对接

### 1. 挑战详情组件
- 文件：[ChallengeDetail.js](file:///G:/Third_year_first_semester/Blockchain/VACP/demo/dashboard/src/components/ChallengeDetail.js)
- 功能：显示挑战详情并提供结算按钮
- 接口调用：`api.settleChallenge(challengeId)`

### 2. 个人中心组件
- 文件：[UserCenter.js](file:///G:/Third_year_first_semester/Blockchain/VACP/demo/dashboard/src/components/UserCenter.js)
- 功能：显示用户声誉信息