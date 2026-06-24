import React from "react";

export default function MetricsTable({ metrics }) {
  if (!metrics) return null;

  return (
    <div style={{ marginTop: "20px" }}>
      <div className="metrics-title">Statistical & Security Analysis</div>
      <div className="metrics-table-wrapper">
        <table className="metrics-table">
          <thead>
            <tr>
              {Object.keys(metrics).map((k) => (
                <th key={k}>{k}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            <tr>
              {Object.values(metrics).map((v, i) => (
                <td key={i}>
                  {typeof v === "number" ? v.toFixed(6) : String(v)}
                </td>
              ))}
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  );
}
