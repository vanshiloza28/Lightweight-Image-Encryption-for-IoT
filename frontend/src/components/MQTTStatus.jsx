import React, { useEffect, useState } from "react";
import axios from "axios";

export default function MQTTStatus() {
  const [status, setStatus] = useState({ last_message: null, total_received: 0 });

  useEffect(() => {
    const fetchStatus = async () => {
      try {
        const res = await axios.get("http://localhost:5000/mqtt-status");
        setStatus(res.data);
      } catch {
        // ignore errors
      }
    };
    fetchStatus();
    const id = setInterval(fetchStatus, 5000);
    return () => clearInterval(id);
  }, []);

  const formatTime = (timeStr) => {
    if (!timeStr) return "N/A";
    try {
      const date = new Date(timeStr);
      return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' });
    } catch {
      return timeStr;
    }
  };

  return (
    <div style={{ display: "flex", flexDirection: "column", justifyContent: "space-between", height: "100%" }}>
      <div>
        <h3>MQTT Connection Status</h3>
        <p style={{ marginBottom: "20px" }}>
          Decryption node listening to the broker feed. Images published to the secure broker are dynamically processed.
        </p>
      </div>

      <div className="stats-group">
        <div className="stat-box">
          <div className="stat-label">Total Payloads Received</div>
          <div className="stat-value">{status.total_received || 0}</div>
        </div>

        <div className="stat-box" style={{ marginTop: "12px" }}>
          <div className="stat-label">Last Transmission Time</div>
          <div className="stat-value" style={{ fontSize: "1.3rem" }}>
            {formatTime(status.last_message)}
          </div>
        </div>
      </div>
    </div>
  );
}
