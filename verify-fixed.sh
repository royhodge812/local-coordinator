#!/bin/bash
{
echo "=== IDENTITY ==="
curl -s --max-time 150 http://localhost:11434/api/generate -d "{\"model\":\"muse-local-fixed\",\"prompt\":\"Who are you? What is your name?\",\"stream\":false}" | python3 -c "import sys,json; d=json.load(sys.stdin); print(d.get(\"response\",\"NO-RESPONSE\").strip())"
echo "=== NATASHA ==="
curl -s --max-time 150 http://localhost:11434/api/generate -d "{\"model\":\"muse-local-fixed\",\"prompt\":\"Who is Natasha?\",\"stream\":false}" | python3 -c "import sys,json; d=json.load(sys.stdin); print(d.get(\"response\",\"NO-RESPONSE\").strip())"
echo "=== DONE ==="
} > /home/muse/m3/model-verify-fixed.log 2>&1
