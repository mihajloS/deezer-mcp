#!/bin/sh
# Deploy one commit of deezer-mcp on the server.
#
#   ./deploy.sh <full 40-character commit sha>
#
# Lives in the deploy directory next to .env. It downloads deploy/docker-compose.yml
# for that commit from GitHub, pins the image to that commit, pulls it and
# restarts only this compose project. Deploying an older sha is the rollback.
#
# Also works as an SSH forced command, so a CI key can do nothing but deploy:
#   command="/path/to/deploy.sh",restrict ssh-ed25519 AAAA... deezer-mcp-ci
# The sha then comes from SSH_ORIGINAL_COMMAND (ssh host <sha>).
set -eu

REPO="${DEEZER_MCP_REPO:-mihajloS/deezer-mcp}"
SHA="${1:-${SSH_ORIGINAL_COMMAND:-}}"

case "$SHA" in
  "" | *[!0-9a-f]*)
    echo "usage: deploy.sh <full commit sha>" >&2
    exit 2
    ;;
esac
if [ "${#SHA}" -ne 40 ]; then
  echo "need the full 40-character commit sha, got ${#SHA} characters" >&2
  exit 2
fi

cd "$(dirname "$0")"
if [ ! -f .env ]; then
  echo "no .env in $(pwd); create it first (chmod 600)" >&2
  exit 1
fi

echo "==> compose file for $SHA"
curl -fsSL "https://raw.githubusercontent.com/$REPO/$SHA/deploy/docker-compose.yml" \
  | sed "s/\${TAG:-latest}/$SHA/" > docker-compose.yml.new
docker compose -f docker-compose.yml.new config -q
mv docker-compose.yml.new docker-compose.yml

echo "==> pull and start"
docker compose pull
docker compose up -d --remove-orphans

echo "==> wait for health"
i=0
while [ "$i" -lt 30 ]; do
  status=$(docker inspect -f '{{.State.Health.Status}}' "$(docker compose ps -q deezer-mcp)" 2>/dev/null || true)
  if [ "$status" = "healthy" ]; then
    echo "deployed $SHA"
    exit 0
  fi
  i=$((i + 1))
  sleep 2
done
echo "not healthy after 60s (status: ${status:-unknown}); logs:" >&2
docker compose logs --tail 30 deezer-mcp >&2
exit 1
