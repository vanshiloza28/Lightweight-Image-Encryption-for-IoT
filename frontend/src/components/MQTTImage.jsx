import React, { useEffect, useState } from "react";
import axios from "axios";

export default function MQTTImage() {
  const [img, setImg] = useState(null);

  const fetchImg = async () => {
    try {
      const res = await axios.get("http://localhost:5000/mqtt-image");
      if (res.data.image) setImg(res.data.image);
    } catch {
      // ignore if no image
    }
  };

  useEffect(() => {
    // Initial fetch trigger
    fetch(`http://localhost:5000/mqtt-image?t=${Date.now()}`).catch(() => {});
    const id = setInterval(fetchImg, 400); // Refresh feed regularly
    return () => clearInterval(id);
  }, []);

  return (
    <div className="mqtt-feed-card" style={{ width: "100%" }}>
      <h3 style={{ alignSelf: "flex-start" }}>MQTT Decrypted Live Feed</h3>
      {img ? (
        <img
          src={img}
          alt="MQTT Decrypted Frame"
          className="mqtt-feed-img"
        />
      ) : (
        <div
          className="image-card-empty"
          style={{ width: "100%", maxWidth: "360px", marginTop: "16px" }}
        >
          Awaiting MQTT broker payloads...
        </div>
      )}
    </div>
  );
}
