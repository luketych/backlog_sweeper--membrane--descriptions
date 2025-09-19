# Backlog Sweeper Documentation

## 📚 Complete Documentation Guide

Welcome to the Backlog Sweeper documentation. This guide is organized as both a book for linear reading and a reference for quick lookup.

## 🗺️ Documentation Map

See [MAP.md](MAP.md) for a visual representation of how all documents connect.

## 📖 Table of Contents

### Part I: Understanding the System

#### Chapter 1: Core Concepts
- [1.1 The Sweep Methodology](_pieces/20250918232401/SWEEP_CONCEPT.md) ⏱️ 15 min
- [1.2 System Architecture](_pieces/20250918232400/ARCHITECTURE.md) ⏱️ 20 min
- [1.3 Directory Structure](_pieces/20250918232402/FOLDER_STRUCTURE.md) ⏱️ 10 min

#### Chapter 2: Getting Started
- [2.1 Example Workflow](_pieces/20250918232405/EXAMPLE_WORKFLOW.md) ⏱️ 30 min
- [2.2 CLI Commands](_pieces/20250918232403/CLI_COMMANDS.md) ⏱️ 15 min
- [2.3 Piece Patterns](_pieces/20250918232406/PIECE_PATTERNS.md) ⏱️ 20 min

### Part II: Building the System

#### Chapter 3: Implementation
- [3.1 Implementation Guide](_pieces/20250918232411/IMPLEMENTATION_GUIDE.md) ⏱️ 45 min
- [3.2 Risk Mitigation](_pieces/20250918232412/RISK_MITIGATION.md) ⏱️ 30 min
- [3.3 Testing Strategy](_pieces/20250918232413/TESTING_STRATEGY.md) ⏱️ 35 min

#### Chapter 4: Integration
- [4.1 LLM Integration](_pieces/20250918232407/LLM_INTEGRATION.md) ⏱️ 25 min
- [4.2 Backlog.md Compatibility](_pieces/20250918232404/BACKLOG_COMPATIBILITY.md) ⏱️ 15 min
- [4.3 POML Templates](_pieces/20250918232410/POML_TEMPLATES.md) ⏱️ 20 min

### Part III: Operating the System

#### Chapter 5: Operations
- [5.1 Monitoring & Operations](_pieces/20250918232414/MONITORING_OPERATIONS.md) ⏱️ 40 min
- [5.2 Troubleshooting](_pieces/20250918232408/TROUBLESHOOTING.md) ⏱️ 20 min
- [5.3 Migration Guide](_pieces/20250918232409/MIGRATION_GUIDE.md) ⏱️ 25 min

## 🎯 Learning Paths

### 🚀 Quick Start Path (2 hours)
Perfect for getting a working understanding quickly:
1. [Sweep Concept](_pieces/20250918232401/SWEEP_CONCEPT.md) - Understand the core idea
2. [Example Workflow](_pieces/20250918232405/EXAMPLE_WORKFLOW.md) - See it in action
3. [CLI Commands](_pieces/20250918232403/CLI_COMMANDS.md) - Start using it

### 🏗️ Implementation Path (8 hours)
For developers building the system:
1. [Architecture](_pieces/20250918232400/ARCHITECTURE.md) - System design
2. [Folder Structure](_pieces/20250918232402/FOLDER_STRUCTURE.md) - File organization
3. [Implementation Guide](_pieces/20250918232411/IMPLEMENTATION_GUIDE.md) - Build it
4. [Risk Mitigation](_pieces/20250918232412/RISK_MITIGATION.md) - Avoid pitfalls
5. [Testing Strategy](_pieces/20250918232413/TESTING_STRATEGY.md) - Ensure quality

### 🤖 LLM Development Path (4 hours)
For AI-assisted development:
1. [LLM Integration](_pieces/20250918232407/LLM_INTEGRATION.md) - AI commands
2. [Piece Patterns](_pieces/20250918232406/PIECE_PATTERNS.md) - Content structure
3. [POML Templates](_pieces/20250918232410/POML_TEMPLATES.md) - Document assembly
4. [Example Workflow](_pieces/20250918232405/EXAMPLE_WORKFLOW.md) - LLM examples

### 🔄 Migration Path (3 hours)
For teams moving from existing systems:
1. [Backlog Compatibility](_pieces/20250918232404/BACKLOG_COMPATIBILITY.md) - Integration
2. [Migration Guide](_pieces/20250918232409/MIGRATION_GUIDE.md) - Step-by-step
3. [Troubleshooting](_pieces/20250918232408/TROUBLESHOOTING.md) - Common issues

### 🛠️ Operations Path (5 hours)
For running in production:
1. [Monitoring Operations](_pieces/20250918232414/MONITORING_OPERATIONS.md) - Observability
2. [Testing Strategy](_pieces/20250918232413/TESTING_STRATEGY.md) - Quality assurance
3. [Troubleshooting](_pieces/20250918232408/TROUBLESHOOTING.md) - Problem solving
4. [Risk Mitigation](_pieces/20250918232412/RISK_MITIGATION.md) - Preventive measures

## 📚 Glossary

### A
- **Archive**: Process of moving old tasks to compressed storage
- **Acceptance Criteria**: Conditions that must be met for task completion

### B
- **Bundle**: Generated markdown file combining all pieces via POML
- **Backlog**: Initial column where new tasks are created

### C
- **Copy Strategy**: Fallback when symlinks aren't available

### P
- **Piece**: Atomic unit of content with timestamp ID
- **POML**: Prompt Orchestration Markup Language for assembling documents

### S
- **Sweep**: Iterative copy of a task to track progression
- **Symlink**: Symbolic link to avoid duplicating unchanged pieces

### T
- **Task**: Directory containing pieces, POML template, and bundle
- **Timestamp ID**: Unique identifier based on creation time (YYYYMMDDHHMMSS)

## 🔍 Topic Index

### Configuration
- Basic setup: [FOLDER_STRUCTURE](_pieces/20250918232402/FOLDER_STRUCTURE.md#configuration-file)
- Performance tuning: [MONITORING_OPERATIONS](_pieces/20250918232414/MONITORING_OPERATIONS.md#performance-tuning)
- Platform-specific: [IMPLEMENTATION_GUIDE](_pieces/20250918232411/IMPLEMENTATION_GUIDE.md#cross-platform-considerations)

### Error Handling
- Common errors: [TROUBLESHOOTING](_pieces/20250918232408/TROUBLESHOOTING.md)
- Error recovery: [IMPLEMENTATION_GUIDE](_pieces/20250918232411/IMPLEMENTATION_GUIDE.md#error-recovery)
- Risk prevention: [RISK_MITIGATION](_pieces/20250918232412/RISK_MITIGATION.md)

### Performance
- Optimization: [MONITORING_OPERATIONS](_pieces/20250918232414/MONITORING_OPERATIONS.md#performance-monitoring)
- Benchmarks: [TESTING_STRATEGY](_pieces/20250918232413/TESTING_STRATEGY.md#performance-tests)
- Scaling: [RISK_MITIGATION](_pieces/20250918232412/RISK_MITIGATION.md#scaling-risks)

### Testing
- Unit tests: [TESTING_STRATEGY](_pieces/20250918232413/TESTING_STRATEGY.md#unit-tests)
- Integration tests: [TESTING_STRATEGY](_pieces/20250918232413/TESTING_STRATEGY.md#integration-tests)
- Health checks: [MONITORING_OPERATIONS](_pieces/20250918232414/MONITORING_OPERATIONS.md#health-checks)

## 📊 Document Metadata

| Document | ID | Category | Difficulty | Read Time |
|----------|-----|----------|------------|-----------|
| [ARCHITECTURE](_pieces/20250918232400/ARCHITECTURE.md) | 20250918232400 | Core | Intermediate | 20 min |
| [SWEEP_CONCEPT](_pieces/20250918232401/SWEEP_CONCEPT.md) | 20250918232401 | Core | Beginner | 15 min |
| [FOLDER_STRUCTURE](_pieces/20250918232402/FOLDER_STRUCTURE.md) | 20250918232402 | Core | Beginner | 10 min |
| [CLI_COMMANDS](_pieces/20250918232403/CLI_COMMANDS.md) | 20250918232403 | Reference | Beginner | 15 min |
| [BACKLOG_COMPATIBILITY](_pieces/20250918232404/BACKLOG_COMPATIBILITY.md) | 20250918232404 | Integration | Intermediate | 15 min |
| [EXAMPLE_WORKFLOW](_pieces/20250918232405/EXAMPLE_WORKFLOW.md) | 20250918232405 | Tutorial | Beginner | 30 min |
| [PIECE_PATTERNS](_pieces/20250918232406/PIECE_PATTERNS.md) | 20250918232406 | Patterns | Intermediate | 20 min |
| [LLM_INTEGRATION](_pieces/20250918232407/LLM_INTEGRATION.md) | 20250918232407 | Integration | Advanced | 25 min |
| [TROUBLESHOOTING](_pieces/20250918232408/TROUBLESHOOTING.md) | 20250918232408 | Operations | Intermediate | 20 min |
| [MIGRATION_GUIDE](_pieces/20250918232409/MIGRATION_GUIDE.md) | 20250918232409 | Operations | Intermediate | 25 min |
| [POML_TEMPLATES](_pieces/20250918232410/POML_TEMPLATES.md) | 20250918232410 | Reference | Advanced | 20 min |
| [IMPLEMENTATION_GUIDE](_pieces/20250918232411/IMPLEMENTATION_GUIDE.md) | 20250918232411 | Building | Advanced | 45 min |
| [RISK_MITIGATION](_pieces/20250918232412/RISK_MITIGATION.md) | 20250918232412 | Building | Advanced | 30 min |
| [TESTING_STRATEGY](_pieces/20250918232413/TESTING_STRATEGY.md) | 20250918232413 | Building | Advanced | 35 min |
| [MONITORING_OPERATIONS](_pieces/20250918232414/MONITORING_OPERATIONS.md) | 20250918232414 | Operations | Advanced | 40 min |

## 🚦 Getting Help

- **Quick questions**: Check the [Glossary](#glossary) and [Index](#topic-index)
- **Specific problems**: See [TROUBLESHOOTING](20250918232408/TROUBLESHOOTING.md)
- **Implementation issues**: Refer to [RISK_MITIGATION](20250918232412/RISK_MITIGATION.md)
- **Best practices**: Review [PIECE_PATTERNS](20250918232406/PIECE_PATTERNS.md)

---

**Total Reading Time**: ~6 hours for complete documentation
**Recommended**: Start with a [Learning Path](#learning-paths) suited to your needs