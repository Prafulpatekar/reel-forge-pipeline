export type StatValue = {
  prefix: string;
  number: number;
  decimals: number;
  grouped: boolean;
  suffix: string;
};

// A prefix without digits, one number (optionally with thousands separators and decimals) and a
// suffix without digits, e.g. "$4.5M", "69%", "1,234". "v8.3.29" or "CVE-2026-1" are not counts.
const STAT_PATTERN = /^([^\d-]*)(-?(?:\d{1,3}(?:,\d{3})+|\d+))(?:\.(\d+))?(\D*)$/;

export const parseStatValue = (value: string): StatValue | null => {
  const match = STAT_PATTERN.exec(value);
  if (!match) {
    return null;
  }
  const [, prefix = '', whole = '', fraction = '', suffix = ''] = match;
  return {
    prefix,
    number: Number(`${whole.replaceAll(',', '')}.${fraction || '0'}`),
    decimals: fraction.length,
    grouped: whole.includes(','),
    suffix,
  };
};

const groupThousands = (digits: string): string => digits.replace(/\B(?=(\d{3})+(?!\d))/g, ',');

// Formats by hand rather than with toLocaleString so the output never depends on the
// machine's locale.
export const countUpText = (value: StatValue, progress: number): string => {
  const current = value.number * progress + 0; // `+ 0` turns -0 into 0
  const fixed = Math.abs(current).toFixed(value.decimals);
  const [whole = '0', fraction] = fixed.split('.');
  const sign = current < 0 && Number(fixed) !== 0 ? '-' : '';
  const body = `${value.grouped ? groupThousands(whole) : whole}${fraction ? `.${fraction}` : ''}`;
  return `${value.prefix}${sign}${body}${value.suffix}`;
};
