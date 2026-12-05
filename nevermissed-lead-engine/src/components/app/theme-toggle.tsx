"use client";
/**
 * Light / Dark / Auto switch. The choice is kept per device in localStorage;
 * the inline script in app/layout.tsx applies it before first paint and keeps
 * "Auto" in step with the device setting.
 */
import { useEffect, useState } from "react";
import { Monitor, Moon, Sun } from "lucide-react";
import { cn } from "@/lib/utils";

export type ThemePref = "light" | "dark" | "system";
export const THEME_KEY = "nm-theme";

export function applyTheme(pref: ThemePref) {
  const dark = pref === "dark" || (pref === "system" && window.matchMedia("(prefers-color-scheme: dark)").matches);
  const root = document.documentElement;
  root.dataset.theme = dark ? "dark" : "light";
  root.dataset.themePref = pref;
}

const OPTIONS: { value: ThemePref; label: string; Icon: typeof Sun }[] = [
  { value: "light", label: "Light", Icon: Sun },
  { value: "dark", label: "Dark", Icon: Moon },
  { value: "system", label: "Auto", Icon: Monitor },
];

export function ThemeToggle({ className, showLabels = false }: { className?: string; showLabels?: boolean }) {
  const [pref, setPref] = useState<ThemePref>("system");

  useEffect(() => {
    const current = document.documentElement.dataset.themePref as ThemePref | undefined;
    if (current) setPref(current);
  }, []);

  const choose = (p: ThemePref) => {
    setPref(p);
    try {
      localStorage.setItem(THEME_KEY, p);
    } catch {
      /* private mode: the choice still applies until the page is closed */
    }
    applyTheme(p);
  };

  return (
    <div role="radiogroup" aria-label="Theme" className={cn("inline-flex items-center gap-0.5 rounded-md border bg-card p-0.5", className)}>
      {OPTIONS.map(({ value, label, Icon }) => {
        const on = pref === value;
        return (
          <button
            key={value}
            type="button"
            role="radio"
            aria-checked={on}
            aria-label={`${label} theme`}
            title={value === "system" ? "Auto: follow this device's setting" : `${label} theme`}
            onClick={() => choose(value)}
            className={cn(
              "flex h-7 items-center justify-center gap-1.5 rounded px-2 text-xs font-medium transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
              on ? "bg-muted text-foreground" : "text-muted-foreground hover:text-foreground",
              showLabels ? "flex-1" : "w-8",
            )}
          >
            <Icon className="h-3.5 w-3.5" aria-hidden />
            {showLabels ? label : null}
          </button>
        );
      })}
    </div>
  );
}
