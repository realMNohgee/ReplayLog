# ReplayLog ⏮️
![CI](https://github.com/realMNohgee/replaylog/actions/workflows/ci.yml/badge.svg) ![Python](https://img.shields.io/badge/python-3.9%2B-blue.svg) ![License](https://img.shields.io/badge/license-MIT-blue.svg)

**Agent session recorder & deterministic replayer.** Record every tool call and response. Replay sessions for debugging, testing, or training data generation.

> Part of the **Agentic Reliability Suite**.

## Install
```bash
git clone git@github.com:realMNohgee/replaylog.git
cd replaylog
python3 replaylog.py --help
```

## Quick start
```bash
python3 replaylog.py record --tool search --args '{"q":"AI"}' --response '{"results":5}'
python3 replaylog.py replay     # replay full session
python3 replaylog.py stats      # tool call statistics
```

## License
MIT — see [LICENSE](LICENSE).

🧰 **[Tool on Hermtica Marketplace](https://hermtica.com/marketplace)**
