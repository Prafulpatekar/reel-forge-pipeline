import React from 'react';
import {Icon} from '../icons';
import type {IssueScene} from '../schema/render-props';
import {useBrand} from '../theme/BrandContext';
import {Chip} from '../theme/Chip';
import {Appear} from '../theme/motion';
import {ArrowRow} from './ArrowRow';
import {fitFontSize} from './fit';
import {Heading} from './Heading';

const FIRST_POINT = 30;
const POINT_GAP = 14;

export const Issue: React.FC<{scene: IssueScene}> = ({scene}) => {
  const {palette} = useBrand();
  return (
    <>
      <Appear start={0} y={-20}>
        <Icon name={scene.icon} size={88} color={palette.alert} />
        <div style={{marginTop: 24}}>
          <Chip
            label={scene.tag}
            color={palette.alert}
            mono
            size={fitFontSize(scene.tag, {largest: 44, smallest: 40, shortAt: 24, longAt: 32})}
          />
        </div>
      </Appear>
      <div style={{height: 36}} />
      <Heading
        text={scene.title}
        start={8}
        fit={{largest: 104, smallest: 84, shortAt: 14, longAt: 32}}
      />
      <div style={{display: 'flex', flexDirection: 'column', gap: 32, marginTop: 52, width: 920}}>
        {scene.points.map((point, index) => (
          <Appear key={`${index}-${point}`} start={FIRST_POINT + index * POINT_GAP} y={24}>
            <ArrowRow
              fontSize={fitFontSize(point, {largest: 50, smallest: 44, shortAt: 30, longAt: 60})}
            >
              {point}
            </ArrowRow>
          </Appear>
        ))}
      </div>
    </>
  );
};
