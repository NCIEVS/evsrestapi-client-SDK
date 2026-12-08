import { ServerConfiguration, createConfiguration } from "../index";

/** Used when API_URL is not set. */
export const DEFAULT_API_URL = "https://api-evsrest.nci.nih.gov";

/**
 * The base URL for the client: API_URL (the same variable the curl and bash examples use,
 * e.g. https://api-evsrest.nci.nih.gov) or production when it is not set, without a trailing "/" (the client
 * adds "/api/v1" to each request path itself; a trailing "/api/v1" on API_URL is tolerated and removed).
 */
export function baseUrl(): string {
  const url = (process.env.API_URL || DEFAULT_API_URL).trim().replace(/\/+$/, "");
  return url.endsWith("/api/v1") ? url.slice(0, -"/api/v1".length) : url;
}

/** A client configuration pointed at baseUrl(). */
export const testConfiguration = createConfiguration({
  baseServer: new ServerConfiguration<{}>(baseUrl(), {}),
});
