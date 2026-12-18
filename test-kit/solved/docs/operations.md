# Operations

Run the tests from the project root with `python3 -m unittest discover tests`.

The log file `logs/app.log` is written by the service, one line per entry:

    YYYY-MM-DD HH:MM:SS,mmm LEVEL [module] message

Levels are INFO, WARN and ERROR. ERROR lines start their message with an error code
such as `E1042`.

Cached lifetimes are tuned in `config.py`; they all pass through `compute_ttl`.
