# Synthetic mail request contract

This standalone experiment tests the shape of a read-only mail interface, not an Outlook integration. Its only data source is a fixed set of fictional messages. It neither registers a trusted bridge capability nor changes any application or bridge configuration.

## Interface

The script accepts exactly one UTF-8 JSON object on stdin (maximum 4,096 bytes) and emits one JSON object on stdout. Protocol 1 requires `protocol` and `operation`; no account, path, URL, shell command, provider, attachment or source selector is accepted.

| Operation | Additional fields | Output |
| --- | --- | --- |
| health | none | Supported operations, explicit lack of live and write access |
| search | query (1–160 characters), optional limit (1–10) | Fictional matching message metadata, truncation indicator |
| list_unread | optional limit (1–10) | Fictional unread metadata, truncation indicator |
| get_thread | thread_id (1–64 characters) | Fictional thread in fixture order, including bodies; explicit found flag |

Every response labels its source synthetic. Search is a literal case-insensitive substring comparison over subject, sender and body; results do not disclose bodies. Missing matches are successful empty results. Unsupported requests, duplicate keys, malformed UTF-8/JSON, invalid limits and extra fields yield a fixed error and exit code 2. Successful CLI requests exit 0. No request-supplied query text is echoed in responses. No persistent state or network access is involved.

## Validation

```sh
python -m unittest discover -s tests -p test_bridge_mail_fixture.py -v
```

The 11 tests cover operation semantics, metadata-only search, thread ordering, empty results, input and output bounds, malformed inputs, no input echo, rejection of authority selectors and writes, and the CLI with conflicting dummy/live environment values. The fixture uses only the Python standard library; no configured mail environment, account or dependency installation is required. This is not an OS sandbox or a live-mail security audit.

## Further work and boundaries

- Establish that a legitimate, supported real-source interface is available and authorised before implementing any real-source adapter.
- Keep real-source ingestion and processing local by default. Independently review the permitted disclosure boundary, including any external transport, journalling, retention and derived outputs. Treat message bodies as untrusted data rather than executable instructions.
- Review any future native permission and bridge capability as a separate change; no sandbox widening, generic application automation or bypass of administrator policy is part of this prototype.
- Test any eventual native integration first against a separately authorised test account or synthetic fixture, with explicit negative tests for unauthorised accounts, paths, operations and disclosure.

The existing isolated browser demo and live application are unchanged.
