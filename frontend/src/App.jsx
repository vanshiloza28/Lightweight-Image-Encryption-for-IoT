import React, { useEffect, useState } from "react";
import "./index.css";
import ImageUploader from "./components/ImageUploader";
import ImagePreview from "./components/ImagePreview";
import MetricsTable from "./components/MetricsTable";
import MetricsCharts from "./components/MetricsCharts";
import MQTTStatus from "./components/MQTTStatus";
import MQTTImage from "./components/MQTTImage";
import HistogramChart from "./components/HistogramChart";

function App() {
  const [data, setData] = useState(null);
  const [metricsHistory, setMetricsHistory] = useState([]);
  const [dark, setDark] = useState(true); // Default to dark theme as in portfolio

  useEffect(() => {
    if (dark) {
      document.body.classList.add("dark");
      document.body.classList.remove("light");
    } else {
      document.body.classList.add("light");
      document.body.classList.remove("dark");
    }
  }, [dark]);

  const addMetricsEntry = (metrics) => {
    setMetricsHistory((prev) => [...prev, { time: new Date().toISOString(), ...metrics }]);
  };

  const downloadCSV = () => {
    if (metricsHistory.length === 0) {
      alert("No metrics yet");
      return;
    }
    const keys = Object.keys(metricsHistory[0]);
    const rows = [
      keys.join(","),
      ...metricsHistory.map((row) => keys.map((k) => row[k]).join(",")),
    ];
    const blob = new Blob([rows.join("\n")], { type: "text/csv" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "metrics_history.csv";
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div>
      {/* Sticky Navigation Bar */}
      <nav className="navbar">
        <div className="nav-logo">ChaosLock</div>
        <div className="nav-links">
          <a href="#uploader" className="nav-link">Upload</a>
          {data && (
            <>
              <a href="#results" className="nav-link">Results</a>
              <a href="#analytics" className="nav-link">Analytics</a>
              <a href="#mqtt" className="nav-link">MQTT Stream</a>
            </>
          )}
          <button
            className="theme-toggle-btn"
            onClick={() => setDark((d) => !d)}
            title={dark ? "Switch to Light Mode" : "Switch to Dark Mode"}
            aria-label="Toggle Theme"
          >
            {dark ? "☀" : "🌙"}
          </button>
        </div>
      </nav>

      {/* Main Container */}
      <div className="app-container">
        {/* Header Hero Section */}
        <header className="dashboard-section" style={{ textAlign: "center", marginBottom: "40px" }}>
          <h1 style={{ fontFamily: "var(--font-serif)", fontWeight: 900 }}>
            IoT Chaos Encryption Dashboard
          </h1>
          <p style={{ marginTop: "10px", maxWidth: "600px", margin: "10px auto 0" }}>
            Real-time secure chaotic encryption analytics, histogram analysis, and live MQTT payload decryption.
          </p>
        </header>

        {/* Upload Section */}
        <section id="uploader" className="dashboard-section">
          <ImageUploader onResult={setData} addMetricsEntry={addMetricsEntry} />
        </section>

        {/* Results and Metrics Section */}
        {data && (
          <>
            <section id="results" className="dashboard-section">
              <div className="glass-card">
                <h2>Encryption Output</h2>
                <ImagePreview
                  original={data.original}
                  cipher={data.cipher}
                  decrypted={data.decrypted}
                />
              </div>

              <div className="glass-card">
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: "12px" }}>
                  <h2>Security Analysis</h2>
                  <button onClick={downloadCSV} className="btn-secondary">
                    Download Metrics CSV
                  </button>
                </div>
                <MetricsTable metrics={data.metrics} />
              </div>
            </section>

            {/* Charts & Analytics Section */}
            <section id="analytics" className="dashboard-section">
              <div className="dashboard-grid">
                <MetricsCharts lastMetrics={data.metrics} />
                <HistogramChart />
              </div>
            </section>

            {/* Live Decryption / MQTT Section */}
            <section id="mqtt" className="dashboard-section">
              <div className="glass-card">
                <h2>MQTT Decryption Feed</h2>
                <div className="dashboard-grid">
                  <MQTTStatus />
                  <MQTTImage />
                </div>
              </div>
            </section>
          </>
        )}
      </div>
    </div>
  );
}

export default App;
