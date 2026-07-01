import React from 'react';

const TaskList = ({ tasks }) => {
  if (tasks.length === 0) {
    return <div className="empty-state">暂无任务</div>;
  }

  const getStatusText = (status) => {
    const statusMap = {
      0: 'Registered',
      1: 'Executed',
      2: 'Challenged',
      3: 'Settled'
    };
    return statusMap[status] || `Unknown (${status})`;
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 1: // Executed
        return 'executed';
      case 2: // Challenged
        return 'challenged';
      case 3: // Settled
        return 'settled';
      default:
        return '';
    }
  };

  return (
    <div>
      {tasks.map(task => (
        <div key={task.id} className={`task-item ${getStatusColor(task.status)}`}>
          <div><strong>任务 #{task.id}</strong></div>
          <div className="task-hash">哈希: {task.taskHash?.substring(0, 16)}...</div>
          <div>提交者: {task.submitter?.substring(0, 10)}...</div>
          <div>质押: {task.stakeAmount} ETH</div>
          <div>状态: <strong>{getStatusText(task.status)}</strong></div>
          {task.resultHash && (
            <div className="task-hash">结果哈希: {task.resultHash.substring(0, 16)}...</div>
          )}
          {task.resultSubmitter && (
            <div>结果提交者: {task.resultSubmitter.substring(0, 10)}...</div>
          )}
        </div>
      ))}
    </div>
  );
};

export default TaskList;

