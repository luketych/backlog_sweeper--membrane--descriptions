# RISK_MITIGATION.md

## Proactive Risk Mitigation for Backlog Sweeper

### Overview

This document identifies critical risks in the Backlog Sweeper implementation and provides proactive mitigation strategies. Based on common systemic coding problems, it focuses on preventing issues rather than fixing them after they occur.

## 🚨 Critical Risk Categories

### 1. Foundational/Architectural Risks

#### Risk: Storage Backend Lock-in
**Impact:** Choosing wrong storage strategy makes system unusable on some platforms
**Probability:** High (Windows symlink issues)
**Severity:** Critical

**Mitigation Strategy:**
```python
# DAY 1: Build abstraction layer
class StorageStrategy:
    @staticmethod
    def create(platform_config):
        if platform_config.supports_symlinks:
            return HybridStrategy()  # Try symlink, fallback to copy
        return CopyStrategy()

# Never directly use os.symlink() in business logic
```

**Early Warning Signs:**
- Direct filesystem operations in task logic
- Platform-specific code outside of adapters
- No fallback mechanisms

#### Risk: POML Processing Bottleneck
**Impact:** Bundle generation becomes too slow with many pieces
**Probability:** High (will hit at ~100 pieces)
**Severity:** High

**Mitigation Strategy:**
```yaml
# config.yml - Set limits from start
performance:
  max_pieces_per_task: 200
  max_piece_size: 100KB
  bundle_cache_ttl: 60s
  incremental_processing: true
```

**Early Warning Signs:**
- No caching implementation
- Full regeneration on every change
- Synchronous processing only

### 2. Cross-Cutting Concerns

#### Risk: Timestamp Handling Chaos
**Impact:** Collisions, timezone issues, sorting problems
**Probability:** High
**Severity:** High

**Mitigation Strategy:**
```python
# Centralize ALL timestamp generation
class TimestampManager:
    def __init__(self):
        self.format = '%Y%m%d%H%M%S'  # Include seconds
        self.last_timestamp = None
        self.sequence = 0
    
    def generate(self):
        """Generate unique timestamp with collision prevention"""
        current = datetime.now().strftime(self.format)
        if current == self.last_timestamp:
            self.sequence += 1
            return f"{current}_{self.sequence:03d}"
        self.last_timestamp = current
        self.sequence = 0
        return current
    
    def parse(self, timestamp_str):
        """Single place to parse timestamps"""
        # Handle with/without sequence
        parts = timestamp_str.split('_')
        return datetime.strptime(parts[0], self.format)
```

**Early Warning Signs:**
- Multiple datetime.now() calls scattered in code
- Different timestamp formats in different places
- No collision detection

#### Risk: Path Handling Inconsistency
**Impact:** Broken on Windows, path too long errors
**Probability:** High
**Severity:** Medium

**Mitigation Strategy:**
```python
# ALWAYS use pathlib, NEVER string concatenation
from pathlib import Path

class PathManager:
    @staticmethod
    def validate_task_name(name: str) -> str:
        """Sanitize task names for filesystem"""
        # Remove invalid characters
        invalid = '<>:"|?*' if platform.system() == 'Windows' else ''
        for char in invalid:
            name = name.replace(char, '_')
        
        # Limit length (leave room for pieces)
        max_length = 50  # Conservative limit
        if len(name) > max_length:
            name = name[:max_length]
        
        return name
    
    @staticmethod
    def build_piece_path(task_path: Path, piece_id: str) -> Path:
        """Consistent path building"""
        return task_path / 'pieces' / piece_id
```

**Early Warning Signs:**
- String concatenation for paths
- os.path usage instead of pathlib
- No length validation

### 3. Scaling Risks

#### Risk: Piece Proliferation
**Impact:** Filesystem limits, slow operations, unusable UI
**Probability:** Medium (after ~6 months)
**Severity:** High

**Mitigation Strategy:**
```python
class PieceManager:
    def __init__(self):
        self.limits = {
            'max_pieces_per_task': 200,
            'max_pieces_per_directory': 1000,
            'archive_after_days': 90
        }
    
    def add_piece(self, task_id, content):
        # Check limits BEFORE adding
        count = self.count_pieces(task_id)
        if count >= self.limits['max_pieces_per_task']:
            raise PieceLimitExceeded(
                f"Task {task_id} has {count} pieces (limit: {self.limits['max_pieces_per_task']})"
            )
        
        # Use hierarchical storage if needed
        if count > 50:
            return self._add_piece_hierarchical(task_id, content)
        return self._add_piece_flat(task_id, content)
    
    def _add_piece_hierarchical(self, task_id, content):
        """Store pieces in year/month/day subdirectories"""
        now = datetime.now()
        piece_dir = Path(f"{now.year:04d}/{now.month:02d}/{now.day:02d}")
        # ...
```

**Archive Strategy:**
```bash
archive/
├── 2025/
│   ├── Q1/
│   │   └── archived_tasks.tar.gz
│   └── Q2/
└── index.json  # What's archived where
```

**Early Warning Signs:**
- No piece counting
- No archive strategy
- Flat directory structure only

#### Risk: Git Performance Degradation
**Impact:** Git operations become unusably slow
**Probability:** Medium
**Severity:** Medium

**Mitigation Strategy:**
```gitattributes
# .gitattributes - Set from day 1
*.cache binary
*.index binary
pieces/*/index.json binary
.piece_index.json binary

# Don't track generated files
bundled.md -diff
*.bundle -diff

# Handle symlinks properly
pieces/* symlink=file
```

```python
class GitOptimizer:
    def __init__(self):
        self.batch_size = 50
    
    def batch_add(self, files):
        """Add files in batches to avoid argument limits"""
        for i in range(0, len(files), self.batch_size):
            batch = files[i:i+self.batch_size]
            subprocess.run(['git', 'add'] + batch)
    
    def should_commit(self, operation_type):
        """Avoid excessive tiny commits"""
        if operation_type == 'piece_add':
            return False  # Batch piece additions
        if operation_type == 'sweep':
            return True  # Always commit sweeps
        return False
```

**Early Warning Signs:**
- git add * usage
- Committing every tiny change
- Large binary files in repo

### 4. Integration Risks

#### Risk: Backlog.md Compatibility Break
**Impact:** Can't import/export with backlog.md
**Probability:** Medium
**Severity:** Low-Medium

**Mitigation Strategy:**
```python
class BacklogCompatibility:
    """Maintain compatibility layer from start"""
    
    FIELD_MAPPING = {
        # Our field -> backlog.md field
        'task_id': 'id',
        'name': 'title',
        'current_sweep': 'status'
    }
    
    STATUS_MAPPING = {
        'sweep1': 'In Progress',
        'sweep2': 'In Progress',
        'sweep3': 'In Progress',
        'review': 'Review',
        'done': 'Done'
    }
    
    @classmethod
    def export_task(cls, task):
        """Convert to backlog.md format"""
        exported = {}
        for our_field, their_field in cls.FIELD_MAPPING.items():
            if our_field in task:
                exported[their_field] = task[our_field]
        
        # Map status
        if 'current_sweep' in task:
            sweep = task['current_sweep']
            exported['status'] = cls.STATUS_MAPPING.get(f'sweep{sweep}', 'In Progress')
        
        return exported
```

**Early Warning Signs:**
- No compatibility tests
- Diverging data models
- No export functionality

### 5. Complexity Management Risks

#### Risk: Cascading Complexity
**Impact:** Simple changes require touching many files
**Probability:** High (without discipline)
**Severity:** Medium

**Mitigation Strategy:**
```python
# Use events to decouple components
class TaskEvents:
    """Central event system prevents tight coupling"""
    
    @staticmethod
    def piece_added(task_id, piece_id):
        EventBus.emit('piece.added', {
            'task_id': task_id,
            'piece_id': piece_id
        })
        # Listeners handle:
        # - Index update
        # - Bundle regeneration
        # - Cache invalidation
        # WITHOUT direct dependencies
```

**Separation of Concerns:**
```
src/
├── core/           # Domain logic only
│   ├── task.py
│   └── piece.py
├── storage/        # Storage concerns only
│   ├── backends.py
│   └── index.py
├── processing/     # Processing only
│   └── poml.py
└── cli/           # UI concerns only
    └── commands.py
```

**Early Warning Signs:**
- Circular imports
- God objects/modules
- Business logic in UI layer

## 🛡️ Preventive Patterns

### 1. Fail Fast Pattern

```python
class TaskValidator:
    """Validate everything upfront"""
    
    def validate_create(self, title, emoji):
        errors = []
        
        # Check title
        if len(title) > 100:
            errors.append("Title too long")
        if not title.strip():
            errors.append("Title cannot be empty")
        
        # Check emoji
        if emoji and len(emoji) > 2:
            errors.append("Invalid emoji")
        
        # Fail fast
        if errors:
            raise ValidationError(errors)
        
        return True
```

### 2. Defensive Programming

```python
def get_piece_content(piece_path: Path) -> Optional[str]:
    """Defensive piece reading"""
    try:
        # Check exists
        if not piece_path.exists():
            logger.warning(f"Piece not found: {piece_path}")
            return None
        
        # Check is file
        if not piece_path.is_file():
            logger.warning(f"Piece is not a file: {piece_path}")
            return None
        
        # Check size
        size = piece_path.stat().st_size
        if size > 1024 * 1024:  # 1MB limit
            logger.warning(f"Piece too large: {size} bytes")
            return None
        
        # Read with encoding fallback
        try:
            return piece_path.read_text(encoding='utf-8')
        except UnicodeDecodeError:
            return piece_path.read_text(encoding='latin-1')
            
    except Exception as e:
        logger.error(f"Failed to read piece: {e}")
        return None
```

### 3. Configuration Validation

```python
from jsonschema import validate

CONFIG_SCHEMA = {
    "type": "object",
    "properties": {
        "max_sweeps": {
            "type": "integer",
            "minimum": 1,
            "maximum": 20
        },
        "storage_strategy": {
            "type": "string",
            "enum": ["symlink", "copy", "hybrid"]
        },
        "auto_bundle": {
            "type": "boolean"
        }
    },
    "required": ["max_sweeps", "storage_strategy"]
}

def load_config(path: Path):
    """Load and validate configuration"""
    with open(path) as f:
        config = yaml.safe_load(f)
    
    # Validate against schema
    validate(config, CONFIG_SCHEMA)
    
    # Apply defaults
    defaults = {
        'auto_bundle': True,
        'max_pieces': 200,
        'cache_ttl': 60
    }
    for key, value in defaults.items():
        config.setdefault(key, value)
    
    return config
```

## 🔴 Anti-Patterns to Avoid

### ❌ Direct File Operations
```python
# BAD
os.symlink(source, target)  # Will fail on Windows

# GOOD
storage_backend.create_link(source, target)  # Abstracted
```

### ❌ Scattered Timestamp Logic
```python
# BAD
piece_id = datetime.now().strftime('%Y%m%d%H%M')  # In multiple places

# GOOD
piece_id = timestamp_manager.generate()  # Centralized
```

### ❌ Assuming Operations Succeed
```python
# BAD
shutil.copy(source, target)
bundle = generate_bundle()  # Assumes copy worked

# GOOD
try:
    shutil.copy(source, target)
except IOError as e:
    logger.error(f"Copy failed: {e}")
    return fallback_bundle()
bundle = generate_bundle()
```

### ❌ Tight Coupling
```python
# BAD
class Task:
    def add_piece(self, content):
        piece_id = datetime.now().strftime('%Y%m%d%H%M')  # Direct dependency
        Path(f'pieces/{piece_id}').mkdir()  # Direct filesystem
        bundle = POMLProcessor().process()  # Direct processing
        git.add(f'pieces/{piece_id}')  # Direct git

# GOOD
class Task:
    def add_piece(self, content):
        piece_id = self.id_generator.generate()
        self.storage.save_piece(piece_id, content)
        self.events.emit('piece.added', piece_id)
        # Other components listen and react
```

### ❌ Silent Failures
```python
# BAD
def load_config():
    try:
        return yaml.load(open('config.yml'))
    except:
        return {}  # Silent failure!

# GOOD
def load_config():
    try:
        return yaml.load(open('config.yml'))
    except FileNotFoundError:
        raise ConfigError("config.yml not found")
    except yaml.YAMLError as e:
        raise ConfigError(f"Invalid YAML: {e}")
```

## 🎯 Risk Matrix

| Risk | Probability | Impact | Priority | Mitigation |
|------|------------|--------|----------|------------|
| Symlink failures on Windows | High | High | 1 | Storage abstraction |
| Timestamp collisions | High | High | 2 | Centralized generation |
| Piece proliferation | Medium | High | 3 | Limits and archiving |
| POML performance | High | Medium | 4 | Caching layer |
| Path length limits | Medium | Medium | 5 | Path validation |
| Git performance | Medium | Medium | 6 | .gitattributes |
| Backlog.md compatibility | Low | Medium | 7 | Compatibility layer |

## 📋 Risk Mitigation Checklist

### Week 1: Foundation
- [ ] Implement storage abstraction
- [ ] Create timestamp manager
- [ ] Set up path validation
- [ ] Define configuration schema

### Week 2: Safety Nets
- [ ] Add piece limits
- [ ] Implement validation layer
- [ ] Create error recovery
- [ ] Set up logging

### Week 3: Performance
- [ ] Build caching system
- [ ] Implement lazy loading
- [ ] Add index system
- [ ] Configure git optimization

### Week 4: Monitoring
- [ ] Add health checks
- [ ] Implement metrics
- [ ] Create alerts
- [ ] Build debugging tools

## 🚦 Early Warning System

Monitor these metrics from day 1:

```python
class EarlyWarning:
    thresholds = {
        'piece_count_per_task': 100,
        'symlink_failure_rate': 0.01,
        'bundle_generation_time': 1.0,  # seconds
        'piece_collision_rate': 0.001,
        'git_operation_time': 5.0  # seconds
    }
    
    def check_health(self):
        warnings = []
        
        metrics = collect_metrics()
        for metric, threshold in self.thresholds.items():
            if metrics.get(metric, 0) > threshold:
                warnings.append(f"{metric} exceeded threshold: {metrics[metric]} > {threshold}")
        
        return warnings
```

## 📚 References

- [Systemic Coding Problems](/_symlinks/.opencode/_pieces/202509182302/systemic_coding_problems.md)
- [Filesystem Limits](https://en.wikipedia.org/wiki/Comparison_of_file_systems#Limits)
- [Git Symlinks](https://git-scm.com/docs/gitattributes#_symlink)
- [Python Pathlib](https://docs.python.org/3/library/pathlib.html)
