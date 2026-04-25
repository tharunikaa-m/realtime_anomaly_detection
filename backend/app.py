from flask import Flask, jsonify, send_from_directory
from detector import start_detection, stop_detection, get_status
from threading import Thread
import os

app = Flask(__name__)

# Move ONE level up from backend to reach project root
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRONTEND_FOLDER = os.path.join(BASE_DIR, 'frontend')

detector_thread = None


@app.route('/')
def serve_index():
    return send_from_directory(FRONTEND_FOLDER, 'index.html')


@app.route('/<path:filename>')
def serve_static(filename):
    return send_from_directory(FRONTEND_FOLDER, filename)


@app.route('/start', methods=['GET'])
def start_sniffing():
    global detector_thread
    if detector_thread is None or not detector_thread.is_alive():
        detector_thread = Thread(target=start_detection)
        detector_thread.daemon = True
        detector_thread.start()
        return "Sniffing started", 200
    else:
        return "Sniffing already running", 200


@app.route('/stop', methods=['GET'])
def stop_sniffing():
    stop_detection()
    return "Sniffing stopped", 200


@app.route('/status', methods=['GET'])
def check_status():
    return jsonify(get_status()), 200


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)