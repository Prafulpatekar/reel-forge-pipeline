// The hook's words enter one after another so the first line reads in the opening second; a
// 10-word hook is fully shown by about frame 44 (1.5 s at 30 fps).
export const HOOK_FRAMES_PER_WORD = 4;
export const HOOK_FADE_FRAMES = 8;

// Progress in [0, 1] of word `wordIndex`, which starts at `wordIndex * framesPerWord` and takes
// `fadeFrames` to appear. Eased (cubic out) so each word settles instead of stopping hard.
export const wordRevealProgress = (
  frame: number,
  wordIndex: number,
  framesPerWord: number,
  fadeFrames: number,
): number => {
  const linear = Math.min(1, Math.max(0, (frame - wordIndex * framesPerWord) / fadeFrames));
  return 1 - (1 - linear) ** 3;
};
