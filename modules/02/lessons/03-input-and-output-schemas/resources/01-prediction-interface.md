MLOps: Deploy, Version and Monitor Machine-Learning Systems — Lesson 3: Input and output schemas
Resource: prediction-interface.md
Purpose: Complete example request and response contract to adapt to a documented use case and supported model inputs.

# Prediction interface — parcel late-arrival example

Late means arrival after the carrier's promised delivery time. This file defines an example interface, not the output of a running model.

## Request

Send one JSON object. Field names are case-sensitive.

| Field | Type and allowed values | Presence and missing-value rule | Meaning |
| --- | --- | --- | --- |
| `distance_km` | JSON number, 0 or greater | Required; omission and null invalid | Parcel route distance in kilometres. |
| `dispatch_hour` | JSON integer, 0 through 23 | Required; omission and null invalid | Hour beginning at dispatch, in the carrier's local time. |
| `service_level` | JSON string: exactly `standard` or `express` | Required; omission, null, and empty string invalid | Carrier service level; spelling and case must match. |
| `traffic_index` | JSON number from 0 through 1, or null | Optional; omitted or null means unknown; empty string invalid | Route traffic index, with 0 at the low end and 1 at the high end; not a percentage. Unknown must remain distinguishable from an observed 0. |

Unknown field names are not accepted; only `distance_km`, `dispatch_hour`, `service_level`, and `traffic_index` belong in a request. The optional missing-value rule is a contract choice that must be supported by the model used with this interface.

## Valid request examples

Known traffic index:

```json
{
  "distance_km": 12.5,
  "dispatch_hour": 14,
  "service_level": "standard",
  "traffic_index": 0.4
}
```

Unknown traffic index, represented by omission:

```json
{
  "distance_km": 12.5,
  "dispatch_hour": 14,
  "service_level": "standard"
}
```

A present `"traffic_index": null` also means unknown.

## Invalid request examples

```json
{
  "distance_km": "12.5",
  "dispatch_hour": 14,
  "service_level": "standard"
}
```

Invalid: `distance_km` is a string rather than a JSON number.

```json
{
  "dispatch_hour": 14,
  "service_level": "standard",
  "traffic_index": 0.4
}
```

Invalid: required `distance_km` is absent.

```json
{
  "distance_km": 12.5,
  "dispatch_hour": 14,
  "service_level": "overnight",
  "traffic_index": null
}
```

Invalid: null is allowed for `traffic_index`, but `overnight` is not an accepted `service_level`.

## Response fields

| Field | Type | Meaning |
| --- | --- | --- |
| `late_probability` | Required JSON number from 0 through 1 | Model-estimated probability that the parcel arrives after the carrier's promised delivery time; not an observed outcome or a guarantee. |
| `predicted_late` | Required JSON boolean | `true` when `late_probability` is at least 0.5; `false` when it is below 0.5. The cutoff is specific to this example contract. |

Both response fields are required. No other fields belong in a successful prediction response. No example response value is supplied because this document does not run a model.

Verified course plan date: 2026-11-04