import React from 'react';
import {Easing, interpolate, useCurrentFrame} from 'remotion';

export const ease = Easing.bezier(0.16, 1, 0.3, 1);

export const useProgress = (start: number, len = 20): number => {
  const frame = useCurrentFrame();
  return interpolate(frame, [start, start + len], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: ease,
  });
};

export const Appear: React.FC<{
  start: number;
  y?: number;
  x?: number;
  len?: number;
  style?: React.CSSProperties;
  children: React.ReactNode;
}> = ({start, y = 40, x = 0, len = 20, style, children}) => {
  const progress = useProgress(start, len);
  return (
    <div
      style={{
        opacity: progress,
        translate: `${(1 - progress) * x}px ${(1 - progress) * y}px`,
        ...style,
      }}
    >
      {children}
    </div>
  );
};
