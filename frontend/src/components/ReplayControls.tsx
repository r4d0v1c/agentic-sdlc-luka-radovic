interface ReplayControlsProps {
  cursor: number;
  total: number;
  onPrevious: () => void;
  onNext: () => void;
}

export function ReplayControls({ cursor, total, onPrevious, onNext }: ReplayControlsProps) {
  return (
    <div role="group" aria-label="Replay controls" className="replay">
      <button type="button" onClick={onPrevious} disabled={cursor === 0}>
        Previous Step
      </button>
      <span>
        Step {cursor} / {total}
      </span>
      <button type="button" onClick={onNext} disabled={cursor === total}>
        Next Step
      </button>
    </div>
  );
}
