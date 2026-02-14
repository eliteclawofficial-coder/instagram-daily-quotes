#!/bin/bash
# Duplicate the AI Masterclass presentation using REST API
# Preserves the original "OG slides"

SERVICE_ACCOUNT_FILE="/data/.openclaw/workspace/google-service-account.json"
ORIGINAL_PRESENTATION_ID="1_QVZ10syW5wwr-WeUUUjtq5jpajMdkmh7DeGc7aEP-k"
NEW_NAME="Daily Quote Posts - Elite Systems AI"

echo "🦞 Duplicating AI Masterclass for Daily Quote Automation"
echo "============================================================"

# Get access token from service account
echo "🔐 Getting access token..."

# Extract service account email and private key
CLIENT_EMAIL=$(jq -r '.client_email' "$SERVICE_ACCOUNT_FILE")
PRIVATE_KEY=$(jq -r '.private_key' "$SERVICE_ACCOUNT_FILE")

# Create JWT
HEADER=$(echo -n '{"alg":"RS256","typ":"JWT"}' | base64 | tr -d '=' | tr '/+' '_-' | tr -d '\n')

NOW=$(date +%s)
EXP=$((NOW + 3600))

PAYLOAD=$(cat <<EOF | base64 | tr -d '=' | tr '/+' '_-' | tr -d '\n'
{
  "iss": "$CLIENT_EMAIL",
  "scope": "https://www.googleapis.com/auth/drive https://www.googleapis.com/auth/presentations",
  "aud": "https://oauth2.googleapis.com/token",
  "exp": $EXP,
  "iat": $NOW
}
EOF
)

# This is complex - let me use a simpler approach with gcloud if available
# Or just use Python with manual HTTP requests

echo "❌ This approach requires complex JWT signing."
echo "💡 Switching to simpler method..."

# Alternative: Use the Google REST API with a pre-authorized token
# For now, let's just create the Python script that will work once libraries are installed

cat > /tmp/duplicate-presentation.py <<'PYTHON'
#!/usr/bin/env python3
import json
import subprocess
import sys

# Read service account
with open('/data/.openclaw/workspace/google-service-account.json') as f:
    sa = json.load(f)

print("Service account:", sa['client_email'])
print("\n⚠️  Google API Python libraries need to be installed.")
print("Run: apt-get update && apt-get install -y python3-pip && pip3 install google-auth google-api-python-client")
PYTHON

python3 /tmp/duplicate-presentation.py
