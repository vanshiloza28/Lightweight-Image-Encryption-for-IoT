# ChaosLock: Lightweight IoT Image Chaotic Encryption

A high-performance, lightweight image encryption and security analytics platform designed for IoT devices. By employing low-overhead **Chaotic Maps** (Logistic and Tent maps), ChaosLock achieves high diffusion and confusion properties suitable for resource-constrained IoT architectures, complete with a professional real-time decryption dashboard and MQTT broker streaming.

---

## 🔒 Cryptographic Core & Chaotic Maps
Traditional ciphers (e.g., AES) introduce computational bottlenecks on edge devices. ChaosLock utilizes continuous chaotic sequences to generate high-entropy keystreams:
*   **Logistic Map**: $x_{n+1} = r \cdot x_n \cdot (1 - x_n)$ with chaotic parameter $r = 3.99$.
*   **Tent Map**: A piece-wise linear chaotic map offering uniform distribution and rapid state mixing, parameterized by a split point $\mu = 0.65$.

The generated keystreams are normalized, scaled, and bitwise XORed with the pixel values to execute ultra-fast encryption and decryption.

---

## 📊 Statistical Security Analytics
To ensure resilience against statistical, differential, and cipher-only attacks, the platform computes and tracks crucial security metrics:
*   **NPCR (Number of Pixels Change Rate)**: Measures resistance to differential attacks (target $\ge 99.6\%$).
*   **UACI (Unified Average Changing Intensity)**: Computes average intensity differences (target $\approx 33.4\%$).
*   **Shannon Entropy**: Calculates randomness of the ciphered image pixels (target $\approx 8.0$ bits).
*   **Adjacent Pixel Correlation**: Measures horizontal, vertical, and diagonal correlation coefficients of adjacent pixels (target $\approx 0.0$ to eliminate spatial patterns).

---

## 🌐 Dashboard & System Architecture
The platform is decoupled into a high-performance Python analysis backend and a sleek, modern React frontend:

### Backend (Python/Flask)
*   **Cryptography Engine**: High-speed numpy-based implementation of chaotic map algorithms.
*   **Histogram Analysis**: Real-time channel-specific frequency distribution analysis.
*   **MQTT Client**: Subscribes to secure broker queues to decrypt incoming IoT image streams on-the-fly.

### Frontend (React/Vite/Tailwind)
*   **Design & Theme**: A state-of-the-art monochrome (black and white) styling inspired by high-end design portfolios, supporting smooth transitions between Light and Dark mode.
*   **Glassmorphism Layout**: Translucent glass-morphic cards with backdrop blur and low-contrast borders.
*   **Interactive Analysis**: Tabbed histogram displays for R, G, and B channels alongside graphical metrics charting.
*   **MQTT Live Feed**: Real-time display of decrypted images streaming from the broker.

---

## 🛠️ Project Structure
```text
Lightweight_Image_Encryption/
├── backend/
│   ├── src/
│   │   ├── core/           # Chaotic maps encryption and decryption logic
│   │   ├── metrics/        # NPCR, UACI, Entropy, and Correlation calculations
│   │   ├── net/            # MQTT subscriber client
│   │   └── main.py         # Flask API server
│   ├── requirements.txt    # Python dependencies
│   └── run_server.sh       # Script to launch backend
├── frontend/
│   ├── src/
│   │   ├── components/     # Uploader, Previewers, Charts, and Feed modules
│   │   ├── App.jsx         # Layout and navigation entry point
│   │   ├── index.css       # Core design system and custom CSS variables
│   │   └── main.jsx        # React DOM render root
│   ├── package.json        # NPM dependencies
│   └── vite.config.js      # Vite compilation configurations
└── README.md               # Project documentation
```

---

## 🚀 Installation & Local Setup

### Prerequisite Services
Ensure you have an active MQTT broker (e.g., Mosquitto) running locally on port `1883` if testing the live streaming capabilities.

### 1. Launch the Backend
Navigate to the `backend` directory, install packages, and start the server:
```bash
cd backend
pip install -r requirements.txt
python src/main.py
```
*The Flask backend runs at `http://localhost:5000`.*

### 2. Launch the Frontend
Navigate to the `frontend` directory, install packages, and start the Vite development server:
```bash
cd frontend
npm install
npm run dev
```
*The React dashboard runs at `http://localhost:5173`.*

---

## 📸 Visual Overview
*   **Custom Drag-and-Drop Area**: Interactively select local payloads to benchmark cryptographic operations.
*   **Glassmorphic Analysis Grid**: Real-time statistical values and responsive Chart.js histograms.
*   **Monochrome Theme Control**: Instantly flip themes to align with light or dark ambient environment designs.
