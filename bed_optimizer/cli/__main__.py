"""
CLI entry point - allows running as: python -m bed_optimizer.cli --help
"""
import sys
from .main import main

if __name__ == "__main__":
    sys.exit(main())