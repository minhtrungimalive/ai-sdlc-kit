# Load testing with k6

## Script skeleton (`load/<endpoint>.js`)
```js
import http from "k6/http";
import { check, sleep } from "k6";

export const options = {
  scenarios: {
    load: { executor: "ramping-vus", stages: [{ duration: "1m", target: 50 }, { duration: "3m", target: 200 }, { duration: "1m", target: 0 }] },
  },
  thresholds: {                         // = the TRD's NFRs
    http_req_duration: ["p(95)<4000"],
    http_req_failed: ["rate<0.01"],
  },
};

export default function () {
  const res = http.post(`${__ENV.BASE_URL}/api/attempts`, payload(), { headers: { Authorization: `Bearer ${__ENV.TEST_TOKEN}` } });
  check(res, { "status 2xx": (r) => r.status >= 200 && r.status < 300 });
  sleep(1);
}
```
Run: `k6 run --summary-export=k6-summary.json load/attempts.js` then `perf_check.py --k6 k6-summary.json`.

## Scenarios
- **Smoke** (1–2 VUs, 1 min): script works; run in CI on every PR against a preview.
- **Load** (expected peak): verifies NFRs; run before release.
- **Stress** (beyond peak until errors): find the breaking point; run occasionally.
- **Soak** (expected load for hours): find leaks and slow degradation.

## Rules
- Production-like environment and data volume; external providers stubbed with realistic latency unless you are testing them.
- Test tokens come from env (`__ENV`), never hard-coded.
- Record the environment (instance size, DB size, commit) next to the result, or the numbers are meaningless later.
