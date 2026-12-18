"""Tiny command line front end: python3 -m stockroom.cli <command> ..."""
import sys

from .registry import resolve
from .ttl import compute_ttl


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv:
        print("usage: cli ttl BASE [HITS] | price BASE QTY | shipping TOTAL")
        return 2
    cmd, args = argv[0], argv[1:]
    if cmd == "ttl":
        hits = int(args[1]) if len(args) > 1 else 0
        print(compute_ttl(int(args[0]), hits))
    elif cmd == "price":
        print(resolve("price")(args[0], int(args[1])))
    elif cmd == "shipping":
        print(resolve("shipping")(args[0]))
    else:
        print("unknown command: %s" % cmd)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
