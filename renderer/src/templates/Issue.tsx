import React from 'react';
import {useCurrentFrame} from 'remotion';
import {Icon} from '../icons';
import type {IssueScene} from '../schema/render-props';
import {useBrand} from '../theme/BrandContext';
import {Chip} from '../theme/Chip';
import {Appear} from '../theme/motion';
import {Panel} from '../theme/Panel';
import {fitFontSize} from './fit';
import {Heading} from './Heading';

const FIRST_POINT = 30;
const POINT_GAP = 14;

export const Issue: React.FC<{scene: IssueScene}> = ({scene}) => {
  const {palette} = useBrand();
  const frame = useCurrentFrame();
  const allShown = frame >= FIRST_POINT + (scene.points.length - 1) * POINT_GAP + 10;
  return (
    <>
      <Appear start={0} y={-30}>
        <Chip
          label={scene.tag}
          color={palette.alert}
          mono
          size={fitFontSize(scene.tag, {largest: 44, smallest: 40, shortAt: 24, longAt: 32})}
        />
      </Appear>
      <div style={{height: 36}} />
      <Heading
        text={scene.title}
        start={8}
        fit={{largest: 104, smallest: 84, shortAt: 14, longAt: 32}}
      />
      <Appear start={16} style={{marginTop: 44}}>
        <Panel borderColor={allShown ? palette.alert : palette.line}>
          <div style={{display: 'flex', justifyContent: 'center', marginBottom: 28}}>
            <div
              style={{
                width: 148,
                height: 148,
                borderRadius: 999,
                border: `4px solid ${palette.alert}`,
                background: `${palette.alert}1A`,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
              }}
            >
              <Icon name={scene.icon} size={92} color={palette.alert} />
            </div>
          </div>
          <div style={{display: 'flex', flexDirection: 'column', gap: 24, textAlign: 'left'}}>
            {scene.points.map((point, index) => (
              <Appear
                key={`${index}-${point}`}
                start={FIRST_POINT + index * POINT_GAP}
                x={-30}
                y={0}
              >
                <div style={{display: 'flex', gap: 24, alignItems: 'flex-start'}}>
                  <div
                    style={{
                      flex: 'none',
                      width: 18,
                      height: 18,
                      marginTop: 18,
                      borderRadius: 999,
                      background: palette.alert,
                    }}
                  />
                  <div
                    style={{
                      fontSize: fitFontSize(point, {
                        largest: 50,
                        smallest: 44,
                        shortAt: 30,
                        longAt: 60,
                      }),
                      fontWeight: 600,
                      lineHeight: 1.25,
                      overflowWrap: 'anywhere',
                    }}
                  >
                    {point}
                  </div>
                </div>
              </Appear>
            ))}
          </div>
        </Panel>
      </Appear>
    </>
  );
};
