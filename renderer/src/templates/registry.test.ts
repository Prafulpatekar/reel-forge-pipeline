import {describe, expect, it} from 'vitest';
import schema from '../schema/render-props.schema.json';
import {validateRenderProps} from '../schema/validate';
import {asRenderProps, fixtures, longWordFixtures} from '../fixtures';
import {templates} from '.';

type JsonSchema = {
  $ref?: string;
  anyOf?: JsonSchema[];
  const?: string;
  items?: JsonSchema;
  maxItems?: number;
  maxLength?: number;
  properties?: Record<string, JsonSchema>;
};

const defs = schema.$defs as Record<string, JsonSchema>;

const sceneDefs = Object.values(defs).filter((def) => def.properties?.template?.const);

// Narration is spoken, never drawn, so it does not need to stress the layout.
const NOT_ON_SCREEN = new Set(['narration']);

const maxLengthOf = (property: JsonSchema): number | undefined =>
  property.maxLength ?? property.anyOf?.find((option) => option.maxLength)?.maxLength;

// Lists every on-screen string field that is shorter than its schema maximum, so the Studio
// fixtures always show the worst case each template has to fit.
const shortFields = (value: Record<string, unknown>, def: JsonSchema, path: string): string[] =>
  Object.entries(def.properties ?? {}).flatMap(([key, property]) => {
    const field = value[key];
    const fieldPath = `${path}.${key}`;
    if (NOT_ON_SCREEN.has(key)) {
      return [];
    }
    if (property.$ref) {
      const ref = defs[property.$ref.split('/').pop() ?? ''];
      return ref ? shortFields(field as Record<string, unknown>, ref, fieldPath) : [];
    }
    const max = maxLengthOf(property);
    if (max !== undefined) {
      return typeof field === 'string' && field.length === max ? [] : [fieldPath];
    }
    const itemMax = property.items?.maxLength;
    if (itemMax !== undefined && Array.isArray(field)) {
      const fullList = field.length === property.maxItems;
      const fullItems = field.every((item) => typeof item === 'string' && item.length === itemMax);
      return fullList && fullItems ? [] : [fieldPath];
    }
    return [];
  });

describe('template registry', () => {
  it('has a template for every schema template', () => {
    const schemaTemplates = sceneDefs.map((def) => def.properties?.template?.const).sort();
    expect(Object.keys(templates).sort()).toEqual(schemaTemplates);
  });

  it('has one fixture per template', () => {
    expect(Object.keys(fixtures).sort()).toEqual(Object.keys(templates).sort());
  });

  it.each(Object.entries(fixtures))('every fixture validates: %s', (_name, fixture) => {
    expect(() => validateRenderProps(asRenderProps(fixture))).not.toThrow();
  });

  it.each(Object.entries(longWordFixtures))('long-word fixture validates: %s', (_name, fixture) => {
    expect(() => validateRenderProps(asRenderProps(fixture))).not.toThrow();
  });

  it.each(Object.entries(fixtures))('fixture %s uses maximum lengths', (name, fixture) => {
    const sceneDef = sceneDefs.find((def) => def.properties?.template?.const === name);
    expect(sceneDef).toBeDefined();
    const short = [
      ...shortFields(fixture.scene as Record<string, unknown>, sceneDef!, 'scene'),
      ...shortFields(fixture.brand as Record<string, unknown>, defs.BrandProps!, 'brand'),
    ];
    expect(short).toEqual([]);
  });
});
