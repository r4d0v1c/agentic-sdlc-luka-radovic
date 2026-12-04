const PALETTE = ["#ffb547", "#4fd1c5", "#a78bfa", "#f87171", "#60a5fa", "#34d399"];

export function roverColor(index: number): string {
  return PALETTE[index % PALETTE.length];
}
