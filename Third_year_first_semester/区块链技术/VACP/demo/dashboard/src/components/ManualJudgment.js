import React, { useState, useEffect } from 'react';
import './ManualJudgment.css';

const ManualJudgment = ({ 
  onJudgmentChange, 
  initialJudgment = null,
  showModeSwitch = true,  // 是否显示模式切换
  defaultMode = 'manual'  // 默认模式：'ai' 或 'manual'
}) => {
  const [mode, setMode] = useState(defaultMode);  // 'ai' 或 'manual'
  const [selectedModel, setSelectedModel] = useState('gpt-4o-mini');
  const [violationStatus, setViolationStatus] = useState(
    initialJudgment?.violation_status || '合规'
  );
  const [violationType, setViolationType] = useState(
    initialJudgment?.violation_type || ''
  );

  const violationTypes = [
    '广告',
    '垃圾信息',
    '仇恨言论',
    '暴力内容',
    '成人内容',
    '其他违规'
  ];

  // 可选的AI模型
  const availableModels = [
    { id: 'gpt-4o-mini', name: 'GPT-4o Mini (推荐)', description: '便宜快速' },
    { id: 'gpt-4o', name: 'GPT-4o', description: '高质量' },
    { id: 'gpt-3.5-turbo', name: 'GPT-3.5 Turbo', description: '经济实惠' },
    { id: 'deepseek-v3', name: 'DeepSeek V3', description: '国产模型' },
  ];

  // 初始化时通知父组件
  useEffect(() => {
    if (mode === 'ai') {
      notifyAIMode();
    } else {
      notifyManualChange(violationStatus, violationType);
    }
  }, []);
  
  // 模式切换时通知父组件
  useEffect(() => {
    if (mode === 'ai') {
      notifyAIMode();
    }
  }, [mode, selectedModel]);

  const handleStatusChange = (status) => {
    setViolationStatus(status);
    if (status === '合规') {
      setViolationType('');
    }
    notifyManualChange(status, status === '合规' ? '' : violationType);
  };

  const handleTypeChange = (type) => {
    setViolationType(type);
    notifyManualChange(violationStatus, type);
  };

  const handleModeChange = (newMode) => {
    setMode(newMode);
    if (newMode === 'ai') {
      notifyAIMode();
    } else {
      notifyManualChange(violationStatus, violationType);
    }
  };

  const handleModelChange = (modelId) => {
    setSelectedModel(modelId);
  };

  const notifyAIMode = () => {
    if (onJudgmentChange) {
      onJudgmentChange({
        use_ai: true,
        model_id: selectedModel,
        // 手动判断字段设为null，表示使用AI
        judgment: null
      });
    }
  };

  const notifyManualChange = (status, type) => {
    const judgment = {
      use_ai: false,
      model_id: null,
      judgment: {
        violation_status: status,
        violation_type: type,
        confidence: 0.9,
        explanation: status === '合规' 
          ? '用户手动判断：内容合规' 
          : `用户手动判断：内容违规，类型：${type}`
      }
    };
    if (onJudgmentChange) {
      onJudgmentChange(judgment);
    }
  };

  return (
    <div className="manual-judgment">
      {/* 模式切换开关 */}
      {showModeSwitch && (
        <div className="mode-switch-section">
          <label className="judgment-label">分析模式</label>
          <div className="mode-switch">
            <button
              type="button"
              className={`mode-btn ${mode === 'ai' ? 'active ai-mode' : ''}`}
              onClick={() => handleModeChange('ai')}
            >
              🤖 AI分析
            </button>
            <button
              type="button"
              className={`mode-btn ${mode === 'manual' ? 'active manual-mode' : ''}`}
              onClick={() => handleModeChange('manual')}
            >
              ✋ 手动选择
            </button>
          </div>
        </div>
      )}

      {/* AI模式 - 选择模型 */}
      {mode === 'ai' && (
        <div className="ai-mode-section">
          <div className="judgment-section">
            <label className="judgment-label">选择AI模型</label>
            <div className="model-select">
              {availableModels.map(model => (
                <button
                  key={model.id}
                  type="button"
                  className={`model-btn ${selectedModel === model.id ? 'active' : ''}`}
                  onClick={() => handleModelChange(model.id)}
                >
                  <span className="model-name">{model.name}</span>
                  <span className="model-desc">{model.description}</span>
                </button>
              ))}
            </div>
          </div>
          <div className="ai-mode-preview">
            <div className="ai-icon">🤖</div>
            <div className="ai-info">
              <strong>AI自动分析模式</strong>
              <p>将使用 <span className="model-highlight">{selectedModel}</span> 模型自动分析内容</p>
              <p className="ai-note">⚠️ 需要配置API密钥才能使用</p>
            </div>
          </div>
        </div>
      )}

      {/* 手动模式 - 选择违规状态 */}
      {mode === 'manual' && (
        <>
          <div className="judgment-section">
            <label className="judgment-label">违规状态</label>
            <div className="status-buttons">
              <button
                type="button"
                className={`status-btn ${violationStatus === '合规' ? 'active' : ''}`}
                onClick={() => handleStatusChange('合规')}
              >
                ✅ 合规
              </button>
              <button
                type="button"
                className={`status-btn ${violationStatus === '违规' ? 'active' : ''}`}
                onClick={() => handleStatusChange('违规')}
              >
                ⚠️ 违规
              </button>
            </div>
          </div>

          {violationStatus === '违规' && (
            <div className="judgment-section">
              <label className="judgment-label">违规类型</label>
              <div className="type-buttons">
                {violationTypes.map(type => (
                  <button
                    key={type}
                    type="button"
                    className={`type-btn ${violationType === type ? 'active' : ''}`}
                    onClick={() => handleTypeChange(type)}
                  >
                    {type}
                  </button>
                ))}
              </div>
            </div>
          )}

          {violationStatus && (
            <div className="judgment-preview">
              <strong>判断结果：</strong>
              <span className={`preview-status ${violationStatus === '违规' ? 'violation' : 'compliant'}`}>
                {violationStatus}
                {violationType && ` - ${violationType}`}
              </span>
            </div>
          )}
        </>
      )}
    </div>
  );
};

export default ManualJudgment;

