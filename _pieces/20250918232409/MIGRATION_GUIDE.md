# MIGRATION_GUIDE.md

## Migrating to Piecemeal Tasks

### Overview

This guide helps you migrate from:
- Traditional single-file task systems (like backlog.md)
- Monolithic task management
- Simple markdown files

To:
- Piecemeal task directories
- POML-based assembly
- Piece-based tracking

### Migration Strategies

#### Strategy 1: Clean Start (Recommended)

Best for: New projects or major refactors

```bash
# 1. Initialize fresh sweep system
sweep init "My Project"

# 2. Import existing tasks as initial pieces
sweep import ../old-tasks/*.md --as-pieces

# 3. Each old task becomes a piece in new task
# Old: task-123.md
# New: T-2025-0123/pieces/202509201000/imported_content.md
```

#### Strategy 2: Gradual Migration

Best for: Active projects that can't stop

```bash
# 1. Run both systems in parallel
project/
├── backlog/        # Keep existing (backlog.md)
├── boards/         # New sweep system
└── .git/

# 2. Migrate task by task
sweep migrate-task ../backlog/tasks/task-123.md

# 3. Sync changes back if needed
sweep sync push --to-backlog
```

#### Strategy 3: Bulk Conversion

Best for: Completed projects needing archive

```bash
# 1. Bulk import with structure preservation
sweep migrate-all ../old-project \
  --preserve-history \
  --generate-pieces \
  --maintain-ids

# 2. Verify migration
sweep validate --all
sweep report migration
```

### Step-by-Step Migration

#### Step 1: Analyze Current Structure

```bash
# Understand what you have
find ../old-project -name "*.md" -type f | head -20

# Check task format
head -50 ../old-project/task-001.md

# Count tasks
find ../old-project -name "task-*.md" | wc -l
```

#### Step 2: Prepare Migration Config

Create `migration-config.yml`:
```yaml
migration:
  source: ../backlog/tasks
  target: boards/main/00_backlog
  
  rules:
    # Map old status to sweep columns
    status_mapping:
      "To Do": "00_backlog"
      "In Progress": "10_sweep1"
      "Review": "40_review"
      "Done": "90_done"
    
    # How to split content into pieces
    piece_extraction:
      - pattern: "## Description"
        piece_name: "description"
      - pattern: "## Acceptance Criteria"
        piece_name: "acceptance_criteria"
      - pattern: "## Notes"
        piece_name: "implementation_notes"
    
    # ID mapping
    id_format: 
      old: "task-{number}"
      new: "T-2025-{number:04d}"
```

#### Step 3: Run Migration

```bash
# Dry run first
sweep migrate --config migration-config.yml --dry-run

# Review what will happen
cat migration-report.md

# Execute migration
sweep migrate --config migration-config.yml --execute

# Output:
# Migrating 156 tasks...
# ✓ task-001 → T-2025-0001__implement-login__[🔐]
# ✓ task-002 → T-2025-0002__fix-navigation__[🐛]
# ...
# Migration complete: 156 tasks migrated
```

#### Step 4: Verify Migration

```bash
# Check task count matches
sweep count
# Output: 156 tasks

# Validate all tasks
sweep validate --all

# Spot check specific tasks
sweep task view T-2025-0001
diff ../backlog/tasks/task-001.md boards/main/*/T-2025-0001*/bundled.md
```

### Splitting Monolithic Files into Pieces

#### Before: Single File
```markdown
<!-- task-123.md -->
---
id: task-123
title: Add search
status: In Progress
---

## Description
Implement search functionality...

## Acceptance Criteria
- Search works
- Fast response

## Implementation Notes
Using PostgreSQL full-text...

## Progress
- [x] Basic implementation
- [ ] Tests
```

#### After: Piecemeal Structure
```
T-2025-0123__add-search__[🔍]/
├── task.poml
├── config.yml
├── pieces/
│   ├── 202509201000/
│   │   └── description.md         # "Implement search functionality..."
│   ├── 202509201001/
│   │   └── acceptance_criteria.md # "- Search works\n- Fast response"
│   ├── 202509201002/
│   │   └── implementation_notes.md # "Using PostgreSQL full-text..."
│   └── 202509201003/
│       └── progress.md            # "- [x] Basic implementation\n- [ ] Tests"
└── bundled.md                     # Regenerated full view
```

#### Migration Script Example

```python
# migrate_task.py
import os
import re
import yaml
from datetime import datetime

def migrate_task(old_file, target_dir):
    # Read old task
    with open(old_file) as f:
        content = f.read()
    
    # Parse frontmatter
    frontmatter, body = extract_frontmatter(content)
    
    # Create task directory
    task_id = generate_task_id(frontmatter['id'])
    task_dir = f"{target_dir}/{task_id}__{slugify(frontmatter['title'])}__[📋]"
    os.makedirs(f"{task_dir}/pieces", exist_ok=True)
    
    # Split into pieces
    pieces = extract_pieces(body)
    
    # Create piece directories
    for idx, (name, content) in enumerate(pieces.items()):
        timestamp = datetime.now().strftime("%Y%m%d%H%M")
        piece_dir = f"{task_dir}/pieces/{timestamp}{idx:02d}"
        os.makedirs(piece_dir)
        
        with open(f"{piece_dir}/{name}.md", 'w') as f:
            f.write(content)
    
    # Generate task.poml
    create_poml(task_dir, pieces.keys())
    
    # Generate config.yml
    create_config(task_dir, frontmatter)
    
    # Generate bundle
    run_command(f"sweep bundle {task_id}")
```

### Handling Special Cases

#### Case 1: Tasks with Attachments

```bash
# Old structure
task-123.md
task-123-files/
  ├── screenshot.png
  └── design.pdf

# New structure  
T-2025-0123__[📎]/
  └── pieces/
      └── 202509201000_attachments/
          ├── screenshot.png
          ├── design.pdf
          └── manifest.md
```

#### Case 2: Nested Subtasks

```bash
# Old: Subtasks in single file
## Subtasks
- [ ] Task 1
  - [ ] Subtask 1.1
  - [ ] Subtask 1.2

# New: Grouped pieces
pieces/202509201000_subtasks/
  ├── task_01.md
  ├── task_01_01.md
  └── task_01_02.md
```

#### Case 3: Long-form Documentation

```bash
# Split long sections into logical pieces
pieces/
  ├── 202509201000/overview.md
  ├── 202509201001/architecture.md
  ├── 202509201002/api_design.md
  └── 202509201003/database_schema.md
```

### Post-Migration Tasks

#### 1. Update Git Configuration

```bash
# Handle symlinks properly
git config core.symlinks true

# Add to .gitignore
echo ".poml_cache/" >> .gitignore
echo "*.backup" >> .gitignore
```

#### 2. Update CI/CD

```yaml
# .github/workflows/validate.yml
- name: Validate task structure
  run: |
    sweep validate --all
    sweep bundle --check-all
```

#### 3. Team Training

Create training materials:
```bash
# Generate examples from migrated tasks
sweep examples generate --from-migrated

# Create cheat sheet
sweep docs cheatsheet > CHEATSHEET.md
```

#### 4. Set Up Automation

```bash
# Auto-bundle on piece changes
sweep config set auto_bundle true

# Auto-commit on sweeps
sweep config set auto_commit true

# Set up watchers
sweep watch --auto-bundle --auto-commit
```

### Rollback Plan

If migration fails:

```bash
# 1. Backup before migration
tar -czf backup-pre-migration.tar.gz ../old-project

# 2. If issues, restore
rm -rf boards/
tar -xzf backup-pre-migration.tar.gz

# 3. Or keep both systems
ln -s ../old-project/tasks backlog-classic
# Use old system while gradually migrating
```

### Migration Checklist

- [ ] Backup existing tasks
- [ ] Create migration config
- [ ] Run dry-run migration
- [ ] Review migration report
- [ ] Execute migration
- [ ] Validate all tasks
- [ ] Update git configuration
- [ ] Update documentation
- [ ] Train team on new system
- [ ] Set up automation
- [ ] Monitor for issues (1 week)
- [ ] Remove old system (after confirmation)

### Common Migration Issues

#### Issue: Encoding problems with emojis
```bash
# Fix: Set UTF-8 encoding
export LANG=en_US.UTF-8
export LC_ALL=en_US.UTF-8
```

#### Issue: Path too long on Windows
```bash
# Fix: Use shorter task IDs
sweep config set id_format "T-{number:03d}"
```

#### Issue: Too many pieces generated
```bash
# Fix: Adjust extraction rules
sweep migrate --min-piece-size 100  # Skip tiny pieces
```

### Getting Help

```bash
# Migration-specific help
sweep help migrate

# Check migration status
sweep migration status

# Get migration report
sweep migration report --detailed
```