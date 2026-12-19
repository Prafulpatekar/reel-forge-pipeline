import React from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {useBrand} from './BrandContext';
import {SAFE_AREA} from './Stage';
import {progressFraction} from './progress';

const BAR_HEIGHT = 3;
const BAR_TOP = 16;

// Must render at composition level (outside Series) so frame is the whole-reel frame.
export const ProgressBar: React.FC = () => {
  const {palette} = useBrand();
  const frame = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  const fraction = progressFraction(frame, durationInFrames);
  return (
    <div
      style={{
        position: 'absolute',
        top: BAR_TOP,
        left: SAFE_AREA.side,
        right: SAFE_AREA.side,
        height: BAR_HEIGHT,
        background: palette.line,
      }}
    >
      <div
        style={{
          width: `${fraction * 100}%`,
          height: BAR_HEIGHT,
          background: palette.accent,
        }}
      />
    </div>
  );
};
