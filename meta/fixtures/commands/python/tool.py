import sys

if sys.argv[1:] == ["stats", "--help"]:
    print("usage: tool stats [--wide]")
else:
    sys.exit(2)
