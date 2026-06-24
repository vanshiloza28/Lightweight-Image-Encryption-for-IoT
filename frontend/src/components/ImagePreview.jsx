import React from "react";

export default function ImagePreview({ original, cipher, decrypted }) {
  const downloads = [
    { label: "Original Image", src: original, filename: "original.png" },
    { label: "Cipher Image", src: cipher, filename: "cipher.png" },
    { label: "Decrypted Image", src: decrypted, filename: "decrypted.png" },
  ];

  return (
    <div className="image-grid">
      {downloads.map(({ label, src, filename }) => (
        <div className="image-card" key={label}>
          <h3>{label}</h3>
          {src ? (
            <>
              <img src={src} alt={label} />
              <a
                href={src}
                download={filename}
                className="btn-secondary"
                style={{ width: "100%", marginTop: "8px" }}
              >
                Download {label}
              </a>
            </>
          ) : (
            <div className="image-card-empty">No Image Available</div>
          )}
        </div>
      ))}
    </div>
  );
}
