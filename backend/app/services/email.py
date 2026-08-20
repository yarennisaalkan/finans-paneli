"""SMTP email gönderimi. SMTP yapılandırılmamışsa (host boş) gerçek gönderim

yapılmaz, konsola loglanır — goldapi/EVDS ile aynı desen (ayarlar eklenince
kod değişmeden gerçek gönderime geçer). Gönderim hatası uygulamayı
çökertmez (best-effort — kullanıcı deneyimini bloklamamalı).
"""

import logging
import smtplib
from email.mime.text import MIMEText

from app.config import settings

logger = logging.getLogger("app.email")


def send_email(to: str, subject: str, body: str) -> None:
    if not settings.smtp_host:
        # Projede global logging seviyesi ayarlanmadığı (root logger varsayılan
        # WARNING) için .info() burada sessizce yutulurdu — geliştirme sırasında
        # "email gönderilecekti" durumunun görünür kalması için .warning() kullanıyoruz.
        logger.warning("SMTP yapılandırılmamış — email gönderilmedi (mock): to=%s subject=%r", to, subject)
        return

    msg = MIMEText(body, "plain", "utf-8")
    msg["Subject"] = subject
    msg["From"] = settings.smtp_from
    msg["To"] = to

    try:
        with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=10) as server:
            if settings.smtp_use_tls:
                server.starttls()
            if settings.smtp_user:
                server.login(settings.smtp_user, settings.smtp_password)
            server.send_message(msg)
    except (smtplib.SMTPException, OSError):
        logger.exception("Email gönderilemedi: to=%s subject=%r", to, subject)
