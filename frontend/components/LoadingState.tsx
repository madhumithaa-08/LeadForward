interface LoadingStateProps {
  stage: string;
}

export default function LoadingState({ stage }: LoadingStateProps) {
  return (
    <div className="flex flex-col items-center justify-center py-16" role="status" aria-live="polite">
      <div className="relative w-14 h-14 mb-5">
        <div className="absolute inset-0 rounded-full border-4 border-violet-100" />
        <div className="absolute inset-0 rounded-full border-4 border-violet-600 border-t-transparent animate-spin" />
      </div>
      <p className="text-gray-600 font-medium">{stage}</p>
      <p className="text-gray-400 text-sm mt-1">This may take a few seconds…</p>
    </div>
  );
}
