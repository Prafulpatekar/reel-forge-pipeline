import React from 'react';
import type {HeadlineScene} from '../schema/render-props';
import {useBrand} from '../theme/BrandContext';
import {Appear, useProgress} from '../theme/motion';
import {Panel} from '../theme/Panel';
import {fitFontSize} from './fit';
import {Heading} from './Heading';

export const Headline: React.FC<{scene: HeadlineScene}> = ({scene}) => {
  const {palette} = useBrand();
  const bar = useProgress(12, 18);
  return (
    <>
      <Heading text={scene.title} fit={{largest: 104, smallest: 80, shortAt: 16, longAt: 48}} />
      <div
        style={{
          width: 180 * bar,
          height: 10,
          borderRadius: 5,
          background: palette.alert,
          margin: '36px 0 44px',
        }}
      />
      <Appear start={20}>
        <Panel style={{borderLeft: `12px solid ${palette.alert}`, textAlign: 'left'}}>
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
              overflowWrap: 'anywhere',
            }}
          >
            {scene.summary}
          </div>
        </Panel>
      </Appear>
    </>
  );
};
