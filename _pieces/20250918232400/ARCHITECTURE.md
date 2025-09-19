---
id: 20250918232400
title: System Architecture
category: Core Concepts
difficulty: Intermediate
read_time: 20 minutes
prerequisites:
  - 20250918232401 (SWEEP_CONCEPT)
next_steps:
  - 20250918232402 (FOLDER_STRUCTURE)
  - 20250918232411 (IMPLEMENTATION_GUIDE)
related:
  - 20250918232412 (RISK_MITIGATION)
  - 20250918232413 (TESTING_STRATEGY)
---

# System Architecture

> **Navigation**: [← Back to Index](../README.md) | [Concepts](../20250918232401/SWEEP_CONCEPT.md) → **Architecture** → [Structure](../20250918232402/FOLDER_STRUCTURE.md)

> **Quick Links**: [Implementation](../20250918232411/IMPLEMENTATION_GUIDE.md) | [Risks](../20250918232412/RISK_MITIGATION.md) | [Testing](../20250918232413/TESTING_STRATEGY.md)

## Backlog Sweeper - System Architecture

### Core Philosophy

Backlog Sweeper extends the concept of a kanban board by replacing "movement" with "sweeps" - iterative copies that preserve the full history of task evolution. This is designed specifically for LLM-assisted development where tasks rarely complete perfectly on the first attempt.

👤🚧*Modify the Core Philosophy so that in addition to using at like a trditional kanban it also supports special labels/columns called "sweep columns" that exhibit this special behaviour.*🚧👤



### Key Principles

1. **Copy, Don't Move** - Tasks are copied between sweep columns, preserving each iteration
2. **Filesystem as Database** - Everything visible as files and folders, no hidden state
3. **Git-Native** - Every operation is git-friendly, automatic commits on changes
4. **LLM-Optimized** - Simple, predictable structure that AI agents can easily navigate
5. **Backwards Compatible** - Can import/export from backlog.md format

### System Components

#### 1. Boards
- Each board is a directory containing sweep columns
- Boards can represent different projects or swimlanes
- Default board: `boards/main/`

#### 2. Sweep Columns  
- Numbered folders representing progressive task states
- Format: `NN_name/` (e.g., `00_backlog/`, `10_sweep1/`, `20_sweep2/`)
- Tasks are COPIED (not moved) between sweeps

#### 3. Task Files
- Markdown files with YAML frontmatter
- Naming: `T-YYYY-NNNN__title-slug.md`
- Compatible with backlog.md format

#### 4. Sweep Tracking
- Each task copy represents a point-in-time snapshot
- Frontmatter tracks current sweep number
- Diff between sweeps shows progression

### Design Decisions

**Why Sweeps?**
- LLMs often need multiple attempts to complete complex tasks
- Preserves history of what was tried
- Easy rollback to any previous state
- Natural versioning without complex event systems

**Why Copy Instead of Move?**
- Never lose work that was "almost right"
- Can compare attempts side-by-side
- Git tracks the full evolution naturally
- Confidence emerges from iteration count

**Why Filesystem-Based?**
- Transparent - everything visible with `ls`
- Git-friendly - natural versioning and branching
- Tool-agnostic - edit with any text editor
- Debug-friendly - no hidden database state