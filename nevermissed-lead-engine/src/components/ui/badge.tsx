import * as React from "react";
import { cva, type VariantProps } from "class-variance-authority";
import { cn } from "@/lib/utils";

const badgeVariants = cva("inline-flex items-center gap-1 rounded-full border px-2 py-0.5 text-xs font-medium whitespace-nowrap", {
  variants: {
    variant: {
      default: "border-transparent bg-primary/10 text-link",
      secondary: "border-transparent bg-secondary text-secondary-foreground",
      outline: "text-foreground",
      hot: "border-transparent bg-alert-soft text-alert-ink",
      warm: "border-transparent bg-caution-soft text-caution-ink",
      cold: "border-transparent bg-cool-soft text-cool-ink",
      dead: "border-transparent bg-muted text-muted-foreground",
      success: "border-transparent bg-signal-soft text-signal-ink",
      warning: "border-transparent bg-caution-soft text-caution-ink",
    },
  },
  defaultVariants: { variant: "default" },
});

export function Badge({ className, variant, ...props }: React.HTMLAttributes<HTMLSpanElement> & VariantProps<typeof badgeVariants>) {
  return <span className={cn(badgeVariants({ variant }), className)} {...props} />;
}
