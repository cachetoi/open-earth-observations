import test from 'node:test';
import assert from 'node:assert/strict';
import {labPeriod} from '../public/js/designer-core.js';
test('calendar aggregation uses Monday and month boundaries',()=>{assert.equal(labPeriod('2026-11-01','weekly'),'2026-10-26');assert.equal(labPeriod('2026-11-30T12:00:00Z','monthly'),'2026-11-01');assert.equal(labPeriod('2026-12-01','daily'),'2026-12-01')});
test('calendar aggregation rejects missing and invalid dates',()=>{for(const v of [null,'','2026-02-30','2026-13-01','2026-11-01garbage'])assert.equal(labPeriod(v,'daily'),null)});
