// Fraction of the reel played, so the last frame shows a full bar and the first an empty one.
export const progressFraction = (frame: number, totalFrames: number): number => {
  if (frame <= 0 && totalFrames > 1) {
    return 0;
  }
  return Math.min(1, Math.max(0, (frame + 1) / totalFrames));
};
