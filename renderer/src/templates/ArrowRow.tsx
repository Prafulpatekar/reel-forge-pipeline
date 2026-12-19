import React from 'react';
import {useBrand} from '../theme/BrandContext';

// A point with an accent arrow in front, as in the approved style A: no box, no border.
export const ArrowRow: React.FC<{fontSize: number; children: React.ReactNode}> = ({
  fontSize,
  children,
}) => {
  const {palette} = useBrand();
  return (
    <div style={{display: 'flex', gap: Math.round(fontSize * 0.6), alignItems: 'flex-start'}}>
      <div
        style={{
          flex: 'none',
          color: palette.accent,
          fontWeight: 800,
          fontSize: Math.round(fontSize * 1.1),
          lineHeight: 1.2 / 1.1,
        }}
      >
        →
      </div>
      <div style={{fontSize, fontWeight: 600, lineHeight: 1.2, overflowWrap: 'anywhere'}}>
        {children}
      </div>
    </div>
  );
};
