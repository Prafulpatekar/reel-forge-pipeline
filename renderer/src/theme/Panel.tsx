import React from 'react';
import {useBrand} from './BrandContext';

export const Panel: React.FC<{
  borderColor?: string;
  style?: React.CSSProperties;
  children: React.ReactNode;
}> = ({borderColor, style, children}) => {
  const {palette} = useBrand();
  return (
    <div
      style={{
        width: 920,
        borderRadius: 32,
        background: palette.panel,
        border: `3px solid ${borderColor ?? palette.line}`,
        padding: 36,
        boxSizing: 'border-box',
        ...style,
      }}
    >
      {children}
    </div>
  );
};
