#!/usr/bin/env python3
import datetime, re, ssl
from email import message_from_bytes
from aiosmtpd.controller import Controller
from aiosmtpd.smtp import AuthResult

LOG = "/mnt/data/stacks/qm/smtp-sink.log"
CERT = "/mnt/data/stacks/qm/certs-fullchain.pem"
KEY = "/mnt/data/stacks/qm/certs-privkey.pem"

def log(msg: str) -> None:
    with open(LOG, "a") as f:
        f.write(f"{datetime.datetime.now().isoformat()} {msg}\n")

class Sink:
    async def handle_DATA(self, server, session, envelope):
        raw = envelope.original_content or b""
        text = ""
        try:
            msg = message_from_bytes(raw)
            for part in msg.walk():
                if part.is_multipart():
                    continue
                payload = part.get_payload(decode=True)
                if payload:
                    text += payload.decode(part.get_content_charset() or "utf-8", "replace") + "\n"
        except Exception as e:
            log(f"parse error: {e}")
            text = raw.decode("utf-8", "replace")
        log("MAIL RECEIVED:\n" + text[:2000])
        for m in re.finditer(r"https://[^\s\"'<>\s]+", text):
            if "verify" in m.group(0):
                log("SIGN-IN LINK: " + m.group(0).rstrip(").,;"))
        return "250 OK queued"


def authenticator(server, session, envelope, mechanism, auth_data):
    log(f"AUTH {mechanism} ok")
    return AuthResult(success=True, handled=True)

if __name__ == "__main__":
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.load_cert_chain(CERT, KEY)
    controller = Controller(
        Sink(),
        hostname="0.0.0.0",
        port=2525,
        tls_context=ctx,
        authenticator=authenticator,
        auth_required=True,
        auth_require_tls=False,
    )
    controller.start()
    log("aiosmtpd sink listening on 0.0.0.0:2525 (STARTTLS + AUTH)")
    import threading
    threading.Event().wait()
