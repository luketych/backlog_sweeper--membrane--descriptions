# PIECE_PATTERNS.md

## Common Piece Types and Usage Patterns

### Core Specification Pieces

#### Description Piece
```
pieces/YYYYMMDDHHMM/description.md
```
- **Purpose**: Core task description and context
- **When Created**: Task initialization
- **Typically**: Symlinked across sweeps
- **Example Content**:
  ```markdown
  ## Overview
  Implement full-text search across all content types
  
  ## Background
  Users need to quickly find content...
  ```

#### Acceptance Criteria
```
pieces/YYYYMMDDHHMM/acceptance_criteria.md
```
- **Purpose**: Define success conditions
- **Format**: Checkbox list
- **Update Strategy**: Rarely modified, usually symlinked
- **Example**:
  ```markdown
  - [ ] Search returns results in <200ms
  - [ ] Supports boolean operators (AND, OR, NOT)
  - [ ] Handles 10k concurrent searches
  ```

### Progress Tracking Pieces

#### Sweep Progress
```
pieces/YYYYMMDDHHMM/progress_sweep{N}.md
```
- **Purpose**: Document what was accomplished in each sweep
- **When Created**: At the end of each sweep
- **Never**: Symlinked (always unique per sweep)
- **Template**:
  ```markdown
  ## Completed
  - [x] Item 1
  - [x] Item 2
  
  ## Attempted but Failed
  - [ ] Item 3 - Reason
  
  ## Next Steps
  - Item 4
  - Item 5
  ```

#### Cumulative Progress
```
pieces/YYYYMMDDHHMM/cumulative_progress.md
```
- **Purpose**: Running total of all completed work
- **Update Strategy**: Modified in each sweep
- **Use When**: Need single view of total progress

### Implementation Pieces

#### Code References
```
pieces/YYYYMMDDHHMM/code_references.md
```
- **Purpose**: Link task to actual code
- **Format**: File paths with line numbers
- **Example**:
  ```markdown
  ## Created Files
  - src/services/search.ts:1-245
  - src/api/search.controller.ts:15-89
  
  ## Modified Files
  - src/database/schema.sql:145-167
  - src/index.ts:23-24
  ```

#### Implementation Notes
```
pieces/YYYYMMDDHHMM/implementation_notes.md
```
- **Purpose**: Technical decisions and approach
- **Update Strategy**: Modified when approach changes
- **Includes**: Architecture decisions, trade-offs, algorithms

### Quality Assurance Pieces

#### Test Results
```
pieces/YYYYMMDDHHMM/test_results.md
```
- **Format**:
  ```markdown
  ## Unit Tests
  - Passed: 45/47
  - Failed: 2 (see details below)
  - Coverage: 89%
  
  ## Integration Tests
  - Passed: 12/12
  
  ## Failed Test Details
  1. `test_search_with_special_chars` - Unicode handling
  2. `test_concurrent_updates` - Race condition
  ```

#### Performance Metrics
```
pieces/YYYYMMDDHHMM/performance_metrics.md
```
- **Purpose**: Benchmark and performance data
- **Created**: After performance testing
- **Example**:
  ```markdown
  ## Benchmarks
  - Search latency p50: 45ms
  - Search latency p99: 180ms
  - Throughput: 5000 req/s
  - Memory usage: 120MB baseline
  ```

### Issue Tracking Pieces

#### Bugs Found
```
pieces/YYYYMMDDHHMM/bugs_found.md
```
- **Purpose**: Document discovered issues
- **Format**: Problem, impact, and fix
- **Example**:
  ```markdown
  ## BUG-001: SQL Injection in Filter
  - **Found**: Sweep 2
  - **Severity**: Critical
  - **Fix**: Parameterized queries
  - **Status**: Fixed in Sweep 2
  ```

#### Known Limitations
```
pieces/YYYYMMDDHHMM/known_limitations.md
```
- **Purpose**: Document acceptable limitations
- **Use**: When perfect solution isn't feasible

### Review and Feedback Pieces

#### Review Comments
```
pieces/YYYYMMDDHHMM/review_feedback.md
```
- **Created By**: Human reviewers
- **Format**: Issues and suggestions
- **Triggers**: Next sweep to address

#### Questions for Clarification
```
pieces/YYYYMMDDHHMM/questions.md
```
- **Purpose**: LLM or human questions
- **Resolution**: Answered in next sweep

### Grouped Piece Patterns

#### Subtasks Group
```
pieces/YYYYMMDDHHMM_subtasks/
├── subtask_01_api.md
├── subtask_02_database.md
├── subtask_03_ui.md
└── reflection.md
```
- **Purpose**: Break down complex work
- **Benefits**: Parallel work possible

#### Error Handling Group
```
pieces/YYYYMMDDHHMM_error_handling/
├── network_errors.md
├── validation_errors.md
├── database_errors.md
└── error_recovery.md
```

### Meta Pieces

#### Sweep Metadata
```
pieces/YYYYMMDDHHMM/sweep_metadata.yml
```
```yaml
sweep: 2
date: 2025-09-20T10:00:00
actor: claude-3.5
confidence: 0.75
duration: 45m
tokens_used: 12500
files_modified: 8
tests_added: 15
```

#### Dependencies Changed
```
pieces/YYYYMMDDHHMM/dependencies.md
```
- **Purpose**: Track external dependencies
- **Important For**: Security audits, updates

### Special Purpose Pieces

#### Rollback Instructions
```
pieces/YYYYMMDDHHMM/rollback_instructions.md
```
- **Created When**: Making risky changes
- **Contains**: Step-by-step rollback process

#### Deployment Notes
```
pieces/YYYYMMDDHHMM/deployment_notes.md
```
- **Purpose**: Special deployment considerations
- **Includes**: Migrations, config changes, feature flags

### Piece Lifecycle Patterns

#### Immutable Pieces (Always Symlinked)
- Original description
- Acceptance criteria
- Technical specifications
- External requirements

#### Evolving Pieces (Copied and Modified)
- Implementation notes
- Cumulative progress
- Known limitations
- Dependencies

#### Sweep-Specific Pieces (Never Symlinked)
- Progress reports
- Bugs found
- Test results
- Performance metrics

#### Review-Triggered Pieces
- Review feedback → New sweep
- Questions → Answers piece
- Failed tests → Fix piece

### Anti-Patterns to Avoid

#### ❌ Monolithic Pieces
```
pieces/YYYYMMDDHHMM/everything.md  # Bad: Too much in one file
```

#### ❌ Unnamed Timestamps
```
pieces/202509201000.md  # Bad: No directory structure
```

#### ❌ Modifying Symlinked Pieces
```
# Never edit a symlinked piece directly
# Always create new version if changes needed
```

#### ❌ Pieces Without Purpose
```
pieces/YYYYMMDDHHMM/misc.md  # Bad: Unclear purpose
pieces/YYYYMMDDHHMM/stuff.md  # Bad: Vague naming
```

### Best Practices

1. **One Concept Per Piece** - Keep pieces focused
2. **Clear Naming** - Piece name should indicate content
3. **Timestamp Everything** - Maintains chronological order
4. **Group Related Items** - Use grouped directories
5. **Document Modifications** - Note why piece was changed
6. **Preserve History** - Don't delete, archive instead