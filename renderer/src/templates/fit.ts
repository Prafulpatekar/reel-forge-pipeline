// Nothing on screen is smaller than this, so text stays readable on a phone.
export const MIN_FONT_SIZE = 40;

// Width of a capital letter in Inter ExtraBold, the widest case; keep in step with
// MAX_WORD_LENGTH in pipeline/scenes/models.py.
export const WIDE_GLYPH_EM = 0.7;

export type FitRule = {
  /** Size for text of `shortAt` characters or fewer. */
  largest: number;
  /** Size at `longAt` characters, the field's schema maximum; chosen so that text fits. */
  smallest: number;
  shortAt: number;
  longAt: number;
  /**
   * Column width in px. When set, the size is also capped so the longest word fits on one line;
   * pass it for text that wraps at word boundaries or must not wrap at all.
   */
  width?: number;
};

// Length-based sizing instead of DOM measurement keeps rendering deterministic and lets each
// template be checked once, at its maximum field lengths.
export const fitFontSize = (
  text: string,
  {largest, smallest, shortAt, longAt, width}: FitRule,
): number => {
  const share = Math.min(1, Math.max(0, (text.length - shortAt) / (longAt - shortAt)));
  const byLength = Math.round(largest + (smallest - largest) * share);
  const longestWord = Math.max(0, ...text.split(/\s+/).map((word) => word.length));
  const byWord =
    width === undefined || longestWord === 0
      ? Infinity
      : Math.floor(width / (longestWord * WIDE_GLYPH_EM));
  return Math.max(MIN_FONT_SIZE, Math.min(byLength, byWord));
};

// JetBrains Mono glyphs are all 600/1000 em wide, so a line's width is exact: pick the largest
// whole-pixel size (up to `largest`) at which `chars` characters fit in `rowWidth`.
const MONO_ADVANCE_EM = 0.6;

export const monoFontSizeToFit = (chars: number, rowWidth: number, largest: number): number =>
  Math.max(
    MIN_FONT_SIZE,
    Math.min(largest, Math.floor(rowWidth / (Math.max(1, chars) * MONO_ADVANCE_EM))),
  );
