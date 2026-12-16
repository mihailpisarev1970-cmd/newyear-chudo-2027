#!/bin/sh
set -eu
cd /opt/new_year_2027
if [ ! -f .env ]; then
  cp deploy/.env.production.example .env
  SECRET=$(openssl rand -hex 48)
  DBPASS=$(openssl rand -hex 24)
  python3 - <<'PY'
from pathlib import Path
import secrets
p = Path('/opt/new_year_2027/.env')
s = p.read_text()
s = s.replace('replace-with-a-long-random-secret', secrets.token_hex(48))
s = s.replace('replace-with-a-strong-password', secrets.token_hex(24))
p.write_text(s)
PY
  chmod 600 .env
fi
grep -E '^(DJANGO_ALLOWED_HOSTS|POSTGRES_HOST|POSTGRES_DB|POSTGRES_USER)=' .env
