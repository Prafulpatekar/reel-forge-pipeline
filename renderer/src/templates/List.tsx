import React from 'react';
import type {ListScene} from '../schema/render-props';
import {Appear} from '../theme/motion';
import {ArrowRow} from './ArrowRow';
import {fitFontSize} from './fit';
import {Heading} from './Heading';
import {itemStart} from './stagger';

export const List: React.FC<{scene: ListScene}> = ({scene}) => (
  <>
    <Heading text={scene.title} />
    <div style={{display: 'flex', flexDirection: 'column', gap: 36, marginTop: 56, width: 920}}>
      {scene.items.map((item, index) => (
        <Appear key={`${index}-${item}`} start={itemStart(index)} y={24}>
          <ArrowRow
            fontSize={fitFontSize(item, {largest: 56, smallest: 48, shortAt: 20, longAt: 40})}
          >
            {item}
          </ArrowRow>
        </Appear>
      ))}
    </div>
  </>
);
