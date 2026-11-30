# Security Baseline Notes

## Anonymous Access Baseline Experiment

* **2026-11-29 — `GET /recipes` → `200 OK`:** Returned all stored recipe records in JSON format, including private entries where `is_public` was `false` (e.g., `"Secret family hot sauce"`), confirming unauthenticated read access across all records.
* **2026-11-29 — `PATCH /recipes/1` → `200 OK`:** Modified recipe `#1` (`"Shakshuka"` updated to `"Shakshuka (test edit)"`) and persisted the change without authentication or ownership checks.
* **2026-11-29 — `DELETE /recipes/1` → `204 NO CONTENT`:** Deleted recipe `#1` from the database without authentication, proving anonymous callers can permanently remove records.

## Key Security Takeaways

* **Status codes vs. authorization:** A `200 OK` or `204 No Content` response confirms the server routed and executed the request properly, not that the caller was authorized to perform the action.
* **Obscurity is not access control:** Changing endpoint paths (such as `/recipes/1`) to harder-to-guess URLs does not protect data once the path is discovered or shared; authentication and authorization checks are required on every protected endpoint.
