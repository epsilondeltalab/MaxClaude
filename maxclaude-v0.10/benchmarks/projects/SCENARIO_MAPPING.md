# Scenario to Project Mapping

Quick reference for which project to use for each benchmark scenario.

## simple-python
- **S1**: Add `fibonacci(n)` function with tests
- **S2**: Fix off-by-one bug in `paginate()`
- **S3**: Add structured logging to all functions
- **S4**: Refactor `process_data()` for readability
- **S13**: Write comprehensive tests for `paginate()` and `process_data()`

## rest-api
- **S5**: Implement JWT authentication endpoint
- **S7**: Add validation/error handling to `create_user()`
- **S8**: Add `status` field to API responses (model + endpoints)
- **S14**: Generate API documentation with examples

## microservices
- **S10**: Debug and fix race condition in order creation
- **S12**: Convert to async task queue architecture
- **S16**: Resolve merge conflicts (can be artificially created)

## Not Yet Implemented
These scenarios need additional projects or setup:
- **S6**: Refactor module structure (need monolithic module)
- **S9**: Multi-file feature (need e-commerce project)
- **S11**: Performance optimization (need slow queries)
- **S15**: Code review (need PR with issues)

## Notes
- Each project is self-contained with dependencies in `requirements.txt`
- All tests pass in baseline state
- Intentional bugs/gaps are documented in project READMEs
- Projects designed to be minimal but realistic
