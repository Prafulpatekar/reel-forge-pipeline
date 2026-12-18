// Fails when src/schema/render-props.ts is not what json2ts generates from the current schema.
import {execFileSync} from 'node:child_process';
import {mkdtempSync, readFileSync, rmSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';

const schema = 'src/schema/render-props.schema.json';
const committed = 'src/schema/render-props.ts';
const json2ts = join('node_modules', 'json-schema-to-typescript', 'dist', 'src', 'cli.js');

const dir = mkdtempSync(join(tmpdir(), 'render-props-'));
try {
  const generated = join(dir, 'render-props.ts');
  execFileSync(process.execPath, [json2ts, '-i', schema, '-o', generated], {stdio: 'inherit'});
  const normalise = (path) => readFileSync(path, 'utf8').replace(/\r\n/g, '\n');
  if (normalise(generated) !== normalise(committed)) {
    console.error(`${committed} is out of date. Run "npm run gen:types" and commit the result.`);
    process.exit(1);
  }
} finally {
  rmSync(dir, {recursive: true, force: true});
}
