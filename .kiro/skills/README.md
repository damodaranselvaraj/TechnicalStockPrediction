# Skills Directory

This directory contains reusable AI skills that provide specialized expertise for the Bullish Stock Scanner project.

## Available Skills

### 1. **fastapi-expert.md**
Expert knowledge of FastAPI development, API design, middleware, error handling, and Python web frameworks.

**Use when:**
- Creating or modifying FastAPI endpoints
- Designing API request/response schemas
- Implementing error handling and validation
- Setting up middleware (CORS, logging)
- Troubleshooting FastAPI-specific issues

### 2. **react-typescript-expert.md**
Expert knowledge of React with TypeScript, AWS CloudScape components, hooks, state management, and frontend best practices.

**Use when:**
- Creating or modifying React components
- Working with TypeScript types and interfaces
- Implementing CloudScape UI components
- Handling form state and validation
- Making API calls from frontend

### 3. **financial-api-expert.md**
Expert knowledge of financial market data APIs, specifically Polygon.io / Massive REST API, technical indicators, and data caching strategies.

**Use when:**
- Integrating with Polygon.io / Massive REST API
- Calculating technical indicators (SMA, volume, etc.)
- Implementing rate limiting for API calls
- Designing caching strategies for market data
- Working with financial time series data

### 4. **python-testing-expert.md**
Expert knowledge of Python testing with pytest, mocking, test-driven development, and FastAPI testing.

**Use when:**
- Writing unit tests for Python components
- Creating integration tests for workflows
- Mocking external dependencies (APIs, file system)
- Testing FastAPI endpoints
- Improving test coverage

### 5. **technical-analysis-expert.md**
Expert knowledge of technical analysis for stock trading, including indicators, patterns, stage analysis, and trading strategies.

**Use when:**
- Calculating technical indicators (SMA, volume, RS)
- Interpreting bullish/bearish signals
- Classifying market stages (Weinstein)
- Designing scoring algorithms
- Implementing trading strategies

## How to Use Skills

Skills are activated automatically by Kiro when relevant to your task. You can also manually reference them using the `#` context selector in chat.

### Automatic Activation
Kiro analyzes your question and activates relevant skills automatically based on keywords and context.

### Manual Activation
Type `#` in the chat and select the skill you want to include:
```
#fastapi-expert - Include FastAPI expertise
#react-typescript-expert - Include React TypeScript expertise
```

## Skill Organization

Each skill file contains:
- **Core Expertise** - Fundamental concepts and best practices
- **Code Examples** - Practical implementation patterns
- **Project-Specific Guidelines** - Tailored advice for this project
- **Common Patterns** - Frequently used code snippets
- **When to Use** - Situations where the skill is most valuable

## Creating New Skills

To add a new skill:
1. Create a new `.md` file in this directory
2. Follow the structure of existing skills
3. Include practical code examples
4. Add project-specific guidelines
5. Document when the skill should be activated

## Workspace vs User Skills

- **Workspace Skills** (this directory): Project-specific, version-controlled
- **User Skills** (`~/.kiro/skills/`): Personal, cross-project skills

Workspace skills take precedence when names conflict.

## Best Practices

1. **Keep skills focused** - One domain of expertise per skill
2. **Include code examples** - Show, don't just tell
3. **Update regularly** - Keep skills current with project evolution
4. **Reference steering docs** - Link to tech.md, structure.md, product.md
5. **Test skills** - Ensure examples actually work in your codebase
