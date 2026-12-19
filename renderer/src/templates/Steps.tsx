import React from 'react';
import type {StepsScene} from '../schema/render-props';
import {useBrand} from '../theme/BrandContext';
import {MONO} from '../theme/fonts';
import {Appear} from '../theme/motion';
import {fitFontSize} from './fit';
import {Heading} from './Heading';
import {itemStart} from './stagger';

export const Steps: React.FC<{scene: StepsScene}> = ({scene}) => {
  const {palette} = useBrand();
  return (
    <>
      <Heading text={scene.title} />
      <div style={{display: 'flex', flexDirection: 'column', gap: 18, marginTop: 44}}>
        {scene.steps.map((step, index) => (
          <Appear key={`${index}-${step}`} start={itemStart(index)} x={-30} y={0}>
            <div
              style={{
                width: 920,
                display: 'flex',
                alignItems: 'center',
                gap: 28,
                padding: '24px 32px',
                borderRadius: 26,
                background: palette.panel,
                boxSizing: 'border-box',
              }}
            >
              <div
                style={{
                  flex: 'none',
                  width: 64,
                  color: palette.accent,
                  fontFamily: MONO,
                  fontWeight: 700,
                  fontSize: 56,
                }}
              >
                {index + 1}
              </div>
              <div
                style={{
                  fontSize: fitFontSize(step, {largest: 52, smallest: 44, shortAt: 25, longAt: 50}),
                  fontWeight: 800,
                  lineHeight: 1.22,
                  textAlign: 'left',
                  overflowWrap: 'anywhere',
                }}
              >
                {step}
              </div>
            </div>
          </Appear>
        ))}
      </div>
    </>
  );
};
