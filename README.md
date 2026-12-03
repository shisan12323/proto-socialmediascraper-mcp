# SocialMediaScraper proto installation adapter

Original MIT packaging for the unchanged Node stdio MCP client. **AI-assisted preparation, review and automated testing are disclosed.** No human/security certification is claimed.

[SocialMediaScraper](https://socialmediascraper.org/) · [API docs](https://socialmediascraper.org/docs/) · [20 scenario guides](https://github.com/aistudio12/socialmediascraper-mcp/blob/724ae6103d7f12b5212e3e60ad5399f2b64fd36e/docs/skills/index.md)

[Official community PR5](https://github.com/moonrepo/community-plugins/pull/5) has been received and is **pending review/unmerged**. This is not official index/short-name availability. The [immutable0.1.1 bundle](https://github.com/shisan12323/proto-socialmediascraper-mcp/releases/tag/v0.1.1) has actually passed native proto download/checksum/install/bin/run/shim/uninstall tests.

## Install from the reviewable source before merge

Existing Node>=20 and proto0.64.2 are required. Only Linux x64 was verified; Node is not bundled. Review the source before normal configuration trust:

```sh
git clone https://github.com/shisan12323/proto-socialmediascraper-mcp.git
cd proto-socialmediascraper-mcp
proto plugin add socialmediascraper-mcp "file://$PWD/socialmediascraper-mcp.toml" --to local
proto trust .prototools
proto install socialmediascraper-mcp 0.1.1 --pin local
proto run socialmediascraper-mcp 0.1.1
```

The last command runs an stdin/stdout MCP server; it does not issue a data request or print a terminal UI. An MCP host can execute `proto run socialmediascraper-mcp 0.1.1` in the pinned project. These configuration commands modify that project's `.prototools`; no global shell-profile or global npm change is needed. GUI-host configuration has not been tested. To remove the tool:

```sh
proto uninstall socialmediascraper-mcp 0.1.1
proto plugin remove socialmediascraper-mcp --from local
```

The four original tools are `search_operations`, `inspect_operation`, `preview_request`, `execute_request`. Synthetic local search input: `{"query":"instagram profile","limit":3}`. Inspect a returned operation before constructing the required preview parameters. Search/inspect/preview returns dated catalog/request-plan metadata, not an invented provider response.

## Integrity, costs and boundaries

The original development archive0.1.1, serverInfo0.1.0 and dated197-operation catalog are unchanged. All13 original files are preserved. All8 production dependency versions/license texts and immutable npm lock bytes are checked before bundling, with lifecycle scripts disabled. A byte-identical package-lock compatibility name is included. The extra launcher only rejects unsupported platform/Node and imports the original CLI in the same process. It is a package integration, **not a new SDK**.

The MIT client is free. Real social data is separately paid/default-off and requires an operator-owned account/key, prepaid access, explicit opt-in, current price review and positive process budget. This budget is not an account billing cap. No credits, keys, Node runtime or live data are included. Verify current provider contracts/prices before opt-in. Unsupported runtime, missing Node, unavailable download or checksum failure stops visibly.

## Actual verification

- [Bundle build47084110650](https://github.com/shisan12323/proto-socialmediascraper-mcp/actions/runs/47084110650), source `a0e0039faf2d55a8e618f26701dafa5a400fb16e`: Ubuntu24.04x64/Node22.23.5, fixed resource hashes, offline/lifecycle-off production dependency installation from prefetched cache, source13/dependencies8/licenses/lock equality and original18 stdio assertions through the guard passed.
- [Native proto47084651259](https://github.com/shisan12323/proto-socialmediascraper-mcp/actions/runs/47084651259), validation source `233cf47303f3a918a73aadf06213634dad59537b`: exact local TOML references the public release. proto0.64.2 downloaded and checked the archive, installed and pinned it, located the real launcher, checked installed13/8/license/lock, executed original18 assertions via `proto run` and the generated shim, uninstalled the tool and removed its plugin. The missing-executable check after uninstall is intentionally expected. Same18 cases repeated, not36 unique tests.
- All4 public assets were anonymously downloaded with exact bytes/GitHub SHA256 digest matches. The initial local verifier inherited a1MiB read cap, so it stopped on the larger bundle; that incomplete check was corrected to bounded expected sizes before comparison. This was not an artifact integrity failure. The immutable bundle-proof.json records its earlier build-only stage; the later native run and this README record the completed proto verification.

The original hash/stdio helpers retain historical VFOX/HOMEBREW marker names; no vfox/Homebrew is installed in these jobs. The runner post-action punycode deprecation warning remains in the log. Task-local PROTO_HOME isolated the tool state without repurposing HOME. Normal trust applied only to our own task-local configuration. No provider/model/paid calls, real user data, hosted/GUI OAuth, other architecture or current-provider contract tests were run. Official registry search/short-name installation remains unverified until upstream inclusion.
