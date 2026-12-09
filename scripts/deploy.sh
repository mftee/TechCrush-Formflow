#!/bin/bash
set -e
cd ~/formflow
NEW_TAG=${1:?Usage: bash deploy.sh TAG}

sed -i s/^TAG=.*/TAG=$NEW_TAG/ .env
docker compose pull
docker compose up -d --no-build

echo Waiting for the app to become healthy...
for i in 1 2 3 4 5 6 7 8 9 10 11 12; do
  sleep 5
  if curl -fs http://localhost/api/health > /dev/null; then
    echo $(date -u +%FT%TZ) $NEW_TAG OK >> deploy-history.log
    echo Healthy. Live version is:
    curl -s http://localhost/api/version
    echo
    exit 0
  fi
done

echo $(date -u +%FT%TZ) $NEW_TAG FAILED >> deploy-history.log
echo Health check FAILED for $NEW_TAG
exit 1