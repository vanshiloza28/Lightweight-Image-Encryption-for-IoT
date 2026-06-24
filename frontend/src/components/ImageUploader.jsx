import React, { useState, useRef } from "react";
import axios from "axios";

export default function ImageUploader({ onResult, addMetricsEntry }) {
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const fileInputRef = useRef(null);

  const upload = async (e) => {
    e.stopPropagation();
    if (!file) return alert("Choose an image first!");
    setLoading(true);

    try {
      const formData = new FormData();
      formData.append("file", file);
      const res = await axios.post("http://localhost:5000/upload", formData);
      onResult(res.data);
      if (res.data.metrics) addMetricsEntry(res.data.metrics);
    } catch {
      alert("Upload failed. Please ensure the backend is running.");
    }
    setLoading(false);
  };

  const handleContainerClick = () => {
    fileInputRef.current.click();
  };

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
    }
  };

  return (
    <div className="glass-card" style={{ padding: "40px 24px" }}>
      <h2 style={{ marginBottom: "1.5rem" }}>Secure Image Upload</h2>
      <p style={{ marginBottom: "1.5rem" }}>
        Select a high-resolution or local IoT image payload to initiate chaotic maps encryption.
      </p>
      
      <div className="file-upload-container" onClick={handleContainerClick}>
        <input
          type="file"
          ref={fileInputRef}
          onChange={handleFileChange}
          accept="image/*"
          style={{ display: "none" }}
        />
        <svg
          width="36"
          height="36"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          strokeWidth="1"
          strokeLinecap="round"
          strokeLinejoin="round"
          style={{ marginBottom: "12px", opacity: 0.6 }}
        >
          <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
          <polyline points="17 8 12 3 7 8" />
          <line x1="12" y1="3" x2="12" y2="15" />
        </svg>
        <div className="file-upload-text">
          {file ? (
            <>
              Selected: <span className="file-name-preview">{file.name}</span>
              <div style={{ fontSize: "0.75rem", marginTop: "6px", opacity: 0.6 }}>
                Click to change file
              </div>
            </>
          ) : (
            "Click to browse or select your image"
          )}
        </div>
      </div>

      <div style={{ display: "flex", justifyContent: "center", marginTop: "24px" }}>
        <button
          className="btn-premium"
          disabled={loading || !file}
          onClick={upload}
          style={{ width: "100%", maxWidth: "320px" }}
        >
          {loading ? "Encrypting Chaos..." : "Encrypt & Upload"}
        </button>
      </div>
    </div>
  );
}
