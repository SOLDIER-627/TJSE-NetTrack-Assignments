import type { Artifact, WhiteboxPayload } from "../types";
import "./WhiteboxPage.css";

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

interface WhiteboxPageProps {
  artifact: Artifact;
}

export default function WhiteboxPage({ artifact }: WhiteboxPageProps) {
  const { payload: wb, fromServer: wbFromServer } = resolveWhitebox(artifact);

  return (
    <section className="card glass elevate">
      <div className="section-head">
        <h2 className="card-title">Whitebox State Machine</h2>
        <p className="card-sub">State transition model and coverage sequences for the login system.</p>
      </div>

      {!wbFromServer && (
        <div className="wb-banner" role="status">
          Whitebox data was not included in this response; showing the built-in reference state machine.
        </div>
      )}

      <div className="whitebox">
        <p className="cov">{wb.coverage_criterion}</p>
        <div className="state-pills">
          {wb.states.map((s) => (
            <span key={s} className="state-pill">
              {s}
            </span>
          ))}
        </div>

        <h4>Transitions</h4>
        <div className="table-wrap soft">
          <table className="data-table compact">
            <thead>
              <tr>
                <th>Source</th>
                <th>Event</th>
                <th>Target</th>
                <th>Guard</th>
              </tr>
            </thead>
            <tbody>
              {wb.transitions.map((t, i) => (
                <tr key={i}>
                  <td className="mono">{t.source}</td>
                  <td>{t.event}</td>
                  <td className="mono">{t.target}</td>
                  <td>{t.guard || "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <h4>Coverage Sequences</h4>
        <div className="sequences">
          {wb.sequences.map((seq) => (
            <div key={seq.name} className="seq-card">
              <strong>{seq.name}</strong>
              <p className="seq-rationale">{seq.rationale}</p>
              <p className="mono flow">{seq.events.join(" → ")}</p>
              <p className="muted small">State order: {seq.visited_states_in_order.join(" → ")}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
