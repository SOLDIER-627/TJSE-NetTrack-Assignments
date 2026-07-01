export type StructuredRequirement = {
  id: string;
  text: string;
  inputs: string[];
  data_ranges: string[];
  conditions: string[];
  expected_actions: string[];
  notes: string;
};

export type RiskRow = {
  requirement_id: string;
  risk_score: number;
  test_priority: string;
  rationale: string;
};

export type BlackBoxCase = {
  id: string;
  technique: string;
  title: string;
  steps: string[];
  test_data: Record<string, unknown>;
  expected: string;
  traces_to_requirement_ids: string[];
};

export type WhiteboxPayload = {
  name: string;
  states: string[];
  transitions: { source: string; target: string; event: string; guard: string }[];
  coverage_criterion: string;
  sequences: {
    name: string;
    events: string[];
    visited_states_in_order: string[];
    rationale: string;
  }[];
};

export type Artifact = {
  name: string;
  meta: Record<string, unknown>;
  structured_requirements: StructuredRequirement[];
  whitebox: WhiteboxPayload | null;
  cases: BlackBoxCase[];
  risks: RiskRow[];
};

export type RunResponse = {
  suite_name: string;
  paths: { json: string; csv: string | null };
  artifact: Artifact;
  review_snapshot: unknown;
};

export type ReqRow = { id: string; text: string };

export type ReviewSuggestion = {
  type: string;
  target_id: string;
  description: string;
  severity: string;
};

export type ReviewSuggestionsResponse = {
  suggestions: ReviewSuggestion[];
  overall_assessment: string;
};
