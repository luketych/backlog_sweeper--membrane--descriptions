# FOLDER_STRUCTURE.md

## Directory Layout

### Root Structure

```
backlog_sweeper/
├── .git/                      # Git repository (required)
├── config.yml                 # Global configuration
├── boards/                    # All kanban boards
├── templates/                 # Task templates
├── archive/                   # Completed/old sweeps
└── .gitignore                # Git ignore rules
```

### Board Structure

Each board is a self-contained kanban with sweep columns:

```
boards/
├── main/                      # Default board
│   ├── 00_backlog/           # Initial task collection
│   │   └── T-2025-0001__add-search.md
│   ├── 10_sweep1/            # First attempt
│   │   └── T-2025-0001__add-search.md (copy)
│   ├── 20_sweep2/            # Second attempt
│   │   └── T-2025-0001__add-search.md (copy)
│   ├── 30_sweep3/            # Third attempt
│   ├── 40_review/            # Human review
│   ├── 90_done/              # Completed tasks
│   └── 99_blocked/           # Blocked tasks
│
├── frontend/                  # Example swimlane board
│   ├── 00_backlog/
│   ├── 10_sweep1/
│   └── ...
│
└── experimental/              # Experimental work
    ├── 00_ideas/
    └── ...
```

### Column Naming Convention

Format: `NN_name/`
- `NN` = Two-digit number for ordering (00-99)
- `name` = Descriptive column name (lowercase, underscores)

Standard columns:
- `00_backlog/` - New tasks
- `10_sweep1/` - First attempt
- `20_sweep2/` - Second attempt  
- `30_sweep3/` - Third attempt
- `40_review/` - Ready for human review
- `90_done/` - Completed
- `99_blocked/` - Blocked/waiting

### Task File Format

```
T-YYYY-NNNN__title-slug.md
```

Examples:
- `T-2025-0042__add-search-functionality.md`
- `T-2025-0043__fix-login-bug.md`

### Task File Structure

```markdown
---
# Frontmatter (YAML)
id: T-2025-0042
title: Add search functionality
status: sweep2                # Current column (without number prefix)
current_sweep: 2              # Current sweep number
max_sweep: 2                  # Highest sweep reached
created: 2025-09-18
updated: 2025-09-18T14:30:00
assignee: claude-3.5
labels: [feature, search]
priority: high

# Sweep tracking
sweep_history:
  - sweep: 1
    date: 2025-09-18T10:00:00
    actor: claude-3.5
    changes: |
      - Added basic search function
      - Created search component
  - sweep: 2
    date: 2025-09-18T14:00:00
    actor: claude-3.5
    changes: |
      - Added filter support
      - Improved performance
      - TODO: Add tests

# Backlog.md compatibility
dependencies: []
acceptance_criteria:
  - Search returns results
  - Filters work correctly
  - Tests pass
---

## Description

Implement search functionality for the application...

## Progress

### Sweep 1
- [x] Basic search implementation
- [x] UI component
- [ ] Tests

### Sweep 2
- [x] Filter support
- [x] Performance optimization
- [ ] Tests (still pending)

## Notes

Any additional notes...
```

### Configuration File

```yaml
# config.yml
version: 1.0
default_board: main

boards:
  main:
    name: Main Development
    columns:
      - 00_backlog
      - 10_sweep1
      - 20_sweep2
      - 30_sweep3
      - 40_review
      - 90_done
      - 99_blocked
      
  frontend:
    name: Frontend Tasks
    parent: main  # Optional: inherit from main board

settings:
  auto_commit: true
  max_sweeps: 5
  task_template: templates/task.md
  
  # Backlog.md compatibility
  backlog_md_compatible: true
  import_path: ../backlog/tasks/
```

### Archive Structure

```
archive/
├── 2025-09/                  # Monthly archives
│   ├── week-37/
│   │   └── T-2025-0001__old-task.md
│   └── week-38/
│
└── boards/                   # Archived boards
    └── old-project/
```