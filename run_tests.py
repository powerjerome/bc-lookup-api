"""
Test runner script for BC Assessment API.

This script provides convenient commands for running different types of tests
with appropriate configuration and reporting.
"""

import subprocess
import sys
from pathlib import Path
import argparse


def run_command(command: list, description: str) -> int:
    """Run a command and return exit code."""
    print(f"\n🚀 {description}")
    print(f"Command: {' '.join(command)}")
    print("-" * 60)
    
    try:
        result = subprocess.run(command, check=False)
        if result.returncode == 0:
            print(f"✅ {description} completed successfully")
        else:
            print(f"❌ {description} failed with exit code {result.returncode}")
        return result.returncode
    except Exception as e:
        print(f"❌ Error running {description}: {e}")
        return 1


def run_unit_tests(verbose: bool = False, coverage: bool = True) -> int:
    """Run unit tests."""
    command = ["python", "-m", "pytest", "tests/unit/"]
    
    if verbose:
        command.extend(["-v", "-s"])
    
    if coverage:
        command.extend([
            "--cov=app",
            "--cov-report=term-missing",
            "--cov-report=html:htmlcov"
        ])
    
    return run_command(command, "Running unit tests")


def run_integration_tests(verbose: bool = False) -> int:
    """Run integration tests."""
    command = ["python", "-m", "pytest", "tests/integration/"]
    
    if verbose:
        command.extend(["-v", "-s"])
    
    return run_command(command, "Running integration tests")


def run_all_tests(verbose: bool = False, coverage: bool = True) -> int:
    """Run all tests."""
    command = ["python", "-m", "pytest", "tests/"]
    
    if verbose:
        command.extend(["-v", "-s"])
    
    if coverage:
        command.extend([
            "--cov=app",
            "--cov-report=term-missing",
            "--cov-report=html:htmlcov",
            "--cov-report=xml:coverage.xml"
        ])
    
    return run_command(command, "Running all tests")


def run_linting() -> int:
    """Run code linting."""
    commands = [
        (["python", "-m", "flake8", "app", "tests"], "Running flake8 linting"),
        (["python", "-m", "black", "--check", "app", "tests"], "Running black formatting check"),
        (["python", "-m", "isort", "--check-only", "app", "tests"], "Running import sorting check")
    ]
    
    exit_code = 0
    for command, description in commands:
        result = run_command(command, description)
        if result != 0:
            exit_code = result
    
    return exit_code


def run_type_checking() -> int:
    """Run type checking with mypy."""
    command = ["python", "-m", "mypy", "app"]
    return run_command(command, "Running type checking")


def format_code() -> int:
    """Format code with black and isort."""
    commands = [
        (["python", "-m", "black", "app", "tests"], "Formatting code with black"),
        (["python", "-m", "isort", "app", "tests"], "Sorting imports with isort")
    ]
    
    exit_code = 0
    for command, description in commands:
        result = run_command(command, description)
        if result != 0:
            exit_code = result
    
    return exit_code


def run_quality_checks() -> int:
    """Run all quality checks (linting, type checking, tests)."""
    print("🔍 Running comprehensive quality checks...\n")
    
    checks = [
        (run_linting, "Code linting"),
        (run_type_checking, "Type checking"),
        (lambda: run_all_tests(coverage=True), "All tests with coverage")
    ]
    
    failed_checks = []
    
    for check_func, check_name in checks:
        result = check_func()
        if result != 0:
            failed_checks.append(check_name)
    
    if failed_checks:
        print(f"\n❌ Quality checks failed: {', '.join(failed_checks)}")
        return 1
    else:
        print("\n✅ All quality checks passed!")
        return 0


def main():
    """Main entry point for test runner."""
    parser = argparse.ArgumentParser(description="BC Assessment API Test Runner")
    parser.add_argument(
        "command",
        choices=["unit", "integration", "all", "lint", "type-check", "format", "quality"],
        help="Test command to run"
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Enable verbose output"
    )
    parser.add_argument(
        "--no-coverage",
        action="store_true",
        help="Disable coverage reporting"
    )
    
    args = parser.parse_args()
    
    # Change to project root directory
    project_root = Path(__file__).parent
    import os
    os.chdir(project_root)
    
    coverage = not args.no_coverage
    
    if args.command == "unit":
        exit_code = run_unit_tests(args.verbose, coverage)
    elif args.command == "integration":
        exit_code = run_integration_tests(args.verbose)
    elif args.command == "all":
        exit_code = run_all_tests(args.verbose, coverage)
    elif args.command == "lint":
        exit_code = run_linting()
    elif args.command == "type-check":
        exit_code = run_type_checking()
    elif args.command == "format":
        exit_code = format_code()
    elif args.command == "quality":
        exit_code = run_quality_checks()
    else:
        print(f"Unknown command: {args.command}")
        exit_code = 1
    
    sys.exit(exit_code)


if __name__ == "__main__":
    main()