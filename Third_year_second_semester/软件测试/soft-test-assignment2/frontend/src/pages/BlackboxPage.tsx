import type { Artifact } from "../types";
import "./BlackboxPage.css";

const TECH_LABEL: Record<string, string> = {
  equivalence_partitioning: "Equivalence Partitioning",
  boundary_value_analysis: "Boundary Value Analysis",
  decision_table: "Decision Table",
  other: "Other",
};

interface BlackboxPageProps {
  artifact: Artifact;
}

export default function BlackboxPage({ artifact }: BlackboxPageProps) {
  const cases = artifact.cases ?? [];

  return (
    <section className="card glass elevate">
      <div className="section-head">
        <h2 className="card-title">Blackbox Test Cases</h2>
        <p className="card-sub">Test cases generated using equivalence partitioning, boundary value analysis, and decision tables.</p>
      </div>

      <div className="cases-list">
        {cases.map((c) => (
          <article key={c.id} className="case-card">
            <header>
              <span className="tech">{TECH_LABEL[c.technique] ?? c.technique.replace(/_/g, " ")}</span>
              <code className="case-id">{c.id}</code>
            </header>
            <h3>{c.title}</h3>
            <ol className="steps">
              {c.steps.map((s, i) => (
                <li key={i}>{s}</li>
              ))}
            </ol>
            <p className="expected">
              <strong>Expected:</strong>
              {c.expected}
            </p>
            <p className="trace">
              <strong>Traces to:</strong>
              {c.traces_to_requirement_ids.join(", ")}
            </p>
            {Object.keys(c.test_data).length ? <pre className="test-data">{JSON.stringify(c.test_data, null, 2)}</pre> : null}
          </article>
        ))}
      </div>
    </section>
  );
}
