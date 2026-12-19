import {describe, expect, it} from 'vitest';
import {HOOK_FADE_FRAMES, HOOK_FRAMES_PER_WORD, wordRevealProgress} from './reveal';

const per = HOOK_FRAMES_PER_WORD;
const fade = HOOK_FADE_FRAMES;

describe('wordRevealProgress', () => {
  it('uses the approved timing: a word every 4 frames, each fading in over 8', () => {
    expect(per).toBe(4);
    expect(fade).toBe(8);
  });

  it('first word starts at frame 0', () => {
    expect(wordRevealProgress(0, 0, per, fade)).toBe(0);
    expect(wordRevealProgress(1, 0, per, fade)).toBeGreaterThan(0);
  });

  it('word 3 is hidden before frame 12', () => {
    for (let frame = 0; frame <= 12; frame++) {
      expect(wordRevealProgress(frame, 3, per, fade)).toBe(0);
    }
    expect(wordRevealProgress(13, 3, per, fade)).toBeGreaterThan(0);
  });

  it('every word is fully shown by (n-1)*4+8', () => {
    const words = 10;
    const done = (words - 1) * 4 + 8;
    for (let index = 0; index < words; index++) {
      expect(wordRevealProgress(done, index, per, fade)).toBe(1);
    }
    expect(done).toBe(44);
  });

  it('values stay within 0..1', () => {
    for (let frame = -10; frame <= 100; frame++) {
      for (let index = 0; index < 12; index++) {
        const value = wordRevealProgress(frame, index, per, fade);
        expect(value).toBeGreaterThanOrEqual(0);
        expect(value).toBeLessThanOrEqual(1);
      }
    }
  });
});
