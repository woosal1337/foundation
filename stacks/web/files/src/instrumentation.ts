import { environment } from "@/lib/environment";

export function register() {
  if (environment.shortcuts) {
    console.warn(
      "Development shortcuts are on. The checks of production are skipped.",
    );
  }
}
