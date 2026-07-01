// Blockchain connection utilities
import { ethers } from 'ethers';

// Contract addresses (update these after deployment)
// ⚠️ 重要: 地址必须是42个字符（包括0x），不是交易哈希！
// 从 demo/demo.py 复制正确的地址
const REGISTRY_ADDRESS = (process.env.REACT_APP_REGISTRY_ADDRESS || '0x5FbDB2315678afecb367f032d93F642f64180aa3').trim();
const JUDGE_ADDRESS = (process.env.REACT_APP_JUDGE_ADDRESS || '0xe7f1725E7734CE288F8367e1Bb143E90bb3F0512').trim();
const RPC_URL = (process.env.REACT_APP_RPC_URL || 'http://localhost:8545').trim();

// Simplified ABI (only what we need)
const REGISTRY_ABI = [
  "function registerTask(bytes32) payable returns (uint256)",
  "function submitResult(uint256, bytes32) external",
  "function getTask(uint256) view returns (bytes32 taskHash, address submitter, uint256 stakeAmount, uint8 status, uint256 createdAt, bytes32 resultHash, address resultSubmitter, uint256 resultSubmittedAt)",
  "function refundStakeIfNoChallenge(uint256) external",
  "event TaskRegistered(uint256 indexed taskId, bytes32 indexed taskHash, address indexed submitter, uint256 stakeAmount)",
  "event ResultSubmitted(uint256 indexed taskId, bytes32 indexed resultHash, address indexed submitter)",
  "event TaskStatusUpdated(uint256 indexed taskId, uint8 newStatus)",
  "event TaskStakeTransferred(uint256 indexed taskId, address to, uint256 amount)",
  "event DebugTaskInfo(uint256 indexed taskId, uint256 stakeAmount, uint8 status)"
];

const JUDGE_ABI = [
  "function challengeCount() view returns (uint256)",
  "function getChallenge(uint256) view returns (uint256 taskId, address challenger, address resultSubmitter, uint8 status, uint256 votesForChallenger, uint256 votesForSubmitter)",
  "function getChallengeDetailed(uint256) view returns (uint256 taskId, address challenger, address resultSubmitter, uint8 status, uint256 votesForChallenger, uint256 votesForSubmitter, uint256 challengerStake)",
  "function getChallengeJurors(uint256) view returns (address[])",
  "function challengeResult(uint256, bytes32) payable returns (uint256)",
  "function submitJurorVote(uint256, bytes32) external",
  "function settleChallenge(uint256) external",
  "event ChallengeCreated(uint256 indexed challengeId, uint256 indexed taskId, address indexed challenger, address resultSubmitter)",
  "event JurorsSelected(uint256 indexed challengeId, address[] jurors)",
  "event JurorVoted(uint256 indexed challengeId, address indexed juror, bytes32 voteHash)",
  "event AllJurorsVoted(uint256 indexed challengeId)",
  "event ChallengeSettled(uint256 indexed challengeId, bool challengerWon, uint256 penaltyAmount, uint256 rewardAmount)",
  "event DebugTaskInfo(uint256 indexed taskId, uint256 stakeAmount, uint8 status)",
  "event FundsTransferred(address to, uint256 amount, string reason)"
];

let provider = null;
let registryContract = null;
let judgeContract = null;

export function initBlockchain() {
  try {
    // Trim and validate addresses
    const registryAddr = REGISTRY_ADDRESS.trim();
    const judgeAddr = JUDGE_ADDRESS.trim();
    
    if (!ethers.isAddress(registryAddr)) {
      console.error(`❌ 无效的REGISTRY地址: "${registryAddr}"`);
      console.error(`   长度: ${registryAddr.length} 字符（应该是42字符）`);
      console.error('   地址格式: 0x + 40个十六进制字符');
      console.error('   示例: 0x5b73C5498c1E3b4dbA84de0F1833c4a029d90519');
      return false;
    }
    
    if (!ethers.isAddress(judgeAddr)) {
      console.error(`❌ 无效的JUDGE地址: "${judgeAddr}"`);
      console.error(`   长度: ${judgeAddr.length} 字符（应该是42字符）`);
      console.error('   地址格式: 0x + 40个十六进制字符');
      console.error('   示例: 0x7FA9385bE102ac3EAc297483Dd6233D62b3e1496');
      return false;
    }
    
    console.log(`🔗 连接RPC: ${RPC_URL}`);
    console.log(`📋 Registry地址: ${registryAddr}`);
    console.log(`⚖️  Judge地址: ${judgeAddr}`);
    
    // Use ethers v6 API
    const { JsonRpcProvider, Contract } = ethers;
    provider = new JsonRpcProvider(RPC_URL.trim());
    registryContract = new Contract(registryAddr, REGISTRY_ABI, provider);
    judgeContract = new Contract(judgeAddr, JUDGE_ABI, provider);
    
    return true;
  } catch (error) {
    console.error('❌ 初始化区块链失败:', error);
    return false;
  }
}

export async function testConnection() {
  try {
    if (!provider) return { success: false, error: 'Provider未初始化' };
    
    const blockNumber = await provider.getBlockNumber();
    console.log(`✅ RPC连接成功，当前区块: ${blockNumber}`);
    
    // Test registry contract
    if (registryContract) {
      try {
        const taskCount = await registryContract.taskCount();
        console.log(`✅ Registry合约连接成功，任务数: ${taskCount}`);
      } catch (e) {
        console.error(`❌ Registry合约调用失败:`, e.message);
        return { success: false, error: `Registry合约错误: ${e.message}` };
      }
    }
    
    // Test judge contract
    if (judgeContract) {
      try {
        const challengeCount = await judgeContract.challengeCount();
        console.log(`✅ Judge合约连接成功，挑战数: ${challengeCount}`);
      } catch (e) {
        console.error(`❌ Judge合约调用失败:`, e.message);
        return { success: false, error: `Judge合约错误: ${e.message}` };
      }
    }
    
    return { success: true };
  } catch (error) {
    console.error('❌ 连接测试失败:', error);
    return { success: false, error: error.message };
  }
}

export async function fetchTasks() {
  if (!registryContract) {
    console.warn('⚠️ Registry合约未初始化');
    return [];
  }
  
  try {
    const taskCount = await registryContract.taskCount();
    console.log(`📋 获取任务数量: ${taskCount}`);
    
    if (taskCount === 0n || taskCount === 0) {
      return [];
    }
    
    const tasks = [];
    
    for (let i = 0; i < Number(taskCount); i++) {
      try {
        const task = await registryContract.getTask(i);
        const statusMap = ['Registered', 'Executed', 'Challenged', 'Settled'];
        
        tasks.push({
          id: i,
          hash: task.taskHash,
          submitter: task.submitter,
          stake: ethers.formatEther(task.stakeAmount) + ' ETH',
          status: statusMap[Number(task.status)] || 'Unknown',
          resultHash: task.resultHash !== '0x0000000000000000000000000000000000000000000000000000000000000000' ? task.resultHash : null,
          createdAt: new Date(Number(task.createdAt) * 1000).toLocaleString()
        });
      } catch (e) {
        console.warn(`⚠️ 跳过无效任务 #${i}:`, e.message);
        continue;
      }
    }
    
    return tasks.reverse(); // Latest first
  } catch (error) {
    console.error('❌ 获取任务失败:', error);
    return [];
  }
}

export async function fetchChallenges() {
  if (!judgeContract) {
    console.warn('⚠️ Judge合约未初始化');
    return [];
  }
  
  try {
    // Test contract connection first
    try {
      const testCall = await judgeContract.challengeCount();
      console.log(`🔍 Judge合约连接测试成功`);
    } catch (e) {
      console.error('❌ Judge合约调用失败:', e);
      return [];
    }
    
    const challengeCount = await judgeContract.challengeCount();
    const countNum = typeof challengeCount === 'bigint' ? Number(challengeCount) : Number(challengeCount);
    console.log(`⚔️ 获取挑战数量: ${challengeCount} (${countNum})`);
    
    if (countNum === 0) {
      console.log('ℹ️ 当前没有挑战，等待挑战创建...');
      return [];
    }
    
    const challenges = [];
    
    for (let i = 0; i < countNum; i++) {
      try {
        console.log(`📋 获取挑战 #${i}...`);
        const challenge = await judgeContract.getChallenge(i);
        console.log(`✅ 挑战 #${i} 数据:`, challenge);
        
        const statusMap = ['Pending', 'Voting', 'Settled'];
        const statusNum = typeof challenge.status === 'bigint' ? Number(challenge.status) : Number(challenge.status);
        
        challenges.push({
          id: i,
          taskId: typeof challenge.taskId === 'bigint' ? Number(challenge.taskId) : Number(challenge.taskId),
          challenger: challenge.challenger,
          resultSubmitter: challenge.resultSubmitter,
          status: statusMap[statusNum] || 'Unknown',
          votes: {
            forChallenger: typeof challenge.votesForChallenger === 'bigint' ? Number(challenge.votesForChallenger) : Number(challenge.votesForChallenger),
            forSubmitter: typeof challenge.votesForSubmitter === 'bigint' ? Number(challenge.votesForSubmitter) : Number(challenge.votesForSubmitter)
          }
        });
        console.log(`✅ 挑战 #${i} 已解析`);
      } catch (e) {
        console.error(`❌ 获取挑战 #${i} 失败:`, e);
        console.error('错误详情:', e.message, e.stack);
        continue;
      }
    }
    
    console.log(`📊 成功获取 ${challenges.length} 个挑战`);
    return challenges.reverse();
  } catch (error) {
    console.error('❌ 获取挑战失败:', error);
    console.error('错误堆栈:', error.stack);
    return [];
  }
}

export function subscribeToEvents(onTaskRegistered, onResultSubmitted, onChallengeCreated) {
  if (!registryContract || !judgeContract) return null;
  
  const filters = {
    taskRegistered: registryContract.filters.TaskRegistered(),
    resultSubmitted: registryContract.filters.ResultSubmitted(),
    challengeCreated: judgeContract.filters.ChallengeCreated()
  };
  
  registryContract.on(filters.taskRegistered, (taskId, taskHash, submitter, stakeAmount, event) => {
    // Handle BigInt or number conversion
    const taskIdNum = typeof taskId === 'bigint' ? Number(taskId) : (taskId ? Number(taskId) : 0);
    console.log('📝 TaskRegistered事件:', { taskId, taskIdNum, taskHash, submitter });
    onTaskRegistered({
      id: taskIdNum,
      hash: taskHash,
      submitter,
      stake: ethers.formatEther(stakeAmount) + ' ETH',
      status: 'Registered',
      timestamp: new Date().toLocaleTimeString()
    });
  });
  
  registryContract.on(filters.resultSubmitted, (taskId, resultHash, submitter, event) => {
    // Handle BigInt or number conversion
    const taskIdNum = typeof taskId === 'bigint' ? Number(taskId) : (taskId ? Number(taskId) : 0);
    console.log('📤 ResultSubmitted事件:', { taskId, taskIdNum, resultHash, submitter });
    onResultSubmitted({
      taskId: taskIdNum,
      resultHash,
      submitter,
      timestamp: new Date().toLocaleTimeString()
    });
  });
  
  judgeContract.on(filters.challengeCreated, (challengeId, taskId, challenger, resultSubmitter, event) => {
    // Handle BigInt or number conversion
    const challengeIdNum = typeof challengeId === 'bigint' ? Number(challengeId) : (challengeId ? Number(challengeId) : 0);
    const taskIdNum = typeof taskId === 'bigint' ? Number(taskId) : (taskId ? Number(taskId) : 0);
    console.log('⚔️ ChallengeCreated事件:', { challengeId, challengeIdNum, taskId, taskIdNum, challenger });
    onChallengeCreated({
      challengeId: challengeIdNum,
      taskId: taskIdNum,
      challenger,
      resultSubmitter,
      status: 'Voting',
      timestamp: new Date().toLocaleTimeString()
    });
  });
  
  return () => {
    registryContract.removeAllListeners();
    judgeContract.removeAllListeners();
  };
}

export function isConnected() {
  return provider !== null && registryContract !== null && judgeContract !== null;
}

