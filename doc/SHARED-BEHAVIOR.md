# Shared search behavior

These examples apply the common query endpoint behavior to the same NCIt role
query used in [Roles](search/ROLES.md). The examples were verified on 2026-12-08
against a local EVSRESTAPI 2.6.0.RELEASE build dated 2026-12-04 with NCIt 25.12e.
Run the examples to see current responses; terminology content and timings can change.

Set `API_URL` to a deployment supporting the query endpoint, including `/api/v1`.
Every variation changes one URL parameter relative to **Base search**, unless
another baseline is named. The request body stays fixed.

## Base search

Find genes and alleles associated with Melanoma using `Gene_Associated_With_Disease` (`R38`) and target `C3224`. Expect HTTP 200. The response reports the total match count and echoes the effective terminology, offset, page size, and include parameters. A page contains at most `pageSize` concepts; the total counts all matches, not just this page. Empty pages omit `concepts`.

<!-- search-check: {"status": 200, "minTotal": 1} -->

```bash
curl --silent --show-error --include \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=5&include=minimal" \
  --header 'Content-Type: application/json' \
  --data '{
  "type": "HasRole",
  "role": "R38",
  "target": "C3224"
}'
```

## Second page

Change only `fromRecord` to `5`. With page size 5, this begins at the sixth result in the same sorted result set.

<!-- search-check: {"status": 200, "minTotal": 1} -->

```bash
curl --silent --show-error --include \
  "$API_URL/concept/ncit/search?fromRecord=5&pageSize=5&include=minimal" \
  --header 'Content-Type: application/json' \
  --data '{
  "type": "HasRole",
  "role": "R38",
  "target": "C3224"
}'
```

## One result per page

Change only `pageSize` to `1`. Expect HTTP 200 with at most one concept.

<!-- search-check: {"status": 200, "minTotal": 1} -->

```bash
curl --silent --show-error --include \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=1&include=minimal" \
  --header 'Content-Type: application/json' \
  --data '{
  "type": "HasRole",
  "role": "R38",
  "target": "C3224"
}'
```

## Ten results per page

Change only `pageSize` to `10`. Expect HTTP 200 with at most ten concepts.

<!-- search-check: {"status": 200, "minTotal": 1} -->

```bash
curl --silent --show-error --include \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal" \
  --header 'Content-Type: application/json' \
  --data '{
  "type": "HasRole",
  "role": "R38",
  "target": "C3224"
}'
```

## One thousand results per page

Change only `pageSize` to `1000`. Expect HTTP 200 with at most 1000 concepts. This is the maximum page size for NCIt.

<!-- search-check: {"status": 200, "minTotal": 1} -->

```bash
curl --silent --show-error --include \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=1000&include=minimal" \
  --header 'Content-Type: application/json' \
  --data '{
  "type": "HasRole",
  "role": "R38",
  "target": "C3224"
}'
```

## Default offset

Remove only `fromRecord`. Expect the same content as the base search (`fromRecord=0`), except request timing.

<!-- search-check: {"status": 200, "minTotal": 1} -->

```bash
curl --silent --show-error --include \
  "$API_URL/concept/ncit/search?pageSize=5&include=minimal" \
  --header 'Content-Type: application/json' \
  --data '{
  "type": "HasRole",
  "role": "R38",
  "target": "C3224"
}'
```

## Default page size

Remove only `pageSize`. The effective page size is 10. Compare with **Ten results per page**: content should match except request timing.

<!-- search-check: {"status": 200, "minTotal": 1} -->

```bash
curl --silent --show-error --include \
  "$API_URL/concept/ncit/search?fromRecord=0&include=minimal" \
  --header 'Content-Type: application/json' \
  --data '{
  "type": "HasRole",
  "role": "R38",
  "target": "C3224"
}'
```

## Default returned fields

Remove only `include`. Expect the same content as the base search (`include=minimal`), except request timing.

<!-- search-check: {"status": 200, "minTotal": 1} -->

```bash
curl --silent --show-error --include \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=5" \
  --header 'Content-Type: application/json' \
  --data '{
  "type": "HasRole",
  "role": "R38",
  "target": "C3224"
}'
```

## Summary returned fields

Change only `include` to `summary`. Expect HTTP 200. Summary can include synonyms and definitions, while roles remain excluded. Empty optional fields may be omitted.

<!-- search-check: {"status": 200, "minTotal": 1} -->

```bash
curl --silent --show-error --include \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=5&include=summary" \
  --header 'Content-Type: application/json' \
  --data '{
  "type": "HasRole",
  "role": "R38",
  "target": "C3224"
}'
```

## Full returned fields

Change only `include` to `full`. Expect HTTP 200. Matching roles are returned; paths, ancestors, descendants, and extensions remain excluded.

<!-- search-check: {"status": 200, "minTotal": 1} -->

```bash
curl --silent --show-error --include \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=5&include=full" \
  --header 'Content-Type: application/json' \
  --data '{
  "type": "HasRole",
  "role": "R38",
  "target": "C3224"
}'
```

## All returned fields

Change only `include` to `*`. Expect HTTP 200. This permits additional hierarchy fields.. Empty optional fields may be omitted. Raw search highlights are excluded for all include choices.

<!-- search-check: {"status": 200, "minTotal": 1} -->

```bash
curl --silent --show-error --include \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=5&include=*" \
  --header 'Content-Type: application/json' \
  --data '{
  "type": "HasRole",
  "role": "R38",
  "target": "C3224"
}'
```

## Invalid page size

Change only `pageSize` to `0`. Expect HTTP 400 with an error naming `pageSize`. Valid NCIt page sizes range from 1 through 1000.

<!-- search-check: {"status": 400, "errorContains": "pageSize"} -->

```bash
curl --silent --show-error --include \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=0&include=minimal" \
  --header 'Content-Type: application/json' \
  --data '{
  "type": "HasRole",
  "role": "R38",
  "target": "C3224"
}'
```

## Page ending at the result window

Change only `fromRecord` to `299995`. With page size 5 the page ends at the allowed window of 300000. Expect HTTP 200; if the offset exceeds the number of matches, the page is empty.

<!-- search-check: {"status": 200, "minTotal": 1} -->

```bash
curl --silent --show-error --include \
  "$API_URL/concept/ncit/search?fromRecord=299995&pageSize=5&include=minimal" \
  --header 'Content-Type: application/json' \
  --data '{
  "type": "HasRole",
  "role": "R38",
  "target": "C3224"
}'
```

## Page ending beyond the result window

Change only `fromRecord` to `299996`. With page size 5 the page exceeds the window. Expect HTTP 400 with an error naming the 300000 limit.

<!-- search-check: {"status": 400, "errorContains": "300000"} -->

```bash
curl --silent --show-error --include \
  "$API_URL/concept/ncit/search?fromRecord=299996&pageSize=5&include=minimal" \
  --header 'Content-Type: application/json' \
  --data '{
  "type": "HasRole",
  "role": "R38",
  "target": "C3224"
}'
```

## Missing node type

Relative to **Base search**, remove only `type` from the request body. Expect HTTP 400. Requiring a node discriminator is shared query parsing behavior.

<!-- search-check: {"status": 400, "errorContains": "type"} -->

```bash
curl --silent --show-error --include \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=5&include=minimal" \
  --header 'Content-Type: application/json' \
  --data '{
  "role": "R38",
  "target": "C3224"
}'
```

## Query nesting limits

These structural limits belong to the shared endpoint. Additional HTTP checks wrapped the same
fixed leaf query in `Not` nodes and changed only nesting depth:

- Query depth 10 is accepted; depth 11 returns HTTP 400 naming the depth limit.
  A leaf counts as depth 1.
- The HTTP checks confirmed the JSON parser's nesting limit of 1000. At that boundary,
  the body passes parsing but fails the stricter query-depth check. Past the
  parser limit, HTTP 400 identifies the JSON nesting limit.

These are boundary checks rather than typical NCIt searches, so they are recorded
here without a large generated request body.
