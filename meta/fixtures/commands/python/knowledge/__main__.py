import sys

from ._meta import main

# a project's own command, listed by its own `help`
if sys.argv[1:] == ["help"]:
    print("case <name>: Shows a case.\nhelp: Describes every command.")
else:
    main()
