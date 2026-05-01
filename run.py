import argparse
import os
import subprocess
import sys


def main() -> int:
    parser = argparse.ArgumentParser(description="Run ApiPilot API tests")
    parser.add_argument("--env", default="test", choices=["dev", "test", "pre", "prod"])
    parser.add_argument("--clean", action="store_true", help="Clean allure result directory before running")
    args = parser.parse_args()

    os.environ["APIPILOT_ENV"] = args.env

    command = [
        sys.executable,
        "-m",
        "pytest",
        f"--env={args.env}",
        "--alluredir=reports/allure-results",
    ]
    if args.clean:
        command.append("--clean-alluredir")

    return subprocess.call(command)


if __name__ == "__main__":
    raise SystemExit(main())

