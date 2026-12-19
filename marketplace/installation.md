# Build and verify distribution packages

From the reviewed source checkout, run:

```sh
python3 -B scripts/package_marketplace.py /tmp/codex-advisor-packages
python3 -B -m unittest discover -s tests -p test_marketplace.py -v
```

Choose a new output directory. The generator writes five deterministic ZIP files, a byte-identical `zolqari-agensi-<version>.zip` upload copy of the Agensi archive, and `SHA256SUMS`. It obtains the version from the canonical planner configuration. Verify downloads with `sha256sum --check --ignore-missing SHA256SUMS` in the download directory.

| Archive suffix | First step after extraction |
| --- | --- |
| `full` | Review the bundle and run `bash scripts/install.sh --global --skill-only`. |
| `skill` | Place the complete `advisor` folder in the supported Codex user or project skill directory. |
| `companion` | Run `bash advisor/bin/codex-advisor plan 'Rename a variable'`. |
| `native` | Register the extracted directory with `codex plugin marketplace add <directory>`, then run `codex plugin add codex-advisor@codex-advisor-local`. |
| `agensi` | Review the package and run the isolated script check documented in the platform report. |

The packaged planner works without sending network requests. For tagged software and source provenance, consult the public release history.

The full archive provides `bin/zolqari` and a checkout-relative `bin/cadv` alias for the current advisory CLI. It forwards the same commands and exit codes. It leaves independently installed `cadv` executables on your PATH alone.
