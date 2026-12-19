import React from 'react';
import {MONO, SANS} from './fonts';

// Uppercase tracked label; no border or fill. Mono labels (IDs such as CVE numbers) are already
// evenly spaced, so they get lighter tracking and stay within the 920 px safe width at their
// schema maximum.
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
      color,
      fontFamily: isMono ? MONO : SANS,
      fontWeight: isMono ? 700 : 800,
      fontSize: size,
      letterSpacing: isMono ? '0.04em' : '0.12em',
      textTransform: 'uppercase',
      whiteSpace: 'nowrap',
    }}
  >
    {label}
  </div>
);
