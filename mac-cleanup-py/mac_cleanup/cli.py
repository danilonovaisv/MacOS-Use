"""CLI interface for macOS Cleanup Utility."""

import argparse
import sys

from .cleanup_manager import CleanupManager


def main():
    """Main entry point for the macOS cleanup CLI."""
    parser = argparse.ArgumentParser(
        prog="mac-cleanup",
        description="🧹 macOS Cleanup Utility - Free up space and keep your Mac tidy",
        epilog="Built with safety in mind. Use --dry-run to preview before acting.",
    )

    parser.add_argument(
        "--version",
        action="store_true",
        help="Show the version and exit",
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        default=True,
        help="Show what would be cleaned without actually deleting (default: enabled)",
    )

    parser.add_argument(
        "--force",
        action="store_true",
        default=False,
        help="Force cleanup without prompts (overrides --dry-run default safety)",
    )

    parser.add_argument(
        "--no-dry-run",
        action="store_false",
        dest="dry_run",
        help="Actually perform the cleanup (equivalent to --force without extra prompt)",
    )

    parser.add_argument(
        "--all",
        action="store_true",
        default=True,
        help="Run all cleanup modules (default: enabled)",
    )

    parser.add_argument(
        "--no-all",
        action="store_false",
        dest="all_modules",
        help="Run only specified modules, skip --all",
    )

    parser.add_argument(
        "--trash",
        action="store_true",
        default=None,
        help="Empty the Trash (included in --all by default)",
    )

    parser.add_argument(
        "--no-trash",
        action="store_false",
        dest="trash",
        help="Skip Trash cleanup",
    )

    parser.add_argument(
        "--caches",
        action="store_true",
        default=None,
        help="Clear user and system caches (included in --all by default)",
    )

    parser.add_argument(
        "--no-caches",
        action="store_false",
        dest="caches",
        help="Skip cache cleanup",
    )

    parser.add_argument(
        "--logs",
        action="store_true",
        default=None,
        help="Remove old log files (included in --all by default)",
    )

    parser.add_argument(
        "--no-logs",
        action="store_false",
        dest="logs",
        help="Skip log cleanup",
    )

    parser.add_argument(
        "--temp",
        action="store_true",
        default=None,
        help="Clean temporary files (/tmp, etc.) (included in --all by default)",
    )

    parser.add_argument(
        "--no-temp",
        action="store_false",
        dest="temp",
        help="Skip temporary file cleanup",
    )

    parser.add_argument(
        "--docker",
        action="store_true",
        default=None,
        help="Clean Docker leftovers (images, containers, volumes) (included in --all by default)",
    )

    parser.add_argument(
        "--no-docker",
        action="store_false",
        dest="docker",
        help="Skip Docker cleanup",
    )

    parser.add_argument(
        "--xcode",
        action="store_true",
        default=None,
        help="Clean Xcode derived data (included in --all by default)",
    )

    parser.add_argument(
        "--no-xcode",
        action="store_false",
        dest="xcode",
        help="Skip Xcode cleanup",
    )

    parser.add_argument(
        "--simulators",
        action="store_true",
        default=None,
        help="Remove iOS simulators (included in --all by default)",
    )

    parser.add_argument(
        "--no-simulators",
        action="store_false",
        dest="simulators",
        help="Skip iOS simulator cleanup",
    )

    parser.add_argument(
        "--homebrew",
        action="store_true",
        default=None,
        help="Clean Homebrew caches and old versions (included in --all by default)",
    )

    parser.add_argument(
        "--no-homebrew",
        action="store_false",
        dest="homebrew",
        help="Skip Homebrew cleanup",
    )

    parser.add_argument(
        "--npm",
        action="store_true",
        default=None,
        help="Clean npm caches and old data (included in --all by default)",
    )

    parser.add_argument(
        "--no-npm",
        action="store_false",
        dest="npm",
        help="Skip npm cleanup",
    )

    parser.add_argument(
        "--yarn",
        action="store_true",
        default=None,
        help="Clean yarn caches and old data (included in --all by default)",
    )

    parser.add_argument(
        "--no-yarn",
        action="store_false",
        dest="yarn",
        help="Skip yarn cleanup",
    )

    parser.add_argument(
        "--poetry",
        action="store_true",
        default=None,
        help="Clean Poetry caches and old data (included in --all by default)",
    )

    parser.add_argument(
        "--no-poetry",
        action="store_false",
        dest="poetry",
        help="Skip Poetry cleanup",
    )

    parser.add_argument(
        "--gradle",
        action="store_true",
        default=None,
        help="Clean Gradle caches and build artifacts (included in --all by default)",
    )

    parser.add_argument(
        "--no-gradle",
        action="store_false",
        dest="gradle",
        help="Skip Gradle cleanup",
    )

    parser.add_argument(
        "--custom",
        action="store_true",
        default=False,
        help="Include custom cleanup paths specified via --path options",
    )

    parser.add_argument(
        "--path",
        action="append",
        default=[],
        help="Add a custom path to clean (can be used multiple times)",
    )

    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        default=False,
        help="Show detailed output",
    )

    parser.add_argument(
        "--json", "-j",
        action="store_true",
        default=False,
        help="Output results as JSON",
    )

    args = parser.parse_args()

    # Handle version
    if args.version:
        from . import __version__
        print(f"mac-cleanup version {__version__}")
        sys.exit(0)

    # Initialize cleanup manager
    manager = CleanupManager(
        dry_run=args.dry_run,
        force=args.force,
        verbose=args.verbose,
        json_output=args.json,
    )

    # Determine which modules to run
    run_all = args.all_modules if args.all_modules is not None else True

    # Build module configuration
    modules = _build_modules(args, run_all)

    if args.verbose:
        print("🧹 macOS Cleanup Utility")
        print(f"   Dry run: {args.dry_run}")
        print(f"   Force: {args.force}")
        print(f"   Modules to run: {modules}")
        print()

    # Execute cleanup
    try:
        results = manager.run_all(modules)

        if args.json:
            import json
            print(json.dumps(results, indent=2))
        else:
            _print_results(results, args.verbose)

        # Summary
        total_freed = sum(r.get("freed_gb", 0) for r in results.values())
        total_items = sum(r.get("items_removed", 0) for r in results.values())

        print(f"\n📊 Summary: {total_items} items removed, ~{total_freed:.1f} GB freed")
        print("✅ Cleanup complete!")

    except KeyboardInterrupt:
        print("\n⚠️  Cleanup interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


def _build_modules(args, run_all):
    """Build the list of modules to run based on CLI arguments."""
    modules = {}

    if run_all:
        # Default: enable all modules unless explicitly disabled
        modules = {
            "trash": args.trash if args.trash is not None else True,
            "caches": args.caches if args.caches is not None else True,
            "logs": args.logs if args.logs is not None else True,
            "temp": args.temp if args.temp is not None else True,
            "docker": args.docker if args.docker is not None else True,
            "xcode": args.xcode if args.xcode is not None else True,
            "simulators": args.simulators if args.simulators is not None else True,
            "homebrew": args.homebrew if args.homebrew is not None else True,
            "npm": args.npm if args.npm is not None else True,
            "yarn": args.yarn if args.yarn is not None else True,
            "poetry": args.poetry if args.poetry is not None else True,
            "gradle": args.gradle if args.gradle is not None else True,
        }
    else:
        # Only run explicitly specified modules
        if args.trash is not None:
            modules["trash"] = args.trash
        if args.caches is not None:
            modules["caches"] = args.caches
        if args.logs is not None:
            modules["logs"] = args.logs
        if args.temp is not None:
            modules["temp"] = args.temp
        if args.docker is not None:
            modules["docker"] = args.docker
        if args.xcode is not None:
            modules["xcode"] = args.xcode
        if args.simulators is not None:
            modules["simulators"] = args.simulators
        if args.homebrew is not None:
            modules["homebrew"] = args.homebrew
        if args.npm is not None:
            modules["npm"] = args.npm
        if args.yarn is not None:
            modules["yarn"] = args.yarn
        if args.poetry is not None:
            modules["poetry"] = args.poetry
        if args.gradle is not None:
            modules["gradle"] = args.gradle

    # Handle custom paths
    if args.custom and args.path:
        modules["custom"] = args.path

    return modules


def _print_results(results, verbose):
    """Print formatted cleanup results."""
    print("\n" + "=" * 60)
    print("🧹 CLEANUP RESULTS")
    print("=" * 60)

    for module, result in results.items():
        status = result.get("status", "unknown")
        if status == "completed":
            items = result.get("items_removed", 0)
            freed = result.get("freed_gb", 0)
            print(f"  ✅ {module:15s} - {items:5d} items, {freed:.1f} GB")
        elif status == "skipped":
            reason = result.get("reason", "")
            print(f"  ⏭️  {module:15s} - skipped: {reason}")
        elif status == "error":
            error = result.get("error", "")
            print(f"  ❌ {module:15s} - error: {error}")
        else:
            print(f"  ❓ {module:15s} - {status}")

    if verbose:
        print("\n" + "=" * 60)
        print("📦 DETAILED OUTPUT")
        print("=" * 60)
        for module, result in results.items():
            print(f"\n{module.upper()}:")
            for key, value in result.items():
                if key not in ["status", "items_removed", "freed_gb"]:
                    print(f"  {key}: {value}")


if __name__ == "__main__":
    main()
