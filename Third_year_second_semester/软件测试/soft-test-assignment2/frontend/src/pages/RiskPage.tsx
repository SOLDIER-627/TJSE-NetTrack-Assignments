import type { Artifact } from "../types";
import "./RiskPage.css";

const PRI_LABEL: Record<string, string> = {
  high: "High",
  medium: "Medium",
  low: "Low",
};

interface RiskPageProps {
  artifact: Artifact;
}

export default function RiskPage({ artifact }: RiskPageProps) {
  const risks = artifact.risks ?? [];

  return (
    <section className="card glass elevate">
      <div className="section-head">
        <h2 className="card-title">Risk Assessment</h2>
        <p className="card-sub">Test risk score, priority, and rationale for each requirement.</p>
      </div>

      <div className="table-wrap soft">
        <table className="data-table">
          <thead>
            <tr>
              <th>Requirement</th>
              <th>Score</th>
              <th>Priority</th>
              <th>Rationale</th>
            </tr>
          </thead>
          <tbody>
            {risks.map((r) => (
              <tr key={r.requirement_id}>
                <td className="mono">{r.requirement_id}</td>
                <td>
                  <span className="score-badge">{r.risk_score}</span>
                </td>
                <td>
                  <span className={`prio ${r.test_priority}`}>{PRI_LABEL[r.test_priority] ?? r.test_priority}</span>
                </td>
                <td className="rationale">{r.rationale}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}
