# MONITORING_OPERATIONS.md

## Production Monitoring and Operations Guide

### Overview

This document defines the monitoring, observability, and operational procedures for the Backlog Sweeper system in production. It covers logging standards, metrics collection, health checks, and maintenance procedures.

## 📊 Observability Stack

### Logging Architecture

```python
# sweep/logging/config.py
import logging
import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict

class StructuredLogger:
    """Structured logging for better observability"""
    
    def __init__(self, name: str, log_dir: Path = None):
        self.logger = logging.getLogger(name)
        self.log_dir = log_dir or Path.home() / '.sweep' / 'logs'
        self.log_dir.mkdir(parents=True, exist_ok=True)
        
        # Configure handlers
        self._setup_handlers()
    
    def _setup_handlers(self):
        """Setup multiple log handlers"""
        
        # Console handler for INFO+
        console = logging.StreamHandler()
        console.setLevel(logging.INFO)
        console.setFormatter(ColoredFormatter())
        
        # File handler for DEBUG+ (JSON)
        log_file = self.log_dir / f'sweep_{datetime.now():%Y%m%d}.jsonl'
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(JSONFormatter())
        
        # Error file handler
        error_file = self.log_dir / 'errors.log'
        error_handler = logging.FileHandler(error_file)
        error_handler.setLevel(logging.ERROR)
        error_handler.setFormatter(DetailedFormatter())
        
        self.logger.addHandler(console)
        self.logger.addHandler(file_handler)
        self.logger.addHandler(error_handler)
    
    def log_operation(self, operation: str, **kwargs):
        """Log an operation with structured data"""
        self.logger.info(
            operation,
            extra={
                'operation': operation,
                'timestamp': datetime.now().isoformat(),
                **kwargs
            }
        )

class JSONFormatter(logging.Formatter):
    """JSON log formatter for structured logging"""
    
    def format(self, record):
        log_obj = {
            'timestamp': datetime.fromtimestamp(record.created).isoformat(),
            'level': record.levelname,
            'logger': record.name,
            'message': record.getMessage(),
            'module': record.module,
            'function': record.funcName,
            'line': record.lineno
        }
        
        # Add extra fields
        if hasattr(record, 'operation'):
            log_obj['operation'] = record.operation
        if hasattr(record, 'task_id'):
            log_obj['task_id'] = record.task_id
        if hasattr(record, 'sweep'):
            log_obj['sweep'] = record.sweep
        if hasattr(record, 'duration'):
            log_obj['duration_ms'] = record.duration
            
        return json.dumps(log_obj)
```

### Logging Standards

```python
# Logging levels and when to use them

logger = StructuredLogger('sweep.operations')

# DEBUG - Detailed diagnostic information
logger.debug("Checking piece existence", 
    piece_id="202509181000",
    path="/boards/main/10_sweep1/..."
)

# INFO - Normal operations
logger.info("Task created",
    task_id="T-2025-0042",
    title="Add search",
    pieces_count=0
)

# WARNING - Recoverable issues
logger.warning("Symlink failed, using copy fallback",
    source="/path/to/source",
    target="/path/to/target",
    error="Permission denied"
)

# ERROR - Failures that need attention
logger.error("Bundle generation failed",
    task_id="T-2025-0042",
    error="POML parse error",
    line=42
)

# CRITICAL - System-wide failures
logger.critical("Index corruption detected",
    index_path="/boards/.piece_index.json",
    recovery_attempted=True,
    recovery_success=False
)
```

### Log Aggregation

```python
class LogAggregator:
    """Aggregate logs for analysis"""
    
    def __init__(self, log_dir: Path):
        self.log_dir = log_dir
    
    def get_operation_stats(self, operation: str, 
                           start_time: datetime = None,
                           end_time: datetime = None):
        """Get statistics for specific operation"""
        logs = self._read_logs(start_time, end_time)
        
        operation_logs = [
            log for log in logs 
            if log.get('operation') == operation
        ]
        
        if not operation_logs:
            return None
        
        durations = [log['duration_ms'] for log in operation_logs 
                    if 'duration_ms' in log]
        
        return {
            'count': len(operation_logs),
            'success_count': len([l for l in operation_logs 
                                 if l['level'] != 'ERROR']),
            'error_count': len([l for l in operation_logs 
                               if l['level'] == 'ERROR']),
            'avg_duration_ms': sum(durations) / len(durations) if durations else 0,
            'max_duration_ms': max(durations) if durations else 0,
            'min_duration_ms': min(durations) if durations else 0
        }
    
    def get_error_summary(self, hours: int = 24):
        """Get error summary for last N hours"""
        start_time = datetime.now() - timedelta(hours=hours)
        logs = self._read_logs(start_time)
        
        errors = [log for log in logs if log['level'] == 'ERROR']
        
        # Group by error type
        error_groups = {}
        for error in errors:
            key = f"{error.get('module', 'unknown')}:{error.get('message', '')[:50]}"
            error_groups.setdefault(key, []).append(error)
        
        return {
            'total_errors': len(errors),
            'error_groups': {
                key: {
                    'count': len(group),
                    'first_occurrence': min(e['timestamp'] for e in group),
                    'last_occurrence': max(e['timestamp'] for e in group),
                    'sample': group[0]
                }
                for key, group in error_groups.items()
            }
        }
```

## 📈 Metrics Collection

### Core Metrics

```python
# sweep/metrics/collector.py
from dataclasses import dataclass
from typing import Dict, List
import time
import psutil
import threading

@dataclass
class Metric:
    name: str
    value: float
    unit: str
    timestamp: float
    labels: Dict[str, str] = None

class MetricsCollector:
    """Collect and expose system metrics"""
    
    def __init__(self):
        self.metrics: List[Metric] = []
        self._lock = threading.Lock()
        
        # Start background collectors
        self._start_system_metrics_collector()
    
    def record_operation(self, operation: str, duration: float, 
                        success: bool, **labels):
        """Record an operation metric"""
        with self._lock:
            self.metrics.append(Metric(
                name=f"sweep_operation_duration",
                value=duration,
                unit="seconds",
                timestamp=time.time(),
                labels={
                    'operation': operation,
                    'success': str(success),
                    **labels
                }
            ))
    
    def record_gauge(self, name: str, value: float, unit: str = "count", **labels):
        """Record a gauge metric"""
        with self._lock:
            self.metrics.append(Metric(
                name=name,
                value=value,
                unit=unit,
                timestamp=time.time(),
                labels=labels
            ))
    
    def get_current_metrics(self) -> Dict:
        """Get current metrics snapshot"""
        with self._lock:
            # Keep only recent metrics (last 5 minutes)
            cutoff = time.time() - 300
            self.metrics = [m for m in self.metrics if m.timestamp > cutoff]
            
            return {
                'system': self._get_system_metrics(),
                'operations': self._get_operation_metrics(),
                'application': self._get_application_metrics()
            }
    
    def _get_system_metrics(self) -> Dict:
        """Get system resource metrics"""
        return {
            'cpu_percent': psutil.cpu_percent(interval=1),
            'memory_percent': psutil.virtual_memory().percent,
            'disk_usage_percent': psutil.disk_usage('/').percent,
            'open_files': len(psutil.Process().open_files()),
            'threads': threading.active_count()
        }
    
    def _get_operation_metrics(self) -> Dict:
        """Get operation performance metrics"""
        operations = {}
        for metric in self.metrics:
            if metric.name == "sweep_operation_duration":
                op = metric.labels['operation']
                if op not in operations:
                    operations[op] = {
                        'count': 0,
                        'success': 0,
                        'failed': 0,
                        'total_duration': 0,
                        'max_duration': 0
                    }
                
                operations[op]['count'] += 1
                operations[op]['total_duration'] += metric.value
                operations[op]['max_duration'] = max(
                    operations[op]['max_duration'], 
                    metric.value
                )
                
                if metric.labels.get('success') == 'True':
                    operations[op]['success'] += 1
                else:
                    operations[op]['failed'] += 1
        
        # Calculate averages
        for op, stats in operations.items():
            if stats['count'] > 0:
                stats['avg_duration'] = stats['total_duration'] / stats['count']
                stats['success_rate'] = stats['success'] / stats['count']
        
        return operations
    
    def _get_application_metrics(self) -> Dict:
        """Get application-specific metrics"""
        app_metrics = {}
        for metric in self.metrics:
            if metric.name.startswith('sweep_'):
                if metric.name not in app_metrics:
                    app_metrics[metric.name] = {
                        'current': metric.value,
                        'unit': metric.unit,
                        'samples': []
                    }
                app_metrics[metric.name]['samples'].append(metric.value)
                app_metrics[metric.name]['current'] = metric.value
        
        return app_metrics

# Global metrics instance
metrics = MetricsCollector()
```

### Performance Monitoring

```python
# sweep/metrics/performance.py
import functools
import time

def measure_performance(operation_name: str):
    """Decorator to measure operation performance"""
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.perf_counter()
            success = True
            try:
                result = func(*args, **kwargs)
                return result
            except Exception as e:
                success = False
                raise
            finally:
                duration = time.perf_counter() - start_time
                metrics.record_operation(
                    operation_name,
                    duration,
                    success
                )
                
                if duration > 1.0:  # Log slow operations
                    logger.warning(f"Slow operation: {operation_name}",
                        duration=duration,
                        args=str(args)[:100]
                    )
        return wrapper
    return decorator

# Usage example
@measure_performance("task.create")
def create_task(title: str) -> Task:
    # Task creation logic
    pass

@measure_performance("sweep.copy")
def copy_to_sweep(task_id: str, sweep_num: int):
    # Sweep logic
    pass
```

## 🏥 Health Checks

### Health Check System

```python
# sweep/health/checks.py
from enum import Enum
from typing import List, Dict, Optional
from dataclasses import dataclass

class HealthStatus(Enum):
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"

@dataclass
class HealthCheck:
    name: str
    status: HealthStatus
    message: str
    details: Dict = None

class HealthChecker:
    """System health checker"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.checks = [
            self.check_filesystem,
            self.check_index,
            self.check_symlinks,
            self.check_git,
            self.check_performance,
            self.check_storage
        ]
    
    def run_all_checks(self) -> Dict:
        """Run all health checks"""
        results = []
        overall_status = HealthStatus.HEALTHY
        
        for check_func in self.checks:
            try:
                check = check_func()
                results.append(check)
                
                # Update overall status
                if check.status == HealthStatus.UNHEALTHY:
                    overall_status = HealthStatus.UNHEALTHY
                elif check.status == HealthStatus.DEGRADED and overall_status == HealthStatus.HEALTHY:
                    overall_status = HealthStatus.DEGRADED
                    
            except Exception as e:
                results.append(HealthCheck(
                    name=check_func.__name__,
                    status=HealthStatus.UNHEALTHY,
                    message=f"Check failed: {str(e)}"
                ))
                overall_status = HealthStatus.UNHEALTHY
        
        return {
            'status': overall_status.value,
            'timestamp': datetime.now().isoformat(),
            'checks': [
                {
                    'name': c.name,
                    'status': c.status.value,
                    'message': c.message,
                    'details': c.details
                }
                for c in results
            ]
        }
    
    def check_filesystem(self) -> HealthCheck:
        """Check filesystem health"""
        boards_dir = Path(self.config['boards_dir'])
        
        if not boards_dir.exists():
            return HealthCheck(
                "filesystem",
                HealthStatus.UNHEALTHY,
                f"Boards directory not found: {boards_dir}"
            )
        
        # Check write permissions
        test_file = boards_dir / '.health_check'
        try:
            test_file.touch()
            test_file.unlink()
        except Exception as e:
            return HealthCheck(
                "filesystem",
                HealthStatus.UNHEALTHY,
                f"Cannot write to boards directory: {e}"
            )
        
        # Check disk space
        disk_usage = psutil.disk_usage(str(boards_dir))
        if disk_usage.percent > 90:
            return HealthCheck(
                "filesystem",
                HealthStatus.DEGRADED,
                f"Low disk space: {disk_usage.percent}% used",
                {'disk_usage_percent': disk_usage.percent}
            )
        
        return HealthCheck(
            "filesystem",
            HealthStatus.HEALTHY,
            "Filesystem is healthy",
            {'disk_usage_percent': disk_usage.percent}
        )
    
    def check_index(self) -> HealthCheck:
        """Check piece index health"""
        index_file = Path(self.config['boards_dir']) / '.piece_index.json'
        
        if not index_file.exists():
            return HealthCheck(
                "index",
                HealthStatus.DEGRADED,
                "Index file not found (will be created)"
            )
        
        try:
            with open(index_file) as f:
                index = json.load(f)
            
            # Validate index structure
            if not isinstance(index, dict):
                raise ValueError("Invalid index structure")
            
            # Check index size
            entry_count = sum(len(pieces) for pieces in index.values())
            if entry_count > 10000:
                return HealthCheck(
                    "index",
                    HealthStatus.DEGRADED,
                    f"Large index: {entry_count} entries",
                    {'entry_count': entry_count}
                )
            
            return HealthCheck(
                "index",
                HealthStatus.HEALTHY,
                f"Index is healthy with {entry_count} entries",
                {'entry_count': entry_count}
            )
            
        except Exception as e:
            return HealthCheck(
                "index",
                HealthStatus.UNHEALTHY,
                f"Index corrupted: {e}"
            )
    
    def check_symlinks(self) -> HealthCheck:
        """Check symlink health"""
        boards_dir = Path(self.config['boards_dir'])
        broken_symlinks = []
        total_symlinks = 0
        
        for symlink in boards_dir.glob('**/pieces/*'):
            if symlink.is_symlink():
                total_symlinks += 1
                if not symlink.exists():
                    broken_symlinks.append(str(symlink))
        
        if broken_symlinks:
            return HealthCheck(
                "symlinks",
                HealthStatus.DEGRADED,
                f"Found {len(broken_symlinks)} broken symlinks",
                {
                    'broken_count': len(broken_symlinks),
                    'total_count': total_symlinks,
                    'samples': broken_symlinks[:5]
                }
            )
        
        return HealthCheck(
            "symlinks",
            HealthStatus.HEALTHY,
            f"All {total_symlinks} symlinks are valid",
            {'total_count': total_symlinks}
        )
    
    def check_git(self) -> HealthCheck:
        """Check git repository health"""
        try:
            result = subprocess.run(
                ['git', 'status', '--porcelain'],
                capture_output=True,
                text=True,
                cwd=self.config['boards_dir']
            )
            
            if result.returncode != 0:
                return HealthCheck(
                    "git",
                    HealthStatus.UNHEALTHY,
                    "Git repository error"
                )
            
            # Check for uncommitted changes
            uncommitted = len(result.stdout.strip().split('\n')) if result.stdout.strip() else 0
            
            if uncommitted > 100:
                return HealthCheck(
                    "git",
                    HealthStatus.DEGRADED,
                    f"Many uncommitted changes: {uncommitted}",
                    {'uncommitted_count': uncommitted}
                )
            
            return HealthCheck(
                "git",
                HealthStatus.HEALTHY,
                f"Git repository healthy ({uncommitted} uncommitted)",
                {'uncommitted_count': uncommitted}
            )
            
        except FileNotFoundError:
            return HealthCheck(
                "git",
                HealthStatus.UNHEALTHY,
                "Git not found"
            )
    
    def check_performance(self) -> HealthCheck:
        """Check system performance metrics"""
        recent_metrics = metrics.get_current_metrics()
        operations = recent_metrics.get('operations', {})
        
        # Check for slow operations
        slow_operations = []
        for op_name, op_stats in operations.items():
            if op_stats.get('avg_duration', 0) > 1.0:
                slow_operations.append({
                    'operation': op_name,
                    'avg_duration': op_stats['avg_duration']
                })
        
        # Check success rates
        failing_operations = []
        for op_name, op_stats in operations.items():
            success_rate = op_stats.get('success_rate', 1.0)
            if success_rate < 0.95:
                failing_operations.append({
                    'operation': op_name,
                    'success_rate': success_rate
                })
        
        if failing_operations:
            return HealthCheck(
                "performance",
                HealthStatus.UNHEALTHY,
                f"Operations failing: {len(failing_operations)}",
                {'failing_operations': failing_operations}
            )
        
        if slow_operations:
            return HealthCheck(
                "performance",
                HealthStatus.DEGRADED,
                f"Slow operations detected: {len(slow_operations)}",
                {'slow_operations': slow_operations}
            )
        
        return HealthCheck(
            "performance",
            HealthStatus.HEALTHY,
            "Performance is normal"
        )
    
    def check_storage(self) -> HealthCheck:
        """Check storage usage"""
        boards_dir = Path(self.config['boards_dir'])
        
        # Count tasks and pieces
        task_count = len(list(boards_dir.glob('*/T-*')))
        piece_count = len(list(boards_dir.glob('*/T-*/pieces/*')))
        
        # Calculate directory size
        total_size = sum(f.stat().st_size for f in boards_dir.rglob('*') if f.is_file())
        size_mb = total_size / (1024 * 1024)
        
        # Check limits
        if piece_count > 10000:
            return HealthCheck(
                "storage",
                HealthStatus.DEGRADED,
                f"High piece count: {piece_count}",
                {
                    'task_count': task_count,
                    'piece_count': piece_count,
                    'size_mb': size_mb
                }
            )
        
        if size_mb > 1000:  # 1GB
            return HealthCheck(
                "storage",
                HealthStatus.DEGRADED,
                f"Large storage usage: {size_mb:.1f}MB",
                {
                    'task_count': task_count,
                    'piece_count': piece_count,
                    'size_mb': size_mb
                }
            )
        
        return HealthCheck(
            "storage",
            HealthStatus.HEALTHY,
            f"Storage usage normal: {size_mb:.1f}MB",
            {
                'task_count': task_count,
                'piece_count': piece_count,
                'size_mb': size_mb
            }
        )
```

### Health Check Endpoint

```python
# sweep/api/health.py
from flask import Flask, jsonify
import threading

app = Flask(__name__)
health_checker = HealthChecker(config)

@app.route('/health')
def health():
    """Health check endpoint"""
    result = health_checker.run_all_checks()
    
    status_code = {
        'healthy': 200,
        'degraded': 200,  # Still return 200 for degraded
        'unhealthy': 503
    }.get(result['status'], 503)
    
    return jsonify(result), status_code

@app.route('/health/live')
def liveness():
    """Liveness probe - is the service alive?"""
    return jsonify({'status': 'alive'}), 200

@app.route('/health/ready')
def readiness():
    """Readiness probe - is the service ready to handle requests?"""
    # Quick check - just verify core systems
    try:
        # Can we access the boards directory?
        boards_dir = Path(config['boards_dir'])
        if not boards_dir.exists():
            return jsonify({'status': 'not ready', 'reason': 'boards directory not found'}), 503
        
        return jsonify({'status': 'ready'}), 200
    except Exception as e:
        return jsonify({'status': 'not ready', 'reason': str(e)}), 503

@app.route('/metrics')
def metrics_endpoint():
    """Prometheus-compatible metrics endpoint"""
    current_metrics = metrics.get_current_metrics()
    
    # Format as Prometheus text format
    lines = []
    
    # System metrics
    for name, value in current_metrics['system'].items():
        lines.append(f"sweep_system_{name} {value}")
    
    # Operation metrics
    for op_name, stats in current_metrics['operations'].items():
        safe_name = op_name.replace('.', '_')
        lines.append(f'sweep_operation_count{{operation="{safe_name}"}} {stats["count"]}')
        lines.append(f'sweep_operation_duration_avg{{operation="{safe_name}"}} {stats.get("avg_duration", 0)}')
        lines.append(f'sweep_operation_success_rate{{operation="{safe_name}"}} {stats.get("success_rate", 0)}')
    
    return '\n'.join(lines), 200, {'Content-Type': 'text/plain'}

# Start health server in background
def start_health_server(port=8080):
    thread = threading.Thread(target=lambda: app.run(port=port, debug=False))
    thread.daemon = True
    thread.start()
```

## 🔧 Operational Procedures

### Backup Strategy

```python
# sweep/ops/backup.py
import tarfile
import shutil
from datetime import datetime

class BackupManager:
    """Manage backups of sweep data"""
    
    def __init__(self, boards_dir: Path, backup_dir: Path):
        self.boards_dir = boards_dir
        self.backup_dir = backup_dir
        self.backup_dir.mkdir(parents=True, exist_ok=True)
    
    def create_backup(self, name: str = None) -> Path:
        """Create full backup"""
        if not name:
            name = f"sweep_backup_{datetime.now():%Y%m%d_%H%M%S}"
        
        backup_file = self.backup_dir / f"{name}.tar.gz"
        
        # Create tarball
        with tarfile.open(backup_file, 'w:gz') as tar:
            tar.add(self.boards_dir, arcname='boards')
            
            # Add index files
            index_file = self.boards_dir / '.piece_index.json'
            if index_file.exists():
                tar.add(index_file, arcname='piece_index.json')
            
            # Add config
            config_file = self.boards_dir.parent / 'config.yml'
            if config_file.exists():
                tar.add(config_file, arcname='config.yml')
        
        # Verify backup
        self._verify_backup(backup_file)
        
        logger.info(f"Backup created: {backup_file}",
            size_mb=backup_file.stat().st_size / (1024*1024)
        )
        
        return backup_file
    
    def restore_backup(self, backup_file: Path, target_dir: Path = None):
        """Restore from backup"""
        if not backup_file.exists():
            raise FileNotFoundError(f"Backup not found: {backup_file}")
        
        if not target_dir:
            target_dir = self.boards_dir.parent / f"restore_{datetime.now():%Y%m%d_%H%M%S}"
        
        target_dir.mkdir(parents=True, exist_ok=True)
        
        # Extract backup
        with tarfile.open(backup_file, 'r:gz') as tar:
            tar.extractall(target_dir)
        
        logger.info(f"Backup restored to: {target_dir}")
        return target_dir
    
    def rotate_backups(self, keep_daily: int = 7, keep_weekly: int = 4):
        """Rotate old backups"""
        backups = sorted(self.backup_dir.glob('sweep_backup_*.tar.gz'))
        
        # Group by date
        daily_backups = {}
        for backup in backups:
            date_str = backup.stem.split('_')[2]  # Extract date part
            date = datetime.strptime(date_str, '%Y%m%d').date()
            daily_backups.setdefault(date, []).append(backup)
        
        # Keep most recent backup per day
        for date, date_backups in daily_backups.items():
            # Keep the latest backup of the day
            date_backups.sort()
            for backup in date_backups[:-1]:
                backup.unlink()
                logger.info(f"Deleted old backup: {backup}")
        
        # Apply retention policy
        # ... (implement weekly/monthly retention logic)
```

### Archive Strategy

```python
# sweep/ops/archive.py
class ArchiveManager:
    """Archive old tasks to reduce active data"""
    
    def __init__(self, boards_dir: Path, archive_dir: Path):
        self.boards_dir = boards_dir
        self.archive_dir = archive_dir
        self.archive_dir.mkdir(parents=True, exist_ok=True)
    
    def archive_completed_tasks(self, older_than_days: int = 90):
        """Archive completed tasks older than N days"""
        cutoff_date = datetime.now() - timedelta(days=older_than_days)
        archived_count = 0
        
        done_dir = self.boards_dir / 'main' / '90_done'
        if not done_dir.exists():
            return 0
        
        for task_dir in done_dir.iterdir():
            if task_dir.is_dir():
                # Check modification time
                mtime = datetime.fromtimestamp(task_dir.stat().st_mtime)
                if mtime < cutoff_date:
                    # Archive this task
                    archive_path = self._archive_task(task_dir)
                    archived_count += 1
                    logger.info(f"Archived task: {task_dir.name}",
                        archive_path=str(archive_path)
                    )
        
        return archived_count
    
    def _archive_task(self, task_dir: Path) -> Path:
        """Archive single task"""
        # Create archive structure (year/month)
        now = datetime.now()
        archive_subdir = self.archive_dir / f"{now.year:04d}" / f"{now.month:02d}"
        archive_subdir.mkdir(parents=True, exist_ok=True)
        
        # Create tarball of task
        task_id = task_dir.name.split('__')[0]
        archive_file = archive_subdir / f"{task_id}.tar.gz"
        
        with tarfile.open(archive_file, 'w:gz') as tar:
            tar.add(task_dir, arcname=task_dir.name)
        
        # Remove original after successful archive
        shutil.rmtree(task_dir)
        
        # Update index to note archival
        self._update_archive_index(task_id, archive_file)
        
        return archive_file
    
    def _update_archive_index(self, task_id: str, archive_file: Path):
        """Update archive index"""
        index_file = self.archive_dir / 'index.json'
        
        if index_file.exists():
            with open(index_file) as f:
                index = json.load(f)
        else:
            index = {}
        
        index[task_id] = {
            'archived_date': datetime.now().isoformat(),
            'archive_file': str(archive_file.relative_to(self.archive_dir))
        }
        
        with open(index_file, 'w') as f:
            json.dump(index, f, indent=2)
```

### Maintenance Procedures

```python
# sweep/ops/maintenance.py
class MaintenanceManager:
    """Routine maintenance operations"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.boards_dir = Path(config['boards_dir'])
    
    def run_daily_maintenance(self):
        """Daily maintenance tasks"""
        logger.info("Starting daily maintenance")
        
        # 1. Clean up temp files
        self.cleanup_temp_files()
        
        # 2. Rebuild index if needed
        self.verify_and_rebuild_index()
        
        # 3. Fix broken symlinks
        self.repair_symlinks()
        
        # 4. Rotate logs
        self.rotate_logs()
        
        # 5. Archive old tasks
        archive_mgr = ArchiveManager(self.boards_dir, self.boards_dir.parent / 'archive')
        archived = archive_mgr.archive_completed_tasks(90)
        
        # 6. Create backup
        backup_mgr = BackupManager(self.boards_dir, self.boards_dir.parent / 'backups')
        backup_mgr.create_backup("daily")
        backup_mgr.rotate_backups()
        
        logger.info("Daily maintenance completed",
            tasks_archived=archived
        )
    
    def cleanup_temp_files(self):
        """Remove temporary files"""
        patterns = [
            '**/.tmp_*',
            '**/*.swp',
            '**/*~',
            '**/.DS_Store'
        ]
        
        removed_count = 0
        for pattern in patterns:
            for temp_file in self.boards_dir.glob(pattern):
                temp_file.unlink()
                removed_count += 1
        
        if removed_count > 0:
            logger.info(f"Removed {removed_count} temporary files")
    
    def verify_and_rebuild_index(self):
        """Verify index integrity and rebuild if needed"""
        index_file = self.boards_dir / '.piece_index.json'
        
        if not index_file.exists():
            logger.info("Index not found, rebuilding")
            self._rebuild_index()
            return
        
        # Verify index integrity
        try:
            with open(index_file) as f:
                index = json.load(f)
            
            # Sample verification - check if referenced pieces exist
            errors = 0
            for task_id, pieces in index.items():
                for piece_id, piece_info in pieces.items():
                    piece_path = self.boards_dir / piece_info['path']
                    if not piece_path.exists():
                        errors += 1
            
            if errors > 0:
                logger.warning(f"Index has {errors} invalid entries, rebuilding")
                self._rebuild_index()
                
        except Exception as e:
            logger.error(f"Index corrupted: {e}, rebuilding")
            self._rebuild_index()
    
    def repair_symlinks(self):
        """Find and repair broken symlinks"""
        repaired = 0
        for symlink in self.boards_dir.glob('**/pieces/*'):
            if symlink.is_symlink() and not symlink.exists():
                # Try to repair
                target = symlink.resolve()
                piece_id = symlink.name
                
                # Find alternative location
                alternatives = list(self.boards_dir.glob(f'**/pieces/{piece_id}'))
                valid_alternatives = [a for a in alternatives 
                                     if a.exists() and not a.is_symlink()]
                
                if valid_alternatives:
                    # Recreate symlink to first valid alternative
                    symlink.unlink()
                    symlink.symlink_to(valid_alternatives[0])
                    repaired += 1
                else:
                    logger.warning(f"Cannot repair broken symlink: {symlink}")
        
        if repaired > 0:
            logger.info(f"Repaired {repaired} broken symlinks")
```

## 📊 Monitoring Dashboard

```python
# sweep/ops/dashboard.py
from rich.console import Console
from rich.table import Table
from rich.live import Live
from rich.layout import Layout
from rich.panel import Panel

class MonitoringDashboard:
    """Terminal-based monitoring dashboard"""
    
    def __init__(self):
        self.console = Console()
        self.health_checker = HealthChecker(config)
        self.metrics_collector = metrics
    
    def run(self):
        """Run live dashboard"""
        with Live(self.generate_dashboard(), refresh_per_second=1) as live:
            while True:
                time.sleep(1)
                live.update(self.generate_dashboard())
    
    def generate_dashboard(self):
        """Generate dashboard layout"""
        layout = Layout()
        
        layout.split_column(
            Layout(self._create_header(), size=3),
            Layout(self._create_health_panel(), size=10),
            Layout(self._create_metrics_panel(), size=15),
            Layout(self._create_operations_panel(), size=15)
        )
        
        return layout
    
    def _create_health_panel(self):
        """Create health status panel"""
        health = self.health_checker.run_all_checks()
        
        table = Table(title="System Health")
        table.add_column("Check", style="cyan")
        table.add_column("Status", style="green")
        table.add_column("Message")
        
        for check in health['checks']:
            status_style = {
                'healthy': 'green',
                'degraded': 'yellow',
                'unhealthy': 'red'
            }.get(check['status'], 'white')
            
            table.add_row(
                check['name'],
                f"[{status_style}]{check['status']}[/{status_style}]",
                check['message']
            )
        
        return Panel(table, title="Health Checks")
```

## 📈 Scaling Considerations

### Performance Tuning

```yaml
# config/production.yml
performance:
  # Caching
  cache_enabled: true
  cache_ttl: 300  # 5 minutes
  cache_size_mb: 100
  
  # Processing
  max_parallel_operations: 4
  bundle_generation_async: true
  incremental_processing: true
  
  # Limits
  max_pieces_per_task: 500
  max_piece_size_kb: 100
  max_tasks_per_board: 10000
  
  # Archival
  auto_archive_days: 90
  archive_done_tasks: true
  compress_archives: true

monitoring:
  enabled: true
  metrics_port: 8080
  log_level: INFO
  
  # Alerts
  alerts:
    - type: disk_space
      threshold: 90  # percent
      action: email
    - type: error_rate
      threshold: 0.05  # 5% error rate
      action: slack
    - type: performance
      threshold: 2.0  # seconds
      action: log
```

### Optimization Strategies

1. **Index Optimization**
   - Keep index in memory with periodic flush
   - Use bloom filters for existence checks
   - Partition index by task prefix

2. **Storage Optimization**
   - Archive completed tasks regularly
   - Compress old pieces
   - Use deduplication for similar content

3. **Performance Optimization**
   - Lazy load task content
   - Cache bundle generation
   - Use async processing for heavy operations

4. **Resource Management**
   - Monitor file descriptor usage
   - Limit concurrent operations
   - Implement connection pooling (future DB)

## 🎯 Key Metrics to Monitor

| Metric | Target | Alert Threshold |
|--------|--------|-----------------|
| Task creation time | <0.5s | >2s |
| Sweep operation time | <2s | >5s |
| Bundle generation time | <1s | >3s |
| Symlink failure rate | <1% | >5% |
| Index lookup time | <10ms | >100ms |
| Error rate | <1% | >5% |
| Disk usage | <80% | >90% |
| Memory usage | <500MB | >1GB |

## 📚 Operational Runbooks

### Runbook: High Disk Usage

1. Check current usage: `df -h /boards`
2. Identify large tasks: `du -sh boards/*/T-* | sort -h | tail -20`
3. Archive old tasks: `sweep ops archive --older-than 30`
4. Clean temp files: `sweep ops cleanup`
5. If still high, increase disk or move archive

### Runbook: Performance Degradation

1. Check metrics: `sweep metrics show --last-hour`
2. Identify slow operations: `sweep metrics slow-ops`
3. Check index size: `ls -lh .piece_index.json`
4. Rebuild index if large: `sweep index rebuild`
5. Clear caches: `sweep cache clear`
6. Restart with profiling: `SWEEP_PROFILE=1 sweep ...`

### Runbook: Corruption Recovery

1. Run health check: `sweep doctor`
2. Backup current state: `sweep backup create emergency`
3. Fix symlinks: `sweep repair symlinks`
4. Rebuild index: `sweep index rebuild`
5. Validate all tasks: `sweep validate --all`
6. If still corrupted, restore from backup
