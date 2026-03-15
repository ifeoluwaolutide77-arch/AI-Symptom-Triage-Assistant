import React from "react";
import { Settings, Database, Shield, Pill } from "lucide-react";
import { Card } from "@/components/ui/Card";

export function AdminScaffoldPage() {
  return (
    <div className="max-w-3xl mx-auto px-4 py-8">
      <div className="flex items-center gap-3 mb-6">
        <Settings className="h-6 w-6 text-clinical-600" />
        <h2 className="text-xl font-bold text-gray-900">
          Administration Panel
        </h2>
      </div>
      <p className="text-sm text-gray-500 mb-6">
        This is a scaffold for future rule and content management. In production,
        this panel would allow authorised clinical staff to review and update
        triage rules, symptom domains, and OTC recommendations.
      </p>
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <Card>
          <div className="text-center">
            <Shield className="h-8 w-8 text-danger-500 mx-auto mb-2" />
            <h4 className="font-semibold text-sm">Red Flag Rules</h4>
            <p className="text-xs text-gray-500 mt-1">
              Manage escalation rules and severity thresholds
            </p>
          </div>
        </Card>
        <Card>
          <div className="text-center">
            <Database className="h-8 w-8 text-clinical-500 mx-auto mb-2" />
            <h4 className="font-semibold text-sm">Symptom Domains</h4>
            <p className="text-xs text-gray-500 mt-1">
              Edit follow-up question trees and condition criteria
            </p>
          </div>
        </Card>
        <Card>
          <div className="text-center">
            <Pill className="h-8 w-8 text-safe-500 mx-auto mb-2" />
            <h4 className="font-semibold text-sm">OTC Recommendations</h4>
            <p className="text-xs text-gray-500 mt-1">
              Update gating rules and product suggestions
            </p>
          </div>
        </Card>
      </div>
    </div>
  );
}
