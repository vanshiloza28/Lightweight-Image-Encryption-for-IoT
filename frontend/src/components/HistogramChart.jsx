import React, { useEffect, useState } from "react";
import axios from "axios";
import { Line } from "react-chartjs-2";
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  LineElement,
  PointElement,
  Legend,
  Tooltip,
} from "chart.js";

ChartJS.register(CategoryScale, LinearScale, LineElement, PointElement, Legend, Tooltip);

export default function HistogramChart({ isDark = true }) {
  const [data, setData] = useState(null);
  const [activeChannel, setActiveChannel] = useState("R");

  const fetchHistogram = async () => {
    try {
      const res = await axios.get("http://localhost:5000/histogram");
      setData(res.data);
    } catch {
      // no image uploaded yet
    }
  };

  useEffect(() => {
    fetchHistogram();
  }, []);

  if (!data) return null;

  const channels = ["R", "G", "B"];
  
  // Theme colors
  const textColor = isDark ? "#f5f5f5" : "#141414";
  const gridColor = isDark ? "rgba(245, 245, 245, 0.08)" : "rgba(20, 20, 20, 0.08)";
  const originalColor = "rgba(128, 128, 128, 0.6)"; // Solid Gray
  const cipherColor = isDark ? "#ffffff" : "#000000"; // Solid Black/White

  const chartFor = (c) => ({
    labels: Array.from({ length: 256 }, (_, i) => i),
    datasets: [
      {
        label: `Original ${c} Channel`,
        data: data.original[c],
        borderColor: originalColor,
        borderWidth: 2,
        fill: false,
        pointRadius: 0,
        pointHoverRadius: 4,
      },
      {
        label: `Cipher ${c} Channel`,
        data: data.cipher[c],
        borderColor: cipherColor,
        borderWidth: 1.5,
        borderDash: [4, 4],
        fill: false,
        pointRadius: 0,
        pointHoverRadius: 4,
      },
    ],
  });

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        labels: {
          color: textColor,
          font: {
            family: "Inter, sans-serif",
            size: 11,
          },
        },
      },
      tooltip: {
        backgroundColor: isDark ? "#1e1e1e" : "#e6e6e2",
        titleColor: textColor,
        bodyColor: textColor,
        borderColor: cipherColor,
        borderWidth: 1,
      },
    },
    scales: {
      x: {
        grid: {
          color: gridColor,
        },
        ticks: {
          color: textColor,
          font: {
            family: "Inter, sans-serif",
          },
        },
      },
      y: {
        beginAtZero: true,
        grid: {
          color: gridColor,
        },
        ticks: {
          color: textColor,
          font: {
            family: "Inter, sans-serif",
          },
        },
      },
    },
  };

  return (
    <div className="glass-card" style={{ display: "flex", flexDirection: "column", height: "380px" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "15px", flexWrap: "wrap", gap: "10px" }}>
        <h2 style={{ margin: 0, borderLeft: "2px solid var(--text)", paddingLeft: "12px" }}>Histogram Analysis</h2>
        
        {/* Tab triggers */}
        <div style={{ display: "flex", gap: "4px", background: "var(--bg-3)", padding: "4px", borderRadius: "8px", border: "1px solid var(--border)" }}>
          {channels.map((c) => (
            <button
              key={c}
              onClick={() => setActiveChannel(c)}
              style={{
                background: activeChannel === c ? "var(--text)" : "transparent",
                color: activeChannel === c ? "var(--bg)" : "var(--text-dim)",
                border: "none",
                padding: "4px 12px",
                borderRadius: "6px",
                fontSize: "0.8rem",
                fontWeight: 600,
                cursor: "pointer",
                transition: "var(--transition)",
              }}
            >
              {c}
            </button>
          ))}
        </div>
      </div>

      <div style={{ flex: 1, position: "relative" }}>
        <Line data={chartFor(activeChannel)} options={options} />
      </div>
    </div>
  );
}
