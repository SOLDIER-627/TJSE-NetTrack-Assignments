import React, { useState, useEffect } from 'react';
import './App.css';
import Login from './components/Login';
import Register from './components/Register';
import PostList from './components/PostList';
import PostDetail from './components/PostDetail';
import ChallengeDetail from './components/ChallengeDetail';
import UserCenter from './components/UserCenter';
import CreatePost from './components/CreatePost';
import EventLog from './components/EventLog';
import api from './api';

function App() {
  const [user, setUser] = useState(null);
  const [tasks, setTasks] = useState([]);
  const [challenges, setChallenges] = useState([]);
  const [events, setEvents] = useState([]);
  const [connected, setConnected] = useState(false);
  const [fundFlows, setFundFlows] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showRegister, setShowRegister] = useState(false);

  // 新增论坛相关状态
  const [currentView, setCurrentView] = useState('forum'); // 'forum', 'post-detail', 'challenge-detail', 'user-center'
  const [selectedPost, setSelectedPost] = useState(null);
  const [selectedChallenge, setSelectedChallenge] = useState(null);
  const [refreshTrigger, setRefreshTrigger] = useState(0);

  useEffect(() => {
    // 检查用户是否已登录
    checkAuth();
    // 检查后端健康状态
    checkBackendHealth();
  }, []);

  useEffect(() => {
    if (user) {
      // 用户登录后，开始加载数据
      loadData();
      const interval = setInterval(loadData, 2000); // 每2秒刷新一次
      return () => clearInterval(interval);
    }
  }, [user]);

  const checkAuth = async () => {
    try {
      const userData = await api.getCurrentUser();
      setUser(userData);
    } catch (error) {
      // 未登录，显示登录页面（这是正常的，不需要显示错误）
      setUser(null);
      // 只在控制台记录，不显示给用户
      if (error.message && !error.message.includes('未登录')) {
        console.log('认证检查:', error.message);
      }
    } finally {
      setLoading(false);
    }
  };

  const checkBackendHealth = async () => {
    try {
      const health = await api.healthCheck();
      setConnected(health.blockchain_connected);
      if (health.blockchain_connected) {
        addEvent('系统', '后端API连接成功', 'success');
      } else {
        addEvent('系统', '后端API连接失败', 'error');
      }
    } catch (error) {
      addEvent('系统', '无法连接到后端API', 'error');
      setConnected(false);
    }
  };

  const handleLogin = (userData) => {
    setUser(userData);
    addEvent('系统', `用户 ${userData.address} 登录成功`, 'success');
  };

  const handleLogout = async () => {
    try {
      await api.logout();
      setUser(null);
      setTasks([]);
      setChallenges([]);
      setEvents([]);
      addEvent('系统', '已登出', 'info');
    } catch (error) {
      console.error('登出失败:', error);
    }
  };

  const loadData = async () => {
    try {
      const [tasksData, challengesData] = await Promise.all([
        api.getTasks(),
        api.getChallenges()
      ]);

      if (tasksData.success) {
        setTasks(tasksData.tasks || []);
      }
      if (challengesData.success) {
        setChallenges(challengesData.challenges || []);
      }
    } catch (error) {
      console.error('加载数据失败:', error);
    }
  };

  const addEvent = (source, message, type = 'info') => {
    const event = {
      id: Date.now() + Math.random(),
      timestamp: new Date().toLocaleTimeString(),
      source,
      message,
      type
    };
    setEvents(prev => [event, ...prev].slice(0, 50));
  };

  const handleTaskCreated = () => {
    addEvent('任务', '新任务已创建', 'success');
    loadData();
  };

  const handleResultSubmitted = () => {
    addEvent('结果', '结果已提交', 'success');
    loadData();
  };

  const handleChallengeCreated = () => {
    addEvent('挑战', '挑战已创建', 'warning');
    loadData();
  };

  const handleVoteSubmitted = () => {
    addEvent('投票', '投票已提交', 'success');
    loadData();
  };

  const handlePostDeleted = (taskId) => {
    addEvent('论坛', `留言 #${taskId} 已删除`, 'info');
    loadData(); // 重新加载数据
  };

  // 新增论坛相关事件处理
  const handlePostCreated = async () => {
    addEvent('论坛', '新留言已发布', 'success');
    // 立即加载数据，确保新留言能显示
    await loadData();
    setRefreshTrigger(prev => prev + 1); // 触发刷新
  };

  const handlePostClick = (post) => {
    setSelectedPost(post);
    setCurrentView('post-detail');
  };

  const handleChallengeClick = (challengeOrPost) => {
    // 如果传入的是任务对象（有challengeId），需要找到真正的挑战对象
    let challenge = challengeOrPost;
    if (challengeOrPost.challengeId !== undefined && challengeOrPost.challengeId !== null) {
      // 从challenges数组中查找真正的挑战对象
      challenge = challenges.find(c => c.id === challengeOrPost.challengeId);
      if (!challenge) {
        console.error('未找到挑战对象，challengeId:', challengeOrPost.challengeId);
        alert('未找到挑战信息，请刷新页面');
        return;
      }
    }
    setSelectedChallenge(challenge);
    setCurrentView('challenge-detail');
  };

  const handleBackToForum = () => {
    setCurrentView('forum');
    setSelectedPost(null);
    setSelectedChallenge(null);
  };

  const handleNavigateToUserCenter = () => {
    setCurrentView('user-center');
  };

  const handleShowCreatePost = () => {
    setCurrentView('create-post');
  };

  if (loading) {
    return (
      <div className="loading-screen">
        <div className="loading-spinner"></div>
        <p>加载中...</p>
      </div>
    );
  }

  if (!user) {
    if (showRegister) {
      return (
        <Register 
          onRegister={handleLogin} 
          onSwitchToLogin={() => setShowRegister(false)}
        />
      );
    }
    return (
      <Login 
        onLogin={handleLogin} 
        onSwitchToRegister={() => setShowRegister(true)}
      />
    );
  }

  return (
    <div className="App">
      <header className="App-header">
        <div className="header-left">
          <h1>🏛️ AI内容审核论坛</h1>
          <div className="status-indicator">
            <span className={`status-dot ${connected ? 'connected' : 'disconnected'}`}></span>
            <span>{connected ? '系统正常' : '系统离线'}</span>
          </div>
        </div>
        <div className="header-right">
          <nav className="forum-nav">
            <button
              className={currentView === 'forum' ? 'active' : ''}
              onClick={handleBackToForum}
            >
              📋 论坛首页
            </button>
            <button
              onClick={handleShowCreatePost}
            >
              ✍️ 发布留言
            </button>
            <button
              className={currentView === 'user-center' ? 'active' : ''}
              onClick={handleNavigateToUserCenter}
            >
              👤 个人中心
            </button>
          </nav>
          <div className="user-info">
            <span className="user-address">👤 {user.username || user.address?.slice(0, 6) + '...' + user.address?.slice(-4)}</span>
            <span className="user-balance">💰 {user.balance} ETH</span>
          </div>
          <button onClick={handleLogout} className="logout-button">退出</button>
        </div>
      </header>

      {/* 论坛视图 */}
      {currentView === 'forum' && (
        <div className="forum-container">
          <div className="forum-main">
            <div className="forum-content">
              <div className="forum-header">
                <h2>🌟 最新留言</h2>
                <p className="forum-description">AI智能检测，社区共同审核</p>
              </div>
              <PostList
                tasks={tasks}
                challenges={challenges}
                onPostClick={handlePostClick}
                onChallengeClick={handleChallengeClick}
                refreshTrigger={refreshTrigger}
                user={user}
                onPostDeleted={handlePostDeleted}
              />
            </div>
            <div className="forum-sidebar">
              <div className="sidebar-section">
                <h3>📊 系统状态</h3>
                <div className="status-cards">
                  <div className="status-card">
                    <span className="status-number">{tasks.length}</span>
                    <span className="status-label">总留言</span>
                  </div>
                  <div className="status-card">
                    <span className="status-number">{challenges.length}</span>
                    <span className="status-label">争议中</span>
                  </div>
                </div>
              </div>
              <div className="sidebar-section">
                <h3>🔥 最新事件</h3>
                <EventLog events={events.slice(0, 5)} />
              </div>
            </div>
          </div>
        </div>
      )}

      {/* 创建留言视图 */}
      {currentView === 'create-post' && (
        <CreatePost
          user={user}
          onPostCreated={handlePostCreated}
          onBack={handleBackToForum}
          addEvent={addEvent}
        />
      )}

      {/* 留言详情视图 */}
      {currentView === 'post-detail' && selectedPost && (
        <PostDetail
          post={selectedPost}
          user={user}
          challenges={challenges}
          onBack={handleBackToForum}
          onChallengeCreated={handleChallengeCreated}
          addEvent={addEvent}
          onPostDeleted={handlePostDeleted}
        />
      )}

      {/* 挑战详情视图 */}
      {currentView === 'challenge-detail' && selectedChallenge && (
        <ChallengeDetail
          challenge={selectedChallenge}
          user={user}
          tasks={tasks}
          challenges={challenges}
          onBack={handleBackToForum}
          onVoteSubmitted={handleVoteSubmitted}
          addEvent={addEvent}
        />
      )}

      {/* 用户中心视图 */}
      {currentView === 'user-center' && (
        <UserCenter
          user={user}
          tasks={tasks}
          challenges={challenges}
          onBack={handleBackToForum}
          addEvent={addEvent}
          onNavigateToChallenge={handleChallengeClick}
        />
      )}

    </div>
  );
}

export default App;
