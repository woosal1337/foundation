import { z } from "zod";

const PRODUCTION_SHORTCUT =
  "Remove DEV_SHORTCUTS: production allows no development shortcut.";

const schema = z
  .object({
    APP_ENV: z.enum(["development", "production"]).default("production"),
    DEV_SHORTCUTS: z.enum(["true", "false"]).optional(),
  })
  .refine(
    (values) =>
      values.APP_ENV === "development" || values.DEV_SHORTCUTS === undefined,
    { message: PRODUCTION_SHORTCUT },
  );

export function readEnvironment(values: Record<string, string | undefined>) {
  const parsed = schema.parse(values);
  return {
    name: parsed.APP_ENV,
    shortcuts:
      parsed.APP_ENV === "development" && parsed.DEV_SHORTCUTS !== "false",
  };
}

export const environment = readEnvironment({
  APP_ENV: process.env.EXPO_PUBLIC_APP_ENV,
  DEV_SHORTCUTS: process.env.EXPO_PUBLIC_DEV_SHORTCUTS,
});
