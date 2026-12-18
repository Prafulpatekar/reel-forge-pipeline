import React from 'react';
import type {ListScene} from '../schema/render-props';
import {useBrand} from '../theme/BrandContext';
import {Appear} from '../theme/motion';
import {fitFontSize} from './fit';
import {Heading} from './Heading';
import {itemStart} from './stagger';

export const List: React.FC<{scene: ListScene}> = ({scene}) => {
  const {palette} = useBrand();
  return (
    <>
      <Heading text={scene.title} />
      <div style={{display: 'flex', flexDirection: 'column', gap: 18, marginTop: 44}}>
        {scene.items.map((item, index) => (
          <Appear key={`${index}-${item}`} start={itemStart(index)} y={24}>
            <div
              style={{
                width: 920,
                padding: '22px 36px',
                borderRadius: 26,
                background: palette.panel,
                border: `2px solid ${palette.line}`,
                borderLeftWidth: 12,
                borderLeftColor: palette.alert,
                fontWeight: 800,
                fontSize: fitFontSize(item, {largest: 56, smallest: 48, shortAt: 20, longAt: 40}),
                lineHeight: 1.2,
                textAlign: 'left',
                boxSizing: 'border-box',
                overflowWrap: 'anywhere',
              }}
            >
              {item}
            </div>
          </Appear>
        ))}
      </div>
    </>
  );
};
