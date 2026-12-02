# Mapped HTTPS record source

For a first installation, [set up the OpenCheque CLI on Linux](LINUX_INSTALL.md). Check the [tools and inputs for your role](ONBOARDING_TOOLS.md) before running the commands below.

Connect your Publisher Node to your existing HTTPS API with a signed
SourceBinding. The same RecordSource, eligibility rules, claim evaluation,
consent checks, mapping canaries and signed G3 gate apply to HTTP and ODBC.
Source records remain inside the custodian boundary; the Switchboard receives
signed answers and the binding digest.

## Connect an existing API

Run on the publisher host:

~~~sh
oc connect init --http --claims UtilityOccupancyV1 --out ./http-source
oc connect validate ./http-source/SourceBinding.json
oc connect test --canaries ./http-source/SourceBinding.json ./private-mapping-canaries.json
oc connect report ./node-config.json ./private-claim-canaries.json ./new-report.json
~~~

Edit the generated configuration before validating. Set the publisher identity,
HTTPS base URL ending in a slash, its exact origin in allowed_origins, an
existing JSON health route, CA bundle if using private PKI, credential file
references, and fixed contact/claim endpoint mappings. Contract columns are
listed by oc claim template. Every required column must be mapped explicitly.

The health route is a read-only, authenticated JSON GET, at most 64 KiB.
Contact paths contain {contact_type} and {contact_key}. Claim paths contain
either {record_ids} (a percent-encoded JSON array) or {record_id} (one GET per
identifier). All request values are encoded. Prefer batch endpoints: at most
eight rows and a shared 100 ms operation budget apply to either form.

Example field mappings inside a claim endpoint:

~~~json
{
  "path": "accounts?ids={record_ids}",
  "rows": "data.items",
  "fields": {
    "record_id": {"path": "identity.id"},
    "premise_address_key": {"path": "identity.address"},
    "active_occupancy_days_90d": {"path": "usage.days"},
    "avg_daily_kwh_milli": {
      "path": "usage.daily",
      "scale": {"numerator": 1000, "denominator": 1}
    },
    "evening_load_ratio_bps": {
      "path": "usage.evening",
      "scale": {"numerator": 10000, "denominator": 1}
    },
    "account_tenure_days": {"path": "usage.tenure"},
    "service_status_code": {
      "path": "usage.status",
      "value_map": {"connected": 1, "closed": 0}
    }
  }
}
~~~

JMESPath is restricted to bounded extraction (fields, indices, slices,
projections and flattening), without executable scripts, functions or constructed
objects. Expressions are compiled at startup. Value maps precede typed conversion.
Integer JSON values retain exact signed 64-bit precision. Scaled decimals must
be strings, such as "2.500"; fractional JSON numbers, rounding, overflow and
exponent notation are rejected. Date fields accept date_format "rfc3339" or an
explicit Chrono format; timezone offsets are honored and naive dates use UTC.

Empty rows mean no match. Invalid rows are dropped and increment a content-free
schema error counter; duplicate or unsolicited claim identifiers invalidate the
claim result. Admission canaries reject schema errors. Transport, JSON parsing,
authentication and timeout failures return CLAIM_UNAVAILABLE without a charge.

## Runtime and credentials

Every request is GET over verified TLS. The client disables proxies and redirects,
enforces the single configured origin and base path, caps bodies at 65,536 bytes,
and rejects encoded response bodies. Each request has an 80 ms deadline within
the shared 100 ms source-operation budget. Optional retry_get permits one retry
for a transport error or 5xx, only within the remaining deadline. Three failed
queries open a five-second circuit; recovery is probed on the next request.
A single bounded worker queue prevents unbounded thread or request growth.

Supported authentication is bearer, basic (username_ref/password_ref), or an
X-* header. Values come only from absolute file:// references. Mount them through
External Secrets Operator or your deployment’s secret manager. Values reload per request, so projected-secret rotation needs no code
change. CA trust changes require a node restart. Credential contents are excluded
from the binding digest and diagnostics; changing the mapping or reference itself
requires a newly signed binding and canaries.

GET-only enforcement does not establish server-side credential permissions.
The custodian must provision a read-only API principal and network egress policy.
The HTTP path refuses the SQL --privileges command rather than attesting an
unobservable privilege boundary. Keep private synthetic canary files on the
publisher host; only signed aggregate G3 reports are submitted.
