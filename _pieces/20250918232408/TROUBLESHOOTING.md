# TROUBLESHOOTING.md

## Common Issues and Solutions

### Task Management Issues

#### Problem: Cannot find task
```bash
sweep task view T-2025-0042
# Error: Task T-2025-0042 not found
```

**Solutions:**
1. Check if task exists in any sweep:
   ```bash
   find boards -name "T-2025-0042*" -type d
   ```

2. Check if task ID is correct:
   ```bash
   sweep list --all | grep 0042
   ```

3. Check if in different board:
   ```bash
   sweep board list
   sweep board use [correct-board]
   ```

#### Problem: Task directory corrupted
```
boards/main/10_sweep1/T-2025-0042__search__[🔍]/
├── task.poml  (missing)
├── pieces/    (exists)
└── bundled.md (outdated)
```

**Solution:**
```bash
# Restore task.poml from template
sweep repair T-2025-0042 --restore-poml

# Regenerate bundle
sweep bundle T-2025-0042 --force

# Verify structure
sweep validate T-2025-0042
```

### Piece Issues

#### Problem: Symlink broken
```bash
ls -la pieces/202509181000
# 202509181000 -> ../../../00_backlog/.../202509181000 (broken)
```

**Solution:**
```bash
# Fix symlinks automatically
sweep repair T-2025-0042 --fix-symlinks

# Or manually recreate
cd pieces
rm 202509181000
ln -s ../../../00_backlog/T-2025-0042*/pieces/202509181000 .
```

#### Problem: Piece timestamp collision
```
Error: Piece with timestamp 202509201000 already exists
```

**Solution:**
```bash
# Wait 1 minute and retry
sleep 60 && sweep piece add T-2025-0042 [name] "content"

# Or force with milliseconds
sweep piece add T-2025-0042 [name] "content" --timestamp-precision ms
```

#### Problem: Cannot edit symlinked piece
```
Error: Cannot modify symlinked piece 202509181000
```

**Solution:**
```bash
# Create new version in current sweep
sweep piece version T-2025-0042 202509181000
# This creates a copy that can be edited

# Or break symlink and copy
sweep piece copy-local T-2025-0042 202509181000
```

### Sweep Issues

#### Problem: Cannot advance to next sweep
```bash
sweep next T-2025-0042
# Error: Maximum sweeps (5) reached
```

**Solutions:**
1. Increase max sweeps:
   ```bash
   sweep config set max_sweeps 10
   ```

2. Complete and reset:
   ```bash
   sweep complete T-2025-0042
   sweep task reopen T-2025-0042  # If need more work
   ```

3. Archive intermediate sweeps:
   ```bash
   sweep archive-sweeps T-2025-0042 --keep-latest 2
   ```

#### Problem: Wrong sweep copied
```
Expected sweep2 content but got sweep1
```

**Solution:**
```bash
# Check current location
sweep whereami T-2025-0042

# Force recopy from correct sweep
sweep recopy T-2025-0042 --from-sweep 2 --to-sweep 3
```

### Bundle Issues

#### Problem: Bundle not generating
```bash
sweep bundle T-2025-0042
# Error: POML parsing failed
```

**Solutions:**
1. Validate POML syntax:
   ```bash
   sweep poml validate T-2025-0042
   ```

2. Check for missing pieces:
   ```bash
   sweep poml check-references T-2025-0042
   ```

3. Use fallback bundler:
   ```bash
   sweep bundle T-2025-0042 --simple
   ```

#### Problem: Bundle outdated
```
bundled.md shows old content despite piece updates
```

**Solution:**
```bash
# Force regenerate
sweep bundle T-2025-0042 --force

# Enable auto-bundling
sweep config set auto_bundle true

# Clear cache
rm -rf .poml_cache/
sweep bundle T-2025-0042
```

### Git Integration Issues

#### Problem: Symlinks not tracked by git
```
git status shows symlinks as new files every time
```

**Solution:**
```bash
# Configure git to handle symlinks
git config core.symlinks true

# Or use copy strategy instead
sweep config set use_symlinks false
```

#### Problem: Merge conflicts in pieces
```
CONFLICT (content): pieces/202509201000/progress.md
```

**Solution:**
```bash
# Usually keep both progress reports
git checkout --theirs pieces/*/progress*.md
git add pieces/*/progress*.md

# For other pieces, review carefully
git mergetool pieces/202509201000/implementation.md
```

### Performance Issues

#### Problem: Slow board visualization
```bash
sweep board  # Takes forever
```

**Solutions:**
1. Limit scope:
   ```bash
   sweep board --sweep current
   sweep board --no-bundle  # Skip bundle generation
   ```

2. Archive old tasks:
   ```bash
   sweep archive --older-than 30d
   ```

3. Use cache:
   ```bash
   sweep board --cached
   ```

### Import/Export Issues

#### Problem: Backlog.md import fails
```bash
sweep import ../backlog/tasks/*.md
# Error: Incompatible format
```

**Solution:**
```bash
# Use compatibility mode
sweep import ../backlog/tasks/*.md --format backlog.md --lenient

# Or import one by one with inspection
for task in ../backlog/tasks/*.md; do
  sweep import "$task" --dry-run
done
```

#### Problem: Lost emoji in task name
```
Created: T-2025-0042__add-search__/
Expected: T-2025-0042__add-search__[🔍]/
```

**Solution:**
```bash
# Fix encoding
export LANG=en_US.UTF-8
sweep task rename T-2025-0042 --add-emoji 🔍

# Or manually rename
mv T-2025-0042__add-search__/ "T-2025-0042__add-search__[🔍]/"
```

### Configuration Issues

#### Problem: Config not loading
```
Changes to config.yml not taking effect
```

**Solution:**
```bash
# Validate config syntax
sweep config validate

# Reload config
sweep config reload

# Check which config is active
sweep config which
# Shows: /path/to/active/config.yml
```

### File System Issues

#### Problem: Too many files in directory
```
Error: Argument list too long
```

**Solution:**
```bash
# Use find instead of glob
find boards/main/00_backlog -name "T-*" -type d | xargs -I {} sweep task view {}

# Archive old tasks
sweep archive --status done --older-than 60d
```

#### Problem: Permissions issues
```
Error: Permission denied: pieces/202509201000/
```

**Solution:**
```bash
# Fix permissions
chmod -R u+rw boards/
chmod -R u+x boards/*/T-*/

# Check ownership
ls -la boards/main/10_sweep1/
```

### Recovery Procedures

#### Full Task Recovery from Git

```bash
# If task directory deleted/corrupted
git checkout HEAD -- boards/main/*/T-2025-0042*/

# If need specific version
git log --oneline -- boards/main/*/T-2025-0042*/
git checkout abc1234 -- boards/main/*/T-2025-0042*/
```

#### Rebuild from Pieces

```bash
# If POML corrupted but pieces intact
sweep rebuild T-2025-0042 --from-pieces

# This will:
# 1. Scan all pieces
# 2. Generate new task.poml
# 3. Rebuild bundle
```

#### Emergency Backup

```bash
# Before risky operations
sweep backup T-2025-0042
# Creates: backups/T-2025-0042_20250920_143000.tar.gz

# Restore if needed
sweep restore backups/T-2025-0042_20250920_143000.tar.gz
```

### Debug Commands

```bash
# Enable verbose logging
sweep --debug [command]

# Check system health
sweep doctor

# Validate entire board
sweep validate --all

# Get system info for bug reports
sweep info --system
```

### Getting Help

```bash
# Built-in help
sweep help [command]

# Show examples
sweep examples [command]

# Version info
sweep --version

# Check for updates
sweep self-update --check
```