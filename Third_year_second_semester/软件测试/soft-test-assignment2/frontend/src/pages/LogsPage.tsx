import { useState, useEffect } from "react";
import "./LogsPage.css";

type LogEntry = {
  timestamp: string;
  category: string;
  level: string;
  message: string;
  duration_ms: number | null;
  model: string | null;
  tokens_used: number | null;
  request_id: string | null;
  details: Record<string, unknown>;
};

type LogStats = {
  total_logs: number;
  by_category: Record<string, number>;
  by_level: Record<string, number>;
  llm_requests: number;
  llm_errors: number;
  avg_llm_duration_ms: number;
};

const CATEGORY_LABELS: Record<string, string> = {
  llm_request: "LLM Request",
  llm_response: "LLM Response",
  llm_error: "LLM Error",
  api_request: "API Request",
  api_response: "API Response",
  pipeline: "Pipeline",
  system: "System",
};

const LEVEL_COLORS: Record<string, string> = {
  debug: "#6b7280",
  info: "#3b82f6",
  warning: "#f59e0b",
  error: "#ef4444",
};

export default function LogsPage() {
  const [logs, setLogs] = useState<LogEntry[]>([]);
  const [stats, setStats] = useState<LogStats | null>(null);
  const [category, setCategory] = useState<string>("");
  const [level, setLevel] = useState<string>("");
  const [loading, setLoading] = useState(false);
  const [expandedId, setExpandedId] = useState<string | null>(null);

  const fetchLogs = async () => {
    setLoading(true);
    try {
      const params = new URLSearchParams();
      if (category) params.append("category", category);
      if (level) params.append("level", level);
      params.append("limit", "200");

      const res = await fetch(`/api/logs?${params}`);
      const data = await res.json();
      setLogs(data.logs || []);
    } catch (e) {
      console.error("Failed to fetch logs:", e);
    } finally {
      setLoading(false);
    }
  };

  const fetchStats = async () => {
    try {
      const res = await fetch("/api/logs/stats");
      const data = await res.json();
      setStats(data);
    } catch (e) {
      console.error("Failed to fetch stats:", e);
    }
  };

  const clearLogs = async () => {
    if (!confirm("Clear all logs?")) return;
    try {
      await fetch("/api/logs", { method: "DELETE" });
      fetchLogs();
      fetchStats();
    } catch (e) {
      console.error("Failed to clear logs:", e);
    }
  };

  useEffect(() => {
    fetchLogs();
    fetchStats();
    // Refresh every 5 seconds
    const interval = setInterval(fetchLogs, 5000);
    return () => clearInterval(interval);
  }, [category, level]);

  const toggleExpand = (requestId: string | null) => {
    setExpandedId(expandedId === requestId ? null : requestId);
  };

  return (
    <section className="card glass elevate">
      <div className="section-head">
        <div>
          <h2 className="card-title">System Logs</h2>
          <p className="card-sub">View LLM API calls and backend request logs.</p>
        </div>
        <div className="logs-actions">
          <button className="btn secondary sm" onClick={fetchLogs} disabled={loading}>
            Refresh
          </button>
          <button className="btn ghost sm danger-outline" onClick={clearLogs}>
            Clear
          </button>
        </div>
      </div>

      {/* Stats cards */}
      {stats && (
        <div className="stats-grid">
          <div className="stat-card">
            <span className="stat-value">{stats.total_logs}</span>
            <span className="stat-label">Total logs</span>
          </div>
          <div className="stat-card">
            <span className="stat-value">{stats.llm_requests}</span>
            <span className="stat-label">LLM requests</span>
          </div>
          <div className="stat-card">
            <span className="stat-value llm-error">{stats.llm_errors}</span>
            <span className="stat-label">LLM errors</span>
          </div>
          <div className="stat-card">
            <span className="stat-value">
              {stats.avg_llm_duration_ms > 0 ? `${stats.avg_llm_duration_ms.toFixed(0)}ms` : "-"}
            </span>
            <span className="stat-label">Avg duration</span>
          </div>
        </div>
      )}

      {/* Filters */}
      <div className="logs-filters">
        <div className="field">
          <label>Category</label>
          <select value={category} onChange={(e) => setCategory(e.target.value)}>
            <option value="">All</option>
            {Object.entries(CATEGORY_LABELS).map(([key, label]) => (
              <option key={key} value={key}>
                {label}
              </option>
            ))}
          </select>
        </div>
        <div className="field">
          <label>Level</label>
          <select value={level} onChange={(e) => setLevel(e.target.value)}>
            <option value="">All</option>
            <option value="debug">Debug</option>
            <option value="info">Info</option>
            <option value="warning">Warning</option>
            <option value="error">Error</option>
          </select>
        </div>
      </div>

      {/* Log list */}
      <div className="logs-list">
        {logs.length === 0 ? (
          <p className="muted">No logs yet</p>
        ) : (
          logs.map((log, index) => (
            <div
              key={`${log.timestamp}-${index}`}
              className={`log-item ${log.level}`}
              onClick={() => toggleExpand(log.request_id)}
            >
              <div className="log-header">
                <span
                  className="log-level"
                  style={{ backgroundColor: LEVEL_COLORS[log.level] || "#6b7280" }}
                >
                  {log.level}
                </span>
                <span className="log-category">{CATEGORY_LABELS[log.category] || log.category}</span>
                <span className="log-time">{log.timestamp}</span>
                {log.duration_ms && (
                  <span className="log-duration">{log.duration_ms.toFixed(0)}ms</span>
                )}
                {log.model && <span className="log-model">{log.model}</span>}
              </div>
              <div className="log-message">{log.message}</div>

              {/* Expanded details */}
              {expandedId === log.request_id && Object.keys(log.details).length > 0 && (
                <div className="log-details">
                  <pre>{JSON.stringify(log.details, null, 2)}</pre>
                </div>
              )}
            </div>
          ))
        )}
      </div>
    </section>
  );
}
