# Roles: HasRole

`HasRole` finds concepts with an outgoing role of a specified kind, optionally pointing to a target. These examples ask which genes are associated with a disease: `Gene_Associated_With_Disease` (`R38`) points **from a gene to Melanoma (`C3224`)**, rather than from Melanoma to a gene.

The role is required and accepts its exact name or code. The optional target accepts a name/code string; omission or null permits any target. Role and target must match the **same role entry**. A matching target on a different role does not satisfy the request.

Target codes match exactly, including case. Target names compare the supplied string to the stored, analyzed lowercase words of `relatedName`; the supplied string is not analyzed. Thus `melanoma` can match longer target names, while a capitalized or full multiword name is not a whole-name lookup. Use a target code to identify one precise concept. Matching uses stored role entries; it does not automatically expand target descendants or synonyms.

Set `API_URL` to a deployment of the inspected query API, including `/api/v1`, for example:

```bash
export API_URL=http://localhost:8082/api/v1
```

Every call below uses the same URL parameters. `curl --include` leaves the HTTP status and body visible for both successful and rejected requests.

**Sample capture (2026-12-08):** Every example was executed against a local
EVSRESTAPI 2.6.0.RELEASE build dated 2026-12-04, with `ncit` resolving to
**25.12e**. Sample files contain the observed HTTP status and headers followed by
the response JSON, formatted for readability. Counts describe that release;
response dates, timings, ordering, and terminology content can vary by deployment.
Role name/code equality was checked on the captured pages and totals; additional
HTTP requests compared all 30 target-code matches and the 32 target-name matches.

For paging, returned fields, defaults, and common limits, see
[Shared search behavior](../shared-behavior.md).

## Role by name without target

Find concepts with any outgoing Gene_Associated_With_Disease role. Only the required fields are supplied; target is unnecessary. Expected HTTP 200. Captured total: 1,321.

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasRole", "role": "Gene_Associated_With_Disease"}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```

See sample payload in [`samples/curl/roles-role-name.txt`](samples/curl/roles-role-name.txt).

## Role by code without target

Baseline: **Role by name without target**. Change only role to the code of the same relationship. Expected HTTP 200. The captured responses have the same total (1,321) and the same returned concept page as the baseline.

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasRole", "role": "R38"}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```

See sample payload in [`samples/curl/roles-role-code.txt`](samples/curl/roles-role-code.txt).

## Target by name with role name

Baseline: **Role by name without target**. Add only target to ask for genes associated with diseases whose stored target name contains the indexed word melanoma. Expected HTTP 200. Captured total: 32.

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasRole", "role": "Gene_Associated_With_Disease", "target": "melanoma"}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```

See sample payload in [`samples/curl/roles-target-name.txt`](samples/curl/roles-target-name.txt).

## Target by code with role name

Baseline: **Target by name with role name**. Change only target to Melanoma’s exact code. Expected HTTP 200. Captured total: 30, including RAB8A Gene (C18336). The name query also finds MIR222 Gene (C80726) and MIR222 wt Allele (C82172), whose R38 target is Metastatic Melanoma (C8925).

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasRole", "role": "Gene_Associated_With_Disease", "target": "C3224"}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```

See sample payload in [`samples/curl/roles-target-code.txt`](samples/curl/roles-target-code.txt).

## Role by code with target code

Baseline: **Target by code with role name**. Change only role to R38; keep the Melanoma target code fixed. Expected HTTP 200. The captured responses have the same total (30) and the same returned concept page as the baseline. Additional HTTP requests compared all 30 concepts and confirmed the same complete result set.

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasRole", "role": "R38", "target": "C3224"}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```

See sample payload in [`samples/curl/roles-role-code-target-code.txt`](samples/curl/roles-role-code-target-code.txt).

## Breast Carcinoma target with role code fixed

Baseline: **Role by code with target code**. Change only target to Breast Carcinoma (C4872), another disease associated with genes. Expected HTTP 200. Captured total: 170, including MIR27B Gene (C155665).

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasRole", "role": "R38", "target": "C4872"}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```

See sample payload in [`samples/curl/roles-breast-carcinoma.txt`](samples/curl/roles-breast-carcinoma.txt).

## Existing unrelated target with role code fixed

Baseline: **Role by code with target code**. Change only target to Skin (C12470). Skin exists, but no R38 entry points to it in the checked release. Expected HTTP 200 with zero matches, confirmed by the captured response.

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasRole", "role": "R38", "target": "C12470"}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```

See sample payload in [`samples/curl/roles-unrelated-target.txt`](samples/curl/roles-unrelated-target.txt).

## Nonexistent target identifier with role code fixed

Baseline: **Role by code with target code**. Change only target to an identifier absent from the checked index. Target is matched against stored relationship entries without a target lookup. Expected HTTP 200 with zero matches; the captured response reports zero matches. This differs from supplying an unknown role, which is rejected.

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasRole", "role": "R38", "target": "C0000000000"}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```

See sample payload in [`samples/curl/roles-nonexistent-target.txt`](samples/curl/roles-nonexistent-target.txt).

## Null target with role code fixed

Baseline: **Role by code with target code**. Change only target to null. Null removes the target restriction, just as omitting target does. The captured HTTP 200 response has the same total (1,321) and returned concept page as **Role by code without target**.

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasRole", "role": "R38", "target": null}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```

See sample payload in [`samples/curl/roles-null-target.txt`](samples/curl/roles-null-target.txt).

## Capitalized target name with role name fixed

Baseline: **Target by name with role name**. Change only target to capitalized Melanoma. The indexed target-name words are lowercase, but the supplied value is not analyzed or lowercased by HasRole. Expected HTTP 200 with zero matches, confirmed by the captured response. Use lowercase melanoma for the word match or C3224 for the exact target.

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasRole", "role": "Gene_Associated_With_Disease", "target": "Melanoma"}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```

See sample payload in [`samples/curl/roles-target-name-case.txt`](samples/curl/roles-target-name-case.txt).

## Lowercase target code with role code fixed

Baseline: **Role by code with target code**. Change only target to lowercase c3224. Target codes are case sensitive. Expected HTTP 200 with zero matches, confirmed by the captured response.

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasRole", "role": "R38", "target": "c3224"}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```

See sample payload in [`samples/curl/roles-target-code-case.txt`](samples/curl/roles-target-code-case.txt).

## Unknown role with target code fixed

Baseline: **Role by code with target code**. Change only role to an unknown role code. Expected HTTP 400. The error names the rejected role and lists the terminology’s available role codes and names, so callers can choose a valid role. The captured error includes the rejected role and the available role codes and names for NCIt 25.12e.

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasRole", "role": "R999", "target": "C3224"}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```

See sample payload in [`samples/curl/roles-unknown-role.txt`](samples/curl/roles-unknown-role.txt).

## Wrong-case role name with target code fixed

Baseline: **Target by code with role name**. Change only role to a lowercase spelling. Expected HTTP 400: role names must match the terminology’s spelling and case.

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasRole", "role": "gene_associated_with_disease", "target": "C3224"}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```

See sample payload in [`samples/curl/roles-role-name-case.txt`](samples/curl/roles-role-name-case.txt).

## Association supplied as role with target code fixed

Baseline: **Role by code with target code**. Change only role to A13, Related_To_Genetic_Biomarker, verified as a non-subset association in the checked data. Expected HTTP 400: an association is not a role. Use a role code (R38 here) for HasRole.

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasRole", "role": "A13", "target": "C3224"}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```

See sample payload in [`samples/curl/roles-association-as-role.txt`](samples/curl/roles-association-as-role.txt).

## Missing role with target code fixed

Baseline: **Role by code with target code**. Remove only role. Expected HTTP 400 because role is required.

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasRole", "target": "C3224"}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```

See sample payload in [`samples/curl/roles-missing-role.txt`](samples/curl/roles-missing-role.txt).

## Null role with target code fixed

Baseline: **Role by code with target code**. Change only role to null. Expected HTTP 400 because role must be non-null.

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasRole", "role": null, "target": "C3224"}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```

See sample payload in [`samples/curl/roles-null-role.txt`](samples/curl/roles-null-role.txt).

## Query object supplied as target with role code fixed

Baseline: **Role by code with target code**. Change only target to a query object. Expected HTTP 400: target accepts a plain name/code string or null, not another query node.

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasRole", "role": "R38", "target": {"type": "Exact", "term": "C3224"}}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```

See sample payload in [`samples/curl/roles-target-query-object.txt`](samples/curl/roles-target-query-object.txt).

## Unsupported source field with role and target codes fixed

Baseline: **Role by code with target code**. Add only source. Expected HTTP 400: HasRole has no source field.

```bash
curl --silent --show-error --include \
  --request POST \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data-raw '{"type": "HasRole", "role": "R38", "target": "C3224", "source": "NCI"}' \
  "$API_URL/concept/ncit/search?fromRecord=0&pageSize=10&include=minimal"
```

See sample payload in [`samples/curl/roles-unsupported-source.txt`](samples/curl/roles-unsupported-source.txt).
