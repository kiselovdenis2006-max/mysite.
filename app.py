```python
import os
from datetime import datetime
from flask import Flask, request, render_template_string, Response

app = Flask(__name__)
LOG_FILE = "visits.log"
USER = os.environ.get("ADMIN_USER", "admin")
PASSWORD = os.environ.get("ADMIN_PASS", "changeme")

PAGE = """<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><title>Привет</title></head>
<body><h1>Добро пожаловать!</h1><p>Спасибо, что зашли.</p></body></html>"""

ADMIN = """<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><title>Посетители</title>
<style>body{font-family:monospace;background:#111;color:#ddd;padding:20px}
pre{white-space:pre-wrap;border-bottom:1px solid #333;padding:10px 0}</style></head>
<body><h1>Логи</h1><p>Всего: {{ count }}</p>
{% for line in lines %}<pre>{{ line }}</pre>{% endfor %}</body></html>"""


def client_ip():
    fwd = request.headers.get("X-Forwarded-For")
    if fwd:
        return fwd.split(",")[0].strip()
    return request.remote_addr


@app.route("/")
def index():
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"{datetime.utcnow().isoformat()}Z | ip={client_ip()} | "
                f"ua={request.headers.get('User-Agent')} | "
                f"ref={request.headers.get('Referer')}\n")
    return render_template_string(PAGE)


@app.route("/admin")
def admin():
    a = request.authorization
    if not (a and a.username == USER and a.password == PASSWORD):
        return Response("Нужен пароль", 401,
                        {"WWW-Authenticate": 'Basic realm="logs"'})
    lines = []
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, encoding="utf-8") as f:
            lines = f.read().splitlines()[::-1]
    return render_template_string(ADMIN, lines=lines, count=len(lines))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
```

```text
flask
gunicorn
```

```text
web: gunicorn app:app
```
