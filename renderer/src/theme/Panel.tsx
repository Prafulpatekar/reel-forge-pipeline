import React from 'react';
import {useBrand} from './BrandContext';

// A subtle filled card with no border.
export const Panel: React.FC<{
  style?: React.CSSProperties;
  children: React.ReactNode;
}> = ({style, children}) => {
  const {palette} = useBrand();
  return (
    <div
      style={{
        width: 920,
        borderRadius: 32,
        background: palette.panel,
        padding: 36,
        boxSizing: 'border-box',
        ...style,
      }}
    >
      {children}
    </div>
  );
};
