# AI Impact Estimator for Software Development

**Automatically track and report the real-world impact of using AI assistance during software development**

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

## Overview

This tool passively tracks AI interactions during software development and calculates multi-dimensional impact metrics:

- 💰 **Financial Cost** - Token-based pricing per model
- ⚡ **Energy Consumption** - kWh for client and datacenter computation
- 🌍 **Carbon Emissions** - kg CO2e based on regional grid intensity
- 💧 **Water Usage** - Liters for datacenter cooling

### Key Features

✅ **Passive Tracking** - Zero workflow changes, no manual logging required  
✅ **Real-Time Display** - Live impact metrics in your IDE status bar  
✅ **Session Reports** - Comprehensive markdown reports with contextual comparisons  
✅ **Phase-Aware** - Automatic detection of development phases (spec, test, implement, debug, refactor)  
✅ **Multi-Provider** - Supports GitHub Copilot, OpenAI, Anthropic, and local models  
✅ **Privacy-First** - Local-only processing, no cloud dependencies  
✅ **Lightweight** - <10ms capture overhead, <50MB memory footprint  

## Quick Start

### Installation

**Coming Soon**: VS Code Extension Marketplace

For now, install from source:

```bash
# Clone repository
git clone https://github.com/your-org/ai-impact-estimator.git
cd ai-impact-estimator

# Install Python package
pip install -e ".[dev]"

# Install VS Code extension (development mode)
cd src/extensions/vscode
npm install
npm run compile
# Press F5 in VS Code to launch Extension Development Host
```

### First Run

1. **Install the extension** - Tool starts tracking automatically
2. **Use AI as normal** - Make completions, chat interactions, inline suggestions
3. **View real-time impact** - Check status bar for live metrics
4. **Get session report** - Close IDE or run command `AI Impact: Generate Report`

### Configuration

Default configuration works out-of-the-box. To customize:

**Command Palette** → `AI Impact: Configure Settings`

```json
{
  "carbonIntensity": {
    "region": "US-CA",  // Your grid region
    "gCO2ePerKWh": 250  // Override if known
  },
  "thresholds": {
    "costWarning": 10.0,      // USD
    "energyWarning": 5.0,     // kWh
    "carbonWarning": 2.5      // kg CO2e
  },
  "reportFormat": "detailed",  // "summary" | "detailed"
  "autoReportOnExit": true
}
```

## Documentation

- **[Quickstart Guide](specs/001-ai-impact-estimator/quickstart.md)** - Detailed getting started
- **[Feature Specification](specs/001-ai-impact-estimator/spec.md)** - Complete feature requirements
- **[Implementation Plan](specs/001-ai-impact-estimator/plan.md)** - Technical architecture
- **[Data Model](specs/001-ai-impact-estimator/data-model.md)** - Core entities and relationships
- **[API Contracts](specs/001-ai-impact-estimator/contracts/)** - Extension and profile schemas

## Development

### Prerequisites

- Python 3.11+
- Node.js 18+ (for VS Code extension)
- VS Code 1.85+ (for extension development)

### Setup

```bash
# Install Python dependencies
pip install -e ".[dev]"

# Install pre-commit hooks
pre-commit install

# Run tests
pytest

# Run type checking
mypy src

# Run linting
ruff check src
black --check src
```

### Project Structure

```
src/
├── core/                # Core library (platform-agnostic)
│   ├── tracking/        # AI interaction tracking
│   ├── calculation/     # Impact calculation engine
│   ├── models/          # Data models
│   ├── phase/           # Development phase detection
│   └── reporting/       # Report generation
├── extensions/          # IDE-specific adapters
│   ├── vscode/          # VS Code extension
│   └── jetbrains/       # JetBrains plugin (coming soon)
├── cli/                 # CLI for historical estimation
└── data/                # Bundled model profiles

tests/
├── unit/                # Unit tests
├── integration/         # Integration tests
├── contract/            # Contract tests
└── performance/         # Performance tests
```

### Running Tests

```bash
# All tests
pytest

# Unit tests only
pytest tests/unit

# With coverage
pytest --cov=src --cov-report=html

# Performance tests
pytest tests/performance -v
```

## Architecture

### Core Design Principles

1. **Local-First** - No cloud dependencies for core functionality
2. **Minimal Overhead** - <1% CPU, <50MB RAM, <10ms capture latency
3. **Privacy-Preserving** - All processing happens locally
4. **Extensible** - Support multiple AI providers and IDEs
5. **Constitution-Compliant** - Follows project governance principles

### Data Flow

```
IDE AI Event → Capture Queue → Core Library → Impact Calculator
                                     ↓
                              Storage Layer (JSON)
                                     ↓
                              Real-time Display
                                     ↓
                              Report Generator
```

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for development setup and contribution guidelines.

### Constitution

This project follows strict governance principles defined in [.specify/memory/constitution.md](.specify/memory/constitution.md):

- **Code Quality**: Cyclomatic complexity <10, comprehensive docstrings, type hints mandatory
- **Testing Excellence**: TDD required, 80% coverage minimum, tests must pass before merge
- **UX Consistency**: WCAG 2.1 AA compliance, clear error messages, zero-friction workflow

## Roadmap

### v0.1.0 - MVP (Current)
- [x] Passive AI interaction tracking
- [ ] Real-time impact calculation
- [ ] Session end reports
- [ ] VS Code extension

### v0.2.0 - Enhanced Features
- [ ] Phase-aware attribution
- [ ] Historical estimation for existing repos
- [ ] JetBrains plugin support

### v1.0.0 - Production Ready
- [ ] Team aggregation and analytics
- [ ] Custom model profile contributions
- [ ] CI/CD integration for project-level tracking

## License

MIT License - see [LICENSE](LICENSE) file for details.

## Acknowledgments

Built with ❤️ using the [Spec Kit](https://github.com/your-org/spec-kit) workflow for specification-driven development.

---

**Questions?** See [quickstart.md](specs/001-ai-impact-estimator/quickstart.md) or open an issue.
