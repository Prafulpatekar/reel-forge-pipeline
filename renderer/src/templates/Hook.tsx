import React from 'react';
import type {HookScene} from '../schema/render-props';
import {useBrand} from '../theme/BrandContext';
import {Chip} from '../theme/Chip';
import {Appear, useProgress} from '../theme/motion';
import {fitFontSize} from './fit';

// Splits the headline around the first occurrence of the accent phrase (the schema guarantees
// the accent is a substring of the headline; if not, nothing is highlighted).
const splitAccent = (headline: string, accent: string | null | undefined) => {
  const at = accent ? headline.indexOf(accent) : -1;
  if (!accent || at < 0) {
    return {before: headline, accent: '', after: ''};
  }
  return {
    before: headline.slice(0, at),
    accent,
    after: headline.slice(at + accent.length),
  };
};

export const Hook: React.FC<{scene: HookScene}> = ({scene}) => {
  const {palette} = useBrand();
  const underline = useProgress(30, 18);
  const parts = splitAccent(scene.headline, scene.accent);
  return (
    <>
      <Appear start={0} y={-30}>
        <Chip
          label={scene.kicker}
          color={palette.alert}
          size={fitFontSize(scene.kicker, {largest: 44, smallest: 40, shortAt: 18, longAt: 28})}
        />
      </Appear>
      <Appear start={10} style={{marginTop: 72}}>
        <div
          style={{
            fontSize: fitFontSize(scene.headline, {
              largest: 128,
              smallest: 92,
              shortAt: 16,
              longAt: 60,
              width: 920,
            }),
            fontWeight: 800,
            lineHeight: 1.12,
            overflowWrap: 'anywhere',
          }}
        >
          {parts.before}
          {parts.accent ? (
            <span
              style={{
                color: palette.accent,
                backgroundImage: `linear-gradient(${palette.accent}, ${palette.accent})`,
                backgroundRepeat: 'no-repeat',
                backgroundPosition: '0 92%',
                backgroundSize: `${underline * 100}% 8px`,
              }}
            >
              {parts.accent}
            </span>
          ) : null}
          {parts.after}
        </div>
      </Appear>
    </>
  );
};
