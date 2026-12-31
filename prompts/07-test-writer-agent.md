# 07. Test writer agent

**Teaches:** getting independent evidence.

An agent that writes both code and tests can repeat the same misunderstanding in both.
This agent writes tests from the rules **before** reading the implementation.

**Prompt file:** [07-test-writer-agent.pmt](07-test-writer-agent.pmt)

Phase 3 is a small manual form of **mutation testing**. Coverage shows which lines ran.
Mutation testing shows whether the tests would notice a mistake. Run
this phase in a disposable copy or branch.
