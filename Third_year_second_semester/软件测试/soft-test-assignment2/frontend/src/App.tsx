import { useState } from "react";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import type { RunResponse, ReviewSuggestion } from "./types";
import Layout from "./components/Layout";
import InputPage from "./pages/InputPage";
import OverviewPage from "./pages/OverviewPage";
import StructuredPage from "./pages/StructuredPage";
import RiskPage from "./pages/RiskPage";
import BlackboxPage from "./pages/BlackboxPage";
import WhiteboxPage from "./pages/WhiteboxPage";
import ReviewPage from "./pages/ReviewPage";
import JsonPage from "./pages/JsonPage";
import "./App.css";

export default function App() {
  const [result, setResult] = useState<RunResponse | null>(null);
  const [useLlm, setUseLlm] = useState(true);
  const [suggestions, setSuggestions] = useState<ReviewSuggestion[]>([]);
  const [overallAssessment, setOverallAssessment] = useState<string>("");
  const [reviewLoading, setReviewLoading] = useState(false);

  const hasResult = result !== null;

  // Clear review suggestions when result is cleared
  const handleSetResult = (newResult: RunResponse | null) => {
    setResult(newResult);
    if (!newResult) {
      setSuggestions([]);
      setOverallAssessment("");
      setReviewLoading(false);
    }
  };

  return (
    <BrowserRouter>
      <Layout hasResult={hasResult}>
        <Routes>
          <Route path="/" element={<InputPage setResult={handleSetResult} setUseLlm={setUseLlm} />} />
          <Route
            path="/overview"
            element={
              result ? (
                <OverviewPage artifact={result.artifact} suiteName={result.suite_name} />
              ) : (
                <Navigate to="/" replace />
              )
            }
          />
          <Route
            path="/structured"
            element={
              result ? (
                <StructuredPage artifact={result.artifact} />
              ) : (
                <Navigate to="/" replace />
              )
            }
          />
          <Route
            path="/risk"
            element={
              result ? (
                <RiskPage artifact={result.artifact} />
              ) : (
                <Navigate to="/" replace />
              )
            }
          />
          <Route
            path="/blackbox"
            element={
              result ? (
                <BlackboxPage artifact={result.artifact} />
              ) : (
                <Navigate to="/" replace />
              )
            }
          />
          <Route
            path="/whitebox"
            element={
              result ? (
                <WhiteboxPage artifact={result.artifact} />
              ) : (
                <Navigate to="/" replace />
              )
            }
          />
          <Route
            path="/review"
            element={
              result ? (
                <ReviewPage
                  artifact={result.artifact}
                  suiteName={result.suite_name}
                  suggestions={suggestions}
                  overallAssessment={overallAssessment}
                  loading={reviewLoading}
                  setSuggestions={setSuggestions}
                  setOverallAssessment={setOverallAssessment}
                  setLoading={setReviewLoading}
                />
              ) : (
                <Navigate to="/" replace />
              )
            }
          />
          <Route
            path="/json"
            element={
              result ? (
                <JsonPage result={result} />
              ) : (
                <Navigate to="/" replace />
              )
            }
          />
        </Routes>
      </Layout>
    </BrowserRouter>
  );
}
