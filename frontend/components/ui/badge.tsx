import { cn } from "@/lib/utils";

type BadgeProps = React.HTMLAttributes<HTMLSpanElement> & {
  tone?: "default" | "good" | "warn" | "neutral";
};

export function Badge({ className, tone = "default", ...props }: BadgeProps) {
  const tones = {
    default: "bg-primary/12 text-primary border-primary/25",
    good: "bg-emerald-500/12 text-emerald-700 dark:text-emerald-300 border-emerald-500/25",
    warn: "bg-amber-500/14 text-amber-800 dark:text-amber-300 border-amber-500/30",
    neutral: "bg-muted text-muted-foreground border-border"
  };
  return (
    <span
      className={cn(
        "inline-flex min-h-6 items-center rounded-md border px-2 py-1 text-xs font-medium",
        tones[tone],
        className
      )}
      {...props}
    />
  );
}
