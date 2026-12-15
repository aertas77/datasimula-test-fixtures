// Generated deterministically (seed 42) — export your own OpenAPI 3.0/3.1 -> MSW 2 handlers at:
// https://datasimula.com/fixture-studio/
import { http, HttpResponse } from "msw";

export const handlers = [
  http.get("*/api/orders", () => {
    return HttpResponse.json([
      { order_id: "ORD-0001", tier: "expedited", elapsed_hours: 19.4, on_time_48h: true },
      { order_id: "ORD-0002", tier: "standard", elapsed_hours: 61.8, on_time_48h: false },
      { order_id: "ORD-0003", tier: "standard", elapsed_hours: 44.2, on_time_48h: true }
    ]);
  })
];
