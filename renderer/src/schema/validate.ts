import Ajv2020 from 'ajv/dist/2020';
import addFormats from 'ajv-formats';
import schema from './render-props.schema.json';
import type {RenderProps} from './render-props';

// Pydantic emits JSON Schema 2020-12 with `$defs`, hence Ajv2020. The Python exporter already
// strips the `discriminator` keyword (Ajv strict mode rejects its `mapping`); `oneOf` plus each
// scene's `template` const is enough to pick the branch.
// `useDefaults` stays off on purpose: the schema has `default: null` entries and Ajv would
// inject them into the validated input.
const ajv = new Ajv2020({allErrors: true, strict: true});
addFormats(ajv);
const validate = ajv.compile<RenderProps>(schema);

export const validateRenderProps = (input: unknown): RenderProps => {
  if (validate(input)) {
    return input;
  }
  const problems = (validate.errors ?? []).map(
    (error) => `${error.instancePath || '/'}: ${error.message ?? 'is invalid'}`,
  );
  throw new Error(`Invalid render props:\n${problems.join('\n')}`);
};
