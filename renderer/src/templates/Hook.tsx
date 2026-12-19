import React from 'react';
import {useCurrentFrame} from 'remotion';
import type {HookScene} from '../schema/render-props';
import {useBrand} from '../theme/BrandContext';
import {Chip} from '../theme/Chip';
import {Appear} from '../theme/motion';
import {fitFontSize} from './fit';
import {HOOK_FADE_FRAMES, HOOK_FRAMES_PER_WORD, wordRevealProgress} from './reveal';

// Each word rises this far as it fades in.
const WORD_RISE = 12;

type Word = {text: string; isAccent: boolean};

// Splits the headline into words, marking those inside the first occurrence of the accent phrase
// (the schema guarantees the accent is a substring of the headline; if not, nothing is
// highlighted).
const splitWords = (headline: string, accent: string | null | undefined): Word[] => {
  const at = accent ? headline.indexOf(accent) : -1;
  const words = (text: string, isAccent: boolean): Word[] =>
    text
      .split(/\s+/)
      .filter((word) => word.length > 0)
      .map((word) => ({text: word, isAccent}));
  if (!accent || at < 0) {
    return words(headline, false);
  }
  return [
    ...words(headline.slice(0, at), false),
    ...words(accent, true),
    ...words(headline.slice(at + accent.length), false),
  ];
};

export const Hook: React.FC<{scene: HookScene}> = ({scene}) => {
  const {palette} = useBrand();
  const frame = useCurrentFrame();
  const words = splitWords(scene.headline, scene.accent);
  return (
    <>
      <Appear start={0} y={-20} len={12}>
        <Chip
          label={scene.kicker}
          color={palette.muted}
          size={fitFontSize(scene.kicker, {largest: 44, smallest: 40, shortAt: 18, longAt: 28})}
        />
      </Appear>
      <div
        style={{
          marginTop: 48,
          width: 920,
          fontSize: fitFontSize(scene.headline, {
            largest: 128,
            smallest: 92,
            shortAt: 16,
            longAt: 60,
            width: 920,
          }),
          fontWeight: 800,
          letterSpacing: '-0.02em',
          lineHeight: 1.08,
        }}
      >
        {words.map((word, index) => {
          const progress = wordRevealProgress(frame, index, HOOK_FRAMES_PER_WORD, HOOK_FADE_FRAMES);
          return (
            <React.Fragment key={`${index}-${word.text}`}>
              {index > 0 ? ' ' : null}
              <span
                style={{
                  display: 'inline-block',
                  opacity: progress,
                  translate: `0 ${(1 - progress) * WORD_RISE}px`,
                  color: word.isAccent ? palette.accent : undefined,
                }}
              >
                {word.text}
              </span>
            </React.Fragment>
          );
        })}
      </div>
    </>
  );
};
