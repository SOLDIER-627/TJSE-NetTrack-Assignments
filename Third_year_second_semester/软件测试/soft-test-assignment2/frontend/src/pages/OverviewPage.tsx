import { useMemo } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { Artifact, WhiteboxPayload } from "../types";
import "./OverviewPage.css";

const TECH_LABEL: Record<string, string> = {
  equivalence_partitioning: "Equivalence Partitioning",
  boundary_value_analysis: "Boundary Value Analysis",
  decision_table: "Decision Table",
  other: "Other",
};

const PRI_LABEL: Record<string, string> = {
  high: "High",
  medium: "Medium",
  low: "Low",
};

const CHART_PRI = {
  high: "#c2410c",
  medium: "#b45309",
  low: "#15803d",
};

const REFERENCE_WHITEBOX: WhiteboxPayload = {
  name: "login_system_reference_fsm",
  states: ["LoggedOut", "LoggedIn", "Locked", "SessionExpired"],
  transitions: [
    { source: "LoggedOut", target: "LoggedIn", event: "submit_valid_credentials", guard: "Credentials validated" },
    { source: "LoggedOut", target: "LoggedOut", event: "submit_invalid_credentials", guard: "Failure count below threshold" },
    { source: "LoggedOut", target: "Locked", event: "account_lock_threshold_reached", guard: "Consecutive failures ≥ N" },
    { source: "LoggedIn", target: "LoggedOut", event: "logout", guard: "User-initiated logout" },
    { source: "LoggedIn", target: "SessionExpired", event: "idle_timeout", guard: "Idle exceeds session TTL" },
    { source: "SessionExpired", target: "LoggedOut", event: "session_cleared_or_redirect", guard: "Clear token / redirect to login" },
    { source: "Locked", target: "LoggedOut", event: "lock_window_elapsed", guard: "Unlock after lock window expires" },
  ],
  coverage_criterion: "Full state coverage: S1–S3 visit LoggedIn / Locked / SessionExpired; S4 reinforces LoggedOut self-loop",
  sequences: [
    {
      name: "S1 — Successful login and logout (covers LoggedOut ↔ LoggedIn)",
      events: ["submit_valid_credentials", "logout"],
      visited_states_in_order: ["LoggedOut", "LoggedIn", "LoggedOut"],
      rationale: "Verify basic authentication and logout loop",
    },
    {
      name: "S2 — Account lock and unlock (covers Locked)",
      events: ["account_lock_threshold_reached", "lock_window_elapsed"],
      visited_states_in_order: ["LoggedOut", "Locked", "LoggedOut"],
      rationale: "Exercise failure lock and time-window unlock policy",
    },
    {
      name: "S3 — Session idle timeout (covers SessionExpired)",
      events: ["submit_valid_credentials", "idle_timeout", "session_cleared_or_redirect"],
      visited_states_in_order: ["LoggedOut", "LoggedIn", "SessionExpired", "LoggedOut"],
      rationale: "Verify session lifecycle and re-login entry point",
    },
    {
      name: "S4 — Supplement: invalid credentials stay logged out",
      events: ["submit_invalid_credentials"],
      visited_states_in_order: ["LoggedOut", "LoggedOut"],
      rationale: "Negative path does not introduce illegal state transitions",
    },
  ],
};

function resolveWhitebox(artifact: Artifact): { payload: WhiteboxPayload; fromServer: boolean } {
  const w = artifact.whitebox;
  if (w && Array.isArray(w.states) && w.states.length > 0 && Array.isArray(w.transitions) && w.transitions.length > 0) {
    return { payload: w, fromServer: true };
  }
  return { payload: REFERENCE_WHITEBOX, fromServer: false };
}

interface OverviewPageProps {
  artifact: Artifact;
  suiteName: string;
}

export default function OverviewPage({ artifact, suiteName }: OverviewPageProps) {
  const risks = artifact.risks ?? [];
  const cases = artifact.cases ?? [];
  const { payload: wb, fromServer: wbFromServer } = resolveWhitebox(artifact);

  const stats = useMemo(() => {
    const wb = resolveWhitebox(artifact).payload;
    return {
      reqs: (artifact.structured_requirements ?? []).length,
      cases: (artifact.cases ?? []).length,
      risks: (artifact.risks ?? []).length,
      transitions: wb.transitions.length,
      wbSequences: wb.sequences.length,
    };
  }, [artifact]);

  const prioData = useMemo(() => {
    const m: Record<string, number> = { high: 0, medium: 0, low: 0 };
    for (const r of risks) {
      const k = r.test_priority in m ? r.test_priority : "medium";
      m[k] = (m[k] ?? 0) + 1;
    }
    return (["high", "medium", "low"] as const)
      .filter((k) => m[k] > 0)
      .map((k) => ({
        name: PRI_LABEL[k] ?? k,
        value: m[k],
        key: k,
      }));
  }, [risks]);

  const techData = useMemo(() => {
    const m: Record<string, number> = {};
    for (const c of cases) {
      m[c.technique] = (m[c.technique] ?? 0) + 1;
    }
    return Object.entries(m).map(([k, v]) => ({
      name: TECH_LABEL[k] ?? k.replace(/_/g, " "),
      count: v,
      key: k,
    }));
  }, [cases]);

  const riskScoreData = useMemo(() => {
    return [...risks]
      .sort((a, b) => b.risk_score - a.risk_score)
      .map((r) => ({
        id: r.requirement_id,
        score: r.risk_score,
        full: r.requirement_id,
      }));
  }, [risks]);

  const inputHeat = useMemo(() => {
    const structured = artifact.structured_requirements ?? [];
    const tally: Record<string, number> = {};
    for (const s of structured) {
      for (const inp of s.inputs) {
        tally[inp] = (tally[inp] ?? 0) + 1;
      }
    }
    return Object.entries(tally).map(([name, count]) => ({ name, count }));
  }, [artifact.structured_requirements]);

  const wbOutgoingData = useMemo(() => {
    const tally: Record<string, number> = {};
    for (const t of wb.transitions) {
      tally[t.source] = (tally[t.source] ?? 0) + 1;
    }
    return Object.entries(tally).map(([state, count]) => ({ state, count }));
  }, [wb.transitions]);

  const llmUsed = artifact.meta?.llm_used;
  const llmModel = artifact.meta?.llm_model;

  return (
    <section className="card glass elevate charts-section">
      <div className="result-head">
        <div>
          <h2 className="card-title">Analysis Dashboard · {suiteName}</h2>
          <p className="card-sub tight">Statistical view based on the current generation result.</p>
        </div>
        <div className="stat-chips subtle">
          <span>{stats.reqs} requirements</span>
          <span>{stats.cases} test cases</span>
          <span>{stats.risks} risks</span>
          <span>{stats.transitions} transitions</span>
          <span>{stats.wbSequences} coverage sequences</span>
          {llmUsed !== undefined && (
            <span className={llmUsed ? "llm-badge llm-on" : "llm-badge llm-off"}>
              {llmUsed ? `AI: ${llmModel || "LLM"}` : "Rule-based mode"}
            </span>
          )}
        </div>
      </div>

      <div className="charts-grid">
        <div className="chart-card">
          <h3 className="chart-title">Test Priority Distribution</h3>
          <div className="chart-body">
            {prioData.length ? (
              <ResponsiveContainer width="100%" height={240}>
                <PieChart>
                  <Pie data={prioData} dataKey="value" nameKey="name" cx="50%" cy="50%" innerRadius={52} outerRadius={72} paddingAngle={3}>
                    {prioData.map((e) => (
                      <Cell key={e.key} fill={CHART_PRI[e.key as keyof typeof CHART_PRI] ?? "#64748b"} />
                    ))}
                  </Pie>
                  <Tooltip formatter={(v: number) => [`${v} items`, "Requirements"]} />
                  <Legend />
                </PieChart>
              </ResponsiveContainer>
            ) : (
              <p className="muted small-pad">No risk entries</p>
            )}
          </div>
        </div>

        <div className="chart-card">
          <h3 className="chart-title">Blackbox Technique Case Count</h3>
          <div className="chart-body">
            {techData.length ? (
              <ResponsiveContainer width="100%" height={240}>
                <BarChart data={techData} margin={{ top: 8, right: 8, left: -12, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis dataKey="name" tick={{ fontSize: 11 }} interval={0} angle={-12} textAnchor="end" height={56} />
                  <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                  <Tooltip formatter={(v: number) => [`${v} cases`, "Test cases"]} />
                  <Bar dataKey="count" fill="#4f46e5" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <p className="muted small-pad">No test case data</p>
            )}
          </div>
        </div>

        <div className="chart-card chart-card-wide">
          <h3 className="chart-title">Requirement Risk Scores</h3>
          <div className="chart-body">
            {riskScoreData.length ? (
              <ResponsiveContainer width="100%" height={260}>
                <BarChart layout="vertical" data={riskScoreData} margin={{ top: 8, right: 16, left: 8, bottom: 8 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" horizontal={false} />
                  <XAxis type="number" domain={[0, 10]} tick={{ fontSize: 11 }} />
                  <YAxis type="category" dataKey="id" width={88} tick={{ fontSize: 10 }} />
                  <Tooltip formatter={(v: number) => [`${v} / 10`, "Risk score"]} />
                  <Bar dataKey="score" fill="#0ea5e9" radius={[0, 6, 6, 0]} barSize={14} />
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <p className="muted small-pad">No risk score data</p>
            )}
          </div>
        </div>

        <div className="chart-card chart-card-wide">
          <h3 className="chart-title">Structured Input Domain Frequency</h3>
          <div className="chart-body">
            {inputHeat.length ? (
              <ResponsiveContainer width="100%" height={260}>
                <BarChart data={inputHeat} margin={{ top: 8, right: 8, left: -12, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                  <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                  <Tooltip formatter={(v: number) => [`${v} times`, "Mentions"]} />
                  <Bar dataKey="count" fill="#059669" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <p className="muted small-pad">No input domain annotations</p>
            )}
          </div>
        </div>

        <div className="chart-card chart-card-wide whitebox-chart-card">
          <div className="chart-title-row">
            <h3 className="chart-title">Whitebox FSM · Outgoing Transitions per State</h3>
            {!wbFromServer ? <span className="badge-soft">Local reference</span> : null}
          </div>
          <p className="chart-caption muted">Abstract state transitions related to login sessions.</p>
          <div className="chart-body">
            {wbOutgoingData.length ? (
              <ResponsiveContainer width="100%" height={240}>
                <BarChart data={wbOutgoingData} margin={{ top: 8, right: 8, left: -8, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis dataKey="state" tick={{ fontSize: 10 }} interval={0} angle={-8} textAnchor="end" height={52} />
                  <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                  <Tooltip formatter={(v: number) => [`${v} transitions`, "Outgoing"]} />
                  <Bar dataKey="count" fill="#7c3aed" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <p className="muted small-pad">No transition data</p>
            )}
          </div>
        </div>
      </div>

      <div className="whitebox-highlight">
        <div className="whitebox-highlight-top">
          <div>
            <h3 className="wb-dash-title">Whitebox Behavior Model</h3>
            <p className="muted wb-dash-sub">{wb.coverage_criterion}</p>
          </div>
        </div>
        <div className="state-pills dash-pills">
          {wb.states.map((s) => (
            <span key={s} className="state-pill">
              {s}
            </span>
          ))}
        </div>
        <p className="wb-dash-meta">
          <strong>{wb.transitions.length}</strong> transitions · <strong>{wb.sequences.length}</strong> coverage sequences
          {!wbFromServer ? <span className="wb-hint"> · Currently showing frontend reference data</span> : null}
        </p>
      </div>
    </section>
  );
}
