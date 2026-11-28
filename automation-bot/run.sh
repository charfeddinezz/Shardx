#!/usr/bin/env bash
# التشغيل المحلي لبوت الأتمتة (بدون ذكاء خارجي؛ محلي بالكامل)
set -euo pipefail
export PATH="$HOME/.local/bin:$PATH"

cd "$(dirname "$0")"

if ! python3 -c "import fastapi" 2>/dev/null; then
  pip install --user -q -r requirements.txt
fi

# تشغيل النموذج المحلي إن وُجد ollama + نموذج محمل (اختياري؛ البوت يعمل بالقواعد لوحده)
if command -v ollama >/dev/null 2>&1 && pgrep -x ollama >/dev/null 2>&1; then
  echo "ollama يعمل بالفعل"
else
  echo "تنبيه: ollama غير يعمل. البوت سيعمل بقوالب محلية بدون نموذج لغوي."
fi

exec python3 -m uvicorn bot.main:app --host 0.0.0.0 --port 8765
