import React from 'react';
import {MONO, SANS} from './fonts';

export const Chip: React.FC<{label: string; color: string; mono?: boolean; size?: number}> = ({
  label,
  color,
  mono: isMono,
  size = 44,
}) => (
  <div
    style={{
      display: 'inline-flex',
      alignItems: 'center',
      padding: '12px 28px',
      borderRadius: 999,
      border: `3px solid ${color}`,
      background: `${color}22`,
      color,
      fontFamily: isMono ? MONO : SANS,
      fontWeight: isMono ? 700 : 800,
      fontSize: size,
      letterSpacing: isMono ? 0 : 2,
      whiteSpace: 'nowrap',
    }}
  >
    {label}
  </div>
);
