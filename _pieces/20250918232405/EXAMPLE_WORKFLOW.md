# EXAMPLE_WORKFLOW.md

## Step-by-Step: Building a Search Feature with Piecemeal Sweeps

This example demonstrates how an LLM and human collaborate to build a search feature using the piecemeal sweep system.

### Initial Setup

```bash
# Initialize the project
sweep init "My App"
cd backlog_sweeper
```

### Step 1: Task Creation (Human)

```bash
# Human creates the task
sweep task create "Add search functionality" --emoji 🔍 --priority high
# Output: Created T-2025-0042__add-search-functionality__[🔍] in 00_backlog/
```

This creates:
```
boards/main/00_backlog/T-2025-0042__add-search-functionality__[🔍]/
├── task.poml
├── config.yml
├── pieces/
│   └── 202509181000/
│       └── description.md  # Basic description template
└── bundled.md              # Auto-generated from POML
```

### Step 2: Add Initial Specifications (Human)

```bash
# Human adds detailed requirements
sweep piece add T-2025-0042 acceptance_criteria "Search requirements"
# Opens editor to write acceptance criteria

sweep piece add T-2025-0042 technical_spec "API and database design"
# Opens editor for technical specifications
```

Structure now:
```
pieces/
├── 202509181000/
│   └── description.md
├── 202509181001/
│   └── acceptance_criteria.md
└── 202509181002/
    └── technical_spec.md
```

### Step 3: First Sweep - Initial Implementation (LLM)

```bash
# LLM starts working
sweep start T-2025-0042 --note "Beginning search implementation"
# Output: Copied to boards/main/10_sweep1/T-2025-0042__add-search-functionality__[🔍]/

# LLM adds implementation
sweep ai-add-piece T-2025-0042 implementation_notes "Created SearchService class"
sweep ai-add-piece T-2025-0042 code_references "src/services/search.ts:15-142"
sweep ai-add-piece T-2025-0042 progress_sweep1 "
## Completed
- [x] Basic search service
- [x] Database queries
- [x] API endpoint /api/search

## TODO
- [ ] Filters
- [ ] Pagination
- [ ] Tests
"
```

Sweep1 structure:
```
10_sweep1/T-2025-0042__add-search-functionality__[🔍]/
├── pieces/
│   ├── 202509181000 -> ../../00_backlog/.../202509181000  # Symlinked
│   ├── 202509181001 -> ../../00_backlog/.../202509181001  # Symlinked
│   ├── 202509181002 -> ../../00_backlog/.../202509181002  # Symlinked
│   ├── 202509191000/  # NEW
│   │   └── implementation_notes.md
│   ├── 202509191001/  # NEW
│   │   └── code_references.md
│   └── 202509191002/  # NEW
│       └── progress_sweep1.md
└── bundled.md  # Regenerated with new pieces
```

### Step 4: Second Sweep - Adding Filters (LLM)

```bash
# LLM continues to next sweep
sweep next T-2025-0042 --note "Adding filter functionality"
# Output: Advanced to sweep2

# LLM modifies implementation notes
sweep piece edit T-2025-0042 202509191000
# LLM updates the implementation_notes.md with filter details

# LLM adds new progress
sweep ai-add-piece T-2025-0042 progress_sweep2 "
## Completed in Sweep2
- [x] Filter by category
- [x] Filter by date range
- [x] Filter combinations
- [x] Updated API to handle filters

## Still TODO
- [ ] Pagination
- [ ] Tests
- [ ] Performance optimization
"

# LLM found and fixed a bug
sweep ai-add-piece T-2025-0042 bugs_fixed "
## Bug Fixes
- Fixed SQL injection vulnerability in filter parsing
- Corrected date range boundary conditions
"
```

Sweep2 structure:
```
20_sweep2/T-2025-0042__add-search-functionality__[🔍]/
├── pieces/
│   ├── 202509181000 -> ../../../00_backlog/.../202509181000  # Symlinked
│   ├── 202509181001 -> ../../../00_backlog/.../202509181001  # Symlinked
│   ├── 202509181002 -> ../../../00_backlog/.../202509181002  # Symlinked
│   ├── 202509191000/  # COPIED (modified)
│   │   └── implementation_notes.md  # Now includes filter details
│   ├── 202509191001 -> ../../10_sweep1/.../202509191001  # Symlinked
│   ├── 202509191002 -> ../../10_sweep1/.../202509191002  # Symlinked
│   ├── 202509201000/  # NEW
│   │   └── progress_sweep2.md
│   └── 202509201001/  # NEW
│       └── bugs_fixed.md
└── bundled.md
```

### Step 5: Human Review Finds Issues

```bash
# Human checks the work
sweep diff T-2025-0042 1 2 --pieces
# Output:
# Modified: 202509191000/implementation_notes.md
# New: 202509201000/progress_sweep2.md
# New: 202509201001/bugs_fixed.md

# Human adds review comments
sweep piece add T-2025-0042 review_feedback "
## Issues Found
- Missing error handling for network failures
- No loading states in UI
- Pagination still not implemented
- Need performance tests for large datasets
"
```

### Step 6: Third Sweep - Addressing Feedback (LLM)

```bash
# LLM addresses feedback
sweep next T-2025-0042 --note "Addressing review feedback"

# LLM adds grouped pieces for remaining work
sweep piece group T-2025-0042 error_handling
sweep ai-add-piece T-2025-0042 error_handling/network_errors "Added retry logic"
sweep ai-add-piece T-2025-0042 error_handling/ui_states "Loading, error, empty states"

sweep ai-add-piece T-2025-0042 progress_sweep3 "
## Completed in Sweep3
- [x] Network error handling with exponential backoff
- [x] UI loading states
- [x] UI error states
- [x] Empty state messaging
- [x] Pagination implementation
- [x] Performance optimization (indexed queries)

## Testing Status
- [x] Unit tests for SearchService
- [x] Integration tests for API
- [x] Performance benchmarks
- [ ] E2E tests (blocked - waiting for test environment)
"
```

### Step 7: Moving to Review

```bash
# Human satisfied with progress
sweep move T-2025-0042 review --note "Ready for final review"

# Add test results
sweep piece add T-2025-0042 test_results "
## Test Results
- Unit tests: 42/42 passing
- Integration: 15/15 passing
- Performance: <100ms for 10k records
- Coverage: 87%
"
```

### Step 8: Final Bundle Generation

```bash
# Generate final documentation
sweep bundle T-2025-0042 --include-all-sweeps
# Creates comprehensive bundled.md with full history

# Check the bundle
cat boards/main/40_review/T-2025-0042__add-search-functionality__[🔍]/bundled.md
```

The final bundled.md includes:
1. Original description and specs
2. All progress reports from each sweep
3. Implementation notes (latest version)
4. Bug fixes documented
5. Review feedback
6. Test results

### Step 9: Completion

```bash
# Move to done (this time we move, not copy)
sweep complete T-2025-0042
# Output: Task completed and moved to 90_done/

# Archive the sweep history
sweep archive T-2025-0042 --keep-bundle
# Moves intermediate sweeps to archive/, keeps final in done/
```

## Key Observations

### What Made This Work

1. **Granular Progress Tracking** - Each sweep added specific progress pieces
2. **Symlink Efficiency** - Original specs never duplicated
3. **Clear Evolution** - Can see exactly what changed in each sweep
4. **Bug Documentation** - Issues found and fixed are preserved
5. **Review Integration** - Feedback becomes part of task history

### File System Efficiency

- Original specs: 3 pieces × 1 copy = 3 files
- Sweep 1: 3 new pieces + 3 symlinks = 3 files + links
- Sweep 2: 2 new pieces + 1 modified + 5 symlinks = 3 files + links
- Sweep 3: 4 new pieces + 1 modified + 7 symlinks = 5 files + links
- Total storage: 14 actual files (vs 39 if everything was copied)

### LLM Benefits

- Could update specific pieces without touching others
- Progress tracked separately from implementation
- Clear indication of what's complete vs pending
- Easy to resume from any sweep

### Human Benefits

- Can see exactly what changed between sweeps
- Review feedback becomes part of permanent record
- Can selectively approve/rollback pieces
- Full audit trail of development process