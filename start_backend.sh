#!/bin/bash
# Start the RBAC Enterprise backend
set -e

echo "🚀 Starting RBAC Enterprise Backend..."
export PATH="$HOME/.local/bin:$PATH"

cd "$(dirname "$0")"

# Check if venv exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Run migrations if needed
python3 manage.py migrate --run-syncdb

# Seed data if database is empty
python3 -c "
from django.db import connection
with connection.cursor() as c:
    c.execute('SELECT COUNT(*) FROM roles')
    count = c.fetchone()[0]
    print(count)
" 2>/dev/null | grep -q "^0$" && python3 manage.py seed_data || true

echo "✅ Starting server at http://localhost:8000"
echo "   API Docs: http://localhost:8000/api/docs/"
echo "   Admin:    http://localhost:8000/admin/"
echo ""

python3 manage.py runserver 0.0.0.0:8000
