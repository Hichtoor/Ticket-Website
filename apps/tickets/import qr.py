import base64
import html
import sys
from io import BytesIO

import qrcode
from qrcode.constants import ERROR_CORRECT_M


def generate_qr_base64(data):
    qr = qrcode.QRCode(
        version=1,
        error_correction=ERROR_CORRECT_M,
        box_size=10,
        border=2,
    )
    qr.add_data(data)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#1B1B3A", back_color="white")

    buffer = BytesIO()
    img.save(buffer, format="PNG")
    return base64.b64encode(buffer.getvalue()).decode()


TICKETS = [
    ("123456789", "John Doe",     "Sample Event",    "2024-06-15", "19:00"),
    ("100000001", "سارا احمدی",   "کنسرت پاییزی",    "2026-12-20", "20:00"),
    ("100000002", "علی رضایی",    "کنسرت پاییزی",    "2026-12-20", "20:00"),
    ("100000003", "Emily Carter", "Tech Conference", "2026-12-05", "09:30"),
    ("100000004", "مریم کریمی",   "Tech Conference", "2026-12-05", "09:30"),
    ("100000005", "Omar Hassan",  "Tech Conference", "2026-12-05", "09:30"),
]

FIELDS = ("id", "name", "event", "date", "time")


def get_ticket(ticket_id):
    """بلیط را با شماره‌اش پیدا می‌کند و به شکل دیکشنری برمی‌گرداند. اگر نبود None."""
    for row in TICKETS:
        if row[0] == ticket_id:
            return dict(zip(FIELDS, row))
    return None


ticket_id = sys.argv[1] if len(sys.argv) > 1 else input("شماره بلیط: ").strip()
ticket = get_ticket(ticket_id)

if ticket is None:
    sys.exit(f"بلیطی با شماره {ticket_id} در لیست بلیط‌ها پیدا نشد.")

ticket_text = (
    f"Ticket ID: {ticket['id']}\n"
    f"Name: {ticket['name']}\n"
    f"Event: {ticket['event']}\n"
    f"Date: {ticket['date']}\n"
    f"Time: {ticket['time']}"
)

qr_base64 = generate_qr_base64(ticket_text)

# همه مقادیر قبل از ورود به HTML escape می‌شوند
t = {k: html.escape(str(v)) for k, v in ticket.items()}

CSS = """
:root {
  --bg: #E8E6F0;
  --paper: #FFFFFF;
  --ink: #1B1B3A;
  --muted: #6B6A85;
  --band: #8e0b92;
  --stamp: #FFC93C;
  --notch: 14px;
}
* { box-sizing: border-box; margin: 0; }

body {
  min-height: 100vh;
  display: grid;
  place-items: center;
  padding: 24px;
  background: var(--bg);
  color: var(--ink);
  font-family: "Vazirmatn", Tahoma, sans-serif;
  line-height: 1.7;
}

/* بلیط: ستون اول (راست) اطلاعات، ستون دوم (چپ) قسمت کَنده‌شونده با QR */
.ticket {
  display: grid;
  grid-template-columns: 1fr 270px;
  width: min(780px, 100%);
  background: var(--paper);
  border-radius: 20px;
  overflow: hidden;
  box-shadow: 0 24px 40px -24px rgba(27, 27, 58, .5);
}

.main { padding: 36px 40px; }

.top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 28px;
}
.kind { color: var(--muted); font-size: .95rem; }
.stamp {
  background: var(--stamp);
  color: var(--ink);
  padding: 4px 14px;
  border-radius: 999px;
  font-weight: 700;
  font-size: .95rem;
  letter-spacing: .04em;
}

.event {
  font-size: clamp(1.8rem, 5vw, 2.6rem);
  font-weight: 800;
  line-height: 1.3;
  margin-bottom: 32px;
}

.fields {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(130px, 1fr));
  gap: 22px 28px;
  padding-top: 24px;
  border-top: 2px solid var(--ink);
}
.field dt { color: var(--muted); font-size: .85rem; }
.field dd { font-size: 1.15rem; font-weight: 600; }

/* قسمت کَنده‌شونده */
.stub {
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 16px;
  padding: 32px 24px;
  background: var(--band);
  color: #fff;
  border-inline-start: 2px dashed rgba(255, 255, 255, .55);
  text-align: center;
}
.stub::before,
.stub::after {
  content: "";
  position: absolute;
  right: calc(var(--notch) * -1);
  width: calc(var(--notch) * 2);
  height: calc(var(--notch) * 2);
  border-radius: 50%;
  background: var(--bg);
}
.stub::before { top: calc(var(--notch) * -1); }
.stub::after  { bottom: calc(var(--notch) * -1); }

.qr {
  width: 100%;
  max-width: 200px;
  padding: 10px;
  background: #fff;
  border-radius: 14px;
}
.qr img { display: block; width: 100%; height: auto; }
.hint { font-size: .9rem; opacity: .9; }

@media (max-width: 640px) {
  .ticket { grid-template-columns: 1fr; }
  .main { padding: 28px 24px; }
  .stub {
    border-inline-start: 0;
    border-top: 2px dashed rgba(255, 255, 255, .55);
  }
  .stub::before { top: calc(var(--notch) * -1); left: calc(var(--notch) * -1); right: auto; }
  .stub::after  { top: calc(var(--notch) * -1); right: calc(var(--notch) * -1); bottom: auto; }
}

@media print {
  body { background: #fff; padding: 0; }
  .ticket { box-shadow: none; border: 1px solid #ccc; }
  .stub::before, .stub::after { background: #fff; }
  * { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
}
"""

page = f"""<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>بلیط {t['event']}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Vazirmatn:wght@400;600;800&display=swap" rel="stylesheet">
  <style>{CSS}</style>
</head>
<body>
  <article class="ticket">
    <section class="main">
      <div class="top">
        <span class="kind">بلیط ورود</span>
        <span class="stamp"><bdi>{t['id']}</bdi></span>
      </div>

      <h1 class="event"><bdi>{t['event']}</bdi></h1>

      <dl class="fields">
        <div class="field"><dt>نام</dt><dd><bdi>{t['name']}</bdi></dd></div>
        <div class="field"><dt>تاریخ</dt><dd><bdi>{t['date']}</bdi></dd></div>
        <div class="field"><dt>ساعت</dt><dd><bdi>{t['time']}</bdi></dd></div>
      </dl>
    </section>

    <aside class="stub">
      <div class="qr">
        <img src="data:image/png;base64,{qr_base64}" alt="کیوآر کد بلیط {t['id']}">
      </div>
      <p class="hint">این کد را هنگام ورود اسکن کنید</p>
    </aside>
  </article>
</body>
</html>
"""

output_file = f"ticket_{ticket['id']}.html"
with open(output_file, "w", encoding="utf-8") as f:
    f.write(page)

print(f"{output_file} با موفقیت ساخته شد.")