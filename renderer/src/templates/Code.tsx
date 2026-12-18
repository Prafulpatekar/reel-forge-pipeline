import React from 'react';
import {useCurrentFrame} from 'remotion';
import type {CodeScene} from '../schema/render-props';
import {useBrand} from '../theme/BrandContext';
import {MONO} from '../theme/fonts';
import {Appear, useProgress} from '../theme/motion';
import {Panel} from '../theme/Panel';
import {monoFontSizeToFit} from './fit';
import {Heading} from './Heading';

const FIRST_LINE = 16;

// Panel and row geometry. The text row is what is left of the 920 px panel after its padding and
// border and the row's highlight bar and padding: 822 px, which holds 34 mono characters at
// 40 px, the schema's per-line maximum. Lines never wrap.
const PANEL_PADDING = 28;
const PANEL_BORDER = 3;
const BAR_WIDTH = 8;
const ROW_PADDING_LEFT = 20;
const ROW_PADDING_RIGHT = 8;
const CODE_ROW_WIDTH =
  920 - 2 * (PANEL_PADDING + PANEL_BORDER) - BAR_WIDTH - ROW_PADDING_LEFT - ROW_PADDING_RIGHT;
const LINE_GAP = 4;

// Palette colours are validated #RRGGBB, so an alpha byte can be appended.
const withAlpha = (hex: string, alpha: number): string =>
  `${hex}${Math.round(alpha * 255)
    .toString(16)
    .padStart(2, '0')}`;

export const Code: React.FC<{scene: CodeScene}> = ({scene}) => {
  const {palette} = useBrand();
  const frame = useCurrentFrame();
  const highlighted = new Set(scene.highlight ?? []);
  const highlightStart = FIRST_LINE + scene.lines.length * LINE_GAP + 6;
  const glow = useProgress(highlightStart, 14);
  const longest = Math.max(...scene.lines.map((line) => line.length));
  const fontSize = monoFontSizeToFit(longest, CODE_ROW_WIDTH, 44);
  return (
    <>
      <Heading text={scene.title} fit={{largest: 88, smallest: 72, shortAt: 16, longAt: 40}} />
      <Appear start={8} style={{marginTop: 36}}>
        <Panel style={{padding: PANEL_PADDING, textAlign: 'left'}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 12, marginBottom: 18}}>
            {(['alert', 'accent', 'secondary'] as const).map((role) => (
              <div
                key={role}
                style={{width: 20, height: 20, borderRadius: 999, background: palette[role]}}
              />
            ))}
            <div
              style={{
                marginLeft: 'auto',
                fontFamily: MONO,
                fontWeight: 500,
                fontSize: 40,
                color: palette.muted,
              }}
            >
              {scene.language}
            </div>
          </div>
          <div
            style={{
              fontFamily: MONO,
              fontWeight: 500,
              fontSize,
              lineHeight: 1.4,
              // Show code exactly as written: no "=>" to arrow ligatures.
              fontVariantLigatures: 'none',
            }}
          >
            {scene.lines.map((line, index) => {
              const lineNumber = index + 1;
              const isHighlighted = highlighted.has(lineNumber);
              const shown = frame >= FIRST_LINE + index * LINE_GAP;
              return (
                <div
                  key={lineNumber}
                  style={{
                    opacity: shown ? 1 : 0,
                    minHeight: '1.4em',
                    padding: `0 ${ROW_PADDING_RIGHT}px 0 ${ROW_PADDING_LEFT}px`,
                    borderLeft: `${BAR_WIDTH}px solid ${isHighlighted ? withAlpha(palette.accent, glow) : 'transparent'}`,
                    background: isHighlighted ? withAlpha(palette.accent, glow * 0.14) : 'none',
                    color: palette.text,
                    whiteSpace: 'pre',
                  }}
                >
                  {line}
                </div>
              );
            })}
          </div>
        </Panel>
      </Appear>
    </>
  );
};
