# GridCraft Python Client

A standalone Python client for the [GridCraft](https://github.com/storytold/gridcraft) control
channel. It lets scripts, notebooks and agents drive a running GridCraft window over
newline-delimited JSON: create workbooks, write and read ranges, evaluate formulas, format cells,
create tables and charts, sort, export and save.

This repository is external to the Rust app repository. The Python package lives in
`gridcraft_mcp`; install it from this checkout.

## Requirements

- **Python 3.10+**
- **GridCraft built from current source** with:
  - challenge-based control authentication (`auth.challenge` / `serverProof`);
  - stable `doc` and `window` ids in `file.new`, `file.open` and `app.open` responses;
  - `app.open` returning import warnings together with the workbook identity.

  These protocol additions are in the Rust change of
  [storytold/gridcraft#444](https://github.com/storytold/gridcraft/pull/444). Older released
  builds (for example `0.20.0`) do **not** support `auth.challenge` or stable ids and will not
  work with this client. Build GridCraft from a revision that includes those changes, or wait
  until they are merged into `storytold/gridcraft` `main`.

## 1. Start GridCraft with a control port

Choose a directory where GridCraft may read and write files — the examples save their outputs
there. Start GridCraft **from that directory** and pass it as the automation roots. Export the
same 64-hex-character token for both GridCraft and Python:

```sh
mkdir -p "$HOME/gridcraft-output"
cd "$HOME/gridcraft-output"

export GRIDCRAFT_CONTROL_TOKEN=$(python3 -c 'import secrets; print(secrets.token_hex(32))')

# In your GridCraft checkout (a revision with the #444 Rust protocol changes):
cargo run --release -p gridcraft -- \
  --control 7979 \
  --control-token "$GRIDCRAFT_CONTROL_TOKEN" \
  --automation-read-root "$PWD" \
  --automation-write-root "$PWD"
```

Keep this terminal running. `--automation-write-root` confines GridCraft's file operations to
that folder; relative and absolute save/export paths must stay inside it.

If you do not set `GRIDCRAFT_CONTROL_TOKEN`, GridCraft creates a private `agent-control.token`
file in its settings folder (`~/.config/gridcraft` on Linux,
`~/Library/Application Support/GridCraft` on macOS, `%APPDATA%\GridCraft` on Windows). The
client reads that file automatically.

## 2. Install the Python client

In a second terminal, from this repository checkout:

```sh
cd /path/to/gridcraft-python
python3 -m venv .venv
. .venv/bin/activate
pip install -e ".[dev]"
```

The package has no third-party runtime dependencies.

## 3. Run the client

Export the same token and output directory in the Python terminal:

```sh
export GRIDCRAFT_CONTROL_TOKEN="<the token from step 1>"
export GRIDCRAFT_PYTHON_OUTPUT_DIR="$HOME/gridcraft-output"
```

Then connect to port `7979`:

```python
from gridcraft_mcp import GridCraftClient

with GridCraftClient(port=7979) as client:
    client.new_workbook()
    client.set_cell("A1", "Product")
    client.set_cell("B1", 100)
    print(client.read_range("A1:B1"))
    client.save_workbook("$HOME/gridcraft-output/example.xlsx")
```

In Python code, expand `~` yourself (`Path.home()`) or use an absolute path; `save_workbook`
passes paths to GridCraft, which does not expand `~`.

### Authentication

Every connection authenticates with the documented `auth.challenge` handshake: the client sends
a random `clientNonce`, verifies the server's HMAC proof (`serverProof`) with the token, and only
then sends its own proof. The token never crosses the wire.

Token lookup order in `GridCraftClient`:

1. `token=` argument
2. `GRIDCRAFT_CONTROL_TOKEN` environment variable
3. `token_file=` argument
4. `agent-control.token` in GridCraft's settings folder
5. legacy `$XDG_RUNTIME_DIR/gridcraft/control-<port>.token`

You can also pass `host=` (default `127.0.0.1`) and `port=` (default `7979`) to
`GridCraftClient`.

## 4. Run the examples

The four example scripts are in [`examples/`](examples). They save files to
`$GRIDCRAFT_PYTHON_OUTPUT_DIR` (or the current working directory if that variable is unset).
Set the same directory as GridCraft's `--automation-write-root`:

```sh
cd /path/to/gridcraft-python
export GRIDCRAFT_CONTROL_TOKEN="<the token from step 1>"
export GRIDCRAFT_PYTHON_OUTPUT_DIR="$HOME/gridcraft-output"

python3 examples/basic_usage.py
python3 examples/data_analysis.py
python3 examples/charts_and_tables.py
python3 examples/automation.py
```

If `GRIDCRAFT_PYTHON_OUTPUT_DIR` is unset, run the examples from GridCraft's write root so their
absolute output paths stay inside it.

## 5. Workbook targeting and reconnects

- `new_workbook()` and `open_workbook()` bind the client to the `window` and `doc` ids returned
  by GridCraft. Later reads, writes, formatting and saves include the bound `window` selector,
  so switching the active workbook or window in the UI does not redirect them.
- `save_workbook()` without a path requires a bound workbook with an existing file path; an
  untitled or unbound workbook requires an explicit path. This avoids GridCraft's interactive
  Save As dialog in unattended jobs.
- If the connection is lost or `start()` is called again, the old binding is invalidated —
  including explicit `window=`/`doc=` pins — because window numbers and document ids can be
  reused by a restarted GridCraft process. Call `new_workbook()` or `open_workbook()` to bind
  again before targeted operations.
- `open_workbook()` returns the open result, including `warnings`. Check `warnings` for lossy
  imports (for example dropped VBA) before editing or saving the workbook.

## 6. Tests

```sh
cd /path/to/gridcraft-python
pytest
```

Protocol and API tests use a real TCP control-port server started by the test suite and cover
the challenge handshake, request/reply shapes, target binding, reconnects and example API usage.
The integration test starts a real `gridcraft --control` process when `gridcraft` is on `PATH`
(or set `GRIDCRAFT_BIN` / `--gridcraft-path`); it skips if the executable is missing, there is
no display, or the installed binary predates `auth.challenge`.

## Documentation

- [Usage examples](docs/usage_examples.md) — full API reference with snippets
- [GridCraft control protocol](https://github.com/storytold/gridcraft/blob/main/docs/control-protocol.md) — request, reply and authentication details
- [GridCraft MCP tools](https://github.com/storytold/gridcraft/blob/main/docs/mcp.md) — equivalent tools exposed by `gridcraft-cli mcp`

## Licence

Dual-licensed under MIT or Apache-2.0, like GridCraft.
