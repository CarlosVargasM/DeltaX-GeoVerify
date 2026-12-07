import test from 'node:test';
import assert from 'node:assert/strict';
import {analyze} from '../analysis.mjs';
const geo={type:'FeatureCollection',features:[{type:'Feature',properties:{parcela:'A'},geometry:{type:'Polygon',coordinates:[[[0,0],[0.001,0],[0.001,0.001],[0,0.001],[0,0]]]}}]};
const row={parcela:'A',evidencia:'fixture',longitud:'0.00001',latitud:'0.0005',precision_m:'5'};
test('uncertainty is separate from geometric inclusion',()=>{
 const r=analyze([row],geo).rows[0];assert.equal(r[4],'Dentro');assert.equal(r[5],5);assert.ok(r[6]<2);assert.match(r[7],/Revisar/);
 assert.equal(analyze([{...row,precision_m:''}],geo).rows[0][7],'Precisión no informada');
 assert.throws(()=>analyze([row,row],geo),/repetida/);
});
