// Example of AC-named tests so spec-lint --tests can check coverage. Bodies omitted in the example.
import { describe, it } from "vitest";

describe("quota", () => {
  it.todo("F01-AC6 free user at 3/3 sees upgrade and provider is not called");
  it.todo("F01-AC7 two parallel attempts at 2/3: exactly one succeeds");
});

describe("recording", () => {
  it.todo("F01-AC1 stops at 60 s and submits once");
  it.todo("F01-AC2 mic denied shows help and retry");
});

describe("scoring", () => {
  it.todo("F01-AC3 p95 ≤ 4 s for 30 s clips");
  it.todo("F01-AC4 under 1 s of speech is not counted");
  it.todo("F01-AC5 provider timeout is not counted and offers retry");
});
