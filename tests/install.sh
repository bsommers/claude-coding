#!/bin/sh
# Exercise installed commands away from the source tree and existing tools.
set -eu
repo=$(pwd)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export UV_TOOL_DIR="$tmp/tools" UV_TOOL_BIN_DIR="$tmp/bin"
make install-uv
make install-system SUDO= PREFIX="$tmp/shared"
unset PYTHONPATH
cd "$tmp"
for bin in "$tmp/bin" "$tmp/shared/bin"; do
    (
        export PATH="$bin:$PATH"
        test "$(command -v claude-harness)" = "$bin/claude-harness"
        claude-harness init "$bin/demo" --profile advanced
        test -f "$bin/demo/.claude/skills/verification/SKILL.md"
        claude-harness prompt discovery
        claude-harness verify --project "$bin/demo"
    )
done
cd "$repo"
make install-system SUDO= PREFIX="$tmp/shared"
mkdir -p "$tmp/occupied/bin"
echo existing > "$tmp/occupied/bin/claude-harness"
touch "$tmp/claude_harness-test.whl"
if ./scripts/install-system.sh "$tmp/claude_harness-test.whl" "$tmp/occupied"; then
    exit 1
fi
test "$(cat "$tmp/occupied/bin/claude-harness")" = existing
