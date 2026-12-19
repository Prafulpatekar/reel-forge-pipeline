import React from 'react';
import {Appear} from '../theme/motion';
import {fitFontSize, type FitRule} from './fit';

// Titles up to 40 characters wrap to at most two lines at 76 px across the 920 px safe width.
export const TITLE_FIT: FitRule = {largest: 96, smallest: 76, shortAt: 16, longAt: 40, width: 920};

export const Heading: React.FC<{text: string; start?: number; fit?: FitRule}> = ({
  text,
  start = 0,
  fit = TITLE_FIT,
}) => (
  <Appear start={start}>
    <div
      style={{
        fontSize: fitFontSize(text, fit),
        fontWeight: 800,
        letterSpacing: '-0.02em',
        lineHeight: 1.08,
        overflowWrap: 'anywhere',
      }}
    >
      {text}
    </div>
  </Appear>
);
