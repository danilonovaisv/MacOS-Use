# mac-cleanup-py

A comprehensive macOS cleanup tool for freeing disk space and keeping your Mac tidy.

## Installation

```bash
# Clone or download the repository
cd mac-cleanup-py

# Install in editable mode
pip install -e .

# Or install globally
pip install .
```

## Usage

```bash
# Show help
mac-cleanup --help

# Show version
mac-cleanup --version

# Dry run (default) - shows what would be cleaned without deleting
mac-cleanup --dry-run

# Actually perform cleanup
mac-cleanup --no-dry-run

# Force cleanup without prompts
mac-cleanup --force

# Run specific modules only
mac-cleanup --caches --logs --temp

# Skip specific modules even with --all
mac-cleanup --all --no-trash --no-docker

# Include custom paths
mac-cleanup --custom --path /path/to/clean1 --path /path/to/second/dir

# JSON output for scripting
mac-cleanup --json

# Verbose output
mac-cleanup --verbose
```

## Cleanup Modules

### Standard Cleanup (included in `--all` by default)

| Module | Description | What it cleans |
|--------|-------------|----------------|
| **trash** | Empty the Trash | `.Trash` directory, volume `.Trashes` |
| **caches** | Clear app and browser caches | User caches, Chrome, Edge, Firefox caches |
| **logs** | Remove old log files | User logs, `/private/var/log`, `/Library/Logs` (files >30 days old) |
| **temp** | Clean temporary files | `/tmp`, user `~/tmp`, Python cache |

### Developer Clutter (included in `--all` by default)

| Module | Description | What it cleans |
|--------|-------------|----------------|
| **docker** | Clean Docker leftovers | Unused images, containers, volumes, build cache |
| **xcode** | Clean Xcode derived data | `DerivedData`, Archives, Junk |
| **simulators** | Remove iOS simulators | CoreSimulator Devices, Runtime, iOS Device Support |
| **homebrew** | Clean Homebrew caches | `brew cleanup`, old versions, cached downloads |
| **npm** | Clean npm cache | `~/.npm/cache`, npm cache files |
| **yarn** | Clean yarn cache | `~/.yarn/cache`, yarn data |
| **poetry** | Clean Poetry cache | `~/.cache/pypoetry`, Poetry temporary files |
| **gradle** | Clean Gradle caches | `~/.gradle/cache`, old builds (>90 days), builds (>180 days) |

### Custom Paths

Use `--path` to specify custom directories to clean:

```bash
mac-cleanup --custom --path /path/to/clean1 --path /path/to/second/dir
```

## Safety Features

- **`--dry-run` (default)**: Preview all cleanup actions without actually deleting anything
- **`--force`**: Skip confirmation prompts (use with caution)
- **`--no-dry-run`**: Actually perform the cleanup
- **Protected paths**: Never cleans `/System/Volumes/Data/System`, `/private/var`, `/usr`
- **Age-based filtering**: Log cleanup only removes files older than 30 days
- **Non-interactive mode**: Automatically proceeds in scripts/ CI environments
- **Input validation**: Validates all paths before cleanup

## Examples

### Quick cleanup (dry run - preview):
```bash
mac-cleanup --dry-run
```

### Full cleanup without prompts:
```bash
mac-cleanup --force
```

### Clean specific types of clutter:
```bash
mac-cleanup --caches --logs --temp --docker --xcode
```

### Skip Docker but clean everything else:
```bash
mac-cleanup --all --no-docker
```

### Custom cleanup paths:
```bash
mac-cleanup --custom --path ~/Downloads --path /tmp/project-temp
```

### JSON output for scripting:
```bash
mac-cleanup --json
```

## Output Format

### Text mode (default):
```
🧹 CLEANUP RESULTS
============================================================
  ✅ trash           -     0 items, 0.0 GB
  ❌ caches          - error: [Errno 1] Operation not permitted: 'ba8db3d0d5cab33e_0'
  ✅ logs            -     0 items, 0.0 GB
  📊 Summary: 1064413 items removed, ~63.2 GB freed
  ✅ Cleanup complete!
```

### JSON mode (`--json`):
```json
{
  "trash": {"status": "completed", "items_removed": 0, "freed_gb": 0.0},
  "caches": {"status": "error", "error": "[Errno 1] Operation not permitted: 'ba8db3d0d5cab33e_0'"},
  ...
  "summary": {"total_items": 1064413, "total_freed_gb": 63.2}
}
```

## Development

This tool is built with Python's standard library only (no external dependencies required). It uses:

- `pathlib` for path manipulation
- `subprocess` for Docker and Homebrew commands
- `shutil` for directory removal
- `logging` for status messages
- `argparse` for CLI argument parsing

## License

MIT
