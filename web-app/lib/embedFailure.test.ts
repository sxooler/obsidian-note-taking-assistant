import assert from "node:assert/strict";
import test from "node:test";

import { classifyEmbedFailure } from "./embedFailure.ts";

test("classifyEmbedFailure: status 503 is soft failure", () => {
  const res = classifyEmbedFailure({ status: 503 });
  assert.ok(res);
  assert.equal(res.kind, "embed-soft-failure");
});

test("classifyEmbedFailure: status 504 is soft failure", () => {
  const res = classifyEmbedFailure({ status: 504 });
  assert.ok(res);
  assert.equal(res.kind, "embed-soft-failure");
});

test("classifyEmbedFailure: non-embed errors are not soft failures", () => {
  const res = classifyEmbedFailure(new Error("Query API error (500)"));
  assert.equal(res, null);
});

