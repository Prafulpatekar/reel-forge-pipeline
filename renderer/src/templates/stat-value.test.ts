import {describe, expect, it} from 'vitest';
import {countUpText, parseStatValue} from './stat-value';

describe('parseStatValue', () => {
  it('splits prefix, number and suffix', () => {
    expect(parseStatValue('$4.5M')).toEqual({
      prefix: '$',
      number: 4.5,
      decimals: 1,
      grouped: false,
      suffix: 'M',
    });
  });

  it('understands thousands separators', () => {
    expect(parseStatValue('1,234,567.89')).toEqual({
      prefix: '',
      number: 1234567.89,
      decimals: 2,
      grouped: true,
      suffix: '',
    });
  });

  it('returns null for values that are not a number', () => {
    expect(parseStatValue('CRITICAL')).toBeNull();
    expect(parseStatValue('v8.3.29')).toBeNull();
    expect(parseStatValue('CVE-2026-1')).toBeNull();
  });
});

describe('countUpText', () => {
  it('ends on the original text at full progress', () => {
    for (const value of ['1,234,567.89', '$4.5M', '69%', '-12', '0.5s']) {
      const parsed = parseStatValue(value);
      expect(parsed).not.toBeNull();
      expect(countUpText(parsed!, 1)).toBe(value);
    }
  });

  it('starts at zero in the same format', () => {
    expect(countUpText(parseStatValue('1,234,567.89')!, 0)).toBe('0.00');
    expect(countUpText(parseStatValue('69%')!, 0)).toBe('0%');
  });

  it('keeps grouping part way through', () => {
    expect(countUpText(parseStatValue('10,000')!, 0.5)).toBe('5,000');
  });
});
