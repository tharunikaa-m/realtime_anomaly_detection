
from scapy.all import sniff, IP, TCP, UDP
import pandas as pd
import joblib
import time
import os
from threading import Thread
from collections import defaultdict
from email_alert import send_email_alert

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "models", "xgboost_multiclass_model.pkl")
ENCODER_PATH = os.path.join(BASE_DIR, "models", "label_encoder.pkl")

# Load model & encoder
model = joblib.load(MODEL_PATH)
encoder = joblib.load(ENCODER_PATH)

print("✅ Model and encoder loaded successfully")

label_map = {index: label for index, label in enumerate(encoder.classes_)}
expected_features = ['Source Port', 'Destination Port', 'Fwd Packets', 'Flow Duration', 'Inbound']
your_local_ip = "192.168.22.239"

flows = defaultdict(lambda: {'first_seen': None, 'packet_count': 0})
attack_detected = False
last_email_time = 0
EMAIL_INTERVAL = 60  # seconds
current_status = "Unknown"
last_alert_time_str = "Never"
stop_flag = False  # ✅ NEW

def extract_features(packet):
    try:
        if IP not in packet or (packet[IP].src != your_local_ip and packet[IP].dst != your_local_ip):
            return None
        sport = packet.sport if (UDP in packet or TCP in packet) else 0
        dport = packet.dport if (UDP in packet or TCP in packet) else 0
        inbound = 1 if packet[IP].dst == your_local_ip else 0
        flow_key = (packet[IP].src, packet[IP].dst, sport, dport)

        if flows[flow_key]['first_seen'] is None:
            flows[flow_key]['first_seen'] = time.time()
        flows[flow_key]['packet_count'] += 1
        flow_duration = time.time() - flows[flow_key]['first_seen']

        return {
            'Source Port': sport,
            'Destination Port': dport,
            'Fwd Packets': 1,
            'Flow Duration': flow_duration,
            'Inbound': inbound
        }
    except Exception as e:
        print("❌ Feature extraction error:", e)
        return None

def predict_attack(packet):
    global attack_detected, last_email_time, current_status, last_alert_time_str

    features = extract_features(packet)
    if features:
        try:
            df = pd.DataFrame([features], columns=expected_features).astype(float)
            prediction = model.predict(df)[0]
            label = label_map.get(prediction, "Unknown")

            timestamp = time.strftime('%H:%M:%S')

            if label.upper() == 'BENIGN':
                current_status = "Benign"
                if not attack_detected:
                    print(f"[{timestamp}] ✅ BENIGN traffic detected.")
            elif label.upper() != 'BENIGN':
                current_status = "DDoS"
                if not attack_detected:
                    print(f"[{timestamp}] 🚨 DDoS Detected: {label}")
                    attack_detected = True

                    if time.time() - last_email_time > EMAIL_INTERVAL:
                        send_email_alert(f"DDoS Detected: {label}")
                        print("[+] Email alert sent.")
                        last_email_time = time.time()
                        last_alert_time_str = time.strftime('%H:%M:%S', time.localtime(last_email_time))

                    # ⏱️ Wait 10 seconds before continuing to avoid rapid re-alerting
                    time.sleep(10)
                    attack_detected = False  # Reset for next detection

        except Exception as e:
            print("❌ Prediction error:", e)


def start_detection():
    global stop_flag
    stop_flag = False
    print("🔍 Detector started...")

    def should_stop(pkt):
        return stop_flag

    sniff(prn=predict_attack, store=False, stop_filter=should_stop)
    print("🛑 Detection stopped.")

def stop_detection():
    global stop_flag
    stop_flag = True

def get_status():
    global last_email_time, current_status
    cooldown = max(0, int(EMAIL_INTERVAL - (time.time() - last_email_time)))
    return {
        "status": current_status,
        "last_alert_time": last_alert_time_str if last_email_time else "Never",
        "cooldown": f"{cooldown}s"
    }


