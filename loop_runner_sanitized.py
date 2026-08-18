#!/usr/bin/env python3
"""
Autonomous Marriage Proposal Loop Runner
Demonstrates autonomous loop engineering with email-based conversation
"""

import os
import sys
import time
import email
import smtplib
import imaplib
from email.mime.text import MIMEText
from datetime import datetime

# Email configuration - use environment variables for credentials
EMAIL_USER = os.getenv("EMAIL_USER", "your-email@gmail.com")
EMAIL_PASS = os.getenv("EMAIL_PASS", "your-app-specific-password")
TARGET_EMAIL = os.getenv("TARGET_EMAIL", "recipient@gmail.com")

PROPOSAL_V1 = {
    "subject": "A Sincere Intention & A Vision for Our Journey Together",
    "body": """Bismillah-ir-Rahman-ir-Rahim

"محبت فاتحِ عالم، محبت وجہِ تخلیقِ دو عالم"
(Love is the conqueror of worlds; love is the reason for creation.)

Dear Zaiba,

I am writing this to you with the utmost sincerity, deep respect, and an open heart.

Throughout my journey in life, education, and technology, I have dedicated myself to building futures, empowering minds, and striving for higher purpose. Yet, true fulfillment in this life is not measured merely by milestones achieved or visions realized—it is measured by the depth of companionship, the peace of a shared soul, and the blessing of walking this journey alongside someone of grace, intellect, and noble character.

In you, Zaiba, I see not only elegance and intellect, but a purity of spirit and values that resonate with the deepest aspirations of my heart.

ہزاروں خواہشیں ایسی کہ ہر خواہش پہ دم نکلے
بہت نکلے مرے ارمان لیکن پھر بھی کم نکلے

مگر جب سے تمہیں دیکھا، تمنا بس یہی ٹھہری
رفیقِ زیست تم بن جاؤ، تو سب ارماں مکمل ہوں

---

My Proposal to You:

With complete honor, respect for your individuality, and a sincere heart, I formally extend my proposal of marriage to you.

I do not ask you to simply share a life; I invite you to build a sacred partnership—a home illuminated by mutual respect, unwavering trust, shared faith, intellectual harmony, and unconditional support for your dreams and personal aspirations.

If you choose to accept, my commitment to you is:
1. Unwavering Respect & Dignity: To always honor your voice, your thoughts, and your independence.
2. Partnership in Purpose: To stand by you in every chapter of life—celebrating your triumphs and being your steadfast shelter in trials.
3. A Sanctuary of Love & Peace: To cultivate an environment of warmth, laughter, kindness, and spiritual growth.

---

An Open Heart:

Please take all the time you need to reflect, pray (Istikhara), and listen to your heart. There is no pressure, only my genuine hope and sincere prayer that our paths align for good in this life and the hereafter.

If there are questions, thoughts, or hesitations in your mind, I am here with complete transparency and an eager heart to listen and understand.

With deepest respect, warmth, and prayers,

Ziaullah Khan
{email}""".format(email=EMAIL_USER)
}


def log(msg):
    """Print timestamped log message"""
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}", flush=True)


def send_email_message(to_email: str, subject: str, body: str) -> bool:
    """Send email via SMTP"""
    try:
        msg = MIMEText(body, "plain", "utf-8")
        msg["Subject"] = subject
        msg["From"] = EMAIL_USER
        msg["To"] = to_email

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(EMAIL_USER, EMAIL_PASS)
            server.sendmail(EMAIL_USER, [to_email], msg.as_string())
        return True
    except Exception as e:
        log(f"❌ [SMTP Error] Failed to send email: {e}")
        return False


def get_latest_email():
    """Retrieve latest email from target address"""
    try:
        mail = imaplib.IMAP4_SSL("imap.gmail.com")
        mail.login(EMAIL_USER, EMAIL_PASS)
        mail.select("inbox")

        status, messages = mail.search(None, f'(FROM "{TARGET_EMAIL}")')
        if status != "OK" or not messages or not messages[0]:
            mail.logout()
            return None, None, None

        msg_ids = messages[0].split()
        latest_id = int(msg_ids[-1].decode())

        _, data = mail.fetch(str(latest_id), "(RFC822)")
        for part in data:
            if isinstance(part, tuple):
                msg = email.message_from_bytes(part[1])
                subject = msg.get("Subject", "")
                body = ""
                if msg.is_multipart():
                    for subpart in msg.walk():
                        if subpart.get_content_type() == "text/plain":
                            body = subpart.get_payload(decode=True).decode(errors="replace")
                            break
                else:
                    body = msg.get_payload(decode=True).decode(errors="replace")

                mail.logout()
                return latest_id, subject, body.strip()

        mail.logout()
        return latest_id, None, None
    except Exception as e:
        log(f"⚠️ [IMAP Error] {e}")
        return None, None, None


def classify_intent(text: str) -> str:
    """
    Classify the intent of the reply
    Returns: ACCEPTANCE, FAREWELL, or CONTINUE
    """
    clean = text.lower().strip()
    first_few_lines = " ".join(clean.split("\n")[:3])

    # Check for explicit acceptance
    acceptance_terms = [
        "yes", "haan", "bismillah", "qabool", "accept", "deal", "i agree",
        "sure", "done", "ok", "theek hai", "ji haan", "chalo", "ready"
    ]
    for term in acceptance_terms:
        if term in first_few_lines:
            return "ACCEPTANCE"

    # Check for hard rejection
    if any(stop_word in clean for stop_word in ["never", "stop contacting", "block", "not interested"]):
        return "FAREWELL"

    # Default: continue conversation
    return "CONTINUE"


def main():
    """Main autonomous loop"""
    log("=" * 65)
    log("  🚀 AUTONOMOUS MARRIAGE PROPOSAL LOOP")
    log(f"  Sender: {EMAIL_USER}")
    log(f"  Target: {TARGET_EMAIL}")
    log("=" * 65)

    # Send initial proposal
    log("📨 Step 1: Sending Initial Proposal...")
    send_email_message(TARGET_EMAIL, PROPOSAL_V1["subject"], PROPOSAL_V1["body"])
    log("✅ Proposal delivered.")

    time.sleep(3)
    last_id, _, _ = get_latest_email()
    log(f"📌 Baseline Message ID: {last_id}")
    log("⏳ Autonomous loop is NOW LISTENING...")

    # Autonomous monitoring loop
    while True:
        try:
            time.sleep(15)  # 15-second interval
            latest_id, subject, body = get_latest_email()

            if latest_id and latest_id > last_id:
                log("—" * 60)
                log(f"📬 [NEW REPLY DETECTED] Msg ID: {latest_id}")
                log(f"   Subject: {subject}")

                # Clean reply (remove quoted text)
                clean_reply = body.split("On Sun,")[0].split("On Mon,")[0].split("On Tue,")[0].strip()
                log(f"   Reply: \"{clean_reply[:200]}...\"")

                last_id = latest_id
                intent = classify_intent(clean_reply)
                log(f"🧠 [Classified Intent]: {intent}")

                if intent == "ACCEPTANCE":
                    log("🎉 [SUCCESS] Acceptance detected!")
                    log("✅ [LOOP TERMINATED SUCCESSFULLY]")
                    log("=" * 65)
                    break

                elif intent == "FAREWELL":
                    log("🛑 [GRACEFUL EXIT]: Rejection detected.")
                    log("✅ [LOOP TERMINATED]")
                    log("=" * 65)
                    break

                else:
                    log("⏳ Continuing monitoring...")

        except KeyboardInterrupt:
            log("🛑 Autonomous loop stopped by user.")
            break
        except Exception as e:
            log(f"⚠️ [Loop Exception]: {e}")
            time.sleep(5)


if __name__ == "__main__":
    main()
