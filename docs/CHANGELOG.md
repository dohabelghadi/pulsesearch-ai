# V2 portfolio release

- Separated credential-free fictional demo from a deliberately enabled live mode.
- Added bounded background jobs and actual backend progress, run-specific files and disk-based history.
- Updated Kafka producer acknowledgment and per-run fresh offsets, exact expected-ID collection, and resource cleanup.
- Validated OpenAI responses against a typed schema; invalid responses are unknown, never neutral. Added topic context and treated posts as data.
- Preserved export identifiers as strings; removed false translation field; protected CSV text cells and provided Power BI reproduction files.
- Added dependency manifests, npm lock, Dockerfiles, health checks, local binding and CI.
- Added historical aggregates, architecture, actual screenshots, synthetic evaluation and offline integration tests.
- Excluded raw and processed source posts, local credentials, dependency directories, and original Power BI cached data.

## Publish checklist
1. Confirm local demo works with the documented commands.
2. If live mode is desired, test one small run with your own credentials, then verify Kafka and Cassandra.
3. Review your own contribution and any existing collaborator attribution obligations before public release.
4. Decide on a license before publishing if you want to grant reuse rights. No new license was assumed.
5. Create a public repository named pulsesearch-ai and add the contents of this folder, not your original archive.
6. Do not force-add .env, runtime data, PBIX or dependencies.
