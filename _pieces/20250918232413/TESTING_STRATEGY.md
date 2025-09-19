# TESTING_STRATEGY.md

## Comprehensive Testing Strategy for Backlog Sweeper

### Overview

This document defines the testing strategy for the Backlog Sweeper system, covering unit tests, integration tests, performance benchmarks, and cross-platform validation. The goal is to ensure reliability, prevent regressions, and maintain confidence in the system.

## 📊 Test Categories

### 1. Unit Tests
**Purpose:** Test individual components in isolation
**Coverage Target:** 80%+
**Run Frequency:** On every commit

### 2. Integration Tests  
**Purpose:** Test component interactions
**Coverage Target:** 60%+
**Run Frequency:** On every PR

### 3. End-to-End Tests
**Purpose:** Test complete workflows
**Coverage Target:** Critical paths
**Run Frequency:** Before release

### 4. Performance Tests
**Purpose:** Ensure system meets performance requirements
**Run Frequency:** Weekly

### 5. Cross-Platform Tests
**Purpose:** Verify functionality across OS
**Run Frequency:** On every PR

## 🧪 Test Infrastructure

### Test Directory Structure

```
tests/
├── unit/
│   ├── test_piece_manager.py
│   ├── test_storage_backend.py
│   ├── test_poml_processor.py
│   └── test_timestamp_manager.py
├── integration/
│   ├── test_sweep_operations.py
│   ├── test_task_lifecycle.py
│   └── test_bundle_generation.py
├── e2e/
│   ├── test_complete_workflow.py
│   └── test_llm_integration.py
├── performance/
│   ├── test_scaling.py
│   └── test_benchmarks.py
├── platform/
│   ├── test_windows.py
│   ├── test_macos.py
│   └── test_linux.py
├── fixtures/
│   ├── sample_tasks/
│   ├── sample_pieces/
│   └── generators.py
└── conftest.py  # Pytest configuration
```

### Base Test Classes

```python
# tests/base.py
import tempfile
import shutil
from pathlib import Path
from typing import Optional
import pytest

class SweepTestCase:
    """Base class for sweep system tests"""
    
    def setup_method(self):
        """Create temp directory for each test"""
        self.temp_dir = Path(tempfile.mkdtemp(prefix='sweep_test_'))
        self.boards_dir = self.temp_dir / 'boards'
        self.boards_dir.mkdir()
        
        # Initialize test configuration
        self.config = {
            'max_sweeps': 5,
            'storage_strategy': 'copy',  # Use copy for tests
            'auto_bundle': False  # Control bundle generation
        }
    
    def teardown_method(self):
        """Clean up temp directory"""
        if self.temp_dir.exists():
            shutil.rmtree(self.temp_dir)
    
    def create_test_task(self, task_id: str = 'T-2025-0001', 
                        title: str = 'Test Task') -> Path:
        """Create a test task with basic structure"""
        task_dir = self.boards_dir / 'main' / '00_backlog' / f'{task_id}__{title}__[🧪]'
        task_dir.mkdir(parents=True)
        
        # Create basic structure
        (task_dir / 'pieces').mkdir()
        (task_dir / 'config.yml').write_text(f'task_id: {task_id}')
        (task_dir / 'task.poml').write_text('<poml></poml>')
        
        return task_dir
    
    def create_test_piece(self, task_dir: Path, piece_id: str, 
                         content: str = 'Test content') -> Path:
        """Create a test piece"""
        piece_dir = task_dir / 'pieces' / piece_id
        piece_dir.mkdir(parents=True)
        piece_file = piece_dir / 'content.md'
        piece_file.write_text(content)
        return piece_file
    
    def assert_task_valid(self, task_dir: Path):
        """Assert task has valid structure"""
        assert task_dir.exists()
        assert (task_dir / 'config.yml').exists()
        assert (task_dir / 'task.poml').exists()
        assert (task_dir / 'pieces').exists()
    
    def assert_piece_exists(self, task_dir: Path, piece_id: str):
        """Assert piece exists in task"""
        piece_dir = task_dir / 'pieces' / piece_id
        assert piece_dir.exists()
        assert any(piece_dir.glob('*.md'))
```

### Fixture Generators

```python
# tests/fixtures/generators.py
import random
import string
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict

class TaskGenerator:
    """Generate test tasks with realistic data"""
    
    @staticmethod
    def generate_task(complexity: str = 'simple') -> Dict:
        """Generate task data"""
        if complexity == 'simple':
            return {
                'id': f'T-2025-{random.randint(1000, 9999)}',
                'title': f'Test Task {random.randint(1, 100)}',
                'pieces': 3,
                'sweeps': 1
            }
        elif complexity == 'complex':
            return {
                'id': f'T-2025-{random.randint(1000, 9999)}',
                'title': ' '.join(random.choices(['Build', 'Fix', 'Add', 'Update'], k=1)) + 
                        ' ' + ' '.join(random.choices(['feature', 'bug', 'system'], k=1)),
                'pieces': random.randint(10, 50),
                'sweeps': random.randint(1, 5)
            }
    
    @staticmethod
    def generate_pieces(count: int) -> List[Dict]:
        """Generate piece data"""
        pieces = []
        base_time = datetime.now()
        
        for i in range(count):
            time = base_time + timedelta(minutes=i)
            pieces.append({
                'id': time.strftime('%Y%m%d%H%M%S'),
                'name': random.choice(['description', 'progress', 'notes', 'tests']),
                'content': ''.join(random.choices(string.ascii_letters + ' \n', k=200))
            })
        
        return pieces

class POMLGenerator:
    """Generate test POML templates"""
    
    @staticmethod
    def simple_template() -> str:
        return '''<?xml version="1.0" encoding="UTF-8"?>
<poml>
  <metadata>
    <task_id>{{TASK_ID}}</task_id>
  </metadata>
  <section title="Description">
    <document src="pieces/*/description.md" glob="true"/>
  </section>
</poml>'''
    
    @staticmethod
    def complex_template() -> str:
        return '''<?xml version="1.0" encoding="UTF-8"?>
<poml>
  <metadata>
    <task_id>{{TASK_ID}}</task_id>
    <sweep>{{SWEEP}}</sweep>
  </metadata>
  <foreach src="pieces/*/progress*.md" glob="true" as="progress">
    <section title="Progress {{progress.index}}">
      <document src="{{progress.path}}"/>
    </section>
  </foreach>
  <if condition="exists:pieces/*/tests.md">
    <section title="Tests">
      <document src="pieces/*/tests.md" glob="true"/>
    </if>
  </if>
</poml>'''
```

## 🔬 Unit Tests

### Piece Manager Tests

```python
# tests/unit/test_piece_manager.py
import pytest
from datetime import datetime
from unittest.mock import Mock, patch
from sweep.core import PieceManager

class TestPieceManager:
    
    def test_generate_piece_id_unique(self):
        """Test piece IDs are unique"""
        manager = PieceManager()
        ids = [manager.generate_id() for _ in range(100)]
        assert len(ids) == len(set(ids)), "Duplicate IDs generated"
    
    def test_generate_piece_id_format(self):
        """Test piece ID format"""
        manager = PieceManager()
        piece_id = manager.generate_id()
        # Should be YYYYMMDDHHMMSS format
        assert len(piece_id) >= 14
        # Should parse as datetime
        datetime.strptime(piece_id[:14], '%Y%m%d%H%M%S')
    
    def test_add_piece_validates_content(self):
        """Test piece content validation"""
        manager = PieceManager()
        
        # Empty content should fail
        with pytest.raises(ValueError):
            manager.add_piece('task1', '')
        
        # Too large content should fail
        large_content = 'x' * (1024 * 1024 + 1)  # 1MB + 1
        with pytest.raises(ValueError):
            manager.add_piece('task1', large_content)
    
    def test_piece_collision_handling(self):
        """Test handling of ID collisions"""
        manager = PieceManager()
        
        # Mock time to force collision
        fixed_time = datetime(2025, 9, 18, 10, 0, 0)
        with patch('datetime.datetime') as mock_datetime:
            mock_datetime.now.return_value = fixed_time
            
            id1 = manager.generate_id()
            id2 = manager.generate_id()
            
            # Should have different IDs despite same time
            assert id1 != id2
            assert id2.endswith('_001') or id2.endswith('_002')
```

### Storage Backend Tests

```python
# tests/unit/test_storage_backend.py
import pytest
from pathlib import Path
from sweep.storage import SymlinkBackend, CopyBackend, HybridBackend

class TestStorageBackends:
    
    def test_symlink_backend_creates_symlink(self, tmp_path):
        """Test symlink creation"""
        backend = SymlinkBackend()
        source = tmp_path / 'source'
        source.mkdir()
        (source / 'file.txt').write_text('content')
        
        target = tmp_path / 'target'
        result = backend.link_piece(source, target)
        
        assert result is True
        assert target.is_symlink()
        assert target.resolve() == source.resolve()
    
    def test_copy_backend_copies_content(self, tmp_path):
        """Test copy backend"""
        backend = CopyBackend()
        source = tmp_path / 'source'
        source.mkdir()
        (source / 'file.txt').write_text('content')
        
        target = tmp_path / 'target'
        result = backend.copy_piece(source, target)
        
        assert result is True
        assert target.exists()
        assert not target.is_symlink()
        assert (target / 'file.txt').read_text() == 'content'
    
    def test_hybrid_backend_fallback(self, tmp_path):
        """Test hybrid backend fallback mechanism"""
        backend = HybridBackend()
        
        # Mock symlink to fail
        backend.symlink = Mock()
        backend.symlink.link_piece.return_value = False
        
        source = tmp_path / 'source'
        source.mkdir()
        
        target = tmp_path / 'target'
        result = backend.link_piece(source, target)
        
        # Should fallback to copy
        assert result is True
        assert target.exists()
```

### POML Processor Tests

```python
# tests/unit/test_poml_processor.py
import pytest
from sweep.processing import POMLProcessor

class TestPOMLProcessor:
    
    def test_parse_simple_poml(self):
        """Test parsing simple POML"""
        processor = POMLProcessor()
        poml = '''<?xml version="1.0"?>
        <poml>
          <section title="Test">
            <document src="test.md"/>
          </section>
        </poml>'''
        
        result = processor.parse(poml)
        assert len(result.sections) == 1
        assert result.sections[0].title == "Test"
    
    def test_glob_pattern_expansion(self, tmp_path):
        """Test glob pattern in document src"""
        processor = POMLProcessor()
        
        # Create test files
        pieces_dir = tmp_path / 'pieces'
        pieces_dir.mkdir()
        (pieces_dir / '001').mkdir()
        (pieces_dir / '001' / 'test.md').write_text('content1')
        (pieces_dir / '002').mkdir() 
        (pieces_dir / '002' / 'test.md').write_text('content2')
        
        poml = '''<poml>
          <section>
            <document src="pieces/*/test.md" glob="true"/>
          </section>
        </poml>'''
        
        result = processor.process(poml, tmp_path)
        assert 'content1' in result
        assert 'content2' in result
    
    def test_conditional_rendering(self):
        """Test conditional sections"""
        processor = POMLProcessor()
        
        poml = '''<poml>
          <if condition="exists:test.md">
            <section title="Found"/>
          </if>
          <else>
            <section title="Not Found"/>
          </else>
        </poml>'''
        
        # When file doesn't exist
        result = processor.process(poml, Path('/nonexistent'))
        assert "Not Found" in str(result)
        assert "Found" not in str(result)
```

## 🔗 Integration Tests

### Sweep Operations Tests

```python
# tests/integration/test_sweep_operations.py
import pytest
from sweep.core import TaskManager, SweepManager

class TestSweepOperations(SweepTestCase):
    
    def test_copy_to_next_sweep(self):
        """Test copying task to next sweep"""
        # Create task in backlog
        task = self.create_test_task()
        self.create_test_piece(task, '202509181000', 'Original content')
        
        # Copy to sweep1
        sweeper = SweepManager(self.boards_dir)
        new_task = sweeper.copy_to_sweep('T-2025-0001', 1)
        
        # Verify structure
        assert new_task.parent.name == '10_sweep1'
        assert (new_task / 'pieces' / '202509181000').exists()
        
        # Verify content preserved
        piece_content = (new_task / 'pieces' / '202509181000' / 'content.md').read_text()
        assert piece_content == 'Original content'
    
    def test_sweep_with_modified_pieces(self):
        """Test sweep with some pieces modified"""
        # Create task with multiple pieces
        task = self.create_test_task()
        self.create_test_piece(task, '001', 'Content 1')
        self.create_test_piece(task, '002', 'Content 2')
        
        # Copy to sweep1
        sweeper = SweepManager(self.boards_dir)
        sweep1_task = sweeper.copy_to_sweep('T-2025-0001', 1)
        
        # Modify one piece in sweep1
        piece_file = sweep1_task / 'pieces' / '001' / 'content.md'
        piece_file.write_text('Modified content 1')
        
        # Add new piece
        self.create_test_piece(sweep1_task, '003', 'New content')
        
        # Copy to sweep2
        sweep2_task = sweeper.copy_to_sweep('T-2025-0001', 2)
        
        # Verify:
        # - Modified piece is copied
        assert (sweep2_task / 'pieces' / '001' / 'content.md').read_text() == 'Modified content 1'
        # - Unchanged piece is symlinked (or copied)
        assert (sweep2_task / 'pieces' / '002' / 'content.md').read_text() == 'Content 2'
        # - New piece is present
        assert (sweep2_task / 'pieces' / '003' / 'content.md').read_text() == 'New content'
    
    def test_max_sweeps_enforcement(self):
        """Test max sweeps limit is enforced"""
        task = self.create_test_task()
        sweeper = SweepManager(self.boards_dir, max_sweeps=3)
        
        # Should work for sweeps 1-3
        for i in range(1, 4):
            sweeper.copy_to_sweep('T-2025-0001', i)
        
        # Should fail for sweep 4
        with pytest.raises(ValueError, match="Maximum sweeps"):
            sweeper.copy_to_sweep('T-2025-0001', 4)
```

### Bundle Generation Tests

```python
# tests/integration/test_bundle_generation.py
class TestBundleGeneration(SweepTestCase):
    
    def test_bundle_includes_all_pieces(self):
        """Test bundle includes all pieces"""
        task = self.create_test_task()
        self.create_test_piece(task, '001', '# Section 1\nContent 1')
        self.create_test_piece(task, '002', '# Section 2\nContent 2')
        
        # Create POML template
        poml = '''<poml>
          <section title="All Content">
            <document src="pieces/*/content.md" glob="true"/>
          </section>
        </poml>'''
        (task / 'task.poml').write_text(poml)
        
        # Generate bundle
        processor = POMLProcessor()
        bundle = processor.generate_bundle(task)
        
        assert 'Section 1' in bundle
        assert 'Content 1' in bundle
        assert 'Section 2' in bundle
        assert 'Content 2' in bundle
    
    def test_incremental_bundle_update(self):
        """Test incremental bundle generation"""
        task = self.create_test_task()
        self.create_test_piece(task, '001', 'Original')
        
        processor = POMLProcessor(cache_enabled=True)
        
        # Generate initial bundle
        bundle1 = processor.generate_bundle(task)
        assert 'Original' in bundle1
        
        # Modify piece
        (task / 'pieces' / '001' / 'content.md').write_text('Modified')
        
        # Regenerate bundle (should detect change)
        bundle2 = processor.generate_bundle(task)
        assert 'Modified' in bundle2
        assert 'Original' not in bundle2
```

## 🏃 End-to-End Tests

### Complete Workflow Test

```python
# tests/e2e/test_complete_workflow.py
import subprocess
from pathlib import Path

class TestCompleteWorkflow(SweepTestCase):
    
    def test_full_task_lifecycle(self):
        """Test complete task lifecycle from creation to completion"""
        # Initialize project
        result = subprocess.run(
            ['sweep', 'init', 'Test Project'],
            cwd=self.temp_dir,
            capture_output=True,
            text=True
        )
        assert result.returncode == 0
        
        # Create task
        result = subprocess.run(
            ['sweep', 'task', 'create', 'Implement feature', '--emoji', '🎯'],
            cwd=self.temp_dir,
            capture_output=True,
            text=True
        )
        assert 'Created T-' in result.stdout
        task_id = result.stdout.split('Created ')[1].split(' ')[0]
        
        # Add pieces
        result = subprocess.run(
            ['sweep', 'piece', 'add', task_id, 'description', 'Feature description'],
            cwd=self.temp_dir,
            capture_output=True,
            text=True
        )
        assert result.returncode == 0
        
        # Start sweep
        result = subprocess.run(
            ['sweep', 'start', task_id],
            cwd=self.temp_dir,
            capture_output=True,
            text=True
        )
        assert 'Started sweep 1' in result.stdout
        
        # Add progress
        result = subprocess.run(
            ['sweep', 'piece', 'add', task_id, 'progress', 'Completed implementation'],
            cwd=self.temp_dir,
            capture_output=True,
            text=True
        )
        assert result.returncode == 0
        
        # Move to next sweep
        result = subprocess.run(
            ['sweep', 'next', task_id],
            cwd=self.temp_dir,
            capture_output=True,
            text=True
        )
        assert 'Advanced to sweep 2' in result.stdout
        
        # Complete task
        result = subprocess.run(
            ['sweep', 'complete', task_id],
            cwd=self.temp_dir,
            capture_output=True,
            text=True
        )
        assert 'Task completed' in result.stdout
        
        # Verify final state
        done_dir = self.temp_dir / 'boards' / 'main' / '90_done'
        assert any(done_dir.glob(f'{task_id}*'))
```

## ⚡ Performance Tests

### Scaling Tests

```python
# tests/performance/test_scaling.py
import time
import pytest
from sweep.core import TaskManager, PieceManager

class TestScaling:
    
    @pytest.mark.performance
    def test_handle_many_pieces(self, tmp_path):
        """Test system handles many pieces efficiently"""
        task_manager = TaskManager(tmp_path)
        task = task_manager.create_task("Performance test")
        
        piece_manager = PieceManager()
        
        # Add 100 pieces
        start_time = time.time()
        for i in range(100):
            piece_manager.add_piece(task.id, f"Content {i}")
        elapsed = time.time() - start_time
        
        # Should complete in reasonable time
        assert elapsed < 10.0, f"Too slow: {elapsed}s for 100 pieces"
        
        # Verify all pieces exist
        pieces = list(task.path.glob('pieces/*'))
        assert len(pieces) == 100
    
    @pytest.mark.performance
    def test_bundle_generation_performance(self, tmp_path):
        """Test bundle generation performance with many pieces"""
        task = self.create_test_task()
        
        # Create 50 pieces
        for i in range(50):
            self.create_test_piece(task, f'{i:03d}', f'Content {i}\n' * 100)
        
        processor = POMLProcessor()
        
        # Measure bundle generation time
        start_time = time.time()
        bundle = processor.generate_bundle(task)
        elapsed = time.time() - start_time
        
        # Should be fast even with many pieces
        assert elapsed < 2.0, f"Bundle generation too slow: {elapsed}s"
        
        # Verify bundle contains all pieces
        for i in range(50):
            assert f'Content {i}' in bundle
    
    @pytest.mark.performance
    def test_sweep_performance_with_many_files(self, tmp_path):
        """Test sweep operation performance"""
        task = self.create_test_task()
        
        # Create many pieces
        for i in range(100):
            self.create_test_piece(task, f'{i:04d}', 'x' * 1000)
        
        sweeper = SweepManager(tmp_path)
        
        # Measure sweep time
        start_time = time.time()
        sweep1 = sweeper.copy_to_sweep(task.id, 1)
        elapsed = time.time() - start_time
        
        # Should handle 100 pieces quickly
        assert elapsed < 5.0, f"Sweep too slow: {elapsed}s for 100 pieces"
```

### Benchmark Suite

```python
# tests/performance/test_benchmarks.py
import pytest
import statistics

class BenchmarkSuite:
    """Benchmark critical operations"""
    
    def benchmark(self, func, iterations=100):
        """Run benchmark and return statistics"""
        times = []
        for _ in range(iterations):
            start = time.perf_counter()
            func()
            times.append(time.perf_counter() - start)
        
        return {
            'mean': statistics.mean(times),
            'median': statistics.median(times),
            'stdev': statistics.stdev(times) if len(times) > 1 else 0,
            'min': min(times),
            'max': max(times)
        }
    
    @pytest.mark.benchmark
    def test_piece_id_generation_benchmark(self):
        """Benchmark piece ID generation"""
        manager = PieceManager()
        
        stats = self.benchmark(lambda: manager.generate_id(), 10000)
        
        print(f"\nPiece ID Generation Benchmark:")
        print(f"  Mean: {stats['mean']*1000:.3f}ms")
        print(f"  Median: {stats['median']*1000:.3f}ms")
        
        # Should be very fast
        assert stats['mean'] < 0.001  # Less than 1ms
    
    @pytest.mark.benchmark 
    def test_symlink_vs_copy_benchmark(self, tmp_path):
        """Compare symlink vs copy performance"""
        source = tmp_path / 'source'
        source.mkdir()
        (source / 'file.txt').write_text('x' * 10000)
        
        symlink_backend = SymlinkBackend()
        copy_backend = CopyBackend()
        
        # Benchmark symlink
        symlink_stats = self.benchmark(
            lambda: symlink_backend.link_piece(source, tmp_path / f'link_{time.time()}'),
            100
        )
        
        # Benchmark copy
        copy_stats = self.benchmark(
            lambda: copy_backend.copy_piece(source, tmp_path / f'copy_{time.time()}'),
            100
        )
        
        print(f"\nSymlink vs Copy Benchmark:")
        print(f"  Symlink mean: {symlink_stats['mean']*1000:.3f}ms")
        print(f"  Copy mean: {copy_stats['mean']*1000:.3f}ms")
        print(f"  Speedup: {copy_stats['mean']/symlink_stats['mean']:.1f}x")
```

## 🖥️ Cross-Platform Tests

### Windows-Specific Tests

```python
# tests/platform/test_windows.py
import pytest
import platform

@pytest.mark.skipif(platform.system() != 'Windows', reason='Windows only')
class TestWindows:
    
    def test_long_path_handling(self, tmp_path):
        """Test handling of long paths on Windows"""
        # Create deep directory structure
        deep_path = tmp_path
        for i in range(20):
            deep_path = deep_path / f'level_{i:02d}_with_long_name'
        
        # Should handle or fail gracefully
        manager = TaskManager(tmp_path)
        try:
            task = manager.create_task('Test', path=deep_path)
            # If successful, verify it works
            assert task.path.exists()
        except ValueError as e:
            # Should give clear error about path length
            assert 'path too long' in str(e).lower()
    
    def test_reserved_names(self):
        """Test handling of Windows reserved names"""
        reserved = ['CON', 'PRN', 'AUX', 'NUL', 'COM1', 'LPT1']
        validator = PathValidator()
        
        for name in reserved:
            result = validator.validate_task_name(name)
            assert result != name, f"Reserved name {name} not sanitized"
    
    def test_admin_symlinks(self, tmp_path):
        """Test symlink behavior without admin rights"""
        backend = WindowsBackend()
        
        if not backend.has_admin_rights():
            # Should fallback to copy
            source = tmp_path / 'source'
            source.mkdir()
            target = tmp_path / 'target'
            
            result = backend.link_piece(source, target)
            assert result is True
            assert target.exists()
            assert not target.is_symlink()  # Should be copy, not symlink
```

### macOS-Specific Tests

```python
# tests/platform/test_macos.py
@pytest.mark.skipif(platform.system() != 'Darwin', reason='macOS only')
class TestMacOS:
    
    def test_case_sensitivity(self, tmp_path):
        """Test case sensitivity handling on macOS"""
        # Create task with mixed case
        task1 = tmp_path / 'Task_ONE'
        task1.mkdir()
        
        # Check if filesystem is case-sensitive
        task2 = tmp_path / 'task_one'
        is_case_sensitive = not task2.exists()
        
        manager = TaskManager(tmp_path)
        config = manager.detect_platform_config()
        
        assert config['case_sensitive'] == is_case_sensitive
    
    def test_xattr_handling(self, tmp_path):
        """Test extended attributes on macOS"""
        import xattr
        
        file = tmp_path / 'test.md'
        file.write_text('content')
        
        # Set extended attribute
        xattr.set(str(file), 'user.sweep.id', b'test-id')
        
        # Verify it persists through operations
        backend = MacOSBackend()
        target = tmp_path / 'copy.md'
        backend.copy_piece(file, target)
        
        # Should preserve xattr
        assert xattr.get(str(target), 'user.sweep.id') == b'test-id'
```

## 🛡️ Test Coverage Configuration

### pytest.ini

```ini
[pytest]
minversion = 7.0
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*

# Coverage settings
addopts = 
    --cov=sweep
    --cov-report=term-missing
    --cov-report=html:htmlcov
    --cov-report=xml
    --cov-fail-under=70

# Markers
markers =
    unit: Unit tests
    integration: Integration tests
    e2e: End-to-end tests
    performance: Performance tests
    benchmark: Benchmark tests
    slow: Slow tests
    platform: Platform-specific tests

# Logging
log_cli = true
log_cli_level = INFO
```

### Coverage Requirements

```python
# .coveragerc
[run]
source = sweep
omit = 
    */tests/*
    */test_*.py
    */__pycache__/*
    */venv/*

[report]
exclude_lines =
    pragma: no cover
    def __repr__
    raise AssertionError
    raise NotImplementedError
    if __name__ == .__main__.:
    if TYPE_CHECKING:
    @abstractmethod

[html]
directory = htmlcov
```

## 🚦 Continuous Integration

### GitHub Actions Workflow

```yaml
# .github/workflows/test.yml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ${{ matrix.os }}
    strategy:
      matrix:
        os: [ubuntu-latest, windows-latest, macos-latest]
        python-version: [3.8, 3.9, 3.10, 3.11]
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: ${{ matrix.python-version }}
    
    - name: Install dependencies
      run: |
        pip install -e .[test]
    
    - name: Run unit tests
      run: pytest tests/unit -v
    
    - name: Run integration tests
      run: pytest tests/integration -v
    
    - name: Run platform tests
      run: pytest tests/platform -v
    
    - name: Upload coverage
      uses: codecov/codecov-action@v3
      with:
        file: ./coverage.xml
        
  performance:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    - name: Run performance tests
      run: pytest tests/performance -v --benchmark-only
    - name: Upload benchmark results
      uses: actions/upload-artifact@v3
      with:
        name: benchmarks
        path: benchmark_results.json
```

## 📈 Test Metrics

### Key Metrics to Track

```python
class TestMetrics:
    """Track test health metrics"""
    
    metrics = {
        'test_count': 0,
        'pass_rate': 0.0,
        'average_duration': 0.0,
        'coverage': 0.0,
        'flaky_tests': [],
        'slow_tests': []
    }
    
    @classmethod
    def analyze_test_run(cls, results):
        """Analyze test run results"""
        cls.metrics['test_count'] = len(results)
        cls.metrics['pass_rate'] = sum(1 for r in results if r.passed) / len(results)
        cls.metrics['average_duration'] = sum(r.duration for r in results) / len(results)
        
        # Find flaky tests (failed then passed on retry)
        cls.metrics['flaky_tests'] = [
            r.name for r in results if r.retry_count > 0
        ]
        
        # Find slow tests (>1 second)
        cls.metrics['slow_tests'] = [
            (r.name, r.duration) for r in results if r.duration > 1.0
        ]
        
        return cls.metrics
```

## 🎯 Test Strategy Summary

1. **Unit Tests** - Fast, isolated, high coverage
2. **Integration Tests** - Component interactions
3. **E2E Tests** - Complete workflows
4. **Performance Tests** - Scaling and benchmarks
5. **Platform Tests** - OS-specific behavior

### Testing Principles

- ✅ Test early and often
- ✅ Automate everything
- ✅ Test across platforms
- ✅ Monitor test health
- ✅ Keep tests fast
- ✅ Make tests deterministic
- ✅ Use realistic test data
- ✅ Test error conditions
