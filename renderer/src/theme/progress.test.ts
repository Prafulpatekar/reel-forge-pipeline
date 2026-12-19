import {describe, expect, it} from 'vitest';
import {progressFraction} from './progress';

describe('progressFraction', () => {
  it('starts at 0', () => {
    expect(progressFraction(0, 300)).toBe(0);
  });

  it('ends at exactly 1 on the last frame', () => {
    expect(progressFraction(299, 300)).toBe(1);
  });

  it('never exceeds 1', () => {
    expect(progressFraction(500, 300)).toBe(1);
  });

  it('single-frame video is 1', () => {
    expect(progressFraction(0, 1)).toBe(1);
  });
});
