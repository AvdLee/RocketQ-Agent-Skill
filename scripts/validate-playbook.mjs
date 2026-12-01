#!/usr/bin/env node
// Validates skills/rocketq/playbook.json against playbook.schema.json, checks its numbers make sense,
// checks that every manifest carries the same version, and scans the skill text for terms that must not appear.
// No dependencies. Usage: node scripts/validate-playbook.mjs [--version 0.2.0]
import { readFileSync, readdirSync, statSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const read = (p) => readFileSync(join(root, p), "utf8");
const json = (p) => JSON.parse(read(p));
const problems = [];
const fail = (message) => problems.push(message);

// 1. A small JSON Schema checker: the keywords the schema uses and nothing else.
function check(value, schema, path) {
  const type = Array.isArray(value) ? "array" : value === null ? "null" : typeof value;
  if (schema.type) {
    const ok = schema.type === "integer" ? Number.isInteger(value) : schema.type === "number" ? type === "number" : schema.type === type;
    if (!ok) return fail(`${path}: expected ${schema.type}, got ${type}`);
  }
  if (schema.enum && !schema.enum.includes(value)) fail(`${path}: ${JSON.stringify(value)} is not one of ${schema.enum.join(", ")}`);
  if (typeof value === "number") {
    if (schema.minimum !== undefined && value < schema.minimum) fail(`${path}: ${value} is below ${schema.minimum}`);
    if (schema.maximum !== undefined && value > schema.maximum) fail(`${path}: ${value} is above ${schema.maximum}`);
  }
  if (typeof value === "string") {
    if (schema.minLength !== undefined && value.length < schema.minLength) fail(`${path}: is shorter than ${schema.minLength}`);
    if (schema.pattern && !new RegExp(schema.pattern).test(value)) fail(`${path}: "${value}" does not match ${schema.pattern}`);
  }
  if (Array.isArray(value)) {
    if (schema.minItems !== undefined && value.length < schema.minItems) fail(`${path}: needs at least ${schema.minItems} items`);
    if (schema.items) value.forEach((item, i) => check(item, schema.items, `${path}[${i}]`));
  }
  if (type === "object") {
    for (const key of schema.required ?? []) if (!(key in value)) fail(`${path}: missing "${key}"`);
    for (const [key, v] of Object.entries(value)) {
      const sub = schema.properties?.[key];
      if (sub) check(v, sub, `${path}.${key}`);
      else if (schema.additionalProperties === false) fail(`${path}: unknown key "${key}"`);
    }
  }
}

const playbook = json("skills/rocketq/playbook.json");
check(playbook, json("skills/rocketq/playbook.schema.json"), "playbook");

// 2. Numbers that must agree with each other.
const unique = (items, what) => {
  const seen = new Set();
  for (const id of items) seen.has(id) ? fail(`${what}: duplicate "${id}"`) : seen.add(id);
};
unique((playbook.timing?.flows ?? []).map((f) => f.flowId), "timing.flows");
for (const flow of playbook.timing?.flows ?? []) {
  unique(flow.steps.map((s) => s.stepId), `timing.${flow.flowId}`);
  for (const s of flow.steps) {
    const where = `timing.${flow.flowId}.${s.stepId}`;
    if (!(s.minDelayHours <= s.defaultDelayHours && s.defaultDelayHours <= s.maxDelayHours)) fail(`${where}: need min <= default <= max`);
    if (s.anchor === "event" && s.minDelayHours < 0) fail(`${where}: an event anchor cannot have a negative delay`);
    if (s.anchor === "expiration" && s.maxDelayHours > 0) fail(`${where}: an expiration anchor lead must not be after the end`);
  }
}
const { subject: sj, preheader: ph, testing: t } = playbook;
if (sj && !(sj.targetMinChars <= sj.targetMaxChars && sj.targetMaxChars <= sj.lintWarnAboveChars)) fail("subject: need targetMin <= targetMax <= lintWarnAbove");
if (ph && !(ph.targetMinChars <= ph.targetMaxChars && ph.targetMaxChars <= ph.lintWarnAboveChars)) fail("preheader: need targetMin <= targetMax <= lintWarnAbove");
if (t) {
  if (t.versionsMin > t.versionsMax) fail("testing: versionsMin is above versionsMax");
  if (t.minSharePercentPerVersion * t.versionsMax > 100) fail("testing: the minimum share times the most versions exceeds 100 percent");
  if (t.minDeliveredPerVersionToRead > t.minDeliveredForRates) fail("testing: minDeliveredPerVersionToRead is above minDeliveredForRates");
}
unique([...(playbook.lint?.enforced ?? []), ...(playbook.lint?.guidance ?? [])].map((r) => r.id), "lint");

// 3. One version everywhere.
const versions = {
  "plugin.json": json("plugin.json").version,
  ".claude-plugin/plugin.json": json(".claude-plugin/plugin.json").version,
  ".claude-plugin/marketplace.json": json(".claude-plugin/marketplace.json").version,
  ".claude-plugin/marketplace.json plugins[0]": json(".claude-plugin/marketplace.json").plugins?.[0]?.version,
  ".codex-plugin/plugin.json": json(".codex-plugin/plugin.json").version,
  ".cursor-plugin/plugin.json": json(".cursor-plugin/plugin.json").version,
  "agents/openai.yaml": /^version:\s*"?([^"\s]+)"?\s*$/m.exec(read("agents/openai.yaml"))?.[1],
  "skills/rocketq/playbook.json": playbook.skillVersion,
};
const wanted = process.argv.includes("--version") ? process.argv[process.argv.indexOf("--version") + 1] : Object.values(versions)[0];
for (const [file, v] of Object.entries(versions)) if (v !== wanted) fail(`version: ${file} is ${v ?? "missing"}, expected ${wanted}`);

// 4. Text that must not appear in what customers' agents read.
// Provider names are assembled from parts so this file does not contain the terms it scans for.
const terms = (parts) => new RegExp(`\\b(${parts.map((p) => p.join("")).join("|")})\\b`, "i");
const blocked = [
  [terms([["cloud", "flare"], ["wran", "gler"], ["work", "erd"]]), "hosting provider"],
  [terms([["amazon", " ses"], ["a", "ws"], ["d1", " database"], ["r2", " bucket"]]), "cloud service"],
  [/(^|[\s`"(])src\/[a-z]/i, "internal source path"],
  [/\.dev\.vars|\.env\b/i, "internal file name"],
  [/\bbearer\s+[a-z0-9._-]{12,}/i, "token"],
  [/\brq_pub_(?!EXAMPLE|PLACEHOLDER)[A-Za-z0-9]{8,}/, "key"],
  [/\b(rs|rq)_(live|secret|sk)_[A-Za-z0-9]+/, "secret"],
  [/\b(111|38) ?%/, "unverified figure"],
];
function files(dir) {
  return readdirSync(join(root, dir)).flatMap((name) => {
    const rel = join(dir, name);
    return statSync(join(root, rel)).isDirectory() ? files(rel) : [rel];
  });
}
const scanned = [...files("skills"), ...files("evals"), "README.md", "llms.txt", "CHANGELOG.md"].filter((f) => /\.(md|json|txt|yaml)$/.test(f));
for (const file of scanned) {
  read(file).split("\n").forEach((line, i) => {
    for (const [pattern, what] of blocked) if (pattern.test(line)) fail(`${file}:${i + 1}: ${what}`);
  });
}

if (problems.length) {
  console.error(problems.map((p) => `  - ${p}`).join("\n"));
  console.error(`playbook check failed: ${problems.length} problem(s)`);
  process.exit(1);
}
console.log(`ok playbook, versions (${wanted}) and text checks, ${scanned.length} files scanned`);
