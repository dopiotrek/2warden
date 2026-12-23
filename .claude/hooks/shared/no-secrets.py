#!/usr/bin/env python3
# ~/.claude/hooks/no-secrets.py
"""Block hardcoded secrets"""

import json
import re
import sys
from pathlib import Path

APP_SECRETS = (
    "BETTER_AUTH_SECRET|AI_GATEWAY_API_KEY|SMTP_PASSWORD|PROXY_SECRET"
    "|RESEND_API_KEY|CLOUDFLARE_API_TOKEN|CF_API_TOKEN"
)

SECRET_PATTERNS = [
    (r"sk_live_[a-zA-Z0-9]+", "Stripe live key detected"),
    (r"sk-[a-zA-Z0-9]{48}", "OpenAI key detected"),
    (r"supabase_service_role_key\s*=\s*['\"][^'\"]+['\"]", "Supabase service role key hardcoded"),
    (r"SUPABASE_SERVICE_ROLE_KEY\s*=\s*['\"][^'\"]+['\"]", "Supabase service role key hardcoded"),
    (r"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9\.[a-zA-Z0-9_-]+\.[a-zA-Z0-9_-]+", "JWT token detected"),
    (r"password\s*=\s*['\"][^'\"]{8,}['\"]", "Possible hardcoded password"),
    # Without quotes only a value with a digit counts, or a variable name would match.
    (rf"(?:{APP_SECRETS})['\"]?\s*[=:]\s*(?:['\"][\w+/=.-]{{16,}}['\"]|(?=[A-Za-z_+/=-]*\d)[\w+/=-]{{16,}})", "App secret with a value"),
    (r"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY-----", "Private key detected"),
    (r"\bgh[pousr]_[A-Za-z0-9]{36,}", "GitHub token detected"),
    (r"\bgithub_pat_[A-Za-z0-9_]{50,}", "GitHub token detected"),
    (r"\bcf(?:k|ut|at)_[A-Za-z0-9_-]{40,}", "Cloudflare token detected"),
    (r"\bre_[A-Za-z0-9]{6,}_[A-Za-z0-9]{16,}", "Resend key detected"),
]

IGNORED_FILES = [".env.example", ".env.template", "README.md"]

def main():
    input_data = json.load(sys.stdin)
    
    if input_data.get("tool_name") not in ("Write", "Edit", "MultiEdit"):
        sys.exit(0)
    
    tool_input = input_data.get("tool_input", {})
    file_path = tool_input.get("file_path", "") or tool_input.get("path", "")
    edits = tool_input.get("edits") or []
    parts = [tool_input.get("content"), tool_input.get("new_string"), *(e.get("new_string") for e in edits)]
    content = "\n".join(p for p in parts if p)
    
    # Skip example files
    if Path(file_path).name in IGNORED_FILES:
        sys.exit(0)
    
    for pattern, message in SECRET_PATTERNS:
        if re.search(pattern, content):
            print(f"🛑 {message} — use environment variables", file=sys.stderr)
            sys.exit(2)
    
    sys.exit(0)

if __name__ == "__main__":
    main()
