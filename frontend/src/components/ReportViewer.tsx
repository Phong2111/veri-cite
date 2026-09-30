import React from 'react';
import { AnalysisReport } from '../types';
import { IntegrityRing } from './analysis/IntegrityRing';
import { CitationTable } from './citations/CitationTable';

interface ReportViewerProps {
  report: AnalysisReport;
  onSelectCitation: (citation: any) => void;
}

export const ReportViewer: React.FC<ReportViewerProps> = ({ report, onSelectCitation }) => {
  return (
    <div className="space-y-6">
      <div className="flex items-center gap-6 p-6 bg-white rounded-xl border border-slate-200 shadow-sm">
        <IntegrityRing score={report.integrityScore} size={96} />
        <div>
          <h2 className="text-base font-bold text-slate-800">{report.filename}</h2>
          <p className="text-xs text-slate-500 mt-1">
            {report.totalCitations} citations analyzed • {report.verified} verified,{' '}
            {report.suspicious} suspicious, {report.hallucinated} hallucinated
          </p>
        </div>
      </div>
      <CitationTable citations={report.citations} onSelectCitation={onSelectCitation} />
    </div>
  );
};
