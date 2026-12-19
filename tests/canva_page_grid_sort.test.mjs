import assert from 'node:assert/strict';
import {test} from 'node:test';
import {moveBlock,nearestIndex} from '../site/canva-page-grid-sort.js';

test('card and page moves keep every other event in order',()=>{
  const ids=['a','b','c','d','e','f','g'];
  assert.deepEqual(moveBlock(ids,0,1,3),['b','c','d','a','e','f','g']);
  assert.deepEqual(moveBlock(ids,5,1,0),['f','a','b','c','d','e','g']);
  // page 2 (a,b) to page 4 (start index 4)
  assert.deepEqual(moveBlock(ids,0,2,4),['c','d','e','f','a','b','g']);
  // odd last page (g) moved to the front
  assert.deepEqual(moveBlock(ids,6,1,0),['g','a','b','c','d','e','f']);
  assert.deepEqual(moveBlock(ids,0,2,99),['c','d','e','f','g','a','b']);
  assert.equal(new Set(moveBlock(ids,2,2,1)).size,ids.length);
});
test('nearest slot is chosen in two dimensions',()=>{
  const c=[{x:100,y:50},{x:300,y:50},{x:100,y:250},{x:300,y:250}];
  assert.equal(nearestIndex(c,290,240),3);
  assert.equal(nearestIndex(c,110,60),0);
  assert.equal(nearestIndex(c,280,70),1);
});
