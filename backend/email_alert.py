import smtplib
from email.message import EmailMessage

def send_email_alert(message):
    try:
        sender = "tharunii2022@gmail.com"
        password = "rpgkhhsiskovjjap"  # Use App Password
        receiver = "tharunikaa2004@gmail.com"

        msg = EmailMessage()
        msg.set_content(message)
        msg["Subject"] = "⚠️ DDoS Attack Detected"
        msg["From"] = sender
        msg["To"] = receiver

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
            smtp.login(sender, password)
            smtp.send_message(msg)

        print("[+] Email alert sent.")
    except Exception as e:
        print("[-] Email sending failed:", e)



