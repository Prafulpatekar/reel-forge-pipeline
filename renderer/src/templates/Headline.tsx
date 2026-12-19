import React from 'react';
import type {HeadlineScene} from '../schema/render-props';
import {useBrand} from '../theme/BrandContext';
import {Appear} from '../theme/motion';
import {fitFontSize} from './fit';
import {Heading} from './Heading';

export const Headline: React.FC<{scene: HeadlineScene}> = ({scene}) => {
  const {palette} = useBrand();
  return (
    <>
      <Heading text={scene.title} fit={{largest: 104, smallest: 80, shortAt: 16, longAt: 48}} />
      <Appear start={16} style={{marginTop: 48, width: 920}}>
        <div
          style={{
            fontSize: fitFontSize(scene.summary, {
              largest: 52,
              smallest: 44,
              shortAt: 80,
              longAt: 160,
            }),
            fontWeight: 600,
            lineHeight: 1.3,
            color: palette.muted,
            overflowWrap: 'anywhere',
          }}
        >
          {scene.summary}
        </div>
      </Appear>
    </>
  );
};
