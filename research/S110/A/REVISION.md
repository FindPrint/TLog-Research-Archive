# S110-A — R0 / R1 declaration hardening

R0 passed all pre-specified 1,372,873 assertions and exact replay. A subsequent direct-API review found that an arbitrary non-JSON Python object supplied as the schema could trigger an overloaded equality operation, or a string-subclass key could pass nominal keys. JSON CLI inputs do not have this representation problem.

R1 validates that schema and dictionary keys are built-in strings before comparisons at the envelope, node and query levels. Six additional refusal fixtures were frozen before the R1 replay. The same numerical expressions, oracle, DEV/HELD seeds, groups and decision criteria are retained without change. The original R0 core/tests/protocol/results/gel remain under R0/; no previous failed or successful outcome is erased.
