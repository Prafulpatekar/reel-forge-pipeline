import React, {createContext, useContext} from 'react';
import type {BrandProps} from '../schema/render-props';

const BrandContext = createContext<BrandProps | null>(null);

export const BrandProvider: React.FC<{brand: BrandProps; children: React.ReactNode}> = ({
  brand,
  children,
}) => <BrandContext.Provider value={brand}>{children}</BrandContext.Provider>;

export const useBrand = (): BrandProps => {
  const brand = useContext(BrandContext);
  if (brand === null) {
    throw new Error('useBrand() must be used inside <BrandProvider>.');
  }
  return brand;
};
