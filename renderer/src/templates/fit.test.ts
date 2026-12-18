import {describe, expect, it} from 'vitest';
import {MIN_FONT_SIZE, WIDE_GLYPH_EM, fitFontSize, monoFontSizeToFit} from './fit';

const rule = {largest: 120, smallest: 80, shortAt: 20, longAt: 60};

describe('fitFontSize', () => {
  it('uses the largest size for short text', () => {
    expect(fitFontSize('x'.repeat(5), rule)).toBe(120);
    expect(fitFontSize('x'.repeat(20), rule)).toBe(120);
  });

  it('uses the smallest size at the maximum length', () => {
    expect(fitFontSize('x'.repeat(60), rule)).toBe(80);
  });

  it('scales linearly in between, rounded to whole pixels', () => {
    expect(fitFontSize('x'.repeat(40), rule)).toBe(100);
    expect(fitFontSize('x'.repeat(30), rule)).toBe(110);
  });

  it('never goes below the global minimum', () => {
    expect(fitFontSize('x'.repeat(200), {...rule, smallest: 20})).toBe(MIN_FONT_SIZE);
    expect(MIN_FONT_SIZE).toBe(40);
  });
});

describe('fitFontSize with a width', () => {
  const hook = {largest: 128, smallest: 92, shortAt: 16, longAt: 60, width: 920};
  const widthOf = (word: string, size: number) => word.length * size * WIDE_GLYPH_EM;

  it.each(['Unauthenticated', 'Vulnerabilities', 'Cryptocurrency'])(
    'keeps %s on one line',
    (word) => {
      const size = fitFontSize(`${word} RCE hits PHP`, hook);
      expect(size).toBeLessThan(128);
      expect(widthOf(word, size)).toBeLessThanOrEqual(920);
    },
  );

  it('fits a 12-letter uppercase stat value on one line', () => {
    const size = fitFontSize('UNPATCHABLE!', {
      largest: 240,
      smallest: 124,
      shortAt: 4,
      longAt: 12,
      width: 920,
    });
    expect(widthOf('UNPATCHABLE!', size)).toBeLessThanOrEqual(920);
  });

  it('leaves text without long words alone', () => {
    expect(fitFontSize('Hi all', hook)).toBe(128);
  });

  it('still never goes below the global minimum', () => {
    expect(fitFontSize('x'.repeat(60), hook)).toBe(MIN_FONT_SIZE);
  });
});

describe('monoFontSizeToFit', () => {
  it('fits a 34-character line into the 822 px code row at the 40 px minimum', () => {
    expect(monoFontSizeToFit(34, 822, 44)).toBe(40);
    expect(34 * 0.6 * monoFontSizeToFit(34, 822, 44)).toBeLessThanOrEqual(822);
  });

  it('grows shorter lines up to the largest size, never past the row width', () => {
    expect(monoFontSizeToFit(32, 822, 44)).toBe(42);
    expect(monoFontSizeToFit(10, 822, 44)).toBe(44);
  });

  it('never goes below the global minimum', () => {
    expect(monoFontSizeToFit(80, 822, 44)).toBe(MIN_FONT_SIZE);
  });
});
