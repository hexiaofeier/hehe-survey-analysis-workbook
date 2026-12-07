"""Run public-package, current-example and historical numeric checks."""
import sys
sys.dont_write_bytecode = True
from validate_package import main

if __name__ == "__main__":
    raise SystemExit(main())
