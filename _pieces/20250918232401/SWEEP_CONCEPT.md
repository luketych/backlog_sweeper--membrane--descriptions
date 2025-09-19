---
id: 20250918232401
title: The Sweep Concept
category: Core Concepts
difficulty: Beginner
read_time: 15 minutes
prerequisites: []
next_steps:
  - 20250918232400 (ARCHITECTURE)
  - 20250918232405 (EXAMPLE_WORKFLOW)
related:
  - 20250918232402 (FOLDER_STRUCTURE)
  - 20250918232406 (PIECE_PATTERNS)
---

# The Sweep Concept

> **Navigation**: [← Back to Index](../README.md) | **Start Here** → [Architecture](../20250918232400/ARCHITECTURE.md) → [Structure](../20250918232402/FOLDER_STRUCTURE.md)

> **Quick Links**: [Example Workflow](../20250918232405/EXAMPLE_WORKFLOW.md) | [CLI Commands](../20250918232403/CLI_COMMANDS.md) | [Piece Patterns](../20250918232406/PIECE_PATTERNS.md)

## The Sweep Methodology

### What is a Sweep?

A "sweep" is an iterative attempt to progress a task. Unlike traditional kanban where cards move from column to column, in the sweep system tasks are COPIED to the next sweep column, preserving the history of each attempt.

### Traditional Kanban vs Sweep System

**Traditional:**
```
Todo → In Progress → Review → Done
(card moves, previous state lost)
```

**Sweep System:**
```
Backlog → Sweep1 → Sweep2 → Sweep3 → Review → Done
         (copy)   (copy)   (copy)   (copy)   (final)
```

### Why Sweeps?

#### 1. LLM Reality
- AI agents rarely complete complex tasks perfectly on first attempt
- Each sweep represents an iteration with more progress
- Natural way to handle "partially complete" work

#### 2. Audit Trail
- Every attempt is preserved
- Can see exactly what changed between sweeps
- Easy to identify patterns in what takes multiple attempts

#### 3. Rollback Safety
- Never lose "almost working" code
- Can cherry-pick good parts from different sweeps
- Compare approaches side-by-side

### Sweep Lifecycle

1. **Initial Creation** - Task created in `00_backlog/`
2. **First Sweep** - Copied to `10_sweep1/` when work begins
3. **Progressive Sweeps** - Copied to `20_sweep2/`, `30_sweep3/` as work continues
4. **Human Review** - Copied to `40_review/` when ready for verification
5. **Completion** - Moved (not copied) to `90_done/` when fully complete

### Sweep Metadata

Each task file tracks its sweep history in frontmatter:

```yaml
---
id: T-2025-0042
title: Add search functionality
current_sweep: 2
max_sweep: 3
sweep_history:
  - sweep: 1
    date: 2025-09-18T10:00:00
    actor: claude-3.5
    changes: "Added basic search function"
  - sweep: 2
    date: 2025-09-18T14:00:00
    actor: claude-3.5
    changes: "Added filters, still need tests"
---
```

👤🚧

I don't like the sweep_history.

It would be confusing and challenging to keep track of this. I will take care of this manually. I will have a LLM add a commit message every time it moves a task card from one column to another, including sweep columns.

Also, do not track current_sweep or max_sweep. Only track the label, which will refer to a sweep column name if it is within one.

🚧👤

### When to Create a New Sweep

- **Time-based**: Daily sweeps for ongoing work
- **Attempt-based**: After each LLM attempt
- **Review-based**: After incorporating feedback

### Sweep Confidence

The number of sweeps naturally indicates confidence:
- 1 sweep = High confidence (got it right first try)
- 2-3 sweeps = Normal iteration
- 4+ sweeps = Complex task or struggling

### Sweep Comparison

Since each sweep is a file, comparing is trivial:
```bash
diff boards/main/10_sweep1/task.md boards/main/20_sweep2/task.md
```

---

## See Also

### Next Steps
- **[System Architecture](../20250918232400/ARCHITECTURE.md)** - Understand the technical design
- **[Example Workflow](../20250918232405/EXAMPLE_WORKFLOW.md)** - See sweeps in action
- **[Folder Structure](../20250918232402/FOLDER_STRUCTURE.md)** - Learn the directory layout

### Related Topics
- **[Piece Patterns](../20250918232406/PIECE_PATTERNS.md)** - Types of pieces in each sweep
- **[CLI Commands](../20250918232403/CLI_COMMANDS.md)** - Commands for sweep operations
- **[LLM Integration](../20250918232407/LLM_INTEGRATION.md)** - AI-powered sweep progression

### Advanced Reading
- **[Implementation Guide](../20250918232411/IMPLEMENTATION_GUIDE.md)** - Building the sweep system
- **[Risk Mitigation](../20250918232412/RISK_MITIGATION.md)** - Avoiding sweep-related pitfalls

---

[← Back to Documentation Index](../README.md) | [View Documentation Map](../MAP.md)