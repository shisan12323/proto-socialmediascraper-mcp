#!/bin/bash
set -euo pipefail
root="$GITHUB_WORKSPACE"
mkdir -p "$RUNNER_TEMP/proto-cli" "$PROTO_HOME/bin" "$RUNNER_TEMP/proto-project"
curl --fail --silent --show-error --location --connect-timeout 15 --max-time 60 https://github.com/moonrepo/proto/releases/download/v0.64.2/proto_cli-x86_64-unknown-linux-gnu.tar.xz -o "$RUNNER_TEMP/proto-cli.tar.xz"
echo "2148571ecd36f85fb76a671515dccd73d187cc628c487d987b27f645d964c8a2  $RUNNER_TEMP/proto-cli.tar.xz" | sha256sum -c
tar -xJf "$RUNNER_TEMP/proto-cli.tar.xz" -C "$RUNNER_TEMP/proto-cli"
find "$RUNNER_TEMP/proto-cli" -type f -name 'proto*' -maxdepth 3 -print
for name in proto proto-shim; do
  host=$(find "$RUNNER_TEMP/proto-cli" -type f -name "$name" -print -quit)
  if [ -n "$host" ]; then install -m755 "$host" "$PROTO_HOME/bin/$name"; fi
done
export PATH="$PROTO_HOME/bin:$PROTO_HOME/shims:$PATH"
proto --version
node --version
cd "$RUNNER_TEMP/proto-project"
proto plugin add socialmediascraper-mcp "file://$root/socialmediascraper-mcp.toml" --to local
proto trust .prototools
proto install socialmediascraper-mcp 0.1.1 --pin local
command_path=$(proto bin socialmediascraper-mcp 0.1.1)
test -f "$command_path"
app=$(dirname "$command_path")
curl --fail --silent --show-error --location --connect-timeout 15 --max-time 60 https://github.com/shisan12323/proto-socialmediascraper-mcp/releases/download/v0.1.1/original-hashes.json -o "$RUNNER_TEMP/proto-original-hashes.json"
node "$root/scripts/verify-installed.cjs" "$app" "$RUNNER_TEMP/proto-original-hashes.json"
cat > "$RUNNER_TEMP/proto-run-test" <<'WRAPPER'
#!/bin/sh
exec proto run socialmediascraper-mcp 0.1.1 -- "$@"
WRAPPER
chmod 755 "$RUNNER_TEMP/proto-run-test"
node "$app/smoke.cjs" "$RUNNER_TEMP/proto-run-test"
shim=$(proto bin socialmediascraper-mcp 0.1.1 --shim)
test -x "$shim"
node "$app/smoke.cjs" "$shim"
echo "PROTO_PUBLIC_BUNDLE_NATIVE_INSTALL_BIN_RUN_SHIM_MCP18_OK"
proto uninstall socialmediascraper-mcp 0.1.1
test ! -e "$command_path"
if proto bin socialmediascraper-mcp 0.1.1; then echo 'Uninstall left usable tool' >&2; exit 1; fi
proto plugin remove socialmediascraper-mcp --from local
echo "PROTO_NATIVE_UNINSTALL_PLUGIN_REMOVE_OK"
