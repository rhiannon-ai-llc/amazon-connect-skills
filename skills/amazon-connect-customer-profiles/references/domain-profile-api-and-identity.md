# Domain, profile API, and identity resolution

Use this reference for the unified-profile control plane and direct profile writes.
Use the generated [source map](source-map.md) for the complete local source set.

## Domain decisions are architectural

A domain contains profiles, object types, profile keys, integrations, and its KMS
key. Each Connect instance can be associated with only one domain, although a
domain can serve associated instances and its integrations are domain-level.
Changing an instance to another domain does not migrate profiles or integrations.

Before creation, record:

- immutable environment identity: account, Region, domain name, instance IDs;
- KMS ownership, rotation, deletion guardrails, and caller/service permissions;
- optional ingestion DLQ and its resource policy;
- data-store decision and object-name normalization review;
- retention, residency, deletion, and incident-recovery requirements;
- identity keys and authoritative source precedence.

Data store keeps up to the documented long-term horizon and is required for Spark
SQL segmentation and predictive insights. It does not compute calculated
attributes or populate Agent Workspace. Once enabled, it cannot be disabled.
Object names are normalized to lowercase with hyphens converted to underscores and
suffixes added for standard/domain types, so preflight collisions before enabling.

Entities that call Customer Profiles APIs need both their `profile:*` permissions
and explicit `kms:Decrypt`/`kms:GenerateDataKey` on the domain key. The service key
policy may also require `kms:CreateGrant`. Bound service access with source account
and source ARN conditions where supported to prevent confused deputy behavior.

## Direct profile lifecycle

Use direct profile CRUD for curated fields and agent/manual updates. A safe server
workflow searches by a stable business key, uses an application command ledger to
serialize creation, creates once, adds the key, and persists the profile ID.

```ts
import {
  AddProfileKeyCommand,
  CreateProfileCommand,
  CustomerProfilesClient,
  SearchProfilesCommand,
  UpdateProfileCommand,
} from "@aws-sdk/client-customer-profiles";

const cp = new CustomerProfilesClient({ region: process.env.AWS_REGION! });
const DomainName = process.env.CUSTOMER_PROFILES_DOMAIN!;

export async function ensureCustomer(commandId: string, customerId: string) {
  // beginCommand must provide a durable uniqueness constraint on commandId or
  // customerId. CreateProfile itself has no client token in this API model.
  return beginCommand(commandId, async () => {
    const found = await cp.send(new SearchProfilesCommand({
      DomainName,
      KeyName: "CustomerId",
      Values: [customerId],
    }));
    if ((found.Items?.length ?? 0) > 1) throw new Error("ambiguous CustomerId");
    if (found.Items?.[0]?.ProfileId) return found.Items[0].ProfileId;

    const created = await cp.send(new CreateProfileCommand({
      DomainName,
      FirstName: "Ada",
      LastName: "Lovelace",
      Attributes: { source: "billing" },
    }));
    if (!created.ProfileId) throw new Error("CreateProfile returned no ProfileId");

    await cp.send(new AddProfileKeyCommand({
      DomainName,
      ProfileId: created.ProfileId,
      KeyName: "CustomerId",
      Values: [customerId],
    }));
    return created.ProfileId;
  });
}

await cp.send(new UpdateProfileCommand({
  DomainName,
  ProfileId: "profile-id",
  MobilePhoneNumber: "+12065550123",
  Attributes: { preferredLocale: "en-US" },
}));
```

The ledger/lock is essential: search-then-create alone races. If the process fails
after creation but before key association, reconcile the ledger by stored profile
ID or a carefully chosen secondary discriminator; do not blindly create again.
Prefer `PutProfileObject` with a `UNIQUE` + `PROFILE` business key for high-volume
source ingestion because the unique object key supplies update semantics.

Search accepts one `KeyName`/`Values` set plus additional search keys and an
`AND`/`OR` logical operator. Treat zero, one, and many matches as distinct outcomes.
Phone/email content types normalize lookup, but they do not make a naturally shared
value globally unique. Never silently choose the first of multiple profiles.

## Profile/contact association

By default, the agent experience searches voice by phone and chat by email. A flow
can set `profileSearchKey` and `profileSearchValue`; custom keys must be indexed by
the object mapping. The `_phone` key can auto-associate a contact only when exactly
one profile matches. Multiple matches are ambiguous; no match can create an
inferred profile depending on the CTR template.

`CTR-NoInferred` changes contact-record association behavior to seek a single
`_phone` profile before creating an inferred profile:

```bash
aws customer-profiles put-profile-object-type \
  --domain-name "$DOMAIN" \
  --object-type-name CTR \
  --description "No inferred contact record profiles" \
  --template-id CTR-NoInferred
```

An inferred profile has an otherwise empty standard profile. Customer Profiles may
populate standard `EmailAddress` or `PhoneNumber` from a source field declared with
`EMAIL_ADDRESS` or `PHONE_NUMBER`, even without an explicit target. Measure inferred
profile growth because it can indicate weak association keys and added cost.

## Identity resolution: match before merge

Identity Resolution finds similar profiles and can consolidate them. General jobs
and rule-based near-real-time matching have different timing; neither is a
synchronous uniqueness constraint for writes.

For rule-based matching:

- configure up to the documented 15 rule levels, most precise first;
- attributes within one rule level are ANDed;
- selected variants inside phone/email/address types can match with OR behavior;
- `ONE_TO_ONE` requires the same subtype; `MANY_TO_MANY` can match across subtypes;
- a maximum rule level bounds matching and a separate threshold bounds merging;
- ingestion order can change which rule is processed first, while the final group
  is expected to converge to the most optimized applicable result.

Deployment sequence:

1. enable matching without automatic merging;
2. wait for `ACTIVE`/completed evaluation of existing profiles;
3. inspect match groups through `ListMatches` and `GetSimilarProfiles` and sample
   false positives/negatives with business owners;
4. quantify effects per rule level and sensitive population;
5. approve a `MaxAllowedRuleLevelForMerging`; and
6. monitor match and merge metrics after every rule/data-source change.

Automatic consolidation cannot be undone. Manually populated profile fields are
preserved over automatically ingested fields when profiles merge. That protects
agent edits but can surprise source-system reconciliation; report both values and
precedence rather than treating the ingest as failed.

## Operational checks

- Domain/KMS: test the exact runtime role, key policy, decrypt, and data-key use.
- Profile CRUD: exercise zero/one/many search results and lost-response recovery.
- Contact association: test voice/chat defaults, custom keys, and ambiguous values.
- Identity: monitor profiles reviewed, match groups, profiles merged, and groups by
  rule level; audit representative match evidence before and after changes.
- Privacy: log only opaque profile IDs and operation metadata; never whole profile
  objects, match PII, or KMS/auth material.
- Destruction: `DeleteProfile`, object-type deletion, and domain deletion have
  different scope. Require an explicit inventory and restore/retention decision.

## Authoritative local pages

- [Customer Profiles overview](../../../references/aws-docs/administrator-guide/pages/0774-customer-profiles.md)
- [Profile data model](../../../references/aws-docs/administrator-guide/pages/0775-what-is-a-customer-profile.md)
- [Enable domains, KMS, DLQ, and data store](../../../references/aws-docs/administrator-guide/pages/0776-enable-customer-profiles-for-your-instance.md)
- [Automatic profile population](../../../references/aws-docs/administrator-guide/pages/0779-use-contact-attributes-to-autopopulate-customer-profiles.md)
- [Identity Resolution](../../../references/aws-docs/administrator-guide/pages/0787-use-identity-resolution-to-consolidate-similar-profiles.md)
- [Rule-based identity behavior](../../../references/aws-docs/administrator-guide/pages/0794-how-rule-based-identity-resolution-works.md)
- [Identity metrics](../../../references/aws-docs/administrator-guide/pages/0797-identity-resolution-metrics.md)
- [Inferred profiles](../../../references/aws-docs/administrator-guide/pages/0868-inferred-profiles.md)
- [CTR phone association](../../../references/aws-docs/administrator-guide/pages/0870-associate-the-contact-record-with-one-profile-found-using-the-phone-key-in-custo.md)
