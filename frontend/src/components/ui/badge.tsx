import * as React from "react";
import { AlertTriangle, CheckCircle2, Clock, Info, XCircle } from "lucide-react";
import { cn } from "@/lib/utils";

export type BadgeVariant = "matched" | "gap" | "verification" | "info" | "neutral";

const badgeStyles: Record<BadgeVariant, string> = {
  matched: "bg-teal/10 text-teal-700 border-teal/30",
  gap: "bg-red-50 text-red-700 border-red-200",
  verification: "bg-amber-50 text-amber-800 border-amber-200",
  info: "bg-blue-50 text-blue-700 border-blue-200",
  neutral: "bg-canvas text-ink-muted border-border",
};

const badgeIcons: Record<BadgeVariant, React.ReactNode> = {
  matched: <CheckCircle2 className="h-3.5 w-3.5" aria-hidden="true" />,
  gap: <XCircle className="h-3.5 w-3.5" aria-hidden="true" />,
  verification: <AlertTriangle className="h-3.5 w-3.5" aria-hidden="true" />,
  info: <Info className="h-3.5 w-3.5" aria-hidden="true" />,
  neutral: <Clock className="h-3.5 w-3.5" aria-hidden="true" />,
};

export interface BadgeProps extends React.HTMLAttributes<HTMLSpanElement> {
  variant?: BadgeVariant;
  showIcon?: boolean;
}

export function Badge({
  variant = "neutral",
  showIcon = true,
  className,
  children,
  ...props
}: BadgeProps) {
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-xs font-semibold",
        badgeStyles[variant],
        className
      )}
      {...props}
    >
      {showIcon && badgeIcons[variant]}
      <span>{children}</span>
    </span>
  );
}
