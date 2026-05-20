# Model Profile Schema Contract

**Feature**: AI Impact Estimator for Software Development  
**Contract Version**: 1.0.0  
**Date**: 2026-05-20

This document defines the JSON schema for AI model resource profiles used by the Impact Estimator.

---

## Purpose

Model profiles enable accurate impact calculations by maintaining known resource characteristics for AI models. This contract ensures:
1. Consistent data structure across all model profiles
2. Version compatibility and migration paths
3. Clear confidence levels for estimates
4. Extensibility for future model capabilities

---

## JSON Schema

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "title": "AI Model Resource Profile",
  "type": "object",
  "required": ["model_id", "vendor", "model_family", "version", "pricing", "energy_profile", "metadata"],
  "properties": {
    "model_id": {
      "type": "string",
      "description": "Canonical model identifier (e.g., 'gpt-4-turbo', 'claude-3.5-sonnet')",
      "pattern": "^[a-z0-9.-]+$"
    },
    "vendor": {
      "type": "string",
      "description": "Provider name",
      "enum": ["openai", "anthropic", "google", "meta", "microsoft", "local", "other"]
    },
    "model_family": {
      "type": "string",
      "description": "Model family/series (e.g., 'gpt-4', 'claude-3', 'llama-2')"
    },
    "version": {
      "type": "string",
      "description": "Specific version identifier (e.g., '2024-04-01', 'v1.5')"
    },
    "pricing": {
      "type": "object",
      "required": ["input_cost_per_1m_tokens", "output_cost_per_1m_tokens", "currency", "effective_date"],
      "properties": {
        "input_cost_per_1m_tokens": {
          "type": "number",
          "minimum": 0,
          "description": "Cost per 1 million input tokens"
        },
        "output_cost_per_1m_tokens": {
          "type": "number",
          "minimum": 0,
          "description": "Cost per 1 million output tokens"
        },
        "currency": {
          "type": "string",
          "default": "USD",
          "enum": ["USD", "EUR", "GBP"]
        },
        "effective_date": {
          "type": "string",
          "format": "date",
          "description": "When this pricing became effective (ISO 8601 date)"
        }
      }
    },
    "energy_profile": {
      "type": "object",
      "required": ["kwh_per_1k_tokens_estimate", "confidence"],
      "properties": {
        "kwh_per_1k_tokens_low": {
          "type": "number",
          "minimum": 0,
          "description": "Lower bound energy estimate per 1000 tokens"
        },
        "kwh_per_1k_tokens_estimate": {
          "type": "number",
          "minimum": 0,
          "description": "Best estimate energy per 1000 tokens"
        },
        "kwh_per_1k_tokens_high": {
          "type": "number",
          "minimum": 0,
          "description": "Upper bound energy estimate per 1000 tokens"
        },
        "confidence": {
          "type": "string",
          "enum": ["high", "medium", "low"],
          "description": "Confidence in energy estimates"
        },
        "data_source": {
          "type": "string",
          "description": "Source of energy data (e.g., 'Published paper', 'Industry report', 'Estimated')"
        }
      }
    },
    "datacenter_metrics": {
      "type": "object",
      "properties": {
        "pue": {
          "type": "number",
          "minimum": 1.0,
          "default": 1.2,
          "description": "Power Usage Effectiveness (total facility power / IT power)"
        },
        "water_per_kwh": {
          "type": "number",
          "minimum": 0,
          "default": 2.0,
          "description": "Water consumption in liters per kWh"
        },
        "cooling_method": {
          "type": "string",
          "enum": ["evaporative", "air-cooled", "liquid-cooled", "hybrid", "unknown"],
          "description": "Primary datacenter cooling method"
        },
        "location": {
          "type": "string",
          "description": "Datacenter region/location if known"
        }
      }
    },
    "metadata": {
      "type": "object",
      "required": ["last_updated"],
      "properties": {
        "max_context_tokens": {
          "type": "integer",
          "minimum": 1,
          "description": "Maximum context window size in tokens"
        },
        "capabilities": {
          "type": "array",
          "items": {
            "type": "string",
            "enum": ["text", "code", "vision", "function-calling", "streaming", "embeddings"]
          },
          "description": "Supported capabilities"
        },
        "last_updated": {
          "type": "string",
          "format": "date",
          "description": "When this profile was last updated (ISO 8601 date)"
        },
        "data_sources": {
          "type": "array",
          "items": {
            "type": "string"
          },
          "description": "References for data in this profile"
        },
        "notes": {
          "type": "string",
          "description": "Additional context or caveats"
        }
      }
    }
  }
}
```

---

## Example Model Profiles

### Example 1: GPT-4 Turbo (High Confidence)

```json
{
  "model_id": "gpt-4-turbo",
  "vendor": "openai",
  "model_family": "gpt-4",
  "version": "2024-04-01",
  "pricing": {
    "input_cost_per_1m_tokens": 10.00,
    "output_cost_per_1m_tokens": 30.00,
    "currency": "USD",
    "effective_date": "2024-04-01"
  },
  "energy_profile": {
    "kwh_per_1k_tokens_low": 0.001,
    "kwh_per_1k_tokens_estimate": 0.0015,
    "kwh_per_1k_tokens_high": 0.002,
    "confidence": "medium",
    "data_source": "Extrapolated from Patterson et al. 2021 estimates"
  },
  "datacenter_metrics": {
    "pue": 1.2,
    "water_per_kwh": 2.0,
    "cooling_method": "hybrid",
    "location": "US-West"
  },
  "metadata": {
    "max_context_tokens": 128000,
    "capabilities": ["text", "code", "vision", "function-calling", "streaming"],
    "last_updated": "2026-05-20",
    "data_sources": [
      "OpenAI pricing page: https://openai.com/pricing",
      "Patterson et al. (2021): Carbon Emissions and Large Neural Network Training"
    ],
    "notes": "Energy estimates based on inference only, not including training costs"
  }
}
```

### Example 2: Claude 3 Haiku (Lower Cost Model)

```json
{
  "model_id": "claude-3-haiku",
  "vendor": "anthropic",
  "model_family": "claude-3",
  "version": "20240307",
  "pricing": {
    "input_cost_per_1m_tokens": 0.25,
    "output_cost_per_1m_tokens": 1.25,
    "currency": "USD",
    "effective_date": "2024-03-07"
  },
  "energy_profile": {
    "kwh_per_1k_tokens_low": 0.0001,
    "kwh_per_1k_tokens_estimate": 0.0002,
    "kwh_per_1k_tokens_high": 0.0004,
    "confidence": "low",
    "data_source": "Estimated based on model size and efficiency class"
  },
  "datacenter_metrics": {
    "pue": 1.15,
    "water_per_kwh": 1.5,
    "cooling_method": "unknown"
  },
  "metadata": {
    "max_context_tokens": 200000,
    "capabilities": ["text", "code", "vision"],
    "last_updated": "2026-05-20",
    "data_sources": [
      "Anthropic pricing: https://anthropic.com/pricing"
    ],
    "notes": "Haiku is optimized for speed and cost; energy estimates are conservative"
  }
}
```

### Example 3: Local Model (Llama 2 70B)

```json
{
  "model_id": "llama-2-70b",
  "vendor": "meta",
  "model_family": "llama-2",
  "version": "70b",
  "pricing": {
    "input_cost_per_1m_tokens": 0.0,
    "output_cost_per_1m_tokens": 0.0,
    "currency": "USD",
    "effective_date": "2023-07-18"
  },
  "energy_profile": {
    "kwh_per_1k_tokens_low": 0.0003,
    "kwh_per_1k_tokens_estimate": 0.0005,
    "kwh_per_1k_tokens_high": 0.0008,
    "confidence": "high",
    "data_source": "Measured on A100 GPU with actual workloads"
  },
  "datacenter_metrics": {
    "pue": 1.0,
    "water_per_kwh": 0.0,
    "cooling_method": "air-cooled",
    "location": "local"
  },
  "metadata": {
    "max_context_tokens": 4096,
    "capabilities": ["text", "code"],
    "last_updated": "2026-05-20",
    "data_sources": [
      "Local measurements on NVIDIA A100 (80GB)",
      "Meta Llama 2 paper: https://arxiv.org/abs/2307.09288"
    ],
    "notes": "Energy measured for local inference; actual costs depend on GPU provider. No API costs for open source model."
  }
}
```

---

## Validation Rules

### Required Constraints

1. **model_id**: Must be unique, lowercase, kebab-case
2. **pricing**: All costs must be non-negative
3. **energy_profile**:
   - `kwh_per_1k_tokens_low` ≤ `kwh_per_1k_tokens_estimate` ≤ `kwh_per_1k_tokens_high`
   - If bounds not known, set all three to same value
4. **datacenter_metrics.pue**: Must be ≥ 1.0 (physically impossible to be lower)
5. **metadata.last_updated**: Must not be in the future

### Recommended Practices

1. **Confidence levels**:
   - **high**: Based on published measurements or official data
   - **medium**: Based on industry estimates or extrapolations
   - **low**: Based on rough approximations or model class averages

2. **Data sources**: Always cite sources for pricing and energy data

3. **Updates**: Review and update profiles quarterly or when pricing changes

4. **Notes**: Document assumptions, limitations, and caveats

---

## Profile Storage Format

### Bundle Location
Model profiles are bundled with the extension at:
```
src/data/model-profiles.json
```

### File Format
```json
{
  "version": "1.0.0",
  "last_updated": "2026-05-20",
  "profiles": [
    { /* model profile 1 */ },
    { /* model profile 2 */ },
    ...
  ]
}
```

### Update Mechanism
1. Profiles bundled with extension releases
2. Check for updates on extension activation (max once per day)
3. Download updated profiles from GitHub releases
4. User can manually trigger refresh via command
5. Fallback to bundled profiles if download fails

---

## Extensibility

### Adding New Models

Users can add custom model profiles via configuration:
```json
// .ai-impact/config.json
{
  "custom_model_profiles": [
    {
      // Custom model profile following same schema
      "model_id": "my-custom-model",
      "vendor": "other",
      ...
    }
  ]
}
```

### Fallback for Unknown Models

If a model is encountered that has no profile:
1. Check custom profiles in config
2. Attempt to match by vendor (use vendor average)
3. Use conservative defaults:
   - Pricing: $10/$30 per 1M tokens (GPT-4 tier)
   - Energy: 0.0015 kWh per 1K tokens (GPT-4 tier)
   - PUE: 1.2, Water: 2.0 L/kWh
   - Confidence: LOW
4. Log warning and invite user to contribute profile

---

## Migration & Versioning

### Schema Version
```json
{
  "schema_version": "1.0.0",
  "profiles": [...]
}
```

### Backward Compatibility
- v1.x.x profiles work with all v1.x.x code
- Breaking schema changes increment MAJOR version
- New optional fields increment MINOR version
- Bug fixes/data updates increment PATCH version

### Migration Strategy
When schema changes:
1. Include migration guide in release notes
2. Provide automatic migration script
3. Support N-1 schema version for 6 months
4. Warn users if using deprecated schema

---

## Testing Requirements

Profile data MUST pass:
1. JSON schema validation
2. Constraint validation (PUE ≥ 1.0, energy bounds correct, etc.)
3. Completeness check (required fields present)
4. Pricing reasonableness check (not negative, within expected ranges)
5. Energy estimate sanity check (compared to known model classes)

---

**Contract Version**: 1.0.0  
**Status**: Approved for implementation  
**Last Updated**: 2026-05-20
