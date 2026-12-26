# Installation

Requirements: Python 3.10+ (standard library only). No package installation or credentials are required.

```sh
python demo.py
python -m unittest discover -s tests -v
```

Run commands from the repository root. The demo produces synthetic results and writes a read-only report to `output/report.html`. Optional local viewing:

```sh
python -m http.server 8767 --bind 127.0.0.1 --directory output
```

Open http://127.0.0.1:8767/report.html. Bind only to loopback. Stop the demonstration server when finished.
