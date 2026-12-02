interface ReplayControlsProps {
  cursor: number;
  total: number;
  onPrevious: () => void;
  onNext: () => void;
}

export function ReplayControls({ cursor, total, onPrevious, onNext }: ReplayControlsProps) {
  return (
    <div role="group" aria-label="Replay controls">
      <button type="button" onClick={onPrevious}>
        Previous Step
      </button>
      <span>
        Step {cursor} / {total}
      </span>
      <button type="button" onClick={onNext}>
        Next Step
      </button>
    </div>
  );
}
