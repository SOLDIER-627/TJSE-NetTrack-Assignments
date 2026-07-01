/**
 * API客户端 - 与后端API通信
 */

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000/api';

class ApiClient {
  constructor() {
    this.baseURL = API_BASE_URL;
  }

  async request(endpoint, options = {}) {
    const url = `${this.baseURL}${endpoint}`;
    const config = {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        ...options.headers,
      },
      credentials: 'include', // 包含cookies
    };

    try {
      const response = await fetch(url, config);
      const data = await response.json();
      
      if (!response.ok) {
        // 对于 /auth/me 的 401 错误，这是正常的（用户未登录），不记录错误
        if (endpoint === '/auth/me' && response.status === 401) {
          throw new Error('未登录');
        }
        throw new Error(data.error || `HTTP ${response.status}`);
      }
      
      return data;
    } catch (error) {
      // 对于 /auth/me 的 401 错误，不打印到控制台（这是正常情况）
      if (endpoint === '/auth/me' && error.message === '未登录') {
        // 静默处理，不记录错误
      } else {
        console.error(`API请求失败 ${endpoint}:`, error);
      }
      throw error;
    }
  }

  // 认证相关
  async register(username) {
    return this.request('/auth/register', {
      method: 'POST',
      body: JSON.stringify({ username: username }),
    });
  }

  async login(usernameOrKey, loginType = 'auto') {
    // 自动判断是用户名还是私钥
    const isPrivateKey = usernameOrKey.startsWith('0x') && usernameOrKey.length > 40;
    const body = isPrivateKey 
      ? { private_key: usernameOrKey, login_type: 'private_key' }
      : { username: usernameOrKey, login_type: 'username' };
    
    return this.request('/auth/login', {
      method: 'POST',
      body: JSON.stringify(body),
    });
  }

  async logout() {
    return this.request('/auth/logout', {
      method: 'POST',
    });
  }

  async fundAccount(address, amount = 10) {
    return this.request('/auth/fund', {
      method: 'POST',
      body: JSON.stringify({ address, amount }),
    });
  }

  async getCurrentUser() {
    return this.request('/auth/me');
  }

  // 节点相关
  async registerNode(stakeAmount = 0.01) {
    return this.request('/nodes/register', {
      method: 'POST',
      body: JSON.stringify({ stake_amount: stakeAmount }),
    });
  }

  // 任务相关
  async getTasks() {
    return this.request('/tasks');
  }

  async registerTask(inputText, taskType = 'text-classification', options = {}) {
    // 质押金额由平台统一决定，前端不传递 stake_amount
    // options 可以包含：
    // - use_ai: 是否使用AI审核（默认true）
    // - judgment: 手动判断结果（use_ai=false时需要）
    // - model_ids: 选择的模型ID列表（多模型投票，use_ai=true时）
    // - voting_strategy: 投票策略 (majority, weighted, unanimous, any)
    const body = {
      input_text: inputText,
      task_type: taskType
    };
    
    // 检查是否为手动模式
    if (options.use_ai === false) {
      body.use_ai = false;
      body.judgment = options.judgment;
    } else {
      body.use_ai = true;
      // 添加多模型投票参数
      if (options.model_ids && options.model_ids.length > 0) {
        body.model_ids = options.model_ids;
      }
      if (options.voting_strategy) {
        body.voting_strategy = options.voting_strategy;
      }
    }
    
    return this.request('/tasks/register', {
      method: 'POST',
      body: JSON.stringify(body),
    });
  }

  // 获取可用于投票的模型列表
  async getVotingModels(taskType = 'content-moderation') {
    return this.request(`/models/voting?task_type=${taskType}`);
  }

  async getTaskInput(taskId) {
    return this.request(`/tasks/${taskId}/input`);
  }

  async runAITask(taskId) {
    return this.request(`/tasks/${taskId}/run-ai`, {
      method: 'POST',
    });
  }

  // 支持两种模式：
  // 1. AI分析模式: { use_ai: true, model_id: 'gpt-4o-mini' }
  // 2. 手动模式: { use_ai: false, judgment: { violation_status, violation_type, ... } }

  async submitResult(taskId, judgmentData = null) {
    // 处理新格式（带 use_ai 字段）和旧格式（直接传 judgment）
    let body = {};
    
    if (judgmentData) {
      if (judgmentData.use_ai !== undefined) {
        // 新格式
        body = {
          use_ai: judgmentData.use_ai,
          model_id: judgmentData.model_id,
          judgment: judgmentData.judgment
        };
      } else {
        // 旧格式（直接传 judgment 对象）- 兼容处理
        body = {
          use_ai: false,
          judgment: judgmentData
        };
      }
    }
    
    return this.request(`/tasks/${taskId}/submit`, {
      method: 'POST',
      body: JSON.stringify(body),
    });
  }

  // 挑战相关
  async getChallenges() {
    return this.request('/challenges');
  }

  async createChallenge(taskId, judgmentData = null) {
    let body = { task_id: taskId };
    
    if (judgmentData) {
      if (judgmentData.use_ai !== undefined) {
        // 新格式
        body.use_ai = judgmentData.use_ai;
        body.model_id = judgmentData.model_id;
        body.judgment = judgmentData.judgment;
      } else {
        // 旧格式
        body.use_ai = false;
        body.judgment = judgmentData;
      }
    }
    
    return this.request('/challenges/create', {
      method: 'POST',
      body: JSON.stringify(body),
    });
  }

  async voteOnChallenge(challengeId, taskId, judgmentData = null) {
    let body = { task_id: taskId };
    
    if (judgmentData) {
      if (judgmentData.use_ai !== undefined) {
        // 新格式
        body.use_ai = judgmentData.use_ai;
        body.model_id = judgmentData.model_id;
        body.judgment = judgmentData.judgment;
      } else {
        // 旧格式
        body.use_ai = false;
        body.judgment = judgmentData;
      }
    }
    
    return this.request(`/challenges/${challengeId}/vote`, {
      method: 'POST',
      body: JSON.stringify(body),
    });
  }

  async checkJurorVote(challengeId, address) {
    return this.request(`/challenges/${challengeId}/check-vote/${address}`, {
      method: 'GET',
    });
  }

  async settleChallenge(challengeId) {
    return this.request(`/challenges/${challengeId}/settle`, {
      method: 'POST',
    });
  }

  async getChallengeJurors(challengeId) {
    return this.request(`/challenges/${challengeId}/jurors`);
  }

  async getMyJurorDuties() {
    return this.request('/challenges/my-juror-duties');
  }

  async getReputation(address) {
    return this.request(`/reputation/${address}`);
  }

  async getSubmittableTasks() {
    return this.request('/tasks/submittable');
  }

  async getChallengeableTasks() {
    return this.request('/tasks/challengeable');
  }

  async deleteTask(taskId, reason = '用户删除') {
    return this.request(`/tasks/${taskId}/delete`, {
      method: 'POST',
      body: JSON.stringify({
        reason: reason
      }),
    });
  }

  async estimateStake(inputText) {
    return this.request('/tasks/estimate-stake', {
      method: 'POST',
      body: JSON.stringify({
        input_text: inputText
      }),
    });
  }

  // 健康检查
  async healthCheck() {
    return this.request('/health');
  }

  // 缓存管理功能已移除，数据现在存储在JSON文件中
  // 如需清理数据，请直接删除 backend/data/ 目录下的JSON文件
}

export default new ApiClient();

