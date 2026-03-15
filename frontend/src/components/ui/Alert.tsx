import React from "react";
import {
  AlertTriangle,
  AlertCircle,
  Info,
  CheckCircle,
  XCircle,
} from "lucide-react";

type AlertVariant = "emergency" | "warning" | "info" | "success" | "error";

interface AlertProps {
  variant: AlertVariant;
  title?: string;
  children: React.ReactNode;
  className?: string;
  onDismiss?: () => void;
}

const config: Record<
  AlertVariant,
  { bg: string; border: string; icon: React.ReactNode; titleColor: string }
> = {
  emergency: {
    bg: "bg-danger-50",
    border: "border-danger-500",
    icon: <AlertCircle className="h-6 w-6 text-danger-700" />,
    titleColor: "text-danger-800",
  },
  warning: {
    bg: "bg-caution-50",
    border: "border-caution-500",
    icon: <AlertTriangle className="h-6 w-6 text-caution-700" />,
    titleColor: "text-caution-700",
  },
  info: {
    bg: "bg-clinical-50",
    border: "border-clinical-400",
    icon: <Info className="h-6 w-6 text-clinical-600" />,
    titleColor: "text-clinical-800",
  },
  success: {
    bg: "bg-safe-50",
    border: "border-safe-500",
    icon: <CheckCircle className="h-6 w-6 text-safe-700" />,
    titleColor: "text-safe-700",
  },
  error: {
    bg: "bg-danger-50",
    border: "border-danger-500",
    icon: <XCircle className="h-6 w-6 text-danger-700" />,
    titleColor: "text-danger-800",
  },
};

export function Alert({
  variant,
  title,
  children,
  className = "",
  onDismiss,
}: AlertProps) {
  const c = config[variant];
  return (
    <div
      className={`${c.bg} border-l-4 ${c.border} p-4 rounded-r-lg ${className}`}
      role="alert"
    >
      <div className="flex items-start gap-3">
        <div className="flex-shrink-0 mt-0.5">{c.icon}</div>
        <div className="flex-1">
          {title && (
            <h4 className={`font-semibold mb-1 ${c.titleColor}`}>{title}</h4>
          )}
          <div className="text-sm text-gray-700">{children}</div>
        </div>
        {onDismiss && (
          <button
            onClick={onDismiss}
            className="text-gray-400 hover:text-gray-600"
            aria-label="Dismiss"
          >
            <XCircle className="h-5 w-5" />
          </button>
        )}
      </div>
    </div>
  );
}
