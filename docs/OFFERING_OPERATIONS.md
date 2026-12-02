# Custodian pause and resume

A custodian can pause one of its offerings through the authenticated publisher API.
ADMIN, PRODUCT_OWNER and PLATFORM_ENGINEER tenant roles may act. The request requires
a fresh MFA session and CSRF protection. Another publisher's membership confers
no authority.

Read GET /v1/orgs/{publisher}/offering-operations/{offering}, then submit:

~~~http
PUT /v1/orgs/{publisher}/offering-operations/{offering}
~~~

~~~json
{"expected_revision":0,"paused":true,"reason":"INCIDENT"}
~~~

Reasons are INCIDENT, MAINTENANCE or CUSTODIAN_POLICY. Resume with the current
revision, paused false and reason RECOVERED. Concurrent or stale changes return
REGISTRY_REVISION_CONFLICT with the current revision; read the status to reconcile
a lost response. Free-form incident text and beneficiary data do not enter this API.

The response state is PAUSED or ENABLED. ENABLED removes only the manual pause;
it does not waive G3, node health, publisher trust, regime or consent checks.
A new canary result or heartbeat cannot silently clear a custodian's pause.

The pause is stored transactionally with an append-only audit event and durable
offering.changed notification. Historical offering.status webhook subscriptions
are accepted as aliases and normalized to the canonical event. Notifications use
the existing HMAC delivery, retry and consumer-fanout mechanism.

A committed pause rejects new cases, new consent authorization and new Exchange
admission with POLICY_DENIED and reason OFFERING_PAUSED. Catalog metadata marks
the offering PAUSED and ineligible. The Switchboard checks authoritative database
state immediately, independently of directory caches. Shared transaction locks
fence requests that read an older catalog but are still waiting for wallet
admission; they cannot reserve funds after the pause commits.

Requests already admitted before the pause may finish and retain their original
charging semantics. A completed exact retry returns its existing receipt without
another charge. Pausing cannot recall a delivered answer. Unrelated offerings
remain usable, and the pause survives process restart.
