# Roles: HasRole

`HasRole` finds concepts with an outgoing role of a specified kind, optionally pointing to a target. These examples ask which genes are associated with a disease: `Gene_Associated_With_Disease` (`R38`) points **from a gene to Melanoma (`C3224`)**, rather than from Melanoma to a gene.

The role is required and accepts its exact name or code. The optional target accepts a name/code string; omission or null permits any target. Role and target must match the **same role entry**. A matching target on a different role does not satisfy the request.

Target codes match exactly, including case. Target names compare the supplied string to the stored, analyzed lowercase words of `relatedName`; the supplied string is not analyzed. Thus `melanoma` can match longer target names, while a capitalized or full multiword name is not a whole-name lookup. Use a target code to identify one precise concept. Matching uses stored role entries; it does not automatically expand target descendants or synonyms.

Set `API_URL` to a deployment of the inspected query API, including `/api/v1`, for example:

```bash
export API_URL=http://localhost:8082/api/v1
```

Every call below uses the same URL parameters. `curl --include` leaves the HTTP status and body visible for both successful and rejected requests.

These examples were verified on 2026-12-08 against a local EVSRESTAPI
2.6.0.RELEASE build dated 2026-12-04 with NCIt 25.12e. Terminology content can
change between releases; run the examples to see current responses. Name/code
and omitted/null comparisons were also checked over the complete result sets.

For paging, returned fields, defaults, and common limits, see
[Shared search behavior](../SHARED-BEHAVIOR.md).

## Role by name without target

Find concepts with any outgoing Gene_Associated_With_Disease role. Only the required fields are supplied; target is unnecessary. Expected HTTP 200. Expect matching concepts.

<!-- search-check: {"status": 200, "minTotal": 1} -->

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasRole", "role": "Gene_Associated_With_Disease"}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```

## Role by code without target

Baseline: **Role by name without target**. Change only role to the code of the same relationship. Expected HTTP 200. Expect the same total and returned concept page as the baseline.

<!-- search-check: {"status": 200, "minTotal": 1} -->

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasRole", "role": "R38"}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```

## Target by name with role name

Baseline: **Role by name without target**. Add only target to ask for genes associated with diseases whose stored target name contains the indexed word melanoma. Expected HTTP 200. Expect matching concepts.

<!-- search-check: {"status": 200, "minTotal": 1} -->

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasRole", "role": "Gene_Associated_With_Disease", "target": "melanoma"}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```

## Target by code with role name

Baseline: **Target by name with role name**. Change only target to Melanoma’s exact code. Expected HTTP 200. Expect genes such as RAB8A Gene (C18336). The name query can also find genes associated with more specific diseases, such as Metastatic Melanoma (C8925).

<!-- search-check: {"status": 200, "minTotal": 1} -->

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasRole", "role": "Gene_Associated_With_Disease", "target": "C3224"}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```

## Role by code with target code

Baseline: **Target by code with role name**. Change only role to R38; keep the Melanoma target code fixed. Expected HTTP 200. Expect the same total and concepts as the baseline.

<!-- search-check: {"status": 200, "minTotal": 1} -->

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasRole", "role": "R38", "target": "C3224"}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```

## Breast Carcinoma target with role code fixed

Baseline: **Role by code with target code**. Change only target to Breast Carcinoma (C4872), another disease associated with genes. Expected HTTP 200. Expect genes such as MIR27B Gene (C155665).

<!-- search-check: {"status": 200, "minTotal": 1} -->

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasRole", "role": "R38", "target": "C4872"}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```

## Existing unrelated target with role code fixed

Baseline: **Role by code with target code**. Change only target to Skin (C12470). Skin exists, but no R38 entry points to it in the checked release. Expected HTTP 200 with zero matches.

<!-- search-check: {"status": 200, "total": 0} -->

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasRole", "role": "R38", "target": "C12470"}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```

## Nonexistent target identifier with role code fixed

Baseline: **Role by code with target code**. Change only target to an identifier absent from the checked index. Target is matched against stored relationship entries without a target lookup. Expected HTTP 200 with zero matches. This differs from supplying an unknown role, which is rejected.

<!-- search-check: {"status": 200, "total": 0} -->

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasRole", "role": "R38", "target": "C0000000000"}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```

## Null target with role code fixed

Baseline: **Role by code with target code**. Change only target to null. Null removes the target restriction, just as omitting target does. Expect HTTP 200 with the same total and returned concept page as **Role by code without target**.

<!-- search-check: {"status": 200, "minTotal": 1} -->

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasRole", "role": "R38", "target": null}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```

## Capitalized target name with role name fixed

Baseline: **Target by name with role name**. Change only target to capitalized Melanoma. The indexed target-name words are lowercase, but the supplied value is not analyzed or lowercased by HasRole. Expected HTTP 200 with zero matches. Use lowercase melanoma for the word match or C3224 for the exact target.

<!-- search-check: {"status": 200, "total": 0} -->

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasRole", "role": "Gene_Associated_With_Disease", "target": "Melanoma"}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```

## Lowercase target code with role code fixed

Baseline: **Role by code with target code**. Change only target to lowercase c3224. Target codes are case sensitive. Expected HTTP 200 with zero matches.

<!-- search-check: {"status": 200, "total": 0} -->

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasRole", "role": "R38", "target": "c3224"}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```

## Unknown role with target code fixed

Baseline: **Role by code with target code**. Change only role to an unknown role code. Expected HTTP 400. The error names the rejected role and lists the terminology’s available role codes and names, so callers can choose a valid role.

<!-- search-check: {"status": 400, "errorContains": "R999"} -->

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasRole", "role": "R999", "target": "C3224"}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```

## Wrong-case role name with target code fixed

Baseline: **Target by code with role name**. Change only role to a lowercase spelling. Expected HTTP 400: role names must match the terminology’s spelling and case.

<!-- search-check: {"status": 400, "errorContains": "gene_associated_with_disease"} -->

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasRole", "role": "gene_associated_with_disease", "target": "C3224"}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```

## Association supplied as role with target code fixed

Baseline: **Role by code with target code**. Change only role to A13, Related_To_Genetic_Biomarker, verified as a non-subset association in the checked data. Expected HTTP 400: an association is not a role. Use a role code (R38 here) for HasRole.

<!-- search-check: {"status": 400, "errorContains": "A13"} -->

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasRole", "role": "A13", "target": "C3224"}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```

## Missing role with target code fixed

Baseline: **Role by code with target code**. Remove only role. Expected HTTP 400 because role is required.

<!-- search-check: {"status": 400, "errorContains": "role"} -->

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasRole", "target": "C3224"}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```

## Null role with target code fixed

Baseline: **Role by code with target code**. Change only role to null. Expected HTTP 400 because role must be non-null.

<!-- search-check: {"status": 400, "errorContains": "role"} -->

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasRole", "role": null, "target": "C3224"}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```

## Query object supplied as target with role code fixed

Baseline: **Role by code with target code**. Change only target to a query object. Expected HTTP 400: target accepts a plain name/code string or null, not another query node.

<!-- search-check: {"status": 400, "errorContains": "String"} -->

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasRole", "role": "R38", "target": {"type": "Exact", "term": "C3224"}}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```

## Unsupported source field with role and target codes fixed

Baseline: **Role by code with target code**. Add only source. Expected HTTP 400: HasRole has no source field.

<!-- search-check: {"status": 400, "errorContains": "source"} -->

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasRole", "role": "R38", "target": "C3224", "source": "NCI"}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```
