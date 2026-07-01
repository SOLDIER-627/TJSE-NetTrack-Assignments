import React from 'react';

const ChallengeMonitor = ({ challenges }) => {
  // 将数字状态转换为文本
  const getChallengeStatusText = (status) => {
    if (typeof status === 'string') {
      return status;
    }
    const statusMap = {
      0: 'Pending',
      1: 'Voting',
      2: 'Settled'
    };
    return statusMap[status] || 'Unknown';
  };

  // 获取状态颜色类名
  const getStatusColor = (status) => {
    const statusText = getChallengeStatusText(status);
    return statusText.toLowerCase();
  };

  if (!challenges || challenges.length === 0) {
    return <div className="empty-state">暂无挑战</div>;
  }

  return (
    <div>
      {challenges.map(challenge => {
        const statusText = getChallengeStatusText(challenge.status);
        const statusColor = getStatusColor(challenge.status);
        
        return (
          <div key={challenge.id} className={`challenge-item ${statusColor === 'settled' ? 'settled' : statusColor === 'voting' ? 'voting' : ''}`}>
            <div><strong>挑战 #{challenge.id}</strong></div>
            <div>任务ID: {challenge.taskId}</div>
            <div className="challenge-address">挑战者: {challenge.challenger ? `${challenge.challenger.substring(0, 10)}...${challenge.challenger.substring(38)}` : 'N/A'}</div>
            <div>状态: <strong className={`status-${statusColor}`}>{statusText}</strong></div>
            
            <div className="vote-count">
              <div>投票统计:</div>
              <div>支持挑战者: <strong>{challenge.votesForChallenger || 0}</strong></div>
              <div>支持提交者: <strong>{challenge.votesForSubmitter || 0}</strong></div>
            </div>
            
            {challenge.jurors && challenge.jurors.length > 0 && (
              <div className="jurors-list">
                <div>陪审团 ({challenge.jurors.length}):</div>
                {challenge.jurors.map((juror, idx) => (
                  <span key={idx} className="juror-badge">{juror.substring(0, 8)}...</span>
                ))}
              </div>
            )}
          </div>
        );
      })}
    </div>
  );
};

export default ChallengeMonitor;

