import React, { useState, useEffect } from 'react';
import './CreatePost.css';
import api from '../api';
import ManualJudgment from './ManualJudgment';

const CreatePost = ({ user, onPostCreated, onBack, addEvent }) => {
  const [content, setContent] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [charCount, setCharCount] = useState(0);
  const [aiResult, setAiResult] = useState(null); // AI分析结果
  
  // 审核模式：'ai' 或 'manual'
  const [reviewMode, setReviewMode] = useState('ai');
  const [manualJudgment, setManualJudgment] = useState(null);
  
  // 多模型投票相关状态
  const [availableModels, setAvailableModels] = useState([]);
  const [selectedModels, setSelectedModels] = useState([]);
  const [votingStrategy, setVotingStrategy] = useState('weighted');
  const [strategies, setStrategies] = useState([]);
  const [showModelSelection, setShowModelSelection] = useState(false);
  const [loadingModels, setLoadingModels] = useState(false);

  const MAX_LENGTH = 500;
  const MIN_LENGTH = 10;

  useEffect(() => {
    setCharCount(content.length);
  }, [content]);


  
  // 加载可用模型列表
  useEffect(() => {
    const loadModels = async () => {
      setLoadingModels(true);
      try {
        const result = await api.getVotingModels();
        if (result.success) {
          setAvailableModels(result.models || []);
          setStrategies(result.strategies || []);
          // 默认选择第一个模型
          if (result.models && result.models.length > 0) {
            setSelectedModels([result.models[0].model_id]);
          }
        }
      } catch (error) {
        console.error('加载模型列表失败:', error);
        // 设置默认选项
        setAvailableModels([
          { model_id: 'rule-based', name: '规则引擎', weight: 0.8, description: '基于关键词的规则检测' }
        ]);
        setSelectedModels(['rule-based']);
      } finally {
        setLoadingModels(false);
      }
    };
    loadModels();
  }, []);

  // 处理模型选择
  const handleModelToggle = (modelId) => {
    setSelectedModels(prev => {
      if (prev.includes(modelId)) {
        // 至少保留一个模型
        if (prev.length <= 1) return prev;
        return prev.filter(id => id !== modelId);
      } else {
        return [...prev, modelId];
      }
    });
  };

  // 全选/取消全选
  const handleSelectAll = () => {
    if (selectedModels.length === availableModels.length) {
      // 保留第一个
      setSelectedModels([availableModels[0]?.model_id].filter(Boolean));
    } else {
      setSelectedModels(availableModels.map(m => m.model_id));
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (content.length < MIN_LENGTH) {
      alert(`留言内容至少需要 ${MIN_LENGTH} 个字符`);
      return;
    }

    if (content.length > MAX_LENGTH) {
      alert(`留言内容不能超过 ${MAX_LENGTH} 个字符`);
      return;
    }

    // AI模式下需要选择模型
    if (reviewMode === 'ai' && selectedModels.length === 0) {
      alert('请至少选择一个AI模型');
      return;
    }

    // 手动模式下需要选择判断结果
    if (reviewMode === 'manual' && !manualJudgment) {
      alert('请选择违规状态');
      return;
    }

    setIsSubmitting(true);
    setAiResult(null);
    
    try {
      // 根据审核模式调用不同的API
      let result;
      if (reviewMode === 'manual') {
        // 手动模式：传递手动判断结果
        result = await api.registerTask(content, 'text-classification', {
          use_ai: false,
          judgment: manualJudgment.judgment
        });
      } else {
        // AI模式：传递多模型投票参数
        result = await api.registerTask(content, 'text-classification', {
          use_ai: true,
          model_ids: selectedModels,
          voting_strategy: selectedModels.length > 1 ? votingStrategy : undefined
        });
      }

      if (result.success) {
        const aiAnalysis = result.ai_result || result.result;
        setAiResult(aiAnalysis);
        
        const violationStatus = aiAnalysis?.violation_status || '合规';
        const violationType = aiAnalysis?.violation_type || '';
        const isMultiModel = aiAnalysis?.multi_model;
        const modelCount = aiAnalysis?.model_count || selectedModels.length;
        const isManualMode = reviewMode === 'manual' || result.analysis_mode === 'manual';
        
        addEvent('论坛', `留言发布成功！任务ID: ${result.task_id}`, 'success');
        
        // 从结果中获取实际质押金
        const actualStake = Number((result.stake_amount || 1).toFixed(4));
        
        if (isManualMode) {
          addEvent('审核', `手动判断结果：${violationStatus}${violationType ? ` - ${violationType}` : ''}`, 
            violationStatus === '违规' ? 'warning' : 'success');
        } else if (isMultiModel) {
          const consistency = (aiAnalysis?.consistency_score * 100 || 0).toFixed(0);
          addEvent('AI审核', `多模型投票(${modelCount}个模型)：${violationStatus}，一致性: ${consistency}%`, 
            violationStatus === '违规' ? 'warning' : 'success');
        } else {
          addEvent('AI审核', `AI判断结果：${violationStatus}${violationType ? ` - ${violationType}` : ''}`, 
            violationStatus === '违规' ? 'warning' : 'success');
        }

        // 显示成功提示
        const modeText = isManualMode ? '✋ 手动审核' : '🤖 AI审核';
        const aiInfo = aiAnalysis?.ai_fallback 
          ? `\n⚠️ 注意：AI服务暂时不可用，使用了降级判断`
          : '';
        
        const multiModelInfo = isMultiModel 
          ? `\n🗳️ 投票模式: ${modelCount}个模型参与\n🎯 一致性: ${(aiAnalysis?.consistency_score * 100 || 0).toFixed(0)}%`
          : '';
        
           // 显示成功提示和实际质押金
            alert(`✅ 留言发布成功！\n任务ID: ${result.task_id}\n审核结果: ${violationStatus}${violationType ? ` - ${violationType}` : ''}\n\n💰 实际质押金额: ${actualStake} ETH\n• 置信度: ${(aiAnalysis?.confidence * 100 || 0).toFixed(1)}%\n• 说明: ${aiAnalysis?.explanation || '无'}${multiModelInfo}${aiInfo}\n\n💡 如果您认为判断有误，可以在帖子详情页发起挑战！`);
        
        // 刷新数据并跳转到论坛首页
        onPostCreated();
        setTimeout(() => {
          if (onBack) {
            onBack();
          }
        }, 500);
      }
    } catch (error) {
      addEvent('论坛', `发布失败：${error.message}`, 'error');
      alert(`发布失败：${error.message}`);
    } finally {
      setIsSubmitting(false);
    }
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

  return (
    <div className="create-post-container">
      <div className="create-post-header">
        <button className="back-btn" onClick={onBack}>
          ← 返回论坛
        </button>
        <h1>✍️ 发布留言</h1>
      </div>

      <form onSubmit={handleSubmit} className="create-post-form">
        <div className="form-section">
          <h3>📝 留言内容</h3>
          <div className="content-input-wrapper">
            <textarea
              value={content}
              onChange={(e) => setContent(e.target.value)}
              placeholder="分享你的想法...请遵守社区规范"
              className="content-textarea"
              maxLength={MAX_LENGTH}
              disabled={isSubmitting}
            />
            <div className="input-footer">
              <span className={`char-count ${charCount > MAX_LENGTH * 0.9 ? 'warning' : ''}`}>
                {charCount}/{MAX_LENGTH}
              </span>
              {charCount < MIN_LENGTH && (
                <span className="min-length-warning">
                  至少还需要 {MIN_LENGTH - charCount} 个字符
                </span>
              )}
            </div>
          </div>

          {/* 审核模式选择 */}
          <div className="ai-review-info">
            <h3>📋 审核模式</h3>
            
            {/* 模式切换 */}
            <div className="review-mode-switch">
              <button
                type="button"
                className={`mode-btn ${reviewMode === 'ai' ? 'active ai-mode' : ''}`}
                onClick={() => setReviewMode('ai')}
              >
                🤖 AI自动审核
              </button>
              <button
                type="button"
                className={`mode-btn ${reviewMode === 'manual' ? 'active manual-mode' : ''}`}
                onClick={() => setReviewMode('manual')}
              >
                ✋ 手动选择
              </button>
            </div>
            
            {/* AI模式说明 */}
            {reviewMode === 'ai' && (
              <>
                <div className="ai-info-box">
                  <div className="ai-info-icon">🔍</div>
                  <div className="ai-info-content">
                    <p className="ai-info-title">发布后将自动进行AI内容审核</p>
                    <p className="ai-info-desc">
                      系统会使用AI模型自动分析您的留言内容，判断是否违规。
                      如果您对AI的判断有异议，可以在帖子详情页发起挑战！
                    </p>
                  </div>
                </div>
            
                {/* 多模型选择 */}
                <div className="model-selection-section">
              <div 
                className="model-selection-header"
                onClick={() => setShowModelSelection(!showModelSelection)}
              >
                <span className="model-selection-title">
                  🗳️ 多模型投票
                  <span className="model-count-badge">
                    已选 {selectedModels.length} 个模型
                  </span>
                </span>
                <span className={`expand-icon ${showModelSelection ? 'expanded' : ''}`}>
                  ▼
                </span>
              </div>
              
              {showModelSelection && (
                <div className="model-selection-content">
                  {loadingModels ? (
                    <div className="loading-models">加载模型列表中...</div>
                  ) : (
                    <>
                      <div className="model-selection-toolbar">
                        <button 
                          type="button"
                          className="select-all-btn"
                          onClick={handleSelectAll}
                        >
                          {selectedModels.length === availableModels.length ? '取消全选' : '全选'}
                        </button>
                        <span className="model-hint">
                          选择多个模型可以提高判断准确性
                        </span>
                      </div>
                      
                      <div className="model-list">
                        {availableModels.map(model => (
                          <div 
                            key={model.model_id}
                            className={`model-item ${selectedModels.includes(model.model_id) ? 'selected' : ''}`}
                            onClick={() => handleModelToggle(model.model_id)}
                          >
                            <div className="model-checkbox">
                              {selectedModels.includes(model.model_id) ? '✓' : ''}
                            </div>
                            <div className="model-info">
                              <div className="model-name">{model.name}</div>
                              <div className="model-desc">{model.description}</div>
                            </div>
                            <div className="model-weight">
                              权重: {model.weight}
                            </div>
                          </div>
                        ))}
                      </div>
                      
                      {selectedModels.length > 1 && (
                        <div className="voting-strategy-section">
                          <label className="strategy-label">投票策略:</label>
                          <select 
                            value={votingStrategy}
                            onChange={(e) => setVotingStrategy(e.target.value)}
                            className="strategy-select"
                          >
                            {strategies.map(s => (
                              <option key={s.id} value={s.id}>
                                {s.name} - {s.description}
                              </option>
                            ))}
                          </select>
                        </div>
                      )}
                    </>
                  )}
                </div>
              )}
            </div>
              </>
            )}
            
            {/* 手动模式 */}
            {reviewMode === 'manual' && (
              <div className="manual-mode-section">
                <div className="ai-info-box manual-info">
                  <div className="ai-info-icon">✋</div>
                  <div className="ai-info-content">
                    <p className="ai-info-title">手动选择审核结果</p>
                    <p className="ai-info-desc">
                      您可以直接指定这条留言的审核结果，适合测试场景。
                      其他用户仍然可以对结果发起挑战。
                    </p>
                  </div>
                </div>
                <ManualJudgment 
                  onJudgmentChange={setManualJudgment}
                  showModeSwitch={false}
                  defaultMode="manual"
                />
              </div>
            )}
            
            {/* 显示AI分析结果（如果有） */}
            {aiResult && (
              <div className={`ai-result-preview ${aiResult.is_violation ? 'violation' : 'compliant'}`}>
                <h4>📊 {aiResult.multi_model ? '多模型投票结果' : 'AI分析结果'}</h4>
                <div className="ai-result-details">
                  <div className="result-item">
                    <span className="result-label">判定结果:</span>
                    <span className={`result-value ${aiResult.is_violation ? 'violation' : 'compliant'}`}>
                      {aiResult.is_violation ? '⚠️ 违规' : '✅ 合规'}
                    </span>
                  </div>
                  {aiResult.violation_type && (
                    <div className="result-item">
                      <span className="result-label">违规类型:</span>
                      <span 
                        className="result-value violation-type-badge"
                        style={{ backgroundColor: getViolationTypeColor(aiResult.violation_type) }}
                      >
                        {aiResult.violation_type}
                      </span>
                    </div>
                  )}
                  <div className="result-item">
                    <span className="result-label">置信度:</span>
                    <span className="result-value">{(aiResult.confidence * 100).toFixed(1)}%</span>
                  </div>
                  
                  {/* 多模型投票特有信息 */}
                  {aiResult.multi_model && (
                    <>
                      <div className="result-item">
                        <span className="result-label">参与模型:</span>
                        <span className="result-value">{aiResult.model_count} 个模型</span>
                      </div>
                      <div className="result-item">
                        <span className="result-label">一致性:</span>
                        <span className={`result-value ${aiResult.consistency_score > 0.8 ? 'high-consistency' : aiResult.consistency_score > 0.5 ? 'medium-consistency' : 'low-consistency'}`}>
                          {(aiResult.consistency_score * 100).toFixed(0)}%
                          {aiResult.consistency_score > 0.8 ? ' (高)' : aiResult.consistency_score > 0.5 ? ' (中)' : ' (低)'}
                        </span>
                      </div>
                      
                      {/* 各模型投票详情 */}
                      {aiResult.model_votes && aiResult.model_votes.length > 0 && (
                        <div className="model-votes-section">
                          <span className="result-label">各模型投票:</span>
                          <div className="model-votes-list">
                            {aiResult.model_votes.map((vote, idx) => (
                              <div key={idx} className={`model-vote-item ${vote.is_violation ? 'violation' : 'compliant'}`}>
                                <span className="vote-model-name">{vote.model_name}</span>
                                <span className="vote-result">
                                  {vote.error ? '❌ 错误' : vote.is_violation ? '⚠️ 违规' : '✅ 合规'}
                                </span>
                                {!vote.error && (
                                  <span className="vote-confidence">
                                    {(vote.confidence * 100).toFixed(0)}%
                                  </span>
                                )}
                              </div>
                            ))}
                          </div>
                        </div>
                      )}
                    </>
                  )}
                  
                  {aiResult.explanation && (
                    <div className="result-item explanation">
                      <span className="result-label">说明:</span>
                      <span className="result-value">{aiResult.explanation}</span>
                    </div>
                  )}
                </div>
              </div>
            )}
          </div>
        </div>

        <div className="form-section">
          <h3>💰 质押说明</h3>
          <div className="stake-info">
              <div className="stake-amount">
                <span className="amount">1 ETH</span>
                <span className="label">原始质押金额</span>
              </div>
            <div className="stake-rules">
              <h4>📋 质押规则：</h4>
              <ul>
                <li>发布留言需要质押若干 ETH 作为保证金</li>
                <li>质押金额根据内容复杂度和信誉等级动态调整</li>
                <li>如果AI判断正确且无人质疑，7天后质押金将自动退还</li>
                <li>如果内容被挑战且挑战成功，质押金将被罚没并分配给挑战者和陪审团</li>
                <li>如果挑战失败，挑战者的质押将被罚没，您的质押金保持安全</li>
              </ul>
            </div>
          </div>
        </div>

        <div className="form-section">
          <h3>🎯 社区指南</h3>
          <div className="community-guidelines">
            <div className="guideline-item">
              <span className="guideline-icon">✅</span>
              <span>友善交流，尊重他人观点</span>
            </div>
            <div className="guideline-item">
              <span className="guideline-icon">✅</span>
              <span>发布有价值、相关的内容</span>
            </div>
            <div className="guideline-item">
              <span className="guideline-icon">✅</span>
              <span>遵守法律法规和平台规则</span>
            </div>
            <div className="guideline-item violation">
              <span className="guideline-icon">❌</span>
              <span>禁止发布垃圾信息、广告内容</span>
            </div>
            <div className="guideline-item violation">
              <span className="guideline-icon">❌</span>
              <span>禁止发布仇恨言论、歧视内容</span>
            </div>
            <div className="guideline-item violation">
              <span className="guideline-icon">❌</span>
              <span>禁止发布暴力、色情等不当内容</span>
            </div>
          </div>
        </div>

        <div className="form-actions">
          <button
            type="button"
            className="cancel-btn"
            onClick={onBack}
            disabled={isSubmitting}
          >
            取消
          </button>
          <button
            type="submit"
            className="submit-btn"
            disabled={isSubmitting || content.length < MIN_LENGTH || content.length > MAX_LENGTH}
          >
            {isSubmitting ? (
              <>
                <div className="submit-loading"></div>
                发布中...
              </>
            ) : (
              <>
                🚀 发布留言
              </>
            )}
          </button>
        </div>
      </form>
    </div>
  );
};

export default CreatePost;