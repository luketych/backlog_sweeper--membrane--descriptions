---
id: 20250918232411
title: Implementation Guide
category: Building
difficulty: Advanced
read_time: 45 minutes
prerequisites:
  - 20250918232400 (ARCHITECTURE)
  - 20250918232402 (FOLDER_STRUCTURE)
next_steps:
  - 20250918232412 (RISK_MITIGATION)
  - 20250918232413 (TESTING_STRATEGY)
related:
  - 20250918232414 (MONITORING_OPERATIONS)
  - 20250918232407 (LLM_INTEGRATION)
---

# Implementation Guide

> **Navigation**: [← Back to Index](../README.md) | [Architecture](../20250918232400/ARCHITECTURE.md) → **Implementation** → [Risk Mitigation](../20250918232412/RISK_MITIGATION.md)

> **Quick Links**: [Testing](../20250918232413/TESTING_STRATEGY.md) | [Monitoring](../20250918232414/MONITORING_OPERATIONS.md) | [Risks](../20250918232412/RISK_MITIGATION.md)

## Implementation Roadmap for Backlog Sweeper

### Overview

This guide provides the technical implementation details for building the Backlog Sweeper system. It covers the critical path, core abstractions, and specific implementation strategies to avoid common pitfalls.

## 📅 Implementation Roadmap

### Week 1: Foundation Layer
**Goal:** Build core abstractions that everything depends on

1. **Storage Backend Abstraction**
   ```python
   class StorageBackend(ABC):
       @abstractmethod
       def create_link(self, source: Path, target: Path) -> bool
       @abstractmethod
       def copy_item(self, source: Path, target: Path) -> bool
       @abstractmethod
       def verify_link(self, link: Path) -> bool
   ```

2. **Piece ID Generator**
   ```python
   class PieceIDGenerator:
       strategies = {
           'timestamp': '%Y%m%d%H%M',
           'timestamp_ms': '%Y%m%d%H%M%S%f',
           'sequential': 'incremental_counter',
           'uuid_short': 'uuid[:8]'
       }
   ```

3. **Configuration System**
   - Platform detection
   - Strategy selection
   - Fallback mechanisms

### Week 2: Piece Management
**Goal:** Robust piece creation, storage, and retrieval

1. **Piece Registry**
   ```python
   class PieceRegistry:
       def __init__(self, index_path=".piece_index.json"):
           self.index = {}  # task_id -> piece_id -> metadata
           self.reverse_index = {}  # piece_id -> locations
   ```

2. **Piece Operations**
   - Create piece with collision detection
   - Version piece (copy with new timestamp)
   - Validate piece integrity

3. **Index Management**
   - Auto-indexing on piece operations
   - Rebuild index from filesystem
   - Index corruption recovery

### Week 3: Sweep Operations
**Goal:** Copy-based progression with symlink optimization

1. **Sweep Manager**
   ```python
   class SweepManager:
       def copy_to_sweep(self, task_id: str, target_sweep: int):
           # 1. Detect changed pieces
           # 2. Create symlinks for unchanged
           # 3. Copy modified pieces
           # 4. Add new pieces
           # 5. Update task.poml
           # 6. Regenerate bundle
   ```

2. **Symlink Strategy**
   - Platform-specific handlers
   - Fallback to copy on failure
   - Symlink validation and repair

3. **Sweep History Tracking**
   - Metadata in config.yml
   - Piece provenance tracking
   - Diff generation between sweeps

### Week 4: POML Processing
**Goal:** Efficient bundle generation with caching

1. **POML Parser**
   ```python
   class POMLProcessor:
       def __init__(self):
           self.cache = POMLCache()
           self.dependency_graph = {}
           
       def process_incremental(self, task_id, changed_pieces):
           # Only rebuild affected sections
   ```

2. **Caching Layer**
   - Piece content caching
   - Parsed POML caching
   - Bundle fragment caching

3. **Performance Optimization**
   - Lazy loading of pieces
   - Parallel processing for large tasks
   - Background bundle generation

### Week 5: CLI Implementation
**Goal:** User interface with all core commands

1. **Command Structure**
   - Git-style subcommands
   - Consistent argument parsing
   - JSON output for LLM commands

2. **Core Commands**
   - Task management
   - Piece operations
   - Sweep progression
   - Board visualization

3. **Error Handling**
   - User-friendly messages
   - Detailed debug output
   - Recovery suggestions

### Week 6: Testing & Validation
**Goal:** Comprehensive test coverage

1. **Test Infrastructure**
   - Fixture generators
   - Mock filesystems
   - Cross-platform testing

2. **Validation System**
   - Task structure validation
   - Piece integrity checks
   - Symlink validation
   - POML syntax validation

## 🏗️ Core Abstractions

### Storage Backend Interface

```python
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional, List, Dict

class StorageBackend(ABC):
    """Abstract interface for piece storage strategies"""
    
    @abstractmethod
    def init_task(self, task_path: Path) -> bool:
        """Initialize task directory structure"""
        pass
    
    @abstractmethod
    def add_piece(self, task_path: Path, piece_id: str, 
                  content: str, metadata: Dict) -> bool:
        """Add new piece to task"""
        pass
    
    @abstractmethod
    def link_piece(self, source: Path, target: Path) -> bool:
        """Create link (symlink or reference) to piece"""
        pass
    
    @abstractmethod
    def copy_piece(self, source: Path, target: Path) -> bool:
        """Copy piece to new location"""
        pass
    
    @abstractmethod
    def verify_integrity(self, task_path: Path) -> List[str]:
        """Check task integrity, return list of issues"""
        pass

class SymlinkBackend(StorageBackend):
    """Unix-style symlink implementation"""
    
    def link_piece(self, source: Path, target: Path) -> bool:
        try:
            target.symlink_to(source)
            return True
        except OSError:
            return False

class CopyBackend(StorageBackend):
    """Fallback copy-based implementation"""
    
    def link_piece(self, source: Path, target: Path) -> bool:
        # Always copy instead of symlink
        return self.copy_piece(source, target)

class HybridBackend(StorageBackend):
    """Try symlink, fallback to copy"""
    
    def __init__(self):
        self.symlink = SymlinkBackend()
        self.copy = CopyBackend()
    
    def link_piece(self, source: Path, target: Path) -> bool:
        return self.symlink.link_piece(source, target) or \
               self.copy.link_piece(source, target)
```

### Event-Driven Architecture

```python
from typing import Callable, Dict, List, Any
from dataclasses import dataclass
from datetime import datetime

@dataclass
class Event:
    type: str
    data: Dict[str, Any]
    timestamp: datetime
    source: str

class EventBus:
    """Central event system for loose coupling"""
    
    def __init__(self):
        self.handlers: Dict[str, List[Callable]] = {}
        self.middleware: List[Callable] = []
    
    def on(self, event_type: str, handler: Callable):
        """Register event handler"""
        self.handlers.setdefault(event_type, []).append(handler)
    
    def emit(self, event_type: str, data: Dict[str, Any]):
        """Emit event to all handlers"""
        event = Event(event_type, data, datetime.now(), 'system')
        
        # Run middleware
        for mw in self.middleware:
            event = mw(event)
        
        # Call handlers
        for handler in self.handlers.get(event_type, []):
            handler(event)
    
    def use(self, middleware: Callable):
        """Add middleware for all events"""
        self.middleware.append(middleware)

# Usage example
bus = EventBus()

# Add logging middleware
bus.use(lambda e: logger.info(f"Event: {e.type}", extra=e.data) or e)

# Register handlers
bus.on('piece.added', lambda e: index.update(e.data['piece_id']))
bus.on('sweep.created', lambda e: regenerate_bundle(e.data['task_id']))
```

### Piece Registry Design

```python
import json
from pathlib import Path
from typing import Dict, List, Optional, Set
from datetime import datetime

class PieceRegistry:
    """Central registry for all pieces across system"""
    
    def __init__(self, root_path: Path):
        self.root = root_path
        self.index_file = root_path / '.piece_index.json'
        self.index: Dict[str, Dict] = self._load_index()
        self.dirty = False
    
    def register_piece(self, task_id: str, piece_id: str, 
                       piece_path: Path, metadata: Dict):
        """Register new piece in index"""
        if task_id not in self.index:
            self.index[task_id] = {}
        
        self.index[task_id][piece_id] = {
            'path': str(piece_path.relative_to(self.root)),
            'created': datetime.now().isoformat(),
            'metadata': metadata
        }
        self.dirty = True
    
    def find_piece(self, piece_id: str) -> List[Path]:
        """Find all locations of a piece ID"""
        locations = []
        for task_id, pieces in self.index.items():
            if piece_id in pieces:
                path = self.root / pieces[piece_id]['path']
                locations.append(path)
        return locations
    
    def get_piece_history(self, task_id: str, piece_id: str) -> List[Dict]:
        """Get history of piece across sweeps"""
        history = []
        # Search all sweeps for this piece
        for sweep_dir in sorted(self.root.glob(f"*/{{task_id}}*/pieces/{piece_id}")):
            history.append({
                'sweep': sweep_dir.parent.parent.parent.name,
                'path': sweep_dir,
                'modified': datetime.fromtimestamp(sweep_dir.stat().st_mtime)
            })
        return history
    
    def rebuild_index(self):
        """Rebuild index from filesystem"""
        self.index = {}
        for task_dir in self.root.glob("*/T-*"):
            task_id = task_dir.name.split('__')[0]
            for piece_dir in task_dir.glob("pieces/*"):
                if piece_dir.is_dir():
                    self.register_piece(
                        task_id,
                        piece_dir.name,
                        piece_dir,
                        self._extract_metadata(piece_dir)
                    )
        self.save()
    
    def save(self):
        """Persist index to disk"""
        if self.dirty:
            with open(self.index_file, 'w') as f:
                json.dump(self.index, f, indent=2)
            self.dirty = False
```

## 💻 Cross-Platform Considerations

### Platform Detection and Configuration

```python
import platform
import os
from pathlib import Path

class PlatformConfig:
    """Platform-specific configuration"""
    
    def __init__(self):
        self.system = platform.system()
        self.config = self._detect_capabilities()
    
    def _detect_capabilities(self):
        config = {
            'symlinks': False,
            'long_paths': True,
            'case_sensitive': True,
            'max_path_length': 4096,
            'storage_backend': 'copy'
        }
        
        if self.system == 'Windows':
            config.update({
                'symlinks': self._check_windows_symlinks(),
                'long_paths': self._check_windows_long_paths(),
                'case_sensitive': False,
                'max_path_length': 260,
                'storage_backend': 'copy'  # Default to copy on Windows
            })
        elif self.system == 'Darwin':  # macOS
            config.update({
                'symlinks': True,
                'case_sensitive': self._check_macos_case_sensitive(),
                'max_path_length': 1024,
                'storage_backend': 'symlink'
            })
        else:  # Linux
            config.update({
                'symlinks': True,
                'storage_backend': 'symlink'
            })
        
        return config
    
    def _check_windows_symlinks(self):
        """Check if Windows symlinks are available"""
        try:
            import ctypes
            return ctypes.windll.shell32.IsUserAnAdmin() != 0
        except:
            return False
    
    def _check_windows_long_paths(self):
        """Check if long paths are enabled on Windows"""
        try:
            import winreg
            key = winreg.OpenKey(
                winreg.HKEY_LOCAL_MACHINE,
                r"SYSTEM\CurrentControlSet\Control\FileSystem"
            )
            value, _ = winreg.QueryValueEx(key, "LongPathsEnabled")
            return value == 1
        except:
            return False
    
    def _check_macos_case_sensitive(self):
        """Check if macOS filesystem is case-sensitive"""
        test_file = Path.home() / '.sweep_case_test'
        test_file.touch()
        case_different = Path(str(test_file).upper())
        result = not case_different.exists()
        test_file.unlink()
        return result
```

### Path Handling

```python
class PathManager:
    """Cross-platform path management"""
    
    def __init__(self, platform_config: PlatformConfig):
        self.config = platform_config
    
    def validate_path(self, path: Path) -> List[str]:
        """Validate path for platform constraints"""
        issues = []
        
        # Check length
        if len(str(path)) > self.config.config['max_path_length']:
            issues.append(f"Path too long: {len(str(path))} chars")
        
        # Check characters (Windows)
        if self.config.system == 'Windows':
            invalid_chars = '<>:"|?*'
            if any(c in str(path) for c in invalid_chars):
                issues.append(f"Invalid characters for Windows: {invalid_chars}")
        
        # Check reserved names (Windows)
        if self.config.system == 'Windows':
            reserved = ['CON', 'PRN', 'AUX', 'NUL', 'COM1', 'LPT1']
            name = path.stem.upper()
            if name in reserved:
                issues.append(f"Reserved Windows name: {name}")
        
        return issues
    
    def make_relative_symlink(self, source: Path, target: Path) -> Path:
        """Create cross-platform compatible relative symlink"""
        try:
            # Calculate relative path
            common = os.path.commonpath([source.parent, target.parent])
            source_rel = os.path.relpath(source, common)
            target_rel = os.path.relpath(target.parent, common)
            
            # Count depth for ../
            depth = len(Path(target_rel).parts)
            prefix = '../' * depth
            
            return Path(prefix) / source_rel
        except ValueError:
            # Different drives on Windows
            return source  # Use absolute path
```

## 🚀 Performance Architecture

### Caching Strategy

```python
from functools import lru_cache
import hashlib
import pickle
from pathlib import Path

class CacheManager:
    """Multi-level caching system"""
    
    def __init__(self, cache_dir: Path):
        self.cache_dir = cache_dir
        self.cache_dir.mkdir(exist_ok=True)
        self.memory_cache = {}
    
    def cache_key(self, *args) -> str:
        """Generate cache key from arguments"""
        key_str = pickle.dumps(args)
        return hashlib.md5(key_str).hexdigest()
    
    @lru_cache(maxsize=1000)
    def get_piece_content(self, piece_path: Path) -> str:
        """Cached piece content reading"""
        mtime = piece_path.stat().st_mtime
        cache_key = self.cache_key(str(piece_path), mtime)
        
        if cache_key in self.memory_cache:
            return self.memory_cache[cache_key]
        
        content = piece_path.read_text()
        self.memory_cache[cache_key] = content
        return content
    
    def cache_bundle(self, task_id: str, bundle_content: str):
        """Cache generated bundle"""
        cache_file = self.cache_dir / f"{task_id}_bundle.cache"
        cache_file.write_text(bundle_content)
    
    def get_cached_bundle(self, task_id: str, max_age: int = 60) -> Optional[str]:
        """Get bundle if cache is fresh"""
        cache_file = self.cache_dir / f"{task_id}_bundle.cache"
        if cache_file.exists():
            age = time.time() - cache_file.stat().st_mtime
            if age < max_age:
                return cache_file.read_text()
        return None
```

### Lazy Loading Patterns

```python
class LazyTask:
    """Lazy-loading task representation"""
    
    def __init__(self, task_path: Path):
        self.path = task_path
        self._config = None
        self._pieces = None
        self._bundle = None
    
    @property
    def config(self):
        """Load config on first access"""
        if self._config is None:
            config_path = self.path / 'config.yml'
            with open(config_path) as f:
                self._config = yaml.load(f)
        return self._config
    
    @property
    def pieces(self):
        """Load piece list on first access"""
        if self._pieces is None:
            self._pieces = {}
            pieces_dir = self.path / 'pieces'
            for piece_dir in pieces_dir.iterdir():
                if piece_dir.is_dir():
                    # Just store path, don't load content
                    self._pieces[piece_dir.name] = piece_dir
        return self._pieces
    
    def get_piece_content(self, piece_id: str) -> str:
        """Load individual piece content on demand"""
        piece_dir = self.pieces[piece_id]
        # Find the .md file in the directory
        md_files = list(piece_dir.glob('*.md'))
        if md_files:
            return md_files[0].read_text()
        return ""
```

### Incremental Processing

```python
class IncrementalProcessor:
    """Process only changed parts"""
    
    def __init__(self):
        self.checksums = {}
        self.dependency_graph = {}
    
    def detect_changes(self, task_path: Path) -> Set[str]:
        """Detect which pieces changed since last processing"""
        changed = set()
        pieces_dir = task_path / 'pieces'
        
        for piece_dir in pieces_dir.iterdir():
            if piece_dir.is_dir():
                piece_id = piece_dir.name
                current_checksum = self._calculate_checksum(piece_dir)
                
                if piece_id not in self.checksums or \
                   self.checksums[piece_id] != current_checksum:
                    changed.add(piece_id)
                    self.checksums[piece_id] = current_checksum
        
        return changed
    
    def get_affected_sections(self, changed_pieces: Set[str]) -> Set[str]:
        """Determine which POML sections need regeneration"""
        affected = set()
        for piece_id in changed_pieces:
            # Add sections that reference this piece
            affected.update(self.dependency_graph.get(piece_id, []))
        return affected
    
    def _calculate_checksum(self, piece_dir: Path) -> str:
        """Calculate checksum for piece directory"""
        hasher = hashlib.md5()
        for file in sorted(piece_dir.glob('*')):
            if file.is_file():
                hasher.update(file.read_bytes())
        return hasher.hexdigest()
```

## 📦 Build vs Buy Decisions

### Dependencies to Use

```yaml
# pyproject.toml or requirements.txt

# Core dependencies - use these
click>=8.0            # CLI framework
pyyaml>=6.0          # YAML parsing
watchdog>=2.0        # File system watching
jinja2>=3.0          # POML template processing
rich>=13.0           # Terminal formatting
jsonschema>=4.0      # Config validation

# Optional but recommended
pytest>=7.0          # Testing
black>=22.0          # Code formatting
mypy>=1.0            # Type checking
pydantic>=2.0        # Data validation

# Avoid these (build custom instead)
# - ORM libraries (too heavy)
# - Web frameworks (unless adding web UI)
# - Database engines (start with JSON)
```

### Custom Components to Build

1. **POML Parser** - Don't use generic XML parsers
   - Custom parser for POML-specific features
   - Support for glob patterns
   - Conditional rendering

2. **Piece ID Generator** - Don't use generic UUID
   - Timestamp-based for sorting
   - Collision detection
   - Platform-aware

3. **Storage Backend** - Don't use generic file managers
   - Symlink handling
   - Atomic operations
   - Transaction support

4. **Index System** - Don't use database initially
   - JSON-based index
   - In-memory caching
   - Incremental updates

## 🔍 Critical Implementation Details

### Atomic Operations

```python
import tempfile
import shutil

def atomic_write(path: Path, content: str):
    """Write file atomically to prevent corruption"""
    # Write to temp file in same directory (same filesystem)
    temp_fd, temp_path = tempfile.mkstemp(
        dir=path.parent,
        prefix='.tmp_',
        suffix=path.suffix
    )
    
    try:
        # Write content
        with os.fdopen(temp_fd, 'w') as f:
            f.write(content)
        
        # Atomic rename (on same filesystem)
        os.replace(temp_path, path)
    except:
        # Clean up on failure
        if os.path.exists(temp_path):
            os.unlink(temp_path)
        raise
```

### Transaction Support

```python
class Transaction:
    """Simple transaction support for multi-step operations"""
    
    def __init__(self):
        self.operations = []
        self.rollback_ops = []
    
    def add_operation(self, forward_op, rollback_op):
        """Add operation with rollback"""
        self.operations.append(forward_op)
        self.rollback_ops.append(rollback_op)
    
    def commit(self):
        """Execute all operations, rollback on failure"""
        completed = []
        try:
            for op in self.operations:
                op()
                completed.append(op)
        except Exception as e:
            # Rollback in reverse order
            for rollback_op in reversed(self.rollback_ops[:len(completed)]):
                try:
                    rollback_op()
                except:
                    pass  # Best effort rollback
            raise e

# Usage
txn = Transaction()
txn.add_operation(
    lambda: shutil.copy2(source, target),
    lambda: os.unlink(target)
)
txn.add_operation(
    lambda: os.symlink(piece1, link1),
    lambda: os.unlink(link1)
)
txn.commit()
```

### Error Recovery

```python
class RecoveryManager:
    """Automated error recovery strategies"""
    
    def repair_symlinks(self, task_path: Path):
        """Detect and repair broken symlinks"""
        repaired = []
        for symlink in task_path.glob('**/pieces/*'):
            if symlink.is_symlink() and not symlink.exists():
                # Broken symlink found
                target = symlink.resolve()
                
                # Try to find the piece
                piece_id = symlink.name
                registry = PieceRegistry(task_path.parent.parent)
                alternatives = registry.find_piece(piece_id)
                
                if alternatives:
                    # Recreate symlink to first alternative
                    symlink.unlink()
                    symlink.symlink_to(alternatives[0])
                    repaired.append(str(symlink))
        
        return repaired
    
    def rebuild_bundle(self, task_path: Path):
        """Force rebuild bundle from pieces"""
        processor = POMLProcessor()
        processor.clear_cache(task_path)
        return processor.process(task_path / 'task.poml')
```

## ⚠️ Common Pitfalls to Avoid

1. **Don't scan filesystem repeatedly**
   - Use indices and caches
   - Watch for changes instead of polling

2. **Don't trust symlinks to always work**
   - Always have fallback to copy
   - Test on target platform early

3. **Don't generate timestamps in tight loops**
   - Will cause collisions
   - Add milliseconds or sequence numbers

4. **Don't process all pieces every time**
   - Use incremental processing
   - Cache aggressively

5. **Don't ignore platform differences**
   - Test on Windows, macOS, Linux
   - Handle path separators correctly

## 🎯 Success Metrics

Track these from day one:

```python
metrics = {
    'avg_bundle_generation_time': [],
    'avg_sweep_operation_time': [],
    'symlink_failure_rate': [],
    'piece_collision_rate': [],
    'cache_hit_rate': [],
    'index_rebuild_frequency': []
}
```

## 📚 Additional Resources

- [POML Specification](https://github.com/microsoft/poml)
- [Python Pathlib Guide](https://docs.python.org/3/library/pathlib.html)
- [Git Symlinks Documentation](https://git-scm.com/docs/gitattributes#_symlink)
- [File System Limits by OS](https://en.wikipedia.org/wiki/Comparison_of_file_systems#Limits)
