import threading
import time
from pathlib import Path
import os

# flexible imports
try:
    from src.net import http_server
    from src.net.http_client import send_image
except ModuleNotFoundError:
    from src.net import http_server
    from src.net.http_client import send_image


def run_flask_in_thread():
    # disable debug & reloader for threaded mode
    http_server.app.run(port=5000, debug=False, use_reloader=False)


def run_demo_http_e2e(input_path: str = "/datasets/lena.png") -> bool:
    # project root
    base_dir = Path(__file__).resolve().parents[2]
    results_dir = base_dir / "" / "results" / "network"
    if not (base_dir / "").exists():
        base_dir = Path(__file__).resolve().parents[1]
        results_dir = base_dir / "results" / "network"
    results_dir.mkdir(parents=True, exist_ok=True)

    # start server
    server_thread = threading.Thread(target=run_flask_in_thread, daemon=True)
    server_thread.start()

    time.sleep(1.0)  # give server a moment

    # send image
    send_image(input_path)

    # wait a bit for server to process
    time.sleep(1.0)

    out_file = results_dir / "http_received.png"
    success = out_file.exists()
    print(f"HTTP E2E success: {success}")
    return success


if __name__ == "__main__":
    run_demo_http_e2e("/datasets/lena.png")
