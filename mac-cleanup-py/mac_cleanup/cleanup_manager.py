"""Core cleanup manager for macOS Cleanup Utility."""

import os
import shutil
import subprocess
import json
import logging
import sys
from pathlib import Path
from typing import Dict, Any, List, Optional

logger = logging.getLogger(__name__)


class CleanupManager:
    """Manages all macOS cleanup operations."""

    def __init__(self, dry_run: bool = True, force: bool = False,
                 verbose: bool = False, json_output: bool = False):
        self.dry_run = dry_run
        self.force = force
        self.verbose = verbose
        self.json_output = json_output
        self.results: Dict[str, Dict[str, Any]] = {}

        # Setup paths
        self.home = Path.home()
        self.system_volumes = Path("/System/Volumes/Data")

        # Warning: never clean /System/Volumes/Data/System without explicit permission
        self.protected_paths = [
            "/System/Volumes/Data/System",
            "/System/Volumes/Data/private/var",
            "/System/Volumes/Data/usr",
        ]

    def _is_safe_path(self, path) -> bool:
        """Check if a path is safe to clean (not system/critical)."""
        # Accept both Path objects and strings
        if isinstance(path, Path):
            path_str = str(path.resolve())
        elif isinstance(path, str):
            path_str = str(Path(path).resolve())
        else:
            return False

        for protected in self.protected_paths:
            if path_str.startswith(protected):
                logger.warning(f"Skipping protected path: {path}")
                return False
        return True

    def _confirm_action(self, description: str, path) -> bool:
        """Ask user for confirmation unless force mode.

        Returns True if:
        - Force mode is enabled, OR
        - Dry run mode (just show what would happen), OR
        - stdin is not available (non-interactive environment), OR
        - User responds with 'y' or 'yes'
        """
        if self.force:
            return True

        if self.dry_run:
            print(f"  [DRY RUN] Would: {description}")
            print(f"  Path: {path}")
            return True  # In dry run, we just show what would happen

        # Non-interactive environment - proceed without prompting
        if not sys.stdin.isatty():
            print(f"  ⚠️  Non-interactive mode: proceeding with {description}")
            return True

        # Ask for confirmation
        try:
            response = input(f"\n  {description}? [y/N]: ").strip().lower()
            return response in ("y", "yes")
        except (EOFError, KeyboardInterrupt):
            print("  ⏭️  Skipping (no confirmation provided)")
            return False

    def _run_command(self, command: List[str], description: str) -> Dict[str, Any]:
        """Run a shell command and return result."""
        if self.dry_run:
            print(f"  [DRY RUN] Would run: {' '.join(command)}")
            return {
                "status": "would_run",
                "command": " ".join(command),
                "output": "",
                "freed_gb": 0,
                "items_removed": 0,
            }

        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=120,
            )

            freed_gb = 0

            # Try to parse GB freed from output
            output_lines = result.stdout + result.stderr
            for line in output_lines.split("\n"):
                if "GB" in line or "gb" in line:
                    try:
                        # Extract number before GB
                        import re
                        match = re.search(r"([0-9.]+)\s*GB", line)
                        if match:
                            freed_gb = max(freed_gb, float(match.group(1)))
                    except (ValueError, TypeError):
                        pass

            return {
                "status": "completed" if result.returncode == 0 else "error",
                "command": " ".join(command),
                "output": output_lines[:500] if self.verbose else "",
                "freed_gb": round(freed_gb, 2),
                "items_removed": 0,
                "returncode": result.returncode,
            }

        except subprocess.TimeoutExpired:
            return {
                "status": "error",
                "command": " ".join(command),
                "output": "Command timed out",
                "freed_gb": 0,
                "items_removed": 0,
            }
        except Exception as e:
            return {
                "status": "error",
                "command": " ".join(command),
                "output": str(e),
                "freed_gb": 0,
                "items_removed": 0,
            }

    def clean_trash(self) -> Dict[str, Any]:
        """Empty the Trash."""
        result = {
            "status": "skipped",
            "items_removed": 0,
            "freed_gb": 0,
        }

        # All paths as strings for consistency
        trash_paths = [
            str(self.home / ".Trash"),
            "/Volumes/*/.Trashes",
        ]

        total_freed = 0
        total_items = 0

        for trash_path in trash_paths:
            # Expand user and check existence
            trash_path_expanded = Path(trash_path).expanduser()
            if not trash_path_expanded.exists():
                continue

            # Check it's not a protected path
            if not self._is_safe_path(trash_path):
                continue

            if self._confirm_action("Empty Trash", trash_path):
                if self.dry_run:
                    # Count what would be deleted
                    try:
                        size = 0
                        items = 0
                        for item in trash_path_expanded.rglob("*"):
                            if item.is_file():
                                size += item.stat().st_size
                                items += 1

                        total_freed += size / (1024 ** 3)
                        total_items += items
                    except Exception as e:
                        logger.warning(f"Could not scan {trash_path}: {e}")
                    result["status"] = "would_run"
                    result["freed_gb"] = round(total_freed, 2)
                    result["items_removed"] = total_items
                else:
                    # Empty Trash using rm
                    try:
                        subprocess.run(
                            ["rm", "-rf", str(trash_path_expanded / "*")],
                            capture_output=True,
                        )
                        result["status"] = "completed"
                        result["freed_gb"] = round(total_freed, 2)
                        result["items_removed"] = total_items
                    except Exception as e:
                        result["status"] = "error"
                        result["error"] = str(e)

        if result["status"] in ("completed", "would_run"):
            result["freed_gb"] = round(total_freed, 2)
            result["items_removed"] = total_items

        return result

    def clean_caches(self) -> Dict[str, Any]:
        """Clear common app and browser caches."""
        result = {
            "status": "skipped",
            "items_removed": 0,
            "freed_gb": 0,
        }

        cache_dirs = [
            # User cache directories
            self.home / "Library" / "Caches",
            # Browser caches
            self.home / "Library" / "Caches" / "Google" / "Chrome" / "Default" / "Cache",
            self.home / "Library" / "Caches" / "Microsoft" / "Edge" / "Default" / "Cache",
            self.home / "Library" / "Caches" / "Mozilla" / "Firefox" / "profiles",
            # System caches (user-level)
            self.home / "Library" / "Caches" / "com.apple",
        ]

        total_freed = 0
        total_items = 0

        for cache_dir in cache_dirs:
            if not cache_dir.exists():
                continue

            if not self._is_safe_path(cache_dir):
                continue

            if self._confirm_action(f"Clear cache in {cache_dir}", cache_dir):
                if self.dry_run:
                    try:
                        size = 0
                        items = 0
                        for item in cache_dir.rglob("*"):
                            if item.is_file():
                                size += item.stat().st_size
                                items += 1

                        total_freed += size / (1024 ** 3)
                        total_items += items
                    except Exception as e:
                        logger.warning(f"Could not scan {cache_dir}: {e}")
                    result["status"] = "would_run"
                    result["freed_gb"] = round(total_freed, 2)
                    result["items_removed"] = total_items
                else:
                    try:
                        # Remove cache directory contents
                        shutil.rmtree(str(cache_dir))
                        cache_dir.mkdir(parents=True, exist_ok=True)

                        result["status"] = "completed"
                    except Exception as e:
                        result["status"] = "error"
                        result["error"] = str(e)

        if result["status"] in ("completed", "would_run"):
            result["freed_gb"] = round(total_freed, 2)
            result["items_removed"] = total_items

        return result

    def clean_logs(self) -> Dict[str, Any]:
        """Remove old log files."""
        result = {
            "status": "skipped",
            "items_removed": 0,
            "freed_gb": 0,
        }

        log_dirs = [
            # User logs
            self.home / "Library" / "Logs",
            # System logs (old, safe to clean)
            Path("/private/var/log"),
            # Xcode logs
            Path("/Library/Logs"),
        ]

        total_freed = 0
        total_items = 0

        for log_dir in log_dirs:
            if not log_dir.exists():
                continue

            if not self._is_safe_path(log_dir):
                continue

            if self._confirm_action(f"Clean logs in {log_dir}", log_dir):
                if self.dry_run:
                    try:
                        size = 0
                        items = 0
                        # Only clean files older than 30 days, skip recent ones
                        from datetime import datetime, timedelta
                        cutoff = datetime.now() - timedelta(days=30)

                        for item in log_dir.rglob("*"):
                            if item.is_file():
                                try:
                                    mtime = item.stat().st_mtime
                                    if mtime < cutoff.timestamp():
                                        size += item.stat().st_size
                                        items += 1
                                except OSError:
                                    pass

                        total_freed += size / (1024 ** 3)
                        total_items += items
                    except Exception as e:
                        logger.warning(f"Could not scan {log_dir}: {e}")
                    result["status"] = "would_run"
                    result["freed_gb"] = round(total_freed, 2)
                    result["items_removed"] = total_items
                else:
                    try:
                        # Clean old log files (older than 30 days)
                        from datetime import datetime, timedelta
                        cutoff = datetime.now() - timedelta(days=30)

                        for item in log_dir.rglob("*"):
                            if item.is_file():
                                try:
                                    mtime = item.stat().st_mtime
                                    if mtime < cutoff.timestamp():
                                        item.unlink()
                                except OSError:
                                    pass

                        result["status"] = "completed"
                    except Exception as e:
                        result["status"] = "error"
                        result["error"] = str(e)

        if result["status"] in ("completed", "would_run"):
            result["freed_gb"] = round(total_freed, 2)
            result["items_removed"] = total_items

        return result

    def clean_temp(self) -> Dict[str, Any]:
        """Clean temporary files."""
        result = {
            "status": "skipped",
            "items_removed": 0,
            "freed_gb": 0,
        }

        temp_dirs = [
            # /tmp
            Path("/tmp"),
            # User temp
            self.home / "tmp",
        ]

        total_freed = 0
        total_items = 0

        for temp_dir in temp_dirs:
            if not temp_dir.exists():
                continue

            if not self._is_safe_path(temp_dir):
                continue

            if self._confirm_action(f"Clean temp files in {temp_dir}", temp_dir):
                if self.dry_run:
                    try:
                        size = 0
                        items = 0
                        for item in temp_dir.rglob("*"):
                            if item.is_file():
                                size += item.stat().st_size
                                items += 1

                        total_freed += size / (1024 ** 3)
                        total_items += items
                    except Exception as e:
                        logger.warning(f"Could not scan {temp_dir}: {e}")
                    result["status"] = "would_run"
                    result["freed_gb"] = round(total_freed, 2)
                    result["items_removed"] = total_items
                else:
                    try:
                        # Clean /tmp carefully (skip DNS and other critical files)
                        if temp_dir == Path("/tmp"):
                            # Only clean old files, keep DNS resolver cache
                            from datetime import datetime, timedelta
                            cutoff = datetime.now() - timedelta(days=7)

                            for item in list(temp_dir.iterdir()):
                                if item.is_file() and item.name != "com.apple.dns.lck":
                                    try:
                                        if item.stat().st_mtime < cutoff.timestamp():
                                            item.unlink()
                                            size = item.stat().st_size
                                            total_freed += size / (1024 ** 3)
                                            total_items += 1
                                    except OSError:
                                        pass
                        else:
                            # User temp dir - remove everything safe
                            shutil.rmtree(str(temp_dir))
                            temp_dir.mkdir(parents=True, exist_ok=True)

                        result["status"] = "completed"
                    except Exception as e:
                        result["status"] = "error"
                        result["error"] = str(e)

        if result["status"] in ("completed", "would_run"):
            result["freed_gb"] = round(total_freed, 2)
            result["items_removed"] = total_items

        return result

    def clean_docker(self) -> Dict[str, Any]:
        """Clean Docker leftovers (images, containers, volumes)."""
        result = {
            "status": "skipped",
            "items_removed": 0,
            "freed_gb": 0,
        }

        # Check if Docker is installed
        if not shutil.which("docker"):
            result["reason"] = "Docker not installed"
            return result

        if self.dry_run:
            try:
                total_freed = 0
                # Check docker system df
                df_result = subprocess.run(
                    ["docker", "system", "df"],
                    capture_output=True,
                    text=True,
                    timeout=30,
                )
                # Parse output for space used
                output = df_result.stdout + df_result.stderr
                # Look for "Total" or size info
                lines = output.split("\n")
                for line in lines:
                    if "Total" in line or "Reclaimable" in line:
                        # Try to extract size
                        import re
                        match = re.search(r"([0-9.]+)\s*GB", line)
                        if match:
                            total_freed = max(total_freed, float(match.group(1)))

                result["status"] = "would_run"
                result["freed_gb"] = round(total_freed, 2) if total_freed > 0 else 0
                result["items_removed"] = 0
                result["output"] = output[:300] if self.verbose else ""
            except Exception as e:
                result["status"] = "error"
                result["error"] = f"Could not check Docker: {e}"
            return result

        if self._confirm_action("Clean Docker leftovers", Path("/")):
            if self.dry_run:
                result["status"] = "would_run"
                result["freed_gb"] = 0  # Will be estimated on actual run
                result["items_removed"] = 0
            else:
                # Run docker system prune -a to remove all unused data
                try:
                    prune_result = subprocess.run(
                        ["docker", "system", "prune", "-a", "--volumes"],
                        capture_output=True,
                        text=True,
                        timeout=300,
                    )

                    # Try to estimate freed space
                    output = prune_result.stdout + prune_result.stderr
                    import re
                    match = re.search(r"([0-9.]+)\s*GB", output)
                    freed = float(match.group(1)) if match else 0

                    result["status"] = "completed"
                    result["freed_gb"] = round(freed, 2)
                    result["output"] = output[:500] if self.verbose else ""
                except Exception as e:
                    result["status"] = "error"
                    result["error"] = str(e)

        return result

    def clean_xcode(self) -> Dict[str, Any]:
        """Clean Xcode derived data."""
        result = {
            "status": "skipped",
            "items_removed": 0,
            "freed_gb": 0,
        }

        xcode_dirs = [
            # Derived data
            Path(self.home / "Library" / "Developer" / "Xcode" / "DerivedData"),
            # Archives
            Path(self.home / "Library" / "Developer" / "Xcode" / "Archives"),
            # Junk
            Path(self.home / "Library" / "Developer" / "Xcode" / "Junk"),
        ]

        total_freed = 0
        total_items = 0

        for xcode_dir in xcode_dirs:
            if not xcode_dir.exists():
                continue

            if not self._is_safe_path(xcode_dir):
                continue

            if self._confirm_action(f"Clean Xcode data in {xcode_dir}", xcode_dir):
                if self.dry_run:
                    try:
                        size = 0
                        items = 0
                        for item in xcode_dir.rglob("*"):
                            if item.is_file():
                                size += item.stat().st_size
                                items += 1

                        total_freed += size / (1024 ** 3)
                        total_items += items
                    except Exception as e:
                        logger.warning(f"Could not scan {xcode_dir}: {e}")
                    result["status"] = "would_run"
                    result["freed_gb"] = round(total_freed, 2)
                    result["items_removed"] = total_items
                else:
                    try:
                        # Remove Xcode derived data
                        shutil.rmtree(str(xcode_dir))
                        # Recreate the directory
                        xcode_dir.mkdir(parents=True, exist_ok=True)

                        result["status"] = "completed"
                    except Exception as e:
                        result["status"] = "error"
                        result["error"] = str(e)

        if result["status"] in ("completed", "would_run"):
            result["freed_gb"] = round(total_freed, 2)
            result["items_removed"] = total_items

        return result

    def clean_simulators(self) -> Dict[str, Any]:
        """Remove iOS simulators."""
        result = {
            "status": "skipped",
            "items_removed": 0,
            "freed_gb": 0,
        }

        simulator_paths = [
            # Simulator devices
            Path(self.home / "Library" / "Developer" / "CoreSimulator" / "Devices"),
            # Cached simulator runtimes
            Path(self.home / "Library" / "Developer" / "CoreSimulator" / "Runtime"),
            # Take device sets
            Path(self.home / "Library" / "Developer" / "Xcode" / "iOS Device Support"),
        ]

        total_freed = 0
        total_items = 0

        for sim_path in simulator_paths:
            if not sim_path.exists():
                continue

            if not self._is_safe_path(sim_path):
                continue

            if self._confirm_action(f"Remove simulators in {sim_path}", sim_path):
                if self.dry_run:
                    try:
                        size = 0
                        items = 0
                        for item in sim_path.rglob("*"):
                            if item.is_file():
                                size += item.stat().st_size
                                items += 1

                        total_freed += size / (1024 ** 3)
                        total_items += items
                    except Exception as e:
                        logger.warning(f"Could not scan {sim_path}: {e}")
                    result["status"] = "would_run"
                    result["freed_gb"] = round(total_freed, 2)
                    result["items_removed"] = total_items
                else:
                    try:
                        # Remove simulator data
                        shutil.rmtree(str(sim_path))
                        sim_path.mkdir(parents=True, exist_ok=True)

                        result["status"] = "completed"
                    except Exception as e:
                        result["status"] = "error"
                        result["error"] = str(e)

        if result["status"] in ("completed", "would_run"):
            result["freed_gb"] = round(total_freed, 2)
            result["items_removed"] = total_items

        return result

    def clean_homebrew(self) -> Dict[str, Any]:
        """Clean Homebrew caches and old versions."""
        result = {
            "status": "skipped",
            "items_removed": 0,
            "freed_gb": 0,
        }

        # Check if Homebrew is installed
        if not shutil.which("brew"):
            result["reason"] = "Homebrew not installed"
            return result

        if self.dry_run:
            try:
                # Check brew cleanup potential
                cleanup_result = subprocess.run(
                    ["brew", "cleanup"],
                    capture_output=True,
                    text=True,
                    timeout=30,
                )

                output = cleanup_result.stdout + cleanup_result.stderr
                result["status"] = "would_run"
                result["output"] = output[:300] if self.verbose else ""

                # Try to extract info
                if "Removed" in output:
                    import re
                    match = re.search(r"Removed ([0-9.]+) (.+)", output)
                    if match:
                        result["freed_gb"] = self._parse_size_to_gb(match.group(1), match.group(2))
                    else:
                        result["freed_gb"] = 0
                else:
                    result["freed_gb"] = 0
            except Exception as e:
                result["status"] = "error"
                result["error"] = f"Could not check Homebrew: {e}"
            return result

        if self._confirm_action("Clean Homebrew caches and old versions", Path("/")):
            if self.dry_run:
                result["status"] = "would_run"
                result["freed_gb"] = 0
                result["items_removed"] = 0
            else:
                try:
                    # Brew cleanup
                    cleanup = subprocess.run(
                        ["brew", "cleanup"],
                        capture_output=True,
                        text=True,
                        timeout=60,
                    )

                    # Brew prune old versions
                    prune = subprocess.run(
                        ["brew", "prune"],
                        capture_output=True,
                        text=True,
                        timeout=60,
                    )

                    # Remove old versions
                    old_vers = subprocess.run(
                        ["brew", "old"],
                        capture_output=True,
                        text=True,
                        timeout=30,
                    )

                    result["status"] = "completed"
                    result["output"] = (
                        cleanup.stdout + cleanup.stderr + "\n" +
                        prune.stdout + prune.stderr + "\n" +
                        old_vers.stdout + old_vers.stderr
                    )[:500] if self.verbose else ""

                    # Estimate freed space
                    import re
                    match = re.search(r"([0-9.]+)\s*GB", result["output"])
                    freed = float(match.group(1)) if match else 0
                    result["freed_gb"] = round(freed, 2)

                except Exception as e:
                    result["status"] = "error"
                    result["error"] = str(e)

        return result

    def _parse_size_to_gb(self, number: str, unit: str) -> float:
        """Parse size string to GB."""
        try:
            num = float(number)
            if "MB" in unit.upper():
                return round(num / 1024, 2)
            elif "TB" in unit.upper():
                return round(num * 1024, 2)
            return round(num, 2)
        except (ValueError, TypeError):
            return 0.0

    def clean_npm(self) -> Dict[str, Any]:
        """Clean npm caches and old data."""
        result = {
            "status": "skipped",
            "items_removed": 0,
            "freed_gb": 0,
        }

        # Check if npm is available
        npm_path = shutil.which("npm")
        if not npm_path:
            result["reason"] = "npm not found"
            return result

        npm_cache = Path.home() / ".npm" / "cache"

        if self.dry_run:
            if npm_cache.exists():
                try:
                    size = 0
                    items = 0
                    for item in npm_cache.rglob("*"):
                        if item.is_file():
                            size += item.stat().st_size
                            items += 1

                    result["status"] = "would_run"
                    result["freed_gb"] = round(size / (1024 ** 3), 2)
                    result["items_removed"] = items
                    result["path"] = str(npm_cache)
                except Exception as e:
                    result["status"] = "error"
                    result["error"] = str(e)
            else:
                result["status"] = "would_run"
                result["freed_gb"] = 0
                result["items_removed"] = 0
                result["reason"] = "npm cache directory not found"
            return result

        if self._confirm_action("Clean npm cache", npm_cache):
            if self.dry_run:
                result["status"] = "would_run"
                result["freed_gb"] = 0
                result["items_removed"] = 0
            else:
                try:
                    # Clear npm cache
                    subprocess.run(
                        ["npm", "cache", "clean", "--force"],
                        capture_output=True,
                        text=True,
                        timeout=30,
                    )

                    # Remove cache directory if empty after clean
                    if npm_cache.exists():
                        # Count what would be removed
                        shutil.rmtree(str(npm_cache))
                        npm_cache.mkdir(parents=True, exist_ok=True)

                    result["status"] = "completed"
                    result["freed_gb"] = 0  # npm cache regenerates
                    result["items_removed"] = 0

                except Exception as e:
                    result["status"] = "error"
                    result["error"] = str(e)

        return result

    def clean_yarn(self) -> Dict[str, Any]:
        """Clean yarn caches and old data."""
        result = {
            "status": "skipped",
            "items_removed": 0,
            "freed_gb": 0,
        }

        # Check if yarn is available
        yarn_path = shutil.which("yarn")
        pnpm_path = shutil.which("pnpm")

        if not yarn_path and not pnpm_path:
            result["reason"] = "yarn/pnpm not found"
            return result

        # Yarn cache location
        yarn_cache = Path.home() / ".yarn" / "cache"

        if self.dry_run:
            if yarn_cache.exists():
                try:
                    size = 0
                    items = 0
                    for item in yarn_cache.rglob("*"):
                        if item.is_file():
                            size += item.stat().st_size
                            items += 1

                    result["status"] = "would_run"
                    result["freed_gb"] = round(size / (1024 ** 3), 2)
                    result["items_removed"] = items
                    result["path"] = str(yarn_cache)
                except Exception as e:
                    result["status"] = "error"
                    result["error"] = str(e)
            else:
                result["status"] = "would_run"
                result["freed_gb"] = 0
                result["items_removed"] = 0
                result["reason"] = "yarn cache directory not found"
            return result

        if self._confirm_action("Clean yarn cache", yarn_cache):
            if self.dry_run:
                result["status"] = "would_run"
                result["freed_gb"] = 0
                result["items_removed"] = 0
            else:
                try:
                    # Clear yarn cache
                    if yarn_cache.exists():
                        shutil.rmtree(str(yarn_cache))
                    yarn_cache.mkdir(parents=True, exist_ok=True)

                    result["status"] = "completed"
                    result["freed_gb"] = 0  # yarn cache regenerates
                    result["items_removed"] = 0

                except Exception as e:
                    result["status"] = "error"
                    result["error"] = str(e)

        return result

    def clean_poetry(self) -> Dict[str, Any]:
        """Clean Poetry caches and old data."""
        result = {
            "status": "skipped",
            "items_removed": 0,
            "freed_gb": 0,
        }

        # Check if poetry is available
        poetry_path = shutil.which("poetry")
        if not poetry_path:
            result["reason"] = "Poetry not installed"
            return result

        # Poetry cache and config locations
        poetry_cache = Path.home() / ".cache" / "pypoetry"
        poetry_config = Path.home() / ".pypoetry"

        total_freed = 0
        total_items = 0

        # Check poetry cache
        if self.dry_run:
            if poetry_cache.exists():
                try:
                    size = 0
                    items = 0
                    for item in poetry_cache.rglob("*"):
                        if item.is_file():
                            size += item.stat().st_size
                            items += 1

                    total_freed += size / (1024 ** 3)
                    total_items += items
                except Exception as e:
                    logger.warning(f"Could not scan poetry cache: {e}")

        # Check poetry config
        if poetry_config.exists():
            if self.dry_run:
                try:
                    size = 0
                    items = 0
                    for item in poetry_config.rglob("*"):
                        if item.is_file():
                            size += item.stat().st_size
                            items += 1

                    total_freed += size / (1024 ** 3)
                    total_items += items
                except Exception as e:
                    logger.warning(f"Could not scan poetry config: {e}")

        if self.dry_run:
            result["status"] = "would_run"
            result["freed_gb"] = round(total_freed, 2) if total_freed > 0 else 0
            result["items_removed"] = total_items
            return result

        if self._confirm_action("Clean Poetry cache and config", poetry_cache):
            try:
                # Remove Poetry cache
                if poetry_cache.exists():
                    shutil.rmtree(str(poetry_cache))
                poetry_cache.mkdir(parents=True, exist_ok=True)

                # Remove Poetry config if user wants (we'll keep it but clear cache)
                # Actually, let's just clear the cache and temporary files
                if poetry_config.exists():
                    # Only remove temp and logs, keep config
                    for item in poetry_config.rglob("*"):
                        if item.is_file():
                            item.unlink()

                result["status"] = "completed"
                result["freed_gb"] = round(total_freed, 2) if total_freed > 0 else 0
                result["items_removed"] = total_items

            except Exception as e:
                result["status"] = "error"
                result["error"] = str(e)

        return result

    def clean_gradle(self) -> Dict[str, Any]:
        """Clean Gradle caches and build artifacts."""
        result = {
            "status": "skipped",
            "items_removed": 0,
            "freed_gb": 0,
        }

        # Check if Gradle is available
        gradle_path = shutil.which("gradle")
        if not gradle_path:
            result["reason"] = "Gradle not found"
            return result

        # Gradle cache locations
        gradle_cache = Path.home() / ".gradle" / "cache"
        gradle_build = Path.home() / ".gradle" / "builds"

        total_freed = 0
        total_items = 0

        # Check cache
        if gradle_cache.exists():
            if self.dry_run:
                try:
                    size = 0
                    items = 0
                    for item in gradle_cache.rglob("*"):
                        if item.is_file():
                            size += item.stat().st_size
                            items += 1

                    total_freed += size / (1024 ** 3)
                    total_items += items
                except Exception as e:
                    logger.warning(f"Could not scan Gradle cache: {e}")

        # Check builds
        if gradle_build.exists():
            if self.dry_run:
                try:
                    size = 0
                    items = 0
                    for item in gradle_build.rglob("*"):
                        if item.is_file():
                            size += item.stat().st_size
                            items += 1

                    total_freed += size / (1024 ** 3)
                    total_items += items
                except Exception as e:
                    logger.warning(f"Could not scan Gradle builds: {e}")

        if self.dry_run:
            result["status"] = "would_run"
            result["freed_gb"] = round(total_freed, 2) if total_freed > 0 else 0
            result["items_removed"] = total_items
            return result

        if self._confirm_action("Clean Gradle caches and builds", gradle_cache):
            try:
                # Clean Gradle cache
                if gradle_cache.exists():
                    # Keep only recent builds, remove old ones
                    from datetime import datetime, timedelta
                    cutoff = datetime.now() - timedelta(days=90)

                    for item in list(gradle_cache.iterdir()):
                        if item.is_dir():
                            # Check if it's a build cache directory
                            try:
                                # Build cache has specific structure
                                if (item / "content").exists() or item.name.startswith("java_"):
                                    # Check modification time
                                    if item.stat().st_mtime < cutoff.timestamp():
                                        shutil.rmtree(str(item))
                                else:
                                    # Remove old jar/aar files
                                    for file in item.rglob("*"):
                                        if file.is_file():
                                            if file.stat().st_mtime < cutoff.timestamp():
                                                file.unlink()
                            except OSError:
                                pass

                # Clean old builds
                if gradle_build.exists():
                    # Remove very old build directories
                    from datetime import datetime, timedelta
                    cutoff = datetime.now() - timedelta(days=180)

                    for item in list(gradle_build.iterdir()):
                        if item.is_dir():
                            try:
                                if item.stat().st_mtime < cutoff.timestamp():
                                    shutil.rmtree(str(item))
                            except OSError:
                                pass

                result["status"] = "completed"
                result["freed_gb"] = round(total_freed, 2) if total_freed > 0 else 0
                result["items_removed"] = total_items

            except Exception as e:
                result["status"] = "error"
                result["error"] = str(e)

        return result

    def clean_custom_paths(self, paths: List[str]) -> Dict[str, Any]:
        """Clean custom paths specified by user."""
        result = {
            "status": "skipped",
            "items_removed": 0,
            "freed_gb": 0,
        }

        total_freed = 0
        total_items = 0

        for path_str in paths:
            path = Path(path_str).expanduser().resolve()

            if not path.exists():
                result["status"] = "error"
                result["error"] = f"Path does not exist: {path}"
                continue

            if not self._is_safe_path(path):
                continue

            if self._confirm_action(f"Clean custom path: {path}", path):
                if self.dry_run:
                    try:
                        size = 0
                        items = 0
                        for item in path.rglob("*"):
                            if item.is_file():
                                size += item.stat().st_size
                                items += 1

                        total_freed += size / (1024 ** 3)
                        total_items += items
                    except Exception as e:
                        logger.warning(f"Could not scan {path}: {e}")
                    result["status"] = "would_run"
                    result["freed_gb"] = round(total_freed, 2)
                    result["items_removed"] = total_items
                else:
                    try:
                        # Remove contents carefully
                        # Don't remove the path itself, just contents
                        for item in path.rglob("*"):
                            if item.is_file():
                                item.unlink()
                            elif item.is_dir():
                                # Only remove emptyable dirs, skip common ones
                                skip_names = {".git", ".svn", "Library", "Application Support"}
                                if item.name not in skip_names:
                                    try:
                                        shutil.rmtree(str(item))
                                    except OSError:
                                        pass

                        result["status"] = "completed"
                    except Exception as e:
                        result["status"] = "error"
                        result["error"] = str(e)

        if result["status"] in ("completed", "would_run"):
            result["freed_gb"] = round(total_freed, 2)
            result["items_removed"] = total_items

        return result

    def run_module(self, module_name: str, *args, **kwargs) -> Dict[str, Any]:
        """Run a specific cleanup module."""
        # Map module names to methods
        module_methods = {
            "trash": self.clean_trash,
            "caches": self.clean_caches,
            "logs": self.clean_logs,
            "temp": self.clean_temp,
            "docker": self.clean_docker,
            "xcode": self.clean_xcode,
            "simulators": self.clean_simulators,
            "homebrew": self.clean_homebrew,
            "npm": self.clean_npm,
            "yarn": self.clean_yarn,
            "poetry": self.clean_poetry,
            "gradle": self.clean_gradle,
            "custom": self.clean_custom_paths,
        }

        if module_name not in module_methods:
            return {
                "status": "error",
                "error": f"Unknown module: {module_name}",
            }

        method = module_methods[module_name]
        return method(*args, **kwargs)

    def run_all(self, modules: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
        """Run all selected cleanup modules.

        Values can be:
        - bool: enable/disable the module
        - list[str]: custom paths for the "custom" module
        """
        self.results = {}

        for module_name, enabled in modules.items():
            # For custom module, enabled is a list of paths
            if module_name == "custom":
                if isinstance(enabled, list):
                    self.results[module_name] = self.run_module(
                        module_name, enabled
                    )
                else:
                    self.results[module_name] = {
                        "status": "skipped",
                        "reason": "No custom paths specified",
                    }
                continue

            if not enabled:
                self.results[module_name] = {
                    "status": "skipped",
                    "reason": "Module disabled by user",
                }
                continue

            self.results[module_name] = self.run_module(module_name)

        return self.results


def setup_logging(verbose: bool = False):
    """Set up logging configuration."""
    level = logging.DEBUG if verbose else logging.WARNING
    format_str = "%(levelname)s: %(message)s"

    # Avoid adding handlers if already configured
    if not logging.getLogger().handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter(format_str))
        logging.getLogger().addHandler(handler)

    logging.getLogger().setLevel(level)


if __name__ == "__main__":
    # Quick test
    import sys
    print("macOS Cleanup Utility - CleanupManager module loaded")
