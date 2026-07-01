import { useState } from "react";
import type { Artifact, BlackBoxCase, ReviewSuggestion } from "../types";
import "./ReviewPage.css";

const TECH_LABEL: Record<string, string> = {
  equivalence_partitioning: "Equivalence Partitioning",
  boundary_value_analysis: "Boundary Value Analysis",
  decision_table: "Decision Table",
  other: "Other",
};

const SEVERITY_COLORS: Record<string, string> = {
  high: "#dc2626",
  medium: "#f59e0b",
  low: "#10b981",
};

interface ReviewPageProps {
  artifact: Artifact;
  suiteName: string;
  suggestions: ReviewSuggestion[];
  overallAssessment: string;
  loading: boolean;
  setSuggestions: (suggestions: ReviewSuggestion[]) => void;
  setOverallAssessment: (assessment: string) => void;
  setLoading: (loading: boolean) => void;
}

export default function ReviewPage({
  artifact,
  suiteName,
  suggestions,
  overallAssessment,
  loading,
  setSuggestions,
  setOverallAssessment,
  setLoading,
}: ReviewPageProps) {
  const [cases, setCases] = useState<BlackBoxCase[]>(artifact.cases ?? []);
  const [editingCase, setEditingCase] = useState<string | null>(null);
  const [editForm, setEditForm] = useState<Partial<BlackBoxCase>>({});
  const [sessionId, setSessionId] = useState<string | null>(null);

  // Create session on mount
  useState(() => {
    fetch("/api/review/session", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(artifact),
    })
      .then((res) => res.json())
      .then((data) => setSessionId(data.session_id))
      .catch(() => {});
  });

  const startEdit = (c: BlackBoxCase) => {
    setEditingCase(c.id);
    setEditForm({
      title: c.title,
      steps: [...c.steps],
      test_data: { ...c.test_data },
      expected: c.expected,
    });
  };

  const cancelEdit = () => {
    setEditingCase(null);
    setEditForm({});
  };

  const saveEdit = async (caseId: string) => {
    if (!sessionId) return;
    try {
      const res = await fetch(`/api/review/session/${sessionId}/case/${caseId}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(editForm),
      });
      if (res.ok) {
        setCases((prev) =>
          prev.map((c) => (c.id === caseId ? { ...c, ...editForm } : c))
        );
        setEditingCase(null);
        setEditForm({});
      }
    } catch {
      // Fallback to local update
      setCases((prev) =>
        prev.map((c) => (c.id === caseId ? { ...c, ...editForm } : c))
      );
      setEditingCase(null);
      setEditForm({});
    }
  };

  const deleteCase = async (caseId: string) => {
    if (!confirm("Delete this test case?")) return;
    if (!sessionId) {
      setCases((prev) => prev.filter((c) => c.id !== caseId));
      return;
    }
    try {
      const res = await fetch(`/api/review/session/${sessionId}/case/${caseId}`, {
        method: "DELETE",
      });
      if (res.ok) {
        setCases((prev) => prev.filter((c) => c.id !== caseId));
      }
    } catch {
      setCases((prev) => prev.filter((c) => c.id !== caseId));
    }
  };

  const fetchSuggestions = async () => {
    if (!sessionId) return;
    setLoading(true);
    try {
      const res = await fetch(`/api/review/session/${sessionId}/suggest?use_llm=true`, {
        method: "POST",
      });
      const data = await res.json();
      setSuggestions(data.suggestions || []);
      setOverallAssessment(data.overall_assessment || "");
    } catch (e) {
      console.error("Failed to fetch suggestions:", e);
    } finally {
      setLoading(false);
    }
  };

  const addStep = () => {
    setEditForm((prev) => ({
      ...prev,
      steps: [...(prev.steps || []), ""],
    }));
  };

  const updateStep = (index: number, value: string) => {
    setEditForm((prev) => ({
      ...prev,
      steps: (prev.steps || []).map((s, i) => (i === index ? value : s)),
    }));
  };

  const removeStep = (index: number) => {
    setEditForm((prev) => ({
      ...prev,
      steps: (prev.steps || []).filter((_, i) => i !== index),
    }));
  };

  return (
    <section className="card glass elevate">
      <div className="section-head">
        <div>
          <h2 className="card-title">Interactive Review</h2>
          <p className="card-sub">Edit test cases, request AI suggestions, and export the review report.</p>
        </div>
        <div className="review-actions">
          <button
            type="button"
            className="btn secondary"
            onClick={fetchSuggestions}
            disabled={loading}
          >
            {loading ? "Requesting…" : "AI Suggestions"}
          </button>
          <a
            className="btn primary"
            href={`/api/artifacts/download/${encodeURIComponent(suiteName)}/json`}
            target="_blank"
            rel="noreferrer"
          >
            Download Report
          </a>
        </div>
      </div>

      {/* AI Suggestions */}
      {suggestions.length > 0 && (
        <div className="suggestions-panel">
          <h3>AI Improvement Suggestions</h3>
          {overallAssessment && (
            <p className="overall-assessment">{overallAssessment}</p>
          )}
          <ul className="suggestions-list">
            {suggestions.map((s, i) => (
              <li key={i} className={`suggestion-item severity-${s.severity}`}>
                <span
                  className="suggestion-severity"
                  style={{ backgroundColor: SEVERITY_COLORS[s.severity] || "#64748b" }}
                >
                  {s.severity}
                </span>
                <span className="suggestion-type">{s.type}</span>
                <span className="suggestion-target">{s.target_id}</span>
                <p className="suggestion-desc">{s.description}</p>
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Case List */}
      <div className="cases-list review-cases">
        {cases.map((c) => (
          <article key={c.id} className="case-card review-card">
            {editingCase === c.id ? (
              // Edit Mode
              <div className="edit-form">
                <div className="edit-field">
                  <label>Title</label>
                  <input
                    value={editForm.title || ""}
                    onChange={(e) => setEditForm({ ...editForm, title: e.target.value })}
                  />
                </div>
                <div className="edit-field">
                  <label>Steps</label>
                  <div className="steps-editor">
                    {(editForm.steps || []).map((s, i) => (
                      <div key={i} className="step-row">
                        <input
                          value={s}
                          onChange={(e) => updateStep(i, e.target.value)}
                          placeholder={`Step ${i + 1}`}
                        />
                        <button type="button" className="icon-btn danger" onClick={() => removeStep(i)}>
                          ×
                        </button>
                      </div>
                    ))}
                    <button type="button" className="btn ghost sm" onClick={addStep}>
                      + Add step
                    </button>
                  </div>
                </div>
                <div className="edit-field">
                  <label>Expected result</label>
                  <textarea
                    value={editForm.expected || ""}
                    onChange={(e) => setEditForm({ ...editForm, expected: e.target.value })}
                    rows={3}
                  />
                </div>
                <div className="edit-actions">
                  <button type="button" className="btn primary sm" onClick={() => saveEdit(c.id)}>
                    Save
                  </button>
                  <button type="button" className="btn ghost sm" onClick={cancelEdit}>
                    Cancel
                  </button>
                </div>
              </div>
            ) : (
              // View Mode
              <>
                <header>
                  <span className="tech">{TECH_LABEL[c.technique] ?? c.technique}</span>
                  <code className="case-id">{c.id}</code>
                  <div className="card-actions">
                    <button type="button" className="icon-btn" onClick={() => startEdit(c)}>
                      ✎
                    </button>
                    <button type="button" className="icon-btn danger" onClick={() => deleteCase(c.id)}>
                      ×
                    </button>
                  </div>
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
              </>
            )}
          </article>
        ))}
      </div>
    </section>
  );
}
