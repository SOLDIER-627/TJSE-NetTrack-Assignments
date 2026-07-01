# 结算模块 (Settlement Module)

## 概述

结算模块负责处理挑战结算和声誉系统相关的业务逻辑。主要包括：

1. 挑战结算功能
2. 节点声誉管理
3. 陪审员投票记录

## 目录结构

```
settlement/
├── __init__.py           # 包标识文件
├── settlement_manager.py  # 核心结算管理器
└── README.md            # 本说明文件
```

## 核心组件

### SettlementManager

[SettlementManager](file://G:\Third_year_first_semester\Blockchain\VACP\backend\settlement\settlement_manager.py#L12-L337) 是结算模块的核心类，提供了以下功能：

1. **挑战结算** - 处理挑战的结算逻辑并与智能合约交互
2. **声誉管理** - 管理节点的声誉分数和历史记录
3. **陪审员投票记录** - 记录陪审员的投票信息，用于准确更新声誉
4. **数据持久化** - 将声誉、结算和投票数据保存到本地文件

## API 接口

通过以下 API 接口与结算模块交互：

### 挑战结算
- **URL**: `/api/challenges/<challenge_id>/settle`
- **Method**: POST
- **Description**: 结算已完成投票的挑战

### 获取声誉
- **URL**: `/api/reputation/<address>`
- **Method**: GET
- **Description**: 获取指定节点的声誉信息

### 更新声誉
- **URL**: `/api/reputation/<address>/update`
- **Method**: POST
- **Description**: 根据挑战结果更新节点声誉

## 数据存储

模块使用 JSON 文件存储数据：

1. **声誉数据**: `backend/data/reputations.json`
2. **结算记录**: `backend/data/settlements.json`
3. **陪审员投票记录**: `backend/data/juror_votes.json`

## 设计原理

### 声誉系统准确性

由于智能合约中的陪审员投票信息存储在嵌套映射中且没有提供公共查询函数，我们通过以下方式保证声誉系统的准确性：

1. 在陪审员投票时记录其投票信息到本地文件
2. 在挑战结算时使用这些记录来准确判断每个陪审员的投票是否正确
3. 根据准确的投票结果更新每个参与者的声誉

### 数据一致性

所有数据都通过原子操作进行保存，确保即使在程序意外终止的情况下也能保持数据一致性。

## 依赖关系

- Web3.py: 与区块链智能合约交互
- VACPClient: VACP 区块链客户端