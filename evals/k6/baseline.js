// Phase 1 baseline. Two modes:
//   k6 run -e MODE=chat evals/k6/baseline.js    -> LLM chat latency (real inference)
//   k6 run -e MODE=health evals/k6/baseline.js  -> gateway throughput + HPA trigger
import http from "k6/http";
import { check, sleep } from "k6";

const MODE = __ENV.MODE || "health";
const BASE = __ENV.BASE_URL || "http://localhost:8091";

export const options =
  MODE === "chat"
    ? {
        vus: 2,
        duration: "45s",
        thresholds: { http_req_duration: ["p(95)<30000"] },
      }
    : {
        vus: 40,
        duration: "90s",
        thresholds: {
          http_req_duration: ["p(95)<500"],
          http_req_failed: ["rate<0.01"],
        },
      };

export default function () {
  if (MODE === "chat") {
    const r = http.post(
      `${BASE}/v1/chat`,
      JSON.stringify({ message: "One sentence: why is the sky blue?", max_tokens: 48 }),
      { headers: { "Content-Type": "application/json" }, timeout: "60s" }
    );
    check(r, { "status 200": (res) => res.status === 200 });
  } else {
    const r = http.get(`${BASE}/healthz`);
    check(r, { "status 200": (res) => res.status === 200 });
    sleep(0.05);
  }
}
