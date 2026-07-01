# VACP Dashboard

React可视化仪表盘，展示VACP协议的实时状态。

## 🚀 快速启动

### 1. 安装依赖（首次运行）

```bash
npm install
```

### 2. 更新合约地址

编辑 `src/blockchain.js` 第5-6行，更新为你的实际地址：

```javascript
const REGISTRY_ADDRESS = '0x5FbDB2315678afecb367f032d93F642f64180aa3';
const JUDGE_ADDRESS = '0xe7f1725E7734CE288F8367e1Bb143E90bb3F0512';
```

### 3. 启动开发服务器

```bash
npm start
```

访问 `http://localhost:3000` 查看仪表盘。

## ✨ 功能

- 🌐 网络拓扑动画（D3.js）
- 💰 资金流动粒子效果
- 📋 任务列表
- ⚖️ 挑战监控
- 📊 实时事件日志
- 👤 用户操作界面（注册、任务、挑战、投票）

## ⚠️ 注意事项

- 确保后端API运行在 `http://localhost:5000`
- 确保Anvil运行在 `http://localhost:8545`
- 首次运行需要安装依赖：`npm install`
- 如果遇到`react-scripts`错误，删除`node_modules`和`package-lock.json`后重新安装

## 📖 更多信息

详细使用指南请参考项目根目录的 [README.md](../../README.md)

