const startBtn = document.getElementById("startBtn");
const stopBtn = document.getElementById("stopBtn");
const resetBtn = document.getElementById("resetBtn");
const statusIndicator = document.getElementById("statusIndicator");
const statusText = document.getElementById("statusText");
const logPanel = document.getElementById("logPanel");
const lastEmail = document.getElementById("lastEmail");
const cooldown = document.getElementById("cooldown");
const voiceToggle = document.getElementById("voiceToggle");

let pollingInterval = null;
let voiceEnabled = true;
let detectionStarted = false;
let lastStatus = null;
let firstSendLogged = false;

// Voice Alerts
const ddosAudio = new Audio("assets/ddos-alert.mp3");
const benignAudio = new Audio("assets/monitoring.mp3");
benignAudio.loop = true;

function logMessage(message) {
  const timestamp = new Date().toLocaleTimeString();
  const line = `[${timestamp}] ${message}`;
  const div = document.createElement("div");
  div.textContent = line;
  logPanel.appendChild(div);
  logPanel.scrollTop = logPanel.scrollHeight;
}

function updateStatusUI(status) {
  if (!status || !status.status) return;

  const isDDoS = status.status.toUpperCase() === "DDOS";
  const isBenign = status.status.toUpperCase() === "BENIGN";

  statusIndicator.className =
    "h-4 w-4 rounded-full mr-2 " + (isDDoS ? "bg-red-500" : "bg-green-500");
  statusText.textContent = isDDoS ? "🚨 DDoS Detected!" : "✅ Benign Traffic";

  lastEmail.textContent = status.last_alert_time || "--";
  cooldown.textContent = status.cooldown || "--";

  if (voiceEnabled && lastStatus !== status.status) {
    if (isDDoS) {
      benignAudio.pause();
      ddosAudio.currentTime = 0;
      ddosAudio.play();
    } else if (isBenign) {
      ddosAudio.pause();
      benignAudio.play();
    }
  }

  lastStatus = status.status;
}

function startPolling() {
  if (pollingInterval) return;

  pollingInterval = setInterval(() => {
    fetch("/status")
      .then((res) => res.json())
      .then((data) => updateStatusUI(data))
      .catch((err) => logMessage("❌ Status Error: " + err.message));
  }, 2000);
}

// === Start Detection ===
startBtn.addEventListener("click", () => {
  if (detectionStarted) {
    logMessage("⚠️ Detection already running...");
    return;
  }

  fetch("/start")
    .then((res) => {
      if (!res.ok) throw new Error("Failed to start detection");

      logMessage("🟢 Detection started...");
      detectionStarted = true;
      startPolling();

      if (!firstSendLogged) {
        logMessage("📦 Captured packets from network...");
        setTimeout(() => {
          logMessage("📡 Sent packets to server for analysis.");
        }, 500);
        firstSendLogged = true;
      }
    })
    .catch((err) => logMessage("❌ Start Error: " + err.message));
});

// === Stop Detection ===
stopBtn.addEventListener("click", () => {
  if (!detectionStarted) {
    logMessage("⚠️ Detection is not running.");
    return;
  }

  fetch("/stop") // optional if you implement stop route
    .then(() => {
      detectionStarted = false;
      logMessage("🔴 Detection stopped.");
      statusIndicator.className = "h-4 w-4 rounded-full bg-red-600 mr-2";
      statusText.textContent = "Stopped.";
      benignAudio.pause();
      ddosAudio.pause();
    })
    .catch(() => {
      detectionStarted = false;
      logMessage("🔴 Detection stopped (local).");
      statusIndicator.className = "h-4 w-4 rounded-full bg-red-600 mr-2";
      statusText.textContent = "Stopped.";
      benignAudio.pause();
      ddosAudio.pause();
    });

  clearInterval(pollingInterval);
  pollingInterval = null;
});

// === Reset ===
resetBtn.addEventListener("click", () => {
  detectionStarted = false;
  clearInterval(pollingInterval);
  pollingInterval = null;
  lastStatus = null;
  firstSendLogged = false;

  statusIndicator.className = "h-4 w-4 rounded-full bg-gray-400 mr-2";
  statusText.textContent = "Waiting...";
  lastEmail.textContent = "--";
  cooldown.textContent = "--";
  logPanel.innerHTML = "";

  ddosAudio.pause();
  benignAudio.pause();

  logMessage("🔄 Status reset.");
});

// === Voice Toggle ===
voiceToggle.addEventListener("click", () => {
  voiceEnabled = !voiceEnabled;
  voiceToggle.textContent = voiceEnabled ? "🔊 Mute" : "🔇 Unmute";

  if (!voiceEnabled) {
    ddosAudio.pause();
    benignAudio.pause();
  } else if (lastStatus === "BENIGN") {
    benignAudio.play();
  }
});
