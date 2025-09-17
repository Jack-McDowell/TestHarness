import sys
import json

from .test_config import TestConfig
from .test import run_tests

def print_help():
    print("Usage:")
    print("<test.json>                                           Run the specified test")
    print("  --gen-environment [<output file>]                   Generate environment configuration")
    print("  --gen-test <environment .json path> [<output file>] Generate test configuration")
    print("  --help                                              Show this help message")

def gen_environment(output_file):
    print(f"Generating environment configuration in {output_file}")

    environment_template = {
        "providers": [
            {
                "name": "hyperv",
            },
            {
                "name": "vmware",
                "vmrun_path": "<path_to_vmrun.exe>"
            }
        ],
        "vms": [
            {
                "name": "Example1",
                "username": "<username>",
                "password": "<password>",
                "clean_snapshot_name": "<snapshot_name>",
                "provider": "vmware",
                "vmx_file": "<path_to_vmx_file>",
            },
            {
                "name": "Example2",
                "username": "<username>",
                "password": "<password>",
                "clean_snapshot_name": "<snapshot_name>",
                "provider": "hyperv",
            }
        ],
        "max_threads": 4,
    }

    with open(output_file, "w") as f:
        json.dump(environment_template, f, indent=4)

def gen_test(environment_file, output_file):
    print(f"Generating test configuration in {output_file}")

    test_template = {
        "environment_config": environment_file,
        "output_dir": "output",
        "test_steps": [
            {
                "type": "command",
                "command": ["cmd", "/c", "echo Hello World"],
                "timeout": 30,
                "output_file": "output1.txt"
            },
            {
                 "type": "reboot"
            },
            {
                 "type": "put_file",
                 "local_path": "local.txt",
                 "remote_path": "/remote/path.txt"
            },
            {
                 "type": "get_file",
                 "remote_path": "/remote/path.txt"
            },
            {
                "type": "command",
                "command": ["cmd", "/c", "echo Goodbye World"],
            }
        ]
    }

    with open(output_file, "w") as f:
        json.dump(test_template, f, indent=4)

def evaluate_option(option_str, remaining_args):
    if option_str == "gen-environment" and len(remaining_args) <= 1:
        gen_environment(
            remaining_args[0] if len(remaining_args) == 1 else "environment.json"
        )
    elif option_str == "gen-test" and 1 <= len(remaining_args) <= 2:
        gen_test(
            remaining_args[0],
            remaining_args[1] if len(remaining_args) == 2 else "test.json"
        )
    else:
        print_help()

def main():
    provided_arg = sys.argv[1] if len(sys.argv) > 1 else None

    if provided_arg is None:
        print_help()
    elif provided_arg.startswith("--"):
        evaluate_option(provided_arg[2:], sys.argv[2:])
    else:
        config_path = provided_arg
        config = TestConfig(config_path)
        run_tests(config)

if __name__ == "__main__":
    main()