import type { RunResponse } from "../types";
import "./JsonPage.css";

interface JsonPageProps {
  result: RunResponse;
}

export default function JsonPage({ result }: JsonPageProps) {
  const rawJson = JSON.stringify(
    { artifact: result.artifact, review_snapshot: result.review_snapshot },
    null,
    2
  );

  return (
    <section className="card glass elevate">
      <div className="section-head">
        <h2 className="card-title">Raw JSON</h2>
        <p className="card-sub">Complete analysis result and review snapshot.</p>
      </div>
      <pre className="json-block">{rawJson}</pre>
    </section>
  );
}
