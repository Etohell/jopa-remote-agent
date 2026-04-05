from __future__ import annotations

import sys

from agent.main import main


if __name__ == "__main__":
    if "--headless" not in sys.argv:
        sys.argv.append("--headless")
    main()
