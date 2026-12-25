import * as React from "react";
import { cn } from "@/lib/utils";

export interface LabelProps extends React.LabelHTMLAttributes<HTMLLabelElement> {
  requiredMark?: boolean;
}

export function Label({ className, requiredMark, children, ...props }: LabelProps) {
  return (
    <label
      className={cn("block text-[13px] font-medium leading-5 text-ink", className)}
      {...props}
    >
      {children}
      {requiredMark && (
        <span className="ml-1 text-status-error" aria-hidden="true">
          *
        </span>
      )}
    </label>
  );
}
