import React from 'react';
import {interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import type {StatScene} from '../schema/render-props';
import {useBrand} from '../theme/BrandContext';
import {Appear, ease} from '../theme/motion';
import {fitFontSize} from './fit';
import {countUpText, parseStatValue} from './stat-value';

const COUNT_START = 8;
const COUNT_FRAMES = 30;

export const Stat: React.FC<{scene: StatScene}> = ({scene}) => {
  const {palette} = useBrand();
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const parsed = parseStatValue(scene.value);
  const progress = interpolate(frame, [COUNT_START, COUNT_START + COUNT_FRAMES], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: ease,
  });
  // Numbers count up; anything else (e.g. "CRITICAL") pops in instead.
  const pop = spring({frame: frame - COUNT_START, fps, config: {damping: 12}});
  return (
    <>
      <div
        style={{
          fontSize: fitFontSize(scene.value, {
            largest: 240,
            smallest: 124,
            shortAt: 4,
            longAt: 12,
            width: 920,
          }),
          fontWeight: 800,
          lineHeight: 1,
          whiteSpace: 'nowrap',
          fontVariantNumeric: 'tabular-nums',
          color: palette.accent,
          textShadow: `0 0 60px ${palette.accent}55`,
          opacity: Math.min(1, parsed ? progress * 4 : pop),
          scale: parsed ? 1 : pop,
        }}
      >
        {parsed ? countUpText(parsed, progress) : scene.value}
      </div>
      <Appear start={20} style={{marginTop: 40}}>
        <div
          style={{
            fontSize: fitFontSize(scene.label, {
              largest: 64,
              smallest: 52,
              shortAt: 20,
              longAt: 40,
              width: 920,
            }),
            fontWeight: 800,
            lineHeight: 1.15,
            overflowWrap: 'anywhere',
          }}
        >
          {scene.label}
        </div>
      </Appear>
      <Appear start={30} style={{marginTop: 32}}>
        <div
          style={{
            fontSize: fitFontSize(scene.context, {
              largest: 48,
              smallest: 44,
              shortAt: 50,
              longAt: 100,
              width: 920,
            }),
            fontWeight: 600,
            lineHeight: 1.3,
            color: palette.muted,
            overflowWrap: 'anywhere',
          }}
        >
          {scene.context}
        </div>
      </Appear>
    </>
  );
};
