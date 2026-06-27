# Technical Indicator Validator - Usage Guide

## Quick Start

The `technical-indicator-validator` agent validates the mathematical correctness of all technical analysis calculations in the Bullish Stock Scanner project.

## When to Use This Agent

- ✅ After implementing SMA calculation modules
- ✅ After creating scoring algorithm logic
- ✅ Before deploying to production
- ✅ When debugging calculation discrepancies
- ✅ During code reviews for calculation accuracy
- ✅ After modifying any technical indicator formulas
- ✅ When comparing results with other platforms (TradingView, etc.)

## How to Invoke

### Using Kiro Command
```
Invoke the technical-indicator-validator agent to check calculation accuracy
```

### Using Sub-Agent Tool (from another agent)
```python
invoke_sub_agent(
    agent_id="technical-indicator-validator",
    task="Validate all SMA calculations and scoring algorithms"
)
```

### Specific Validation Requests
```
# Validate specific calculations
"Run technical-indicator-validator to check SMA(20) and SMA(50) accuracy"

# Full validation suite
"Use technical-indicator-validator to perform comprehensive validation of all indicators"

# Edge case testing
"Invoke technical-indicator-validator to test edge cases: insufficient data, zero volumes, NaN handling"

# Comparison with references
"Run technical-indicator-validator and compare our calculations with pandas-ta library"
```

## What the Agent Validates

### 1. **SMA Calculations** (20-day, 50-day, 200-day)
- Mathematical accuracy
- Edge case handling (insufficient data)
- Precision (2 decimal places)
- Comparison with pandas/numpy implementations

### 2. **Volume Analysis**
- Average volume (20-day)
- Relative Volume (RVOL) formula
- Volume trend detection
- Volume dry-up calculations

### 3. **Scoring Algorithm**
- Composite score (0-100 scale)
- Volume subscore (max 40 points)
- Structure subscore (max 30 points)
- Pattern subscore (max 20 points)
- RS subscore (max 10 points)
- Signal classification (BUY ≥70, WATCH ≥50, AVOID <50)

### 4. **Golden Cross Detection**
- SMA20 > SMA50 detection
- SMA50 > SMA200 detection
- Slope analysis

### 5. **Stage Classification** (Weinstein)
- Stage 2 detection accuracy
- Stage 1, 3, 4 classification logic
- Slope calculations

### 6. **52-Week High/Low Analysis**
- Distance calculations
- Percentage accuracy
- Handling of insufficient data

### 7. **Relative Strength (RS)**
- RS line calculation (stock/SPY)
- RS percentile ranking
- Comparison across universe

### 8. **Entry/Stop/Target Calculations**
- Entry zone (pivot + 0.1% to 2%)
- Stop loss logic
- Target calculations (1.0x and 1.5x base height)
- Risk percentage validation (≤7%)

## Expected Output

The agent generates a structured validation report:

### ✅ Passing Validations
- Calculations that are mathematically correct
- Edge cases handled properly
- Comparisons with reference implementations match

### ⚠️ Warnings
- Minor precision issues
- Edge cases with potential improvements
- Non-critical deviations

### ❌ Failing Validations
- Incorrect formulas or calculations
- Edge cases causing errors
- Significant deviations from reference implementations

### 📊 Accuracy Metrics
- Percentage accuracy vs reference implementations
- Error rates and precision measurements
- Test coverage statistics

### 🔧 Recommendations
- Critical fixes (immediate action required)
- High priority improvements
- Medium priority enhancements
- Low priority optimizations

## Example Validation Scenarios

### Scenario 1: Pre-Production Check
**Request:** "Run full validation suite before production deployment"
**Agent Actions:**
1. Reads all calculation service files
2. Executes unit tests if available
3. Creates test datasets and validates calculations
4. Compares with pandas-ta library
5. Tests edge cases
6. Generates comprehensive report

### Scenario 2: Debug Calculation Discrepancy
**Request:** "Our SMA(50) differs from TradingView by 2% - validate the calculation"
**Agent Actions:**
1. Reads sma_calculator.py implementation
2. Tests with known dataset
3. Compares with multiple references (pandas, numpy, TradingView)
4. Identifies source of discrepancy
5. Provides corrected formula if needed

### Scenario 3: New Feature Validation
**Request:** "Validate the new RS ranking algorithm implementation"
**Agent Actions:**
1. Reads RS calculation code
2. Creates test universe of stocks
3. Validates percentile ranking logic
4. Tests edge cases (ties, single stock, etc.)
5. Reports accuracy and recommendations

### Scenario 4: Edge Case Testing
**Request:** "Test all indicators with insufficient data scenarios"
**Agent Actions:**
1. Creates test datasets with <20, <50, <200 bars
2. Tests each indicator's handling
3. Verifies graceful degradation (None/NaN returns)
4. Ensures no crashes or exceptions
5. Reports which indicators need improvement

## Integration with Development Workflow

### During Implementation
```bash
# After implementing SMA calculator
1. Implement backend/services/sma_calculator.py
2. Invoke technical-indicator-validator
3. Fix any failing validations
4. Re-run validation until all pass
5. Commit code with confidence
```

### Before Pull Requests
```bash
# Validation checklist
- [ ] All unit tests pass
- [ ] Technical indicator validator passes
- [ ] No critical issues in validation report
- [ ] Edge cases tested and handled
- [ ] Calculations match reference implementations
```

### Continuous Integration
```bash
# Add to CI pipeline
pytest tests/
invoke_agent technical-indicator-validator
# Fail build if critical validation issues found
```

## Test Data Provided by Agent

The agent includes built-in test datasets:

1. **Simple Increasing Trend**: [100, 102, 104, 106, ...]
2. **Simple Decreasing Trend**: [110, 108, 106, 104, ...]
3. **Flat/Sideways**: [100, 100.5, 99.5, 100, ...]
4. **Golden Cross Scenario**: Prices that trigger SMA crossover
5. **Real Market Data**: AAPL, MSFT, TSLA samples

## Success Criteria

A successful validation session results in:
- ✅ All critical calculations validated
- ✅ Mathematical accuracy confirmed (>99.9%)
- ✅ Edge cases handled gracefully
- ✅ Comparison with reference implementations match
- ✅ No blocking issues for production deployment
- 📋 Clear report with actionable recommendations

## Troubleshooting

### "Service files not found"
**Issue**: Backend services not yet implemented
**Solution**: Implement calculation modules first, then run validation

### "pytest not installed"
**Issue**: Testing dependencies missing
**Solution**: `pip install pytest pytest-asyncio pandas-ta`

### "Reference library comparison fails"
**Issue**: pandas-ta not installed
**Solution**: `pip install pandas-ta` for reference comparisons

### "Real market data unavailable"
**Issue**: API token not configured
**Solution**: Set POLYGON_TOKEN in .env for real data tests, or use synthetic data

## Related Agents

- **api-integration-tester**: Validates API integration and data fetching
- **project-health-checker**: Overall project structure and completeness
- **python-testing-expert** (skill): pytest best practices

## Tools Used by Agent

- **read**: Read calculation service files and test data
- **write**: Generate test datasets and validation reports
- **shell**: Execute pytest, run Python calculations, install dependencies

## Best Practices

1. **Run Early and Often**: Validate as you implement, not just at the end
2. **Fix Critical Issues First**: Address ❌ failing validations before ⚠️ warnings
3. **Use Test Data**: Start with simple datasets before real market data
4. **Compare References**: Always validate against established libraries
5. **Document Assumptions**: Note any calculation assumptions in code
6. **Test Edge Cases**: Don't just test happy paths
7. **Version Control**: Commit after validation passes
8. **Regression Testing**: Re-run validation after any calculation changes

## Future Enhancements

Potential additions to validation capabilities:
- [ ] Automated backtest validation
- [ ] Performance benchmarking (speed tests)
- [ ] Memory usage profiling
- [ ] Concurrent calculation validation
- [ ] Custom reference data upload
- [ ] Visual comparison charts
- [ ] Historical accuracy tracking
- [ ] Integration with CI/CD pipelines

## Support

For questions or issues with the validator agent:
1. Review this usage guide
2. Check validation report recommendations
3. Review technical analysis documentation in .kiro/skills/technical-analysis-expert.md
4. Consult design.md for calculation specifications

---

**Last Updated**: Created with technical-indicator-validator agent
**Agent Version**: 1.0
**Project**: Bullish Stock Scanner MVP
