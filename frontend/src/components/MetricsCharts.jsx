import React from "react";
import { Bar } from "react-chartjs-2";
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Tooltip,
  Legend,
} from "chart.js";

ChartJS.register(CategoryScale, LinearScale, BarElement, Tooltip, Legend);

export default function MetricsCharts({ lastMetrics, isDark = true }) {
  if (!lastMetrics) return null;

  const labels = ["NPCR (%)", "UACI (%)", "Entropy (bits)"];
  const dataValues = [
    lastMetrics.NPCR || 0,
    lastMetrics.UACI || 0,
    lastMetrics.Entropy || 0,
  ];

  // Monochrome chart styling based on theme
  const textColor = isDark ? "#f5f5f5" : "#141414";
  const gridColor = isDark ? "rgba(245, 245, 245, 0.08)" : "rgba(20, 20, 20, 0.08)";
  const barBg = isDark ? "rgba(245, 245, 245, 0.7)" : "rgba(20, 20, 20, 0.7)";
  const barBorder = isDark ? "#f5f5f5" : "#141414";

  const data = {
    labels,
    datasets: [
      {
        label: "Cryptographic Strength Metrics",
        data: dataValues,
        backgroundColor: barBg,
        borderColor: barBorder,
        borderWidth: 1,
        borderRadius: 4,
      },
    ],
  };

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
        borderColor: barBorder,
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
      <h2 style={{ marginBottom: "15px" }}>Security Performance Metrics</h2>
      <div style={{ flex: 1, position: "relative" }}>
        <Bar data={data} options={options} />
      </div>
    </div>
  );
}
