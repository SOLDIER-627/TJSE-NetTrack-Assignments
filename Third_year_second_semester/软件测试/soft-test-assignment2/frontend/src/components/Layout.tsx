import { ReactNode, useState, useEffect } from "react";
import { Link, useLocation } from "react-router-dom";
import "./Layout.css";

type LayoutProps = {
  children: ReactNode;
  hasResult: boolean;
};

type LogEntry = {
  timestamp: string;
  category: string;
  level: string;
  message: string;
  duration_ms: number | null;
  model: string | null;
};

type LogStats = {
  total_logs: number;
  llm_requests: number;
  llm_errors: number;
  avg_llm_duration_ms: number;
};

const navItems = [
  { path: "/", label: "Input" },
  { path: "/overview", label: "Overview", requiresResult: true },
  { path: "/structured", label: "Structured", requiresResult: true },
  { path: "/risk", label: "Risk", requiresResult: true },
  { path: "/blackbox", label: "Blackbox", requiresResult: true },
  { path: "/whitebox", label: "Whitebox", requiresResult: true },
  { path: "/review", label: "Review", requiresResult: true },
  { path: "/json", label: "JSON", requiresResult: true },
];

const LEVEL_COLORS: Record<string, string> = {
  debug: "#6b7280",
  info: "#3b82f6",
  warning: "#f59e0b",
  error: "#ef4444",
};

export default function Layout({ children, hasResult }: LayoutProps) {
  const location = useLocation();
  const [logs, setLogs] = useState<LogEntry[]>([]);
  const [stats, setStats] = useState<LogStats | null>(null);

  const fetchLogs = async () => {
    try {
      const [logsRes, statsRes] = await Promise.all([
        fetch("/api/logs?limit=50"),
        fetch("/api/logs/stats"),
      ]);
      const logsData = await logsRes.json();
      const statsData = await statsRes.json();
      setLogs(logsData.logs || []);
      setStats(statsData);
    } catch (e) {
      console.error("Failed to fetch logs:", e);
    }
  };

  useEffect(() => {
    fetchLogs();
    const interval = setInterval(fetchLogs, 2000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="app-root">
      <header className="hero">
        <div className="hero-inner">
          <div className="hero-content">
            <div className="brand-lockup">
              <div className="brand-emblem" aria-hidden>
                <span>TJ</span>
              </div>
              <div className="brand-text">
                <p className="brand-university">Tongji University</p>
                <p className="brand-product">AutoTestDesign</p>
              </div>
            </div>
            <h1 className="hero-title">Intelligent Test Design Platform</h1>
            <p className="hero-desc">
              Structured understanding of software requirements, risk assessment, and test ideation assistance.
              Supports text / CSV import and visual editing — generate traceable analysis views and test case drafts in one click.
            </p>
            <ul className="feature-pills" aria-label="Capabilities">
              <li>Requirement Parsing</li>
              <li>Risk Prioritization</li>
              <li>Blackbox Testing</li>
              <li>Whitebox Modeling</li>
            </ul>
          </div>
          <div className="hero-logs-panel">
            <div className="logs-panel-header">
              <span className="logs-panel-title">
                📋 System Logs
                {stats && (
                  <span className={`logs-panel-badge ${stats.llm_errors > 0 ? "has-error" : ""}`}>
                    {stats.llm_errors > 0 ? `${stats.llm_errors} errors` : `${stats.llm_requests} LLM`}
                  </span>
                )}
              </span>
              <button className="logs-refresh-btn" onClick={fetchLogs}>Refresh</button>
            </div>
            <div className="logs-panel-stats">
              <span>Total: {stats?.total_logs || 0}</span>
              <span>LLM: {stats?.llm_requests || 0}</span>
              <span className={stats?.llm_errors ? "error-count" : ""}>
                Errors: {stats?.llm_errors || 0}
              </span>
              <span>Duration: {stats?.avg_llm_duration_ms?.toFixed(0) || "-"}ms</span>
            </div>
            <div className="logs-panel-list">
              {logs.length === 0 ? (
                <div className="logs-empty">No logs yet</div>
              ) : (
                logs.map((log, i) => (
                  <div key={i} className={`logs-panel-item level-${log.level}`}>
                    <span className="log-time">{log.timestamp.split("T")[1]?.slice(0, 8)}</span>
                    <span
                      className="log-level-tag"
                      style={{ backgroundColor: LEVEL_COLORS[log.level] || "#6b7280" }}
                    >
                      {log.level.slice(0, 1).toUpperCase()}
                    </span>
                    <span className="log-msg">{log.message}</span>
                    {log.duration_ms && (
                      <span className="log-duration">{log.duration_ms.toFixed(0)}ms</span>
                    )}
                  </div>
                ))
              )}
            </div>
          </div>
        </div>
      </header>

      <nav className="main-nav">
        <div className="nav-inner">
          {navItems.map((item) => {
            const isDisabled = item.requiresResult && !hasResult;
            const isActive = location.pathname === item.path;
            return isDisabled ? (
              <span key={item.path} className="nav-item disabled">
                {item.label}
              </span>
            ) : (
              <Link
                key={item.path}
                to={item.path}
                className={`nav-item ${isActive ? "active" : ""}`}
              >
                {item.label}
              </Link>
            );
          })}
        </div>
      </nav>

      <main className="main-column">{children}</main>

      <footer className="footer">
        <p>Tongji University · AutoTestDesign · Intelligent Test Design Platform</p>
      </footer>
    </div>
  );
}
