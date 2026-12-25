import * as React from "react";
import { AlertCircle, AlertTriangle, CheckCircle2, Info } from "lucide-react";
import { cn } from "@/lib/utils";

type AlertVariant = "info" | "success" | "warning" | "error";

const variantStyles: Record<AlertVariant, string> = {
  info: "border-l-status-info bg-blue-50/70 text-ink",
  success: "border-l-teal bg-teal/5 text-ink",
  warning: "border-l-status-warning bg-amber-50/80 text-ink",
  error: "border-l-status-error bg-red-50/80 text-ink",
};

const variantIcons: Record<AlertVariant, React.ReactNode> = {
  info: <Info className="h-4 w-4 shrink-0 text-status-info" aria-hidden="true" />,
  success: <CheckCircle2 className="h-4 w-4 shrink-0 text-teal" aria-hidden="true" />,
  warning: <AlertTriangle className="h-4 w-4 shrink-0 text-status-warning" aria-hidden="true" />,
  error: <AlertCircle className="h-4 w-4 shrink-0 text-status-error" aria-hidden="true" />,
};

export interface AlertProps extends React.HTMLAttributes<HTMLDivElement> {
  variant?: AlertVariant;
  title?: string;
}

export function Alert({
  variant = "info",
  title,
  className,
  children,
  ...props
}: AlertProps) {
  const role = variant === "error" || variant === "warning" ? "alert" : "status";
  return (
    <div
      role={role}
      className={cn(
        "flex items-start gap-3 rounded-md border border-border border-l-4 px-4 py-3 text-sm",
        variantStyles[variant],
        className
      )}
      {...props}
    >
      <span className="mt-0.5">{variantIcons[variant]}</span>
      <div className="min-w-0 flex-1">
        {title && <p className="font-semibold text-navy">{title}</p>}
        <div className="text-ink">{children}</div>
      </div>
    </div>
  );
}
