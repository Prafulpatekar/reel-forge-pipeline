import React from 'react';
import type {CompareScene, CompareSide} from '../schema/render-props';
import {useBrand} from '../theme/BrandContext';
import {Chip} from '../theme/Chip';
import {Appear} from '../theme/motion';
import {Panel} from '../theme/Panel';
import {fitFontSize} from './fit';
import {Heading} from './Heading';

const Side: React.FC<{side: CompareSide; color: string; start: number}> = ({
  side,
  color,
  start,
}) => (
  <Appear start={start} y={30}>
    <Panel borderColor={color} style={{textAlign: 'left'}}>
      <Chip
        label={side.label}
        color={color}
        mono
        size={fitFontSize(side.label, {largest: 44, smallest: 40, shortAt: 14, longAt: 20})}
      />
      <div
        style={{
          marginTop: 24,
          fontSize: fitFontSize(side.text, {largest: 56, smallest: 46, shortAt: 40, longAt: 80}),
          fontWeight: 800,
          lineHeight: 1.22,
          overflowWrap: 'anywhere',
        }}
      >
        {side.text}
      </div>
    </Panel>
  </Appear>
);

export const Compare: React.FC<{scene: CompareScene}> = ({scene}) => {
  const {palette} = useBrand();
  return (
    <>
      <Heading text={scene.title} />
      <div style={{height: 44}} />
      <Side side={scene.left} color={palette.secondary} start={14} />
      <Appear start={26} y={0}>
        <svg width="80" height="72" viewBox="0 0 80 72">
          <path
            d="M24 14 L40 30 L56 14 M24 42 L40 58 L56 42"
            fill="none"
            stroke={palette.muted}
            strokeWidth="7"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
        </svg>
      </Appear>
      <Side side={scene.right} color={palette.accent} start={34} />
    </>
  );
};
