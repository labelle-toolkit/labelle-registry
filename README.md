# labelle-registry

Source of truth for Labelle provider namespace ownership and versioned package-index metadata.

## Status

The registry publishes the same releases in two files on `main`, read by labelle-cli
(`labelle providers resolve` and the no-provider hints):

- `providers.v3.json`, registry schema 3. labelle-cli reads it from
  `https://raw.githubusercontent.com/labelle-toolkit/labelle-registry/main/providers.v3.json`
  once labelle-toolkit/labelle-cli#545 is released.
- `providers.json`, registry schema 2, at
  `https://raw.githubusercontent.com/labelle-toolkit/labelle-registry/main/providers.json`.
  labelle-cli 2.x reads only this file and rejects any other schema
  (`UnsupportedProviderSchema`), so it stays at schema 2. Newer CLIs read it only when
  `providers.v3.json` answers HTTP 404.

Schema 2 (provider contract §4, labelle-cli `docs/provider-contract-v1.md`):

- each record pins one release: `package`, `repo`, `version`, the full `commit`, and the
  `sha256` of `https://codeload.github.com/<repo>/tar.gz/<commit>`;
- `namespace` and `targets` repeat what that release's `plugin.labelle` declares, so the CLI
  can name the owner of a missing target or namespace without downloading archives
  (`--accept` checks them against the verified manifest);
- `defaults` lists the exact releases `labelle init` proposes. It is empty for now.

Schema 3 is schema 2 plus a required `command_contract` on every record: the exact range
string that release's `plugin.labelle` declares at its pinned commit, e.g. `">=1.3.0 <1.6.0"`.
The CLI uses it to suggest a release it supports, and `--accept` checks it against the
verified manifest.

Adding a release means appending a record to **both files** in the same reviewed PR:
the same record in each, plus `command_contract` in `providers.v3.json`. Records are never
edited or removed once a project may have pinned them, except when the owner withdraws
a target (see below). `python3 scripts/check_registry.py`
(run by CI on every PR) fails unless both files list the same defaults and records in the
same order, and every `providers.v3.json` record carries a `command_contract`.

### Withdrawn targets

The CLI names the owner of a target from these records, so a record left for a target
that can no longer build would send users to a provider that fails. When the owner
withdraws a target, its records are removed.

- `ios`: the records of [labelle-ios](https://github.com/labelle-toolkit/labelle-ios)
  0.1.0, 0.2.0 and 0.3.0 were removed
  ([#24](https://github.com/labelle-toolkit/labelle-registry/issues/24)). It supported only
  the sokol backend, removed in
  [labelle-assembler#913](https://github.com/labelle-toolkit/labelle-assembler/issues/913),
  and the assembler refuses the `ios` target. `labelle build --platform=ios` gets no
  provider suggestion until a new labelle-ios is released here.

## Planned responsibilities

- Reviewed namespace and target ownership records.
- Release metadata containing immutable source identity, archive hash, command-contract requirements, supported host metadata, exact bootstrap Zig version, and projectless command declarations.
- Versioned index snapshots published to the existing Labelle release infrastructure.
- Default package selection as data, consistent with the agreed consent/authentication policy.

Provider workflows submit releases only for their assigned namespace. One registry publisher validates and publishes snapshots. Namespace ownership changes require review. Publication credentials belong in CI secret storage, never in this repository.

## Resolution policy

Inside projects, the CLI uses explicit project declarations and locks. Outside projects, initial resolution selects a compatible stable release and records an approved immutable global pin. Subsequent execution uses that pin; an explicitly scoped provider-update operation moves it only after successful verification/preparation. Updating the CLI binary must not silently update providers.

The registry supplies data. Resolution, verification, host-tool compilation, and execution belong to the CLI. It does not host game runtime implementations.

## Implementation references

- [Provider architecture: CLI #406](https://github.com/labelle-toolkit/labelle-cli/issues/406)
- [Agreed ownership and resolution decisions](https://github.com/labelle-toolkit/labelle-cli/issues/406#issuecomment-5843024463)
- [Contract gaps, including target lookup and default-package consent: CLI #411](https://github.com/labelle-toolkit/labelle-cli/issues/411)

Finalize the schema and publishing contract before adding live entries. Creating this repository does not authorize any provider release or namespace automatically.
