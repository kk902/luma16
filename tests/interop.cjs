"use strict";
const assert=require("node:assert/strict");
const fs=require("node:fs");
global.window={};
require("../docs/data.js");
const api=require("../docs/codec.js")(window.LUMA);
const rows=JSON.parse(fs.readFileSync(0,"utf8"));
for(const {text,tree,hex} of rows){
  assert.deepEqual(api.parse(text),tree,text);
  assert.equal(api.encode(text),hex,text);
  assert.equal(api.decode(hex),text);
}
for(const bad of ["", "00", "ff", "028203080102d4", "0005ff", "028203080082d4"]){
  assert.throws(()=>api.decode(bad));
}
for(const bad of ["mi luki","la tupi","mi ama yu u ka","mi li #2025-02-29","mi li #24:10","mi li @<b>"]){
  assert.throws(()=>api.parse(bad));
}
console.log("Cross-checked",rows.length,"Python/JavaScript vectors");
