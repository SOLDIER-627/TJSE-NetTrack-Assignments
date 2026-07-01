import React, { useState, useEffect, useCallback, useRef } from 'react';
import './PostList.css';
import api from '../api';

const PostList = ({ tasks, challenges, onPostClick, onChallengeClick, refreshTrigger, user, onPostDeleted }) => {
  const [postsWithAI, setPostsWithAI] = useState([]);
  const [loading, setLoading] = useState(false); // 初始状态改为false，避免初始显示loading
  
  // 缓存AI结果，避免重复执行
  const aiResultCache = useRef({});
  const lastTasksRef = useRef([]);

  const loadPostsWithAI = useCallback(async () => {
    // 如果没有任务，直接返回
    if (!tasks || tasks.length === 0) {
      setPostsWithAI([]);
      setLoading(false);
      return;
    }

    setLoading(true);
    const enrichedPosts = await Promise.all(
      tasks.map(async (task) => {
        try {
          // 从任务数据中获取已提交的审核结果
          let aiResult = null;
          if (task.submittedResult) {
            // 使用已提交的审核结果
            aiResult = {
              violation_status: task.submittedResult.violation_status,
              is_violation: task.submittedResult.is_violation,
              violation_type: task.submittedResult.violation_type || '',
              confidence: task.submittedResult.confidence ? `${(task.submittedResult.confidence * 100).toFixed(1)}%` : '90%',
              label: task.submittedResult.label || (task.submittedResult.is_violation ? 'NEGATIVE' : 'POSITIVE'),
              score: task.submittedResult.confidence || 0.9,
              input: task.inputText
            };
          }

          // 检查是否有相关的挑战
          const relatedChallenge = challenges.find(c => c.taskId === task.id);

          return {
            ...task,
            aiResult,
            hasChallenge: !!relatedChallenge,
            challengeStatus: relatedChallenge?.status,
            challengeId: relatedChallenge?.id
          };
        } catch (error) {
          console.error(`Failed to load AI for task ${task.id}:`, error);
          return {
            ...task,
            aiResult: null,
            hasChallenge: false,
            challengeStatus: null,
            challengeId: null
          };
        }
      })
    );

    // 按创建时间倒序排列
    enrichedPosts.sort((a, b) => b.createdAt - a.createdAt);
    setPostsWithAI(enrichedPosts);
    setLoading(false);
  }, [tasks, challenges]);

  useEffect(() => {
    // 如果没有任务，立即设置loading为false并返回
    if (!tasks || tasks.length === 0) {
      setPostsWithAI([]);
      setLoading(false);
      lastTasksRef.current = [];
      return;
    }

    // 检查任务列表是否真的发生了变化
    const tasksChanged = JSON.stringify(tasks.map(t => ({ id: t.id, status: t.status, resultHash: t.resultHash }))) 
                      !== JSON.stringify(lastTasksRef.current.map(t => ({ id: t.id, status: t.status, resultHash: t.resultHash })));
    
    if (tasksChanged || refreshTrigger > 0) {
      lastTasksRef.current = tasks;
      loadPostsWithAI();
    }
  }, [tasks, refreshTrigger, loadPostsWithAI]);

  const getStatusText = (status) => {
    const statusMap = {
      0: '待审核',
      1: '已审核',
      2: '争议中',
      3: '已结案'
    };
    return statusMap[status] || '未知';
  };

  const getViolationType = (aiResult) => {
    if (!aiResult || !aiResult.is_violation) return null;

    // 简单的违规类型分类（基于关键词）
    const input = aiResult.input?.toLowerCase() || '';
    if (input.includes('广告') || input.includes('推广') || input.includes('buy')) return '广告';
    if (input.includes('垃圾') || input.includes('spam')) return '垃圾信息';
    if (input.includes('仇恨') || input.includes('歧视') || input.includes('hate')) return '仇恨言论';
    if (input.includes('暴力') || input.includes('kill') || input.includes('死亡')) return '暴力内容';
    if (input.includes('色情') || input.includes('成人')) return '成人内容';

    return '其他违规';
  };

  const getViolationTypeColor = (type) => {
    const colorMap = {
      '广告': '#ff9800',
      '垃圾信息': '#795548',
      '仇恨言论': '#f44336',
      '暴力内容': '#d32f2f',
      '成人内容': '#e91e63',
      '其他违规': '#607d8b'
    };
    return colorMap[type] || '#607d8b';
  };

  const formatTime = (timestamp) => {
    const date = new Date(timestamp * 1000);
    const now = new Date();
    const diff = now - date;

    if (diff < 60000) return '刚刚';
    if (diff < 3600000) return `${Math.floor(diff / 60000)}分钟前`;
    if (diff < 86400000) return `${Math.floor(diff / 3600000)}小时前`;
    return `${Math.floor(diff / 86400000)}天前`;
  };

  if (loading) {
    return (
      <div className="post-list-loading">
        <div className="loading-spinner"></div>
        <p>AI正在审核内容...</p>
      </div>
    );
  }

  if (postsWithAI.length === 0) {
    return (
      <div className="post-list-empty">
        <div className="empty-icon">📝</div>
        <h3>暂无留言</h3>
        <p>成为第一个发布留言的用户吧！</p>
        <button
          className="create-first-post-btn"
          onClick={() => window.location.hash = '#create-post'}
        >
          ✍️ 发布第一条留言
        </button>
      </div>
    );
  }

  return (
    <div className="post-list">
      {postsWithAI.map((post) => (
        <div
          key={post.id}
          className={`post-item ${post.hasChallenge ? 'has-challenge' : ''}`}
          onClick={() => onPostClick(post)}
        >
          <div className="post-header">
            <div className="post-author">
              <div className="author-avatar">
                👤
              </div>
              <div className="author-info">
                <span className="author-name">
                  匿名用户_{post.submitter.slice(-6)}
                </span>
                <span className="post-time">{formatTime(post.createdAt)}</span>
              </div>
            </div>
            <div className="post-status">
              {post.aiResult ? (
                <div className="ai-status">
                  {post.aiResult.is_violation ? (
                    <div className="violation-badge">
                      <span className="violation-icon">⚠️</span>
                      <span className="violation-text">违规</span>
                    </div>
                  ) : (
                    <div className="safe-badge">
                      <span className="safe-icon">✅</span>
                      <span className="safe-text">通过</span>
                    </div>
                  )}
                  <span className="confidence">
                    {post.aiResult.confidence}
                  </span>
                </div>
              ) : post.status === 1 ? (
                // 如果状态是Executed但没有审核结果，说明缓存丢失
                <div className="pending-badge" style={{ backgroundColor: '#f59e0b20', color: '#f59e0b' }}>
                  <span className="pending-icon">⚠️</span>
                  <span>数据丢失</span>
                </div>
              ) : (
                <div className="pending-badge">
                  <span className="pending-icon">⏳</span>
                  <span>审核中</span>
                </div>
              )}
              {post.hasChallenge && (
                <div className="challenge-indicator">
                  <span className="challenge-icon">⚔️</span>
                  <span>争议</span>
                </div>
              )}
            </div>
          </div>

          <div className="post-content">
            <p className="post-text">
              {post.inputText || (
                <span style={{ color: '#a0aec0', fontStyle: 'italic' }}>
                  ⚠️ 数据已丢失（缓存清空后，原始内容无法恢复）
                </span>
              )}
            </p>

            {post.aiResult && post.aiResult.is_violation && (
              <div className="violation-type-tag">
                <span
                  className="type-label"
                  style={{ backgroundColor: getViolationTypeColor(getViolationType(post.aiResult)) }}
                >
                  {getViolationType(post.aiResult)}
                </span>
              </div>
            )}
          </div>

          <div className="post-footer">
            <div className="post-meta">
              <span className="task-id">#{post.id}</span>
              <span className="stake-info">
                质押 {post.stakeAmount} ETH
              </span>
            </div>
            <div className="post-actions">
              {post.hasChallenge && (
                <button
                  className="view-challenge-btn"
                  onClick={(e) => {
                    e.stopPropagation();
                    onChallengeClick({ ...post, challengeId: post.challengeId });
                  }}
                >
                  ⚖️ 查看争议
                </button>
              )}
              <button className="share-btn">
                🔗 分享
              </button>
            </div>
          </div>
        </div>
      ))}
    </div>
  );
};

export default PostList;