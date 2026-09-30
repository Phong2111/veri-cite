import React from 'react';
import { FileText } from 'lucide-react';

interface PDFHighlightViewerProps {
  claimSentence?: string;
  marker?: string;
  pageNumber?: number;
}

export const PDFHighlightViewer: React.FC<PDFHighlightViewerProps> = ({
  claimSentence,
  marker,
  pageNumber = 1,
}) => {
  if (!claimSentence) return null;

  return (
    <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-2xs space-y-2">
      <div className="flex items-center justify-between text-xs text-slate-500">
        <span className="flex items-center gap-1 font-semibold text-slate-700">
          <FileText className="w-3.5 h-3.5 text-blue-600" />
          PDF Context Preview
        </span>
        <span className="font-mono text-2xs">Page {pageNumber}</span>
      </div>

      <div className="bg-slate-50 p-3 rounded-lg border border-slate-100 text-xs leading-relaxed text-slate-700">
        <p>
          ...
          <mark className="bg-amber-100 text-amber-900 px-1 py-0.5 rounded font-medium">
            {claimSentence}
          </mark>
          {marker && <span className="text-blue-600 font-bold ml-1">{marker}</span>}
          ...
        </p>
      </div>
    </div>
  );
};
