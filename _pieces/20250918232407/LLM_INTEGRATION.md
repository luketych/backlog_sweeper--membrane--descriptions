# LLM_INTEGRATION.md

## LLM Agent Guide for Piecemeal Sweep System

### Quick Start for LLMs

```bash
# Check current task status
sweep ai-status T-2025-0042 --pieces

# Add progress to current sweep
sweep ai-add-piece T-2025-0042 progress "Completed X, Y pending"

# Move to next sweep
sweep next T-2025-0042 --note "Ready for next iteration"

# Update existing piece
sweep ai-update-piece T-2025-0042 202509201000 "Added new content"
```

### Understanding Task Structure

When working with a task, understand its layout:

```json
{
  "task_id": "T-2025-0042",
  "current_sweep": 2,
  "location": "boards/main/20_sweep2/T-2025-0042__add-search__[🔍]/",
  "pieces": {
    "symlinked": ["202509181000", "202509181001"],
    "modified": ["202509191000"],
    "new": ["202509201000", "202509201001"]
  },
  "bundled": true,
  "last_update": "2025-09-20T14:30:00"
}
```

### Core LLM Commands

#### Starting Work on a Task

```bash
# First time working on a task
sweep ai-start T-2025-0042
# Response: {
#   "status": "started",
#   "sweep": 1,
#   "path": "boards/main/10_sweep1/T-2025-0042__add-search__[🔍]/",
#   "pieces_available": ["description", "acceptance_criteria"]
# }
```

#### Adding New Pieces

```bash
# Add implementation notes
sweep ai-add-piece T-2025-0042 implementation "
## Approach
Using PostgreSQL full-text search with GIN indexes

## Key Files
- src/search/service.ts
- src/search/query-builder.ts
"

# Response: {
#   "created": "202509201000/implementation.md",
#   "bundle_updated": true
# }
```

#### Updating Existing Pieces

```bash
# Modify a piece (creates new version in current sweep)
sweep ai-update-piece T-2025-0042 202509191000 "Updated content here"

# Response: {
#   "action": "modified",
#   "piece": "202509191000",
#   "previous_symlink": true,
#   "now_copied": true
# }
```

#### Progress Tracking

```bash
# Add progress for current sweep
sweep ai-progress T-2025-0042 "
- [x] Implemented search service
- [x] Added database indexes
- [ ] Write tests
- [ ] Add documentation
"

# Response: {
#   "created": "202509201001/progress_sweep2.md",
#   "completion": "50%",
#   "todos": ["Write tests", "Add documentation"]
# }
```

### Working with Sweeps

#### Understanding Sweep State

```bash
# Get detailed sweep information
sweep ai-sweep-info T-2025-0042

# Response shows:
{
  "current_sweep": 2,
  "sweep_history": [
    {
      "sweep": 1,
      "pieces_added": 3,
      "date": "2025-09-19",
      "actor": "claude-3.5"
    },
    {
      "sweep": 2,
      "pieces_added": 2,
      "pieces_modified": 1,
      "date": "2025-09-20",
      "actor": "claude-3.5"
    }
  ],
  "can_advance": true,
  "blocking_issues": []
}
```

#### Advancing to Next Sweep

```bash
# Check if ready to advance
sweep ai-ready T-2025-0042
# Response: "Missing: [tests, documentation]"

# Advance when ready
sweep ai-next T-2025-0042 --note "Tests complete, moving forward"
# Response: {
#   "advanced_to": "sweep3",
#   "path": "boards/main/30_sweep3/T-2025-0042__add-search__[🔍]/",
#   "copied_pieces": ["202509201000"],
#   "symlinked_pieces": ["202509181000", "202509181001", "202509191001"]
# }
```

### Reading Task Content

#### Get Specific Piece

```bash
# Read a specific piece
sweep ai-get-piece T-2025-0042 202509181000

# Response: {
#   "piece_id": "202509181000",
#   "filename": "description.md",
#   "content": "## Overview\nImplement search functionality...",
#   "is_symlink": true,
#   "original_location": "boards/main/00_backlog/.../pieces/202509181000"
# }
```

#### Get Bundle

```bash
# Get complete bundled view
sweep ai-get-bundle T-2025-0042

# Response: {
#   "task_id": "T-2025-0042",
#   "bundle_current": true,
#   "content": "# T-2025-0042: Add Search Functionality\n\n## Description\n...",
#   "last_generated": "2025-09-20T14:30:00"
# }
```

### Best Practices for LLMs

#### 1. Always Check Current State First

```bash
# Before making changes
sweep ai-status T-2025-0042 --detailed
```

#### 2. Add Pieces Incrementally

```bash
# Don't create huge monolithic pieces
# ❌ Bad
sweep ai-add-piece T-2025-0042 everything "500 lines of mixed content"

# ✅ Good
sweep ai-add-piece T-2025-0042 api_design "API endpoint specification"
sweep ai-add-piece T-2025-0042 database_schema "Search table design"
sweep ai-add-piece T-2025-0042 implementation_plan "Step by step plan"
```

#### 3. Track Progress Explicitly

```bash
# After each significant change
sweep ai-progress T-2025-0042 "Completed API endpoints"
```

#### 4. Use Structured Responses

```markdown
When adding implementation notes, use structure:

## What Was Done
- Specific accomplishment 1
- Specific accomplishment 2

## What Remains
- TODO item 1
- TODO item 2

## Blockers
- Any blocking issues

## Files Modified
- src/file1.ts:10-50
- src/file2.ts:100-150
```

#### 5. Handle Errors Gracefully

```bash
# Check if piece exists before updating
sweep ai-piece-exists T-2025-0042 202509191000

# Check if can advance before trying
sweep ai-can-advance T-2025-0042
```

### Common LLM Workflows

#### Workflow 1: Implementing a Feature

```bash
# 1. Start the task
sweep ai-start T-2025-0042

# 2. Read requirements
sweep ai-get-piece T-2025-0042 acceptance_criteria

# 3. Add implementation plan
sweep ai-add-piece T-2025-0042 implementation_plan "Plan details..."

# 4. Implement and track
sweep ai-add-piece T-2025-0042 code_references "Files created..."
sweep ai-progress T-2025-0042 "Basic implementation complete"

# 5. Test
sweep ai-add-piece T-2025-0042 test_results "Tests passing: 10/12"

# 6. Advance if ready
sweep ai-next T-2025-0042
```

#### Workflow 2: Fixing Bugs

```bash
# 1. Document the bug
sweep ai-add-piece T-2025-0042 bug_report "Bug details..."

# 2. Add fix
sweep ai-add-piece T-2025-0042 bug_fix "Fix implemented..."

# 3. Add test to prevent regression
sweep ai-add-piece T-2025-0042 regression_test "Test added..."

# 4. Update progress
sweep ai-progress T-2025-0042 "Bug fixed, regression test added"
```

#### Workflow 3: Responding to Review

```bash
# 1. Read review feedback
sweep ai-get-piece T-2025-0042 review_feedback

# 2. Address each point
sweep ai-add-piece T-2025-0042 review_response "Addressing feedback..."

# 3. Make required changes
sweep ai-update-piece T-2025-0042 implementation_notes "Updated based on review"

# 4. Mark ready for re-review
sweep ai-progress T-2025-0042 "All review feedback addressed"
```

### Error Handling for LLMs

Common errors and how to handle them:

```json
{
  "error": "piece_not_found",
  "message": "Piece 202509191000 not found in current sweep",
  "suggestion": "Use ai-piece-list to see available pieces"
}

{
  "error": "cannot_advance",
  "message": "Task has unresolved TODOs",
  "todos": ["Write tests", "Update documentation"],
  "suggestion": "Complete TODOs or mark them as deferred"
}

{
  "error": "piece_already_exists",
  "message": "Piece with same name exists in current timestamp",
  "suggestion": "Use different name or update existing piece"
}
```

### JSON Response Formats

All AI commands return structured JSON:

```json
// Status Response
{
  "task_id": "T-2025-0042",
  "status": "in_progress",
  "sweep": 2,
  "pieces": 8,
  "completion": "60%",
  "next_actions": ["Complete tests", "Add documentation"]
}

// Piece Creation Response
{
  "action": "created",
  "piece_id": "202509201000",
  "file": "implementation_notes.md",
  "bundle_updated": true
}

// Error Response
{
  "error": true,
  "code": "INVALID_SWEEP",
  "message": "Cannot advance beyond sweep 5",
  "current_sweep": 5,
  "max_allowed": 5
}
```

### Tips for Effective LLM Usage

1. **Be Specific in Piece Names** - Use descriptive names like `api_endpoints` not `notes`

2. **Maintain Context** - Reference piece IDs when updating: "Updating 202509191000 to add error handling"

3. **Progress Often** - Add progress pieces after each work session

4. **Check Before Acting** - Use status and info commands before modifications

5. **Structure Content** - Use markdown headers and lists in pieces

6. **Reference Code** - Always include file:line references when mentioning code

7. **Document Decisions** - Explain why, not just what

8. **Handle Interruptions** - Save state with progress pieces if interrupted