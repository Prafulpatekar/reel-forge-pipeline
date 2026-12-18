import React from 'react';
import type {OutroScene} from '../schema/render-props';
import {useBrand} from '../theme/BrandContext';
import {MONO} from '../theme/fonts';
import {Appear} from '../theme/motion';
import {fitFontSize} from './fit';

// The last word of the call to action is drawn in the accent colour, as in the original outro.
const splitLastWord = (text: string) => {
  const at = text.trimEnd().lastIndexOf(' ');
  return at < 0 ? {lead: '', last: text} : {lead: text.slice(0, at + 1), last: text.slice(at + 1)};
};

export const Outro: React.FC<{scene: OutroScene}> = ({scene}) => {
  const brand = useBrand();
  const {palette} = brand;
  const cta = splitLastWord(scene.cta);
  return (
    <>
      <Appear start={0}>
        <div
          style={{
            fontSize: fitFontSize(scene.cta, {
              largest: 124,
              smallest: 88,
              shortAt: 14,
              longAt: 40,
              width: 920,
            }),
            fontWeight: 800,
            lineHeight: 1.1,
            overflowWrap: 'anywhere',
          }}
        >
          {cta.lead}
          <span style={{color: palette.accent}}>{cta.last}</span>
        </div>
      </Appear>
      <Appear start={26} style={{marginTop: 80}}>
        <div
          style={{
            maxWidth: 920,
            padding: '34px 48px',
            borderRadius: 36,
            background: palette.panel,
            border: `3px solid ${palette.secondary}`,
            boxSizing: 'border-box',
          }}
        >
          <div
            style={{
              fontSize: fitFontSize(brand.name, {
                largest: 68,
                smallest: 56,
                shortAt: 20,
                longAt: 40,
              }),
              fontWeight: 800,
              lineHeight: 1.12,
              overflowWrap: 'anywhere',
            }}
          >
            {brand.name}
          </div>
          {brand.tagline ? (
            <div
              style={{
                fontSize: fitFontSize(brand.tagline, {
                  largest: 44,
                  smallest: 40,
                  shortAt: 40,
                  longAt: 80,
                }),
                fontWeight: 600,
                lineHeight: 1.25,
                color: palette.muted,
                marginTop: 12,
                overflowWrap: 'anywhere',
              }}
            >
              {brand.tagline}
            </div>
          ) : null}
          <div
            style={{
              fontFamily: MONO,
              fontWeight: 700,
              fontSize: fitFontSize(brand.handle, {
                largest: 52,
                smallest: 40,
                shortAt: 20,
                longAt: 31,
              }),
              color: palette.secondary,
              marginTop: 18,
              whiteSpace: 'nowrap',
            }}
          >
            {brand.handle}
          </div>
        </div>
      </Appear>
    </>
  );
};
