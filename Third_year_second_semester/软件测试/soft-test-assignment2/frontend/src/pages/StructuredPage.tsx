import type { Artifact } from "../types";
import "./StructuredPage.css";

interface StructuredPageProps {
  artifact: Artifact;
}

export default function StructuredPage({ artifact }: StructuredPageProps) {
  const requirements = artifact.structured_requirements ?? [];

  return (
    <section className="card glass elevate">
      <div className="section-head">
        <h2 className="card-title">Structured Requirements</h2>
        <p className="card-sub">Input domains, constraints, conditions, and expected actions extracted from raw requirement text.</p>
      </div>

      <div className="table-wrap soft">
        <table className="data-table">
          <thead>
            <tr>
              <th>ID</th>
              <th>Original text</th>
              <th>Inputs</th>
              <th>Constraints</th>
              <th>Conditions</th>
              <th>Expected</th>
            </tr>
          </thead>
          <tbody>
            {requirements.map((r) => (
              <tr key={r.id}>
                <td className="mono">{r.id}</td>
                <td className="text-cell">{r.text}</td>
                <td>{r.inputs.join(", ") || "—"}</td>
                <td>
                  <ul className="cell-list">
                    {r.data_ranges.map((x) => (
                      <li key={x}>{x}</li>
                    ))}
                    {!r.data_ranges.length && <li>—</li>}
                  </ul>
                </td>
                <td>
                  <ul className="cell-list">
                    {r.conditions.map((x) => (
                      <li key={x}>{x}</li>
                    ))}
                    {!r.conditions.length && <li>—</li>}
                  </ul>
                </td>
                <td>
                  <ul className="cell-list">
                    {r.expected_actions.map((x) => (
                      <li key={x}>{x}</li>
                    ))}
                    {!r.expected_actions.length && <li>—</li>}
                  </ul>
                  {r.notes && <p className="note">{r.notes}</p>}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}
