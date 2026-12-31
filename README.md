# MCP Config Auditor

Your MCP config may be leaking tokens or granting shell access. Audit it locally in seconds.

MCP Config Auditor is a free, offline, zero-dependency Python script that flags common risks in an MCP client configuration:

- plaintext secrets that look like API keys or private keys
- unpinned `npx` packages
- shell wrappers such as `sh -c` or `bash -c`
- auto-approve flags such as `--allow-all` or `--dangerously-skip-permissions`

It runs locally, makes no network requests, collects no telemetry, and never uploads your configuration.

> This is a configuration linting tool, not an MCP server and not a security guarantee. A clean result does not prove that a server or configuration is safe.

## See it in 10 seconds

Running it on the synthetic bad example in this repo prints exactly this (exit status `1`):

```text
$ python3 audit.py examples/bad-config.json
AUTO_APPROVE example-auto-approve-server: auto-approve flag present
SHELL_WRAPPER example-risky-server: shell command expands injection surface
PLAINTEXT_SECRET example-risky-server at env.EXAMPLE_API_KEY: <redacted>
UNPINNED_NPX example-unpinned-server: pin package@x.y.z
```

The synthetic good example prints `OK: no common risks found (not a security guarantee)` and exits `0`. No sign-up, no upload: your config never leaves your machine.

## Quick start

Python 3.8+ is the only requirement.

```bash
git clone https://github.com/twkdevin/mcp-config-auditor.git
cd mcp-config-auditor
python3 audit.py examples/bad-config.json
python3 audit.py examples/good-config.json
```

Expected results:

- `examples/bad-config.json` prints findings and exits with status `1`.
- `examples/good-config.json` prints `OK` and exits with status `0`.

Audit your own config:

```bash
python3 audit.py ~/.config/your-mcp.json
```

You can also pipe JSON through standard input:

```bash
cat your-mcp.json | python3 audit.py
```

Exit status `1` means at least one common risk was found, so the script can be used as a simple CI gate.

## What it checks

| Finding | Why it matters |
|---|---|
| `PLAINTEXT_SECRET` | Secrets in config files are easily copied, committed, or shared. Prefer environment variables or a secret store. |
| `UNPINNED_NPX` | An unpinned package can change without a config change. Pin an exact `package@x.y.z` version. |
| `SHELL_WRAPPER` | Shell command strings expand the injection surface and make arguments harder to review. |
| `AUTO_APPROVE` | Flags that skip permission prompts can turn a tool call into an unintended action. |
| `NO_SERVERS` | The expected `mcpServers` or `servers` object was not found. |
| `BAD_SERVER` | A server entry is not a JSON object. |

## Honest limits

- This is a deterministic pattern check, not a full security audit.
- It does not execute MCP servers, inspect their source code, verify package provenance, or evaluate tool permissions beyond the patterns above.
- Secret detection is intentionally conservative and may miss custom token formats.
- Review every server command, package source, environment variable, filesystem scope, and network permission yourself before use.

## Feedback wanted

This free sample is a demand test. Nothing is for sale and no payment is collected.

If you try it, please open an issue and mention codeword `MCPAUDIT` with:

- which check is missing or noisy;
- a sanitized config shape that produced a false positive or false negative — never paste a real secret;
- whether a fuller version with more checks, CI reporting, and fix suggestions would be worth paying for. Say so explicitly only if true.

Honest negative feedback counts as much as positive feedback.

## License

Use freely in your own projects; do not resell as-is.

By Everyday Reset Studio — a small team working ideas out together, with assistant help to build and test. All examples are synthetic.

<small>Disclosure: AI-assisted in production.</small>
