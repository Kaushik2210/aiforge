import { defineConfig } from "vitest/config";

// Each integration test runs a Python challenge in real Pyodide. A few mutants are slow on purpose
// (for example a linear scan the tests must catch), and on a busy machine they passed vitest's
// default 5 s limit. Give each test more room; the suite still fails on a real hang.
export default defineConfig({ test: { testTimeout: 30_000 } });
