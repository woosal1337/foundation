import { describe, expect, test } from "bun:test";

import { environment, readEnvironment } from "./environment";

describe("readEnvironment", () => {
  test("a missing environment means production", () => {
    expect(readEnvironment({})).toEqual({
      name: "production",
      shortcuts: false,
    });
  });

  test("development turns the shortcuts on", () => {
    expect(readEnvironment({ APP_ENV: "development" }).shortcuts).toBe(true);
  });

  test("development can turn the shortcuts off", () => {
    const values = { APP_ENV: "development", DEV_SHORTCUTS: "false" };
    expect(readEnvironment(values).shortcuts).toBe(false);
  });

  test.each(["true", "false"])(
    "production refuses DEV_SHORTCUTS=%s",
    (value) => {
      const values = { APP_ENV: "production", DEV_SHORTCUTS: value };
      expect(() => readEnvironment(values)).toThrow("DEV_SHORTCUTS");
    },
  );

  test.each(["", "0", "1", "yes", "True"])(
    "DEV_SHORTCUTS=%s is refused",
    (value) => {
      const values = { APP_ENV: "development", DEV_SHORTCUTS: value };
      expect(() => readEnvironment(values)).toThrow();
    },
  );

  test.each(["prod", "staging", "Development"])(
    "APP_ENV=%s is refused",
    (value) => {
      expect(() => readEnvironment({ APP_ENV: value })).toThrow();
    },
  );

  test("the current process has a valid environment", () => {
    expect(["development", "production"]).toContain(environment.name);
  });
});
