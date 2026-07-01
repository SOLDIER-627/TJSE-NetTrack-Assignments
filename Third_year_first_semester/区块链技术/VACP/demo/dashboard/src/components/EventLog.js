import React from 'react';

const EventLog = ({ events }) => {
  if (events.length === 0) {
    return <div className="empty-state">暂无事件</div>;
  }

  return (
    <div className="event-log">
      {events.map(event => (
        <div key={event.id} className={`event-item ${event.type}`}>
          <div>
            <span className="event-timestamp">{event.timestamp}</span>
            <strong>{event.source}:</strong> {event.message}
          </div>
        </div>
      ))}
    </div>
  );
};

export default EventLog;

