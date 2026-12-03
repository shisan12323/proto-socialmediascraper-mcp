# SocialMediaScraper MCP: direct Debian-format installation

This packages the unchanged MIT [SocialMediaScraper](https://socialmediascraper.org/) Node stdio client and a fixed official Node runtime into a local `.deb` installer. It is an additional format of the existing public GitHub distribution, **not** Debian archive inclusion, an APT repository, a new SDK/model or a hosted MCP service. Packaging is AI-assisted on behalf of SocialMediaScraper.

## Payload and prerequisites

Package `socialmediascraper-mcp`, Debian version `0.1.1-1`, architecture `amd64`. It contains client archive0.1.1, protocol `serverInfo.version`0.1.0 and a dated197-operation catalog. The fixed Node22.23.5 executable lives under `/usr/lib/socialmediascraper-mcp/runtime`; no separate Node/npm installation, lifecycle script, new account or provider key is needed for planning. Standard ELF shared-library requirements are derived by `dpkg-shlibdeps` and declared in package metadata. Only Ubuntu24.04 Linuxamd64 is the native test target; other distributions/CPUs and MCP host applications are not verified.

The entire fixed client bundle is size/SHA checked, with original13files/launcher/smoke/locks and eight dependency version/license metadata checked. The official Node archive is independently size/SHA checked against its fixed primary-origin checksum. Full Node LICENSE/third-party notices and original client/dependency licenses are included. Dependency payload files are not individually rehashed on every later run. SHA checks are not a GPG package signature or a security certification.

## Download and install

Use the matching published `.deb`, `.sha256` and versioned native-proof assets from the [existing GitHub release](https://github.com/shisan12323/proto-socialmediascraper-mcp/releases/tag/v0.1.1). Source documentation is not itself evidence that an asset has been published; verify the actual release/proof first.

```sh
curl -fLO https://github.com/shisan12323/proto-socialmediascraper-mcp/releases/download/v0.1.1/socialmediascraper-mcp_0.1.1-1_amd64.deb
curl -fLO https://github.com/shisan12323/proto-socialmediascraper-mcp/releases/download/v0.1.1/socialmediascraper-mcp_0.1.1-1_amd64.deb.sha256
sha256sum -c socialmediascraper-mcp_0.1.1-1_amd64.deb.sha256
sudo apt install ./socialmediascraper-mcp_0.1.1-1_amd64.deb
```

This is an explicit downloaded-file install, **not** `apt install socialmediascraper-mcp` from an official distribution repository. Installation does not add a package feed, rewrite a shell profile or change system Node. The installed launcher uses its own fixed runtime and removes `NODE_OPTIONS` preloads. It speaks MCP stdio and waits for a compatible client; it is not a human-facing `search` shell command.

## Connect an MCP client for offline planning

An illustrative stdio configuration, whose exact container/key names depend on your host:

```json
{
  "mcpServers": {
    "socialmediascraper": {
      "command": "/usr/bin/socialmediascraper-mcp",
      "env": {
        "SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS": "false",
        "SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD": "0"
      }
    }
  }
}
```

This Node client exposes `search_operations`, `inspect_operation`, `preview_request` and the default-disabled `execute_request`. First search catalog metadata, inspect an exact operation, then call `preview_request` with synthetic input such as:

```json
{
  "operation_id": "tiktok_profile",
  "parameters": {"handle": "example"},
  "idempotency_key": "debian-local-preview-0001",
  "request_count": 1
}
```

`example` is synthetic input, not a real user's data response. A successful preview reports `request_sent:false` and produces request/estimate metadata; it does not reserve credits or impose an account-level billing cap. Unknown IDs, invalid schema inputs, damaged fixed files/dependency metadata and disabled execution fail rather than returning invented data. Python adapter tool names can differ from these Node names.

## Costs, testing and removal

MIT software does not make the independent data service free. Data execution requires a separate account/key, prepaid credits, explicit opt-in, a positive process budget and current-price approval. No credentials/free data credits are bundled. The publisher tests no provider/model/paid call, hosted OAuth or GUI/IDE integration. Current auth/parameters/prices can drift beyond this dated snapshot; consult [current provider docs](https://socialmediascraper.org/docs/) before a separate execution integration.

The public Ubuntu workflow builds the actual `.deb`, installs it through native APT/dpkg inside a new empty Linux network namespace, checks original/runtime/license bytes, runs the original18 MCP assertions as a nonroot user with **no Node on PATH**, and removes the package. Public downloads/build preparation happen before that namespace. The versioned native-proof asset records the exact source commit/run, measured checks, package SHA, Node version and scope; publication is separately read back after upload. Pinned inputs and SOURCE_DATE_EPOCH are recorded, without asserting an independent reproducibility test or Debian-policy/third-party endorsement.

```sh
sudo apt remove socialmediascraper-mcp
```

No maintainer hooks or configuration files are installed. Removal is tested for package-owned launcher/runtime/app/docs; it is not a general cleanup of your MCP host or GitHub/OS configuration.

Further developer material: [20 dated scenario guides](https://github.com/aistudio12/socialmediascraper-mcp/blob/724ae6103d7f12b5212e3e60ad5399f2b64fd36e/docs/skills/index.md), [original Node adapter](https://github.com/aistudio12/socialmediascraper-mcp-node), [SocialMediaScraper website](https://socialmediascraper.org/). Original licenses and client source are preserved.

## Measured published revision

The actual installer is **30,737,852 bytes**, SHA256 `969eff04e191c0db1c0f8f1e0b284725193b3be75d573b2ebf0de17bc170f12f`. [Native run47139501893](https://github.com/shisan12323/proto-socialmediascraper-mcp/actions/runs/47139501893) at recipe source `9d450c9d3800cc840f7e4d510c2c3ba57204f03b` passed **16 packaging/lifecycle checkpoints plus the separate original18 MCP assertions**, not34 additional unique tests. Private runtime22.23.5 worked as UID1001 with no Node on the caller's PATH, inside a real empty Linux network namespace. Actual derived dependencies: libc6>=2.34, libgcc-s1>=3.4, libstdc++6>=5.2. Other platforms/host applications remain unverified.

The existing v0.1.1 release now has these three additional installer/proof/checksum assets; its four previous asset digests and tag were preserved. The original client release tag was not moved to claim it contained this later packaging recipe. Anonymous full installer download returned200 and matched the native-tested SHA; proof and checksum downloads were separately read back. This is direct GitHub distribution, not Debian archive acceptance.

The prior schema-validation/HTTP422 and first APT `--no-download` local-file pathname failure remain public/history. The actual successful native install uses ordinary local-file APT inside network isolation, followed by native removal. APT's standard kernel/service informational output is retained in the proof. The original MCP self-test retains its historical Homebrew marker text; this run did not execute Homebrew.
