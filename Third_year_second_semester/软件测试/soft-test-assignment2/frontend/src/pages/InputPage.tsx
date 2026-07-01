import { useCallback, useMemo, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import type { ReqRow, RunResponse } from "../types";
import "./InputPage.css";

const SAMPLE_TXT = `REQ-001: User registration must require username, email, and password; username length 3-32 characters, letters, digits, and underscore only.
REQ-002: Password length 8-128 characters, must include uppercase, lowercase, digit, and special character.
REQ-003: Email must pass standard format validation, including @ symbol and a valid domain suffix.
REQ-004: After 5 consecutive failed login attempts, lock the account for 15 minutes; login and password change prohibited during lock.
REQ-005: Logged-in users may change password; must provide current correct password; new password must differ from old password.
REQ-006: Session expires automatically 30 minutes after last request; protected endpoints require re-login after expiry.
REQ-007: On logout, session is cleared immediately; same credentials cannot re-login within 5 minutes.
REQ-008: Admin may manually unlock locked accounts; failed login counter resets to zero after unlock.
REQ-009: After 3 consecutive wrong passwords, send a security warning email to the user.
REQ-010: Same account allows at most 3 active sessions; exceeding limit auto-logs out the earliest session.`;

const SAMPLE_CSV = `id,text
REQ-001,User registration must require username email and password; username length 3-32 characters letters digits and underscore only.
REQ-002,Password length 8-128 characters must include uppercase lowercase digit and special character.
REQ-003,Email must pass standard format validation including @ symbol and valid domain suffix.
REQ-004,After 5 consecutive failed login attempts lock account for 15 minutes; login and password change prohibited during lock.
REQ-005,Logged-in users may change password; must provide current correct password; new password must differ from old password.
REQ-006,Session expires automatically 30 minutes after last request; protected endpoints require re-login after expiry.
REQ-007,On logout session cleared immediately; same credentials cannot re-login within 5 minutes.
REQ-008,Admin may manually unlock locked accounts; failed login counter resets to zero after unlock.
REQ-009,After 3 consecutive wrong passwords send security warning email to user.
REQ-010,Same account allows at most 3 active sessions; exceeding limit auto-logs out earliest session.`;

const SAMPLE_JSON = `{
  "requirements": [
    {"id": "REQ-001", "text": "User registration must require username, email, and password; username length 3-32 characters, letters, digits, and underscore only."},
    {"id": "REQ-002", "text": "Password length 8-128 characters, must include uppercase, lowercase, digit, and special character."},
    {"id": "REQ-003", "text": "Email must pass standard format validation, including @ symbol and a valid domain suffix."},
    {"id": "REQ-004", "text": "After 5 consecutive failed login attempts, lock the account for 15 minutes; login and password change prohibited during lock."},
    {"id": "REQ-005", "text": "Logged-in users may change password; must provide current correct password; new password must differ from old password."},
    {"id": "REQ-006", "text": "Session expires automatically 30 minutes after last request; protected endpoints require re-login after expiry."},
    {"id": "REQ-007", "text": "On logout, session is cleared immediately; same credentials cannot re-login within 5 minutes."},
    {"id": "REQ-008", "text": "Admin may manually unlock locked accounts; failed login counter resets to zero after unlock."},
    {"id": "REQ-009", "text": "After 3 consecutive wrong passwords, send a security warning email to the user."},
    {"id": "REQ-010", "text": "Same account allows at most 3 active sessions; exceeding limit auto-logs out the earliest session."}
  ]
}`;

function parseTextToRows(text: string): ReqRow[] {
  return text
    .split(/\r?\n/)
    .map((l) => l.trim())
    .filter((l) => l && !l.startsWith("#"))
    .map((line, i) => {
      const idx = line.indexOf(":");
      if (idx > 0) {
        const id = line.slice(0, idx).trim();
        const body = line.slice(idx + 1).trim();
        return { id, text: body };
      }
      return { id: `REQ-${String(i + 1).padStart(3, "0")}`, text: line };
    });
}

function parseCsvToRows(content: string): ReqRow[] {
  const lines = content.split(/\r?\n/).filter((l) => l.trim());
  if (lines.length < 2) return [{ id: "REQ-001", text: "" }];
  const header = lines[0].split(",").map((h) => h.trim().toLowerCase());
  const idCol = header.indexOf("id");
  const textCol = Math.max(header.indexOf("text"), header.indexOf("description"));
  const ic = idCol >= 0 ? idCol : 0;
  const tc = textCol >= 0 ? textCol : 1;
  const rows: ReqRow[] = [];
  for (let i = 1; i < lines.length; i++) {
    const cells = splitCsvLine(lines[i]);
    const id = (cells[ic] ?? "").trim();
    const text = (cells[tc] ?? "").trim();
    if (!id && !text) continue;
    rows.push({ id: id || `ROW-${i}`, text });
  }
  return rows.length ? rows : [{ id: "REQ-001", text: "" }];
}

function parseJsonToRows(content: string): ReqRow[] {
  try {
    const data = JSON.parse(content);
    const reqs = data.requirements || data;
    if (Array.isArray(reqs)) {
      return reqs.map((r: { id?: string; text?: string }, i: number) => ({
        id: r.id || `REQ-${String(i + 1).padStart(3, "0")}`,
        text: r.text || "",
      }));
    }
  } catch {
    // Parse failed
  }
  return [{ id: "REQ-001", text: "" }];
}

function splitCsvLine(line: string): string[] {
  const out: string[] = [];
  let cur = "";
  let q = false;
  for (let i = 0; i < line.length; i++) {
    const c = line[i];
    if (c === '"') {
      if (q && line[i + 1] === '"') {
        cur += '"';
        i++;
      } else q = !q;
    } else if (c === "," && !q) {
      out.push(cur);
      cur = "";
    } else cur += c;
  }
  out.push(cur);
  return out;
}

function escapeCsvField(s: string): string {
  if (/[",\n\r]/.test(s)) return `"${s.replace(/"/g, '""')}"`;
  return s;
}

function rowsToText(rows: ReqRow[]): string {
  return rows
    .filter((r) => r.id.trim() || r.text.trim())
    .map((r) => `${r.id.trim() || "REQ"}: ${r.text.trim()}`)
    .join("\n");
}

function rowsToCsv(rows: ReqRow[]): string {
  const body = rows
    .filter((r) => r.id.trim() || r.text.trim())
    .map((r) => `${escapeCsvField(r.id.trim() || "REQ")},${escapeCsvField(r.text.trim())}`)
    .join("\n");
  return `id,text\n${body}`;
}

function rowsToJson(rows: ReqRow[]): string {
  const requirements = rows
    .filter((r) => r.id.trim() || r.text.trim())
    .map((r) => ({ id: r.id.trim() || "REQ", text: r.text.trim() }));
  return JSON.stringify({ requirements }, null, 2);
}

function serializeForPipeline(mode: "text" | "csv" | "json", editSurface: "visual" | "raw", content: string, rows: ReqRow[]): string {
  if (editSurface === "visual") {
    if (mode === "csv") return rowsToCsv(rows);
    if (mode === "json") return rowsToJson(rows);
    return rowsToText(rows);
  }
  return content;
}

interface InputPageProps {
  setResult: (result: RunResponse | null) => void;
  setUseLlm: (useLlm: boolean) => void;
}

export default function InputPage({ setResult, setUseLlm }: InputPageProps) {
  const navigate = useNavigate();
  const fileRef = useRef<HTMLInputElement>(null);
  const [mode, setMode] = useState<"text" | "csv" | "json">("text");
  const [editSurface, setEditSurface] = useState<"visual" | "raw">("visual");
  const [suiteName, setSuiteName] = useState("login_suite_demo");
  const [useLlmLocal, setUseLlmLocal] = useState(true);
  const [content, setContent] = useState(SAMPLE_TXT);
  const [rows, setRows] = useState<ReqRow[]>(() => parseTextToRows(SAMPLE_TXT));
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const syncRowsFromContent = useCallback(() => {
    if (mode === "csv") setRows(parseCsvToRows(content));
    else if (mode === "json") setRows(parseJsonToRows(content));
    else setRows(parseTextToRows(content));
  }, [content, mode]);

  const syncContentFromRows = useCallback(() => {
    if (mode === "csv") setContent(rowsToCsv(rows));
    else if (mode === "json") setContent(rowsToJson(rows));
    else setContent(rowsToText(rows));
  }, [mode, rows]);

  const handleEditSurface = (next: "visual" | "raw") => {
    if (next === editSurface) return;
    if (next === "raw") syncContentFromRows();
    else syncRowsFromContent();
    setEditSurface(next);
  };

  async function runPipeline() {
    setLoading(true);
    setError(null);
    setResult(null);
    const payloadContent = serializeForPipeline(mode, editSurface, content, rows);
    try {
      const res = await fetch("/api/pipeline/run", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          content: payloadContent,
          mode,
          suite_name: suiteName,
          use_llm: useLlmLocal,
          output_language: "en",
        }),
      });
      const text = await res.text();
      if (!res.ok) {
        let msg = text || res.statusText;
        try {
          const j = JSON.parse(text) as { detail?: unknown };
          if (j.detail) msg = typeof j.detail === "string" ? j.detail : JSON.stringify(j.detail);
        } catch {
          /* keep */
        }
        throw new Error(msg);
      }
      const data = JSON.parse(text) as RunResponse;
      setResult(data);
      setUseLlm(useLlmLocal);
      navigate("/overview");
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    } finally {
      setLoading(false);
    }
  }

  async function onUploadFile(f: File) {
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      const q = new URLSearchParams({
        suite_name: suiteName,
        use_llm: String(useLlmLocal),
        output_language: "en",
      });
      const res = await fetch(`/api/pipeline/upload?${q}`, {
        method: "POST",
        body: (() => {
          const fd = new FormData();
          fd.append("file", f);
          return fd;
        })(),
      });
      const text = await res.text();
      if (!res.ok) {
        let msg = text || res.statusText;
        try {
          const j = JSON.parse(text) as { detail?: unknown };
          if (j.detail) msg = typeof j.detail === "string" ? j.detail : JSON.stringify(j.detail);
        } catch {
          /* keep */
        }
        throw new Error(msg);
      }
      const data = JSON.parse(text) as RunResponse;
      setResult(data);
      setUseLlm(useLlmLocal);
      navigate("/overview");
      const raw = await f.text();
      const isCsv = f.name.toLowerCase().endsWith(".csv");
      const isJson = f.name.toLowerCase().endsWith(".json");
      if (isCsv) {
        setMode("csv");
        setContent(raw);
        setRows(parseCsvToRows(raw));
      } else if (isJson) {
        setMode("json");
        setContent(raw);
        setRows(parseJsonToRows(raw));
      } else {
        setMode("text");
        setContent(raw);
        setRows(parseTextToRows(raw));
      }
      setEditSurface("visual");
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    } finally {
      setLoading(false);
      if (fileRef.current) fileRef.current.value = "";
    }
  }

  const loadSample = () => {
    if (mode === "csv") {
      setContent(SAMPLE_CSV);
      setRows(parseCsvToRows(SAMPLE_CSV));
    } else if (mode === "json") {
      setContent(SAMPLE_JSON);
      setRows(parseJsonToRows(SAMPLE_JSON));
    } else {
      setContent(SAMPLE_TXT);
      setRows(parseTextToRows(SAMPLE_TXT));
    }
    setEditSurface("visual");
  };

  const addRow = () => {
    setRows((prev) => [...prev, { id: `REQ-${Date.now().toString(36)}`, text: "" }]);
  };

  const removeRow = (index: number) => {
    setRows((prev) => prev.filter((_, i) => i !== index));
  };

  const updateRow = (index: number, patch: Partial<ReqRow>) => {
    setRows((prev) => prev.map((r, i) => (i === index ? { ...r, ...patch } : r)));
  };

  const moveRow = (index: number, dir: -1 | 1) => {
    setRows((prev) => {
      const j = index + dir;
      if (j < 0 || j >= prev.length) return prev;
      const next = [...prev];
      [next[index], next[j]] = [next[j], next[index]];
      return next;
    });
  };

  return (
    <section className="card glass elevate">
      <div className="section-head">
        <div>
          <h2 className="card-title">Requirement Input</h2>
          <p className="card-sub">Maintain entries in the table, or switch to raw view to edit the full text directly.</p>
        </div>
      </div>

      <div className="row">
        <div className="field">
          <label htmlFor="mode">Export format (submitted to backend)</label>
          <select
            id="mode"
            value={mode}
            onChange={(e) => {
              const m = e.target.value as "text" | "csv" | "json";
              setMode(m);
              if (m === "csv") {
                setContent(SAMPLE_CSV);
                setRows(parseCsvToRows(SAMPLE_CSV));
              } else if (m === "json") {
                setContent(SAMPLE_JSON);
                setRows(parseJsonToRows(SAMPLE_JSON));
              } else {
                setContent(SAMPLE_TXT);
                setRows(parseTextToRows(SAMPLE_TXT));
              }
              setEditSurface("visual");
            }}
          >
            <option value="text">Text lines (recommended: each line "ID: description")</option>
            <option value="csv">CSV (header: id, text)</option>
            <option value="json">JSON（{`{"requirements": [...]}`}</option>
          </select>
        </div>
        <div className="field grow">
          <label htmlFor="suite">Suite name</label>
          <input id="suite" value={suiteName} onChange={(e) => setSuiteName(e.target.value)} placeholder="suite_name" />
        </div>
        <div className="field">
          <label htmlFor="useLlm">AI mode</label>
          <select id="useLlm" value={useLlmLocal ? "true" : "false"} onChange={(e) => setUseLlmLocal(e.target.value === "true")}>
            <option value="true">Enable LLM</option>
            <option value="false">Rule-based mode</option>
          </select>
        </div>
      </div>

      <div className="segmented" role="tablist" aria-label="Edit mode">
        <button type="button" className={editSurface === "visual" ? "seg active" : "seg"} onClick={() => handleEditSurface("visual")}>
          Table editor
        </button>
        <button type="button" className={editSurface === "raw" ? "seg active" : "seg"} onClick={() => handleEditSurface("raw")}>
          Raw text
        </button>
      </div>

      {editSurface === "visual" ? (
        <div className="req-editor">
          <div className="req-toolbar">
            <button type="button" className="btn ghost sm" onClick={loadSample}>
              Load sample
            </button>
            <button type="button" className="btn ghost sm" onClick={addRow}>
              Add row
            </button>
            <button
              type="button"
              className="btn ghost sm danger-outline"
              onClick={() => {
                if (confirm("Clear all requirements in the table?")) setRows([{ id: "REQ-001", text: "" }]);
              }}
            >
              Clear
            </button>
          </div>
          <div className="req-table-head">
            <span className="col-id">ID</span>
            <span className="col-text">Description</span>
            <span className="col-actions">Order</span>
          </div>
          <ul className="req-list">
            {rows.map((row, index) => (
              <li key={`${row.id}-${index}`} className="req-row">
                <input
                  className="req-id-input"
                  value={row.id}
                  onChange={(e) => updateRow(index, { id: e.target.value })}
                  placeholder="REQ-xxx"
                  aria-label={`Requirement ID ${index + 1}`}
                />
                <textarea
                  className="req-text-input"
                  value={row.text}
                  onChange={(e) => updateRow(index, { text: e.target.value })}
                  placeholder="Requirement description…"
                  rows={2}
                  aria-label={`Requirement description ${index + 1}`}
                />
                <div className="req-row-actions">
                  <button type="button" className="icon-btn" title="Move up" disabled={index === 0} onClick={() => moveRow(index, -1)}>
                    ↑
                  </button>
                  <button type="button" className="icon-btn" title="Move down" disabled={index === rows.length - 1} onClick={() => moveRow(index, 1)}>
                    ↓
                  </button>
                  <button type="button" className="icon-btn danger" title="Delete" onClick={() => removeRow(index)}>
                    ×
                  </button>
                </div>
              </li>
            ))}
          </ul>
        </div>
      ) : (
        <div className="field flush-top">
          <label htmlFor="content">Raw content</label>
          <textarea id="content" value={content} onChange={(e) => setContent(e.target.value)} spellCheck={false} rows={12} />
        </div>
      )}

      <div className="actions">
        <button type="button" className="btn primary" disabled={loading} onClick={() => void runPipeline()}>
          {loading ? "Generating…" : "Run analysis"}
        </button>
        <input ref={fileRef} type="file" accept=".txt,.csv,.json,.md" className="hidden-input" onChange={(e) => e.target.files?.[0] && void onUploadFile(e.target.files[0])} />
        <button type="button" className="btn secondary" disabled={loading} onClick={() => fileRef.current?.click()}>
          Import from file
        </button>
        <span className="hint">If the service is unreachable, ensure the local backend is running.</span>
      </div>

      {error ? <div className="error">{error}</div> : null}
    </section>
  );
}
