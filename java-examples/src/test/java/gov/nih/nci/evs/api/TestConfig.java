package gov.nih.nci.evs.api;

import gov.nih.nci.evs.api.invoker.ApiClient;

/**
 * Shared test setup. Tests run against the URL in the {@code API_URL} environment variable (the same
 * variable the curl and bash examples use, e.g. {@code https://api-evsrest.nci.nih.gov}), or
 * production when it is not set.
 */
public final class TestConfig {

  /** The default API URL. */
  public static final String DEFAULT_API_URL = "https://api-evsrest.nci.nih.gov";

  private TestConfig() {
    // n/a
  }

  /**
   * Returns the base URL for the client: {@code API_URL} without a trailing "/" (the client adds
   * "/api/v1" to each request path itself; a trailing "/api/v1" on API_URL is tolerated and removed).
   *
   * @return the base url
   */
  public static String baseUrl() {
    String url = System.getenv("API_URL");
    if (url == null || url.isBlank()) {
      url = DEFAULT_API_URL;
    }
    url = url.trim().replaceAll("/+$", "");
    return url.endsWith("/api/v1") ? url.substring(0, url.length() - "/api/v1".length()) : url;
  }

  /**
   * Returns an API client pointed at {@link #baseUrl()}.
   *
   * @return the api client
   */
  public static ApiClient apiClient() {
    final ApiClient client = new ApiClient();
    client.updateBaseUri(baseUrl());
    return client;
  }
}
