# BACKLOG_COMPATIBILITY.md

## Integrating with Existing Backlog.md Systems

This guide explains how Backlog Sweeper works alongside traditional backlog.md files and other task management systems.

## Overview

Backlog Sweeper is designed to complement, not replace, existing task management approaches. It provides a migration path that preserves your current workflows while adding powerful new capabilities.

## Compatibility Modes

### 1. Parallel Operation

Run both systems simultaneously during transition:

```bash
project/
├── backlog.md              # Existing system
├── backlog_sweeper/        # New system
│   └── boards/
│       └── main/
└── tasks/                  # Legacy tasks
```

**Benefits:**
- No immediate migration required
- Teams can adopt gradually
- Rollback is always possible

### 2. Import Mode

Import existing tasks from backlog.md:

```bash
sweep import backlog.md --preserve-ids
```

This converts entries like:
```markdown
## TODO
- [ ] Add search feature #42
- [ ] Fix login bug #38

## IN PROGRESS
- [ ] Refactor database layer #35
```

Into sweep tasks:
```
00_backlog/
├── T-0042__add-search-feature/
├── T-0038__fix-login-bug/
└── T-0035__refactor-database-layer/
```

### 3. Export Mode

Generate backlog.md from sweep tasks:

```bash
sweep export --format backlog.md > backlog.md
```

Produces:
```markdown
# Backlog

## Backlog (00_backlog)
- [ ] T-2025-0042: Add search functionality 🔍 [HIGH]
- [ ] T-2025-0043: Implement user settings ⚙️ [MEDIUM]

## Sweep 1 (10_sweep1)
- [ ] T-2025-0041: Fix authentication flow 🔐 [HIGH]

## Review (40_review)
- [ ] T-2025-0040: Update documentation 📚 [LOW]
```

## Synchronization

### Bi-directional Sync

Keep both systems in sync:

```bash
# Setup sync configuration
sweep config sync.enabled true
sweep config sync.source backlog.md
sweep config sync.interval 300  # seconds

# Manual sync
sweep sync
```

### Sync Configuration

```yaml
# .sweep/config.yml
sync:
  enabled: true
  source: ../backlog.md
  target: boards/main
  mode: bidirectional  # or 'import-only', 'export-only'
  conflict_resolution: manual  # or 'sweep-wins', 'backlog-wins'
  mappings:
    - backlog: "## TODO"
      sweep: "00_backlog"
    - backlog: "## IN PROGRESS"
      sweep: "10_sweep1"
    - backlog: "## REVIEW"
      sweep: "40_review"
    - backlog: "## DONE"
      sweep: "90_done"
```

## Migration Strategies

### Strategy 1: Big Bang Migration

Convert everything at once:

```bash
# Backup existing system
cp backlog.md backlog.md.backup
cp -r tasks/ tasks.backup/

# Migrate all tasks
sweep migrate-all --source backlog.md

# Verify migration
sweep verify-migration --compare backlog.md.backup
```

### Strategy 2: Gradual Migration

Migrate task-by-task:

```bash
# Start with new tasks only
sweep config migration.new_tasks_only true

# Migrate specific high-priority tasks
sweep migrate --id 42
sweep migrate --tag "urgent"

# Gradually expand
sweep migrate --created-after "2024-01-01"
```

### Strategy 3: Hybrid Approach

Maintain both systems with clear boundaries:

- Use backlog.md for:
  - Quick notes
  - Meeting agendas
  - High-level planning

- Use Backlog Sweeper for:
  - Active development
  - Detailed specifications
  - Progress tracking

## Field Mapping

### Standard Mappings

| Backlog.md | Backlog Sweeper | Notes |
|------------|-----------------|-------|
| `- [ ] Task` | Task directory | Checkbox becomes task status |
| `#123` | `T-0123` | ID preservation |
| `@mention` | `pieces/owner.md` | Convert to ownership piece |
| `[HIGH]` | `priority: high` | In config.yml |
| `Due: 2024-12-31` | `deadline:` | In config.yml |
| Nested items | Subtask pieces | Hierarchy preserved |

### Custom Mappings

Define in `.sweep/mappings.yml`:

```yaml
patterns:
  - pattern: '\[(\w+)\]'  # [HIGH], [LOW], etc.
    field: priority
    transform: lowercase
    
  - pattern: '@(\w+)'     # @username
    field: assignee
    piece: true  # Create as piece
    
  - pattern: '#(\d+)'     # #123
    field: id
    prefix: "T-"
    
  - pattern: 'Due:\s*(\S+)'  # Due: 2024-12-31
    field: deadline
    type: date
```

## Integration Patterns

### Pattern 1: Task Reference

Reference sweep tasks in backlog.md:

```markdown
## Current Sprint

- [ ] Feature XYZ → [sweep:T-2025-0042](backlog_sweeper/boards/main/00_backlog/T-2025-0042)
- [ ] Bug fix ABC → [sweep:T-2025-0043](backlog_sweeper/boards/main/10_sweep1/T-2025-0043)
```

### Pattern 2: Status Updates

Auto-update backlog.md with sweep progress:

```bash
# Configure auto-update
sweep config backlog.auto_update true
sweep config backlog.update_on "sweep-complete"
```

Results in:
```markdown
## IN PROGRESS
- [x] ~~Feature XYZ~~ ✅ Completed in sweep:T-2025-0042
```

### Pattern 3: Embedded Bundles

Include sweep bundles in backlog.md:

```markdown
## Completed Features

### Search Functionality
<!-- sweep:bundle:T-2025-0042 -->
[Full implementation details...auto-inserted]
<!-- /sweep:bundle:T-2025-0042 -->
```

## Tool Integrations

### GitHub Issues

```bash
# Link with GitHub
sweep config github.enabled true
sweep config github.repo "owner/repo"

# Sync issues
sweep sync-github --two-way
```

### Jira

```bash
# Configure Jira
sweep config jira.url "https://company.atlassian.net"
sweep config jira.project "PROJ"

# Import from Jira
sweep import-jira --status "To Do,In Progress"
```

### Trello

```bash
# Setup Trello sync
sweep config trello.board_id "abc123"

# Export to Trello
sweep export-trello --create-cards
```

## Common Patterns

### Daily Standup

Generate standup notes from both systems:

```bash
sweep standup --include-backlog.md
```

Output:
```markdown
## Daily Standup - 2024-09-18

### Yesterday (Completed)
- ✅ T-2025-0041: Fixed authentication flow
- ✅ Backlog #38: Updated README

### Today (In Progress)
- 🔄 T-2025-0042: Adding search filters (sweep2)
- 🔄 Backlog #39: Review PR comments

### Blockers
- ⚠️ T-2025-0043: Waiting for API specs
```

### Sprint Planning

Combine both systems for planning:

```bash
sweep sprint-plan --merge-backlog
```

### Retrospectives

Generate insights from both:

```bash
sweep retro --compare-backlog --period "2 weeks"
```

## Best Practices

### DO

- ✅ Keep clear naming conventions
- ✅ Document which system owns what
- ✅ Regular synchronization
- ✅ Consistent ID schemes
- ✅ Gradual migration
- ✅ Team training

### DON'T

- ❌ Duplicate tasks in both systems
- ❌ Manual copying between systems
- ❌ Mix metadata formats
- ❌ Force immediate adoption
- ❌ Ignore team preferences

## Troubleshooting

### Issue: Duplicate Tasks

```bash
# Find duplicates
sweep find-duplicates --check-backlog

# Merge duplicates
sweep merge-task T-0042 --with-backlog 42
```

### Issue: Sync Conflicts

```bash
# View conflicts
sweep sync --dry-run

# Resolve conflicts
sweep resolve-conflict T-0042 --prefer sweep
```

### Issue: ID Mismatches

```bash
# Remap IDs
sweep remap-ids --map "old:new"

# Verify mappings
sweep verify-ids --source backlog.md
```

## Migration Checklist

- [ ] Backup existing backlog.md
- [ ] Install Backlog Sweeper
- [ ] Configure mappings
- [ ] Test import with sample tasks
- [ ] Train team on new system
- [ ] Run parallel for 1 sprint
- [ ] Review and adjust
- [ ] Complete migration
- [ ] Archive old system

## Summary

Backlog Sweeper enhances rather than replaces existing workflows. Its compatibility features ensure smooth transition while preserving your team's established practices and historical data.