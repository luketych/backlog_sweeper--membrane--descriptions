# CLI_COMMANDS.md

## Command Line Interface

### Design Principles

- Simple, intuitive commands
- LLM-friendly (easy to specify in prompts)
- Git-like subcommand structure
- Backlog.md compatibility where sensible

### Core Commands

#### Initialize & Setup

```bash
# Initialize a new sweep board
sweep init [name]
sweep init "My Project"

# Configure settings
sweep config set max_sweeps 5
sweep config set auto_commit true
```

#### Task Management

```bash
# Create a new task in backlog
sweep task create "Add search functionality"
sweep task new "Fix login bug" --priority high --label bug

# View task details
sweep task view T-2025-0042
sweep task show T-2025-0042 --sweep 2  # Show specific sweep version

# Edit task
sweep task edit T-2025-0042
```

#### Sweep Operations (Key Feature)

```bash
# Start first sweep (copy from backlog to sweep1)
sweep start T-2025-0042
sweep begin T-2025-0042 --note "Starting implementation"

# Continue to next sweep (copy from current to next)
sweep next T-2025-0042
sweep continue T-2025-0042 --note "Adding tests"

# Move to specific column
sweep move T-2025-0042 review
sweep move T-2025-0042 sweep3

# Compare sweeps
sweep diff T-2025-0042 1 2  # Compare sweep 1 and 2
sweep diff T-2025-0042       # Compare current with previous

# Rollback to previous sweep
sweep rollback T-2025-0042
sweep rollback T-2025-0042 --to-sweep 1
```

#### Board Visualization

```bash
# View board in terminal
sweep board
sweep board --board frontend
sweep board --all  # Show all boards together

# List tasks
sweep list
sweep ls --sweep 2  # List all tasks in sweep2
sweep ls --blocked  # List blocked tasks

# Export board
sweep export
sweep export --format markdown > board.md
```

#### Multiple Boards

```bash
# Create new board/swimlane
sweep board create frontend
sweep board new backend --copy-from main

# Switch default board
sweep board use frontend
sweep board switch main

# List all boards
sweep boards
sweep board list
```

#### LLM Integration Commands

```bash
# Designed for LLM usage
sweep ai-start T-2025-0042
# Returns: "Copied T-2025-0042 to sweep1. Current file: boards/main/10_sweep1/T-2025-0042.md"

sweep ai-continue T-2025-0042 --changes "Added search function, need tests"
# Returns: "Copied to sweep2. Diff shows 47 lines added."

sweep ai-status T-2025-0042
# Returns: JSON with current sweep, file path, completion status

sweep ai-ready T-2025-0042
# Returns: "Ready for review" or "Needs: [tests, documentation]"
```

#### Git Integration

```bash
# Auto-commit is default, but can be controlled
sweep commit "Manual commit message"
sweep commit --amend

# View history
sweep history T-2025-0042
sweep log --task T-2025-0042
```

#### Import/Export

```bash
# Import from backlog.md
sweep import ../backlog/tasks/*.md
sweep import --from-backlog ../my-backlog-project/

# Export to backlog.md format
sweep export --format backlog
sweep export T-2025-0042 --format backlog > task.md
```

### Command Aliases

For compatibility and convenience:

```bash
sweep task create = sweep new
sweep task view = sweep show
sweep board = sweep kanban
sweep list = sweep ls
sweep start = sweep begin
sweep next = sweep continue
```

### Output Formats

```bash
# Default: Human readable
sweep list

# JSON (for LLM/tooling)
sweep list --json
sweep board --json

# Plain (minimal, scriptable)
sweep list --plain
```

### Examples for LLM Usage

```bash
# LLM creating and working on a task
sweep task create "Implement user authentication" --priority high
# Output: Created T-2025-0044

sweep start T-2025-0044
# Output: Started sweep 1 for T-2025-0044

# After making changes...
sweep next T-2025-0044 --note "Added login endpoint, missing validation"
# Output: Advanced to sweep 2

sweep ai-status T-2025-0044
# Output: {"sweep": 2, "status": "in_progress", "needs": ["validation", "tests"]}
```

### Error Handling

Commands should have clear error messages:

```bash
sweep next T-2025-XXXX
# Error: Task T-2025-XXXX not found

sweep next T-2025-0042
# Error: Task T-2025-0042 is already at maximum sweep (3)

sweep rollback T-2025-0042
# Error: Cannot rollback - task only has 1 sweep
```