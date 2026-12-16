# Hierarchy: HasAncestor and HasDescendant

`HasAncestor` finds a target concept and every concept **below** it in the hierarchy; `HasDescendant` finds a target and every concept **above** it. These examples use Melanoma (`C3224`) in NCIt.

The target is required and accepts a code or a name. The target itself is always included in the results. Optional `maxLevel` limits how far from the target to go, by shortest distance: 1 means direct children (HasAncestor) or direct parents (HasDescendant).

Target codes match exactly, including case. A target name is compared as one lowercase word of a concept's name; the supplied string is not analyzed. Thus `melanoma` matches every concept with that word in its name, while a capitalized or multiword name matches nothing. Use a target code to identify one precise concept. A target that matches no concept returns no results rather than an error.

To leave the target out, for example to get only the concepts below Melanoma, combine the hierarchy query with `And` and `Not` on an `Exact` match of the target code. Logical composition is not covered on this page.

Set `API_URL` to a deployment of the inspected query API, including `/api/v1`, for example:

```bash
export API_URL=http://localhost:8082/api/v1
```

Every call below uses the same URL parameters. `curl --include` leaves the HTTP status and body visible for both successful and rejected requests.

**Sample capture (2026-12-09):** Every example was executed against a local
EVSRESTAPI 2.6.0.RELEASE Docker build dated 2026-12-08, with `ncit` resolving to
**25.12e**. Sample files contain the observed HTTP status and headers followed by
the response JSON, formatted for readability. Counts describe that release;
response dates, timings, ordering, and terminology content can vary by deployment.
Additional HTTP requests compared complete result sets: HasAncestor C3224 matched
the `descendantOf=C3224` search; `maxLevel` 1 matched the `/children` and
`/parents` endpoints plus Melanoma; and `maxLevel` 10 (HasAncestor) and 2147483647
(HasDescendant) matched the results without `maxLevel`.

For paging, returned fields, defaults, and common limits, see
[Shared search behavior](../shared-behavior.md).

## HasAncestor with target code

Find Melanoma and every concept below it in the hierarchy, at any depth. Only the required fields are supplied; `maxLevel` is unnecessary. Expected HTTP 200. Captured total: 308, Melanoma itself and the 307 concepts below it: the same set as the `descendantOf=C3224` search parameter.

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasAncestor", "target": "C3224"}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```

See sample payload in [`samples/curl/hierarchies-ancestor-target-code.txt`](samples/curl/hierarchies-ancestor-target-code.txt).

## maxLevel 1 with HasAncestor target code

Baseline: **HasAncestor with target code**. Add only `maxLevel` 1. This finds Melanoma and its direct children: the same concepts as the `/concept/ncit/C3224/children` endpoint, plus Melanoma. Expected HTTP 200. Captured total: 20.

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasAncestor", "target": "C3224", "maxLevel": 1}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```

See sample payload in [`samples/curl/hierarchies-ancestor-max-level-one.txt`](samples/curl/hierarchies-ancestor-max-level-one.txt).

## maxLevel 2 with HasAncestor target code

Baseline: **maxLevel 1 with HasAncestor target code**. Change only `maxLevel` to 2. This adds the grandchildren. Distance is the shortest path, so a concept that is a child on one path and a grandchild on another counts as a child. Expected HTTP 200. Captured total: 100.

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasAncestor", "target": "C3224", "maxLevel": 2}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```

See sample payload in [`samples/curl/hierarchies-ancestor-max-level-two.txt`](samples/curl/hierarchies-ancestor-max-level-two.txt).

## maxLevel 10 with HasAncestor target code

Baseline: **maxLevel 1 with HasAncestor target code**. Change only `maxLevel` to 10. The hierarchy below Melanoma is five levels deep, so this matches the same concepts as **HasAncestor with target code**, which has no `maxLevel`. Expected HTTP 200. Captured total: 308.

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasAncestor", "target": "C3224", "maxLevel": 10}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```

See sample payload in [`samples/curl/hierarchies-ancestor-max-level-ten.txt`](samples/curl/hierarchies-ancestor-max-level-ten.txt).

## HasDescendant with target code

Baseline: **HasAncestor with target code**. Change only type to `HasDescendant`. This finds Melanoma and every concept above it, up to the top of the hierarchy, such as Malignant Neoplasm (C9305) and Melanocytic Neoplasm (C7058). Expected HTTP 200. Captured total: 8.

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasDescendant", "target": "C3224"}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```

See sample payload in [`samples/curl/hierarchies-descendant-target-code.txt`](samples/curl/hierarchies-descendant-target-code.txt).

## maxLevel 1 with HasDescendant target code

Baseline: **HasDescendant with target code**. Add only `maxLevel` 1. This finds Melanoma and its direct parents, the same concepts as the `/concept/ncit/C3224/parents` endpoint plus Melanoma. Expected HTTP 200. Captured total: 3.

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasDescendant", "target": "C3224", "maxLevel": 1}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```

See sample payload in [`samples/curl/hierarchies-descendant-max-level-one.txt`](samples/curl/hierarchies-descendant-max-level-one.txt).

## Largest maxLevel with HasDescendant target code

Baseline: **maxLevel 1 with HasDescendant target code**. Change only `maxLevel` to 2147483647, the largest whole number. HasDescendant reads each target's stored paths to the root, so a large `maxLevel` is accepted and matches the same concepts as **HasDescendant with target code**. HasAncestor rejects the same value; see **Largest maxLevel with HasAncestor target code fixed**. Expected HTTP 200. Captured total: 8.

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasDescendant", "target": "C3224", "maxLevel": 2147483647}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```

See sample payload in [`samples/curl/hierarchies-descendant-max-level-largest.txt`](samples/curl/hierarchies-descendant-max-level-largest.txt).

## Target by name with HasAncestor

Baseline: **HasAncestor with target code**. Change only target to the lowercase word `melanoma`. A name target matches every concept whose name contains that word, so this finds each of them and everything below them: far more than the code. Use a code to name one concept. Expected HTTP 200. Captured total: 1,066.

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasAncestor", "target": "melanoma"}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```

See sample payload in [`samples/curl/hierarchies-target-name.txt`](samples/curl/hierarchies-target-name.txt).

## Capitalized target name with HasAncestor fixed

Baseline: **Target by name with HasAncestor**. Change only target to capitalized `Melanoma`. Names are matched as lowercase words and the supplied value is not lowercased, so this matches nothing, even though it is Melanoma's displayed name. Expected HTTP 200 with zero matches, confirmed by the captured response.

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasAncestor", "target": "Melanoma"}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```

See sample payload in [`samples/curl/hierarchies-target-name-case.txt`](samples/curl/hierarchies-target-name-case.txt).

## Multiword target name with HasAncestor fixed

Baseline: **Target by name with HasAncestor**. Change only target to the two-word name `cutaneous melanoma`. A name target is a single word, so a multiword name, even a concept's full name, matches nothing. Expected HTTP 200 with zero matches, confirmed by the captured response.

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasAncestor", "target": "cutaneous melanoma"}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```

See sample payload in [`samples/curl/hierarchies-target-name-multiword.txt`](samples/curl/hierarchies-target-name-multiword.txt).

## Lowercase target code with HasAncestor fixed

Baseline: **HasAncestor with target code**. Change only target to lowercase `c3224`. Target codes are case sensitive. Expected HTTP 200 with zero matches, confirmed by the captured response.

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasAncestor", "target": "c3224"}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```

See sample payload in [`samples/curl/hierarchies-target-code-case.txt`](samples/curl/hierarchies-target-code-case.txt).

## Unknown target code with HasAncestor fixed

Baseline: **HasAncestor with target code**. Change only target to a code no concept has. An unknown target is not an error. Expected HTTP 200 with zero matches; the captured response reports zero matches.

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasAncestor", "target": "C9999999"}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```

See sample payload in [`samples/curl/hierarchies-target-unknown.txt`](samples/curl/hierarchies-target-unknown.txt).

## Missing target with HasAncestor fixed

Baseline: **HasAncestor with target code**. Remove only target. Expected HTTP 400 because target is required for hierarchy queries (unlike HasRole, where it is optional). The captured error: `target: must not be null`.

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasAncestor"}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```

See sample payload in [`samples/curl/hierarchies-missing-target.txt`](samples/curl/hierarchies-missing-target.txt).

## Null target with HasAncestor fixed

Baseline: **HasAncestor with target code**. Change only target to null. Expected HTTP 400: target must be non-null. Null does not mean "any target" here as it does for HasRole. The captured error: `target: must not be null`.

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasAncestor", "target": null}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```

See sample payload in [`samples/curl/hierarchies-null-target.txt`](samples/curl/hierarchies-null-target.txt).

## Query object supplied as target with HasAncestor fixed

Baseline: **HasAncestor with target code**. Change only target to a query object. Expected HTTP 400: target accepts a plain name or code string, not another query node.

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasAncestor", "target": {"type": "Exact", "term": "C3224"}}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```

See sample payload in [`samples/curl/hierarchies-target-query-object.txt`](samples/curl/hierarchies-target-query-object.txt).

## maxLevel 0 with HasAncestor target code fixed

Baseline: **maxLevel 1 with HasAncestor target code**. Change only `maxLevel` to 0. Expected HTTP 400: `maxLevel` must be at least 1. The captured error: `maxLevel: must be greater than or equal to 1`.

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasAncestor", "target": "C3224", "maxLevel": 0}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```

See sample payload in [`samples/curl/hierarchies-max-level-zero.txt`](samples/curl/hierarchies-max-level-zero.txt).

## Largest maxLevel with HasAncestor target code fixed

Baseline: **maxLevel 1 with HasAncestor target code**. Change only `maxLevel` to 2147483647, the largest whole number. HasAncestor checks each level up to `maxLevel`, and more levels than OpenSearch allows in one query are rejected. Expected HTTP 400. The captured error: `Too many targets for maxLevel 2147483647: 1 targets gives more than 65536 depth tokens`. Leave `maxLevel` out to search at any depth.

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasAncestor", "target": "C3224", "maxLevel": 2147483647}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```

See sample payload in [`samples/curl/hierarchies-max-level-too-large.txt`](samples/curl/hierarchies-max-level-too-large.txt).

## Unsupported source field with HasAncestor target code fixed

Baseline: **HasAncestor with target code**. Add only source. Expected HTTP 400: hierarchy queries have no source field.

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasAncestor", "target": "C3224", "source": "NCI"}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```

See sample payload in [`samples/curl/hierarchies-unsupported-source.txt`](samples/curl/hierarchies-unsupported-source.txt).
