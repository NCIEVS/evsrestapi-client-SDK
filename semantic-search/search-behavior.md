# Shared search behavior

These examples apply the common query endpoint behavior to the same NCIt role
query used in [Roles](roles.md). This is a review draft: payload capture is pending.

Set `API_URL` to a deployment supporting the query endpoint, including `/api/v1`.
Every variation changes one URL parameter relative to **Base search**, unless
another baseline is named. The request body stays fixed.

## Base search

Find genes and alleles associated with Melanoma using `Gene_Associated_With_Disease` (`R38`) and target `C3224`. Expect HTTP 200. The response reports the total match count and echoes the effective terminology, offset, page size, and include parameters. A page contains at most `pageSize` concepts; the total counts all matches, not just this page. Empty pages omit `concepts`.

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

See sample payload in [`samples/curl/search-base.txt`](samples/curl/search-base.txt) — **capture pending**.

## Second page

Change only `fromRecord` to `5`. With page size 5, this begins at the sixth result in the same sorted result set.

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

See sample payload in [`samples/curl/search-offset-five.txt`](samples/curl/search-offset-five.txt) — **capture pending**.

## One result per page

Change only `pageSize` to `1`. Expect HTTP 200 with at most one concept.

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

See sample payload in [`samples/curl/search-page-size-one.txt`](samples/curl/search-page-size-one.txt) — **capture pending**.

## Ten results per page

Change only `pageSize` to `10`. Expect HTTP 200 with at most ten concepts.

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

See sample payload in [`samples/curl/search-page-size-ten.txt`](samples/curl/search-page-size-ten.txt) — **capture pending**.

## One thousand results per page

Change only `pageSize` to `1000`. Expect HTTP 200 with at most 1000 concepts. This is the maximum page size for NCIt.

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

See sample payload in [`samples/curl/search-page-size-thousand.txt`](samples/curl/search-page-size-thousand.txt) — **capture pending**.

## Default offset

Remove only `fromRecord`. Expect the same content as the base search (`fromRecord=0`), except request timing.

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

See sample payload in [`samples/curl/search-default-offset.txt`](samples/curl/search-default-offset.txt) — **capture pending**.

## Default page size

Remove only `pageSize`. The effective page size is 10. Compare with **Ten results per page**: content should match except request timing.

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

See sample payload in [`samples/curl/search-default-page-size.txt`](samples/curl/search-default-page-size.txt) — **capture pending**.

## Default returned fields

Remove only `include`. Expect the same content as the base search (`include=minimal`), except request timing.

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

See sample payload in [`samples/curl/search-default-include.txt`](samples/curl/search-default-include.txt) — **capture pending**.

## Summary returned fields

Change only `include` to `summary`. Expect HTTP 200. Summary can include synonyms and definitions, while roles remain excluded. The shared behavior tests verify synonyms on a known matching concept; empty optional fields may be omitted.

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

See sample payload in [`samples/curl/search-include-summary.txt`](samples/curl/search-include-summary.txt) — **capture pending**.

## Full returned fields

Change only `include` to `full`. Expect HTTP 200. Matching roles are returned; paths, ancestors, descendants, and extensions remain excluded.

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

See sample payload in [`samples/curl/search-include-full.txt`](samples/curl/search-include-full.txt) — **capture pending**.

## All returned fields

Change only `include` to `*`. Expect HTTP 200. This permits additional hierarchy fields; the shared behavior tests verify ancestors on a known matching concept. Empty optional fields may be omitted. Raw search highlights are excluded for all include choices.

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

See sample payload in [`samples/curl/search-include-all.txt`](samples/curl/search-include-all.txt) — **capture pending**.

## Invalid page size

Change only `pageSize` to `0`. Expect HTTP 400 with an error naming `pageSize`. Valid NCIt page sizes range from 1 through 1000.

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

See sample payload in [`samples/curl/search-invalid-page-size.txt`](samples/curl/search-invalid-page-size.txt) — **capture pending**.

## Page ending at the result window

Change only `fromRecord` to `299995`. With page size 5 the page ends at the allowed window of 300000. Expect HTTP 200; if the offset exceeds the number of matches, the page is empty.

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

See sample payload in [`samples/curl/search-window-edge.txt`](samples/curl/search-window-edge.txt) — **capture pending**.

## Page ending beyond the result window

Change only `fromRecord` to `299996`. With page size 5 the page exceeds the window. Expect HTTP 400 with an error naming the 300000 limit.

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

See sample payload in [`samples/curl/search-window-exceeded.txt`](samples/curl/search-window-exceeded.txt) — **capture pending**.

## Missing node type

Relative to **Base search**, remove only `type` from the request body. Expect HTTP 400. Requiring a node discriminator is shared query parsing behavior.

```bash
curl --silent --show-error --include \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=5&include=minimal" \
  --header 'Content-Type: application/json' \
  --data '{
  "role": "R38",
  "target": "C3224"
}'
```

See sample payload in [`samples/curl/search-missing-type.txt`](samples/curl/search-missing-type.txt) — **capture pending**.

## Query nesting limits

These structural limits belong to the shared endpoint. The existing tests wrap a
fixed leaf query in `Not` nodes and change only nesting depth:

- Query depth 10 is accepted; depth 11 returns HTTP 400 naming the depth limit.
  A leaf counts as depth 1.
- The tests exercise the JSON parser's nesting limit of 1000. At that boundary,
  the body passes parsing but fails the stricter query-depth check. Past the
  parser limit, HTTP 400 identifies the JSON nesting limit.

These are boundary checks rather than typical NCIt searches, so they are recorded
here without a large generated request body.
