import sys

from .config import TestConfig
from .test import run_tests

def main():
    config_path = sys.argv[1] if len(sys.argv) > 1 else None
    config = TestConfig(config_path)
    run_tests(config)

if __name__ == "__main__":
    main()