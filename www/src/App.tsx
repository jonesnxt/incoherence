import { useState } from "react";

interface SegmentSimilarity {
  segment: string;
  similarity: number;
  individual_similarity: number;
}

interface AnalysisResponse {
  segments: SegmentSimilarity[];
}

function App() {
  const [text, setText] = useState("");
  const [results, setResults] = useState<SegmentSimilarity[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const analyzeText = async () => {
    if (!text.trim()) return;
    setLoading(true);
    setError(null);

    try {
      const response = await fetch("http://localhost:8000/analyze", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ sentence: text }),
      });
      if (!response.ok) throw new Error("Failed to analyze text");
      const data: AnalysisResponse = await response.json();
      setResults(data.segments);
    } catch (err) {
      setError(err instanceof Error ? err.message : "An error occurred");
    } finally {
      setLoading(false);
    }
  };

  const getChange = (index: number) => {
    if (index === 0) return null;
    return results[index].similarity - results[index - 1].similarity;
  };

  return (
    <div className="h-screen flex gap-6 p-6">
      {/* Left column - Input */}
      <div className="w-1/2 flex flex-col">
        <textarea
          className="flex-1 w-full p-3 border border-gray-300 rounded-md focus:outline-none focus:border-gray-400 resize-none text-md"
          value={text}
          onChange={(e) => setText(e.target.value)}
          placeholder="Enter a prompt to analyze..."
        />
        <button
          className="mt-3 px-5 py-2 bg-gray-800 text-white rounded-md hover:bg-gray-700 disabled:opacity-50 disabled:hover:bg-gray-800"
          onClick={analyzeText}
          disabled={loading || !text.trim()}
        >
          {loading ? "Analyzing..." : "Analyze"}
        </button>
        {error && <p className="mt-3 text-red-500">{error}</p>}
      </div>

      {/* Right column - Results */}
      <div className="w-1/2 flex flex-col overflow-hidden">
        <h2 className="text-lg font-medium mb-3">Results</h2>
        {results.length > 0 ? (
          <>
            <div className="flex gap-4 text-xs text-gray-500 mb-2 px-3">
              <span className="flex-1">Sentence</span>
              <span
                className="w-20 text-right"
                title="How similar this sentence alone is to the full passage"
              >
                Individual
              </span>
              <span className="w-16 text-right">Change</span>
            </div>
            <ul className="space-y-2 overflow-y-auto flex-1">
              {results.map((item, index) => {
                const change = getChange(index);
                const changePercent = change !== null ? change * 100 : null;

                // Individual score colors: <50% = red, 50-70% = amber, 70-80% = neutral, >80% = green
                const individualPercent = item.individual_similarity * 100;
                const individualColorClass =
                  individualPercent < 50
                    ? "text-red-600"
                    : individualPercent >= 80
                    ? "text-green-600"
                    : individualPercent >= 70
                    ? "text-gray-500"
                    : "text-amber-600";

                // Change text color: >= 1% = green, 0-1% = neutral, < 0% = red
                const changeColorClass =
                  changePercent === null
                    ? "text-gray-500"
                    : changePercent >= 1
                    ? "text-green-600"
                    : changePercent < 0
                    ? "text-red-600"
                    : "text-gray-500";

                return (
                  <li
                    key={index}
                    className="p-3 rounded-md border border-gray-200 bg-gray-50"
                  >
                    <div className="flex justify-between items-start gap-4">
                      <span className="flex-1 text-gray-900">
                        {item.segment}
                      </span>
                      <div className="flex gap-4 text-sm shrink-0">
                        <span
                          className={`w-20 text-right ${individualColorClass}`}
                          title="Individual sentence similarity to full passage"
                        >
                          {individualPercent.toFixed(1)}%
                        </span>
                        <span className={`w-16 text-right ${changeColorClass}`}>
                          {changePercent === null
                            ? "—"
                            : `${
                                changePercent >= 0 ? "+" : ""
                              }${changePercent.toFixed(1)}%`}
                        </span>
                      </div>
                    </div>
                  </li>
                );
              })}
            </ul>
          </>
        ) : (
          <p className="text-gray-400 text-sm">
            No results yet. Enter text and click Analyze.
          </p>
        )}
      </div>
    </div>
  );
}

export default App;
