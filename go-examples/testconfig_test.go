package evs_test

import (
	"strings"

	openapiclient "evs"
)

// baseURL returns the base URL for the generated client: evs.APIURL() without "/api/v1"
// (the client adds "/api/v1" to each request path itself).
func baseURL() string {
	return strings.TrimSuffix(openapiclient.APIURL(), "/api/v1")
}

// newTestConfiguration returns a client configuration pointed at baseURL().
func newTestConfiguration() *openapiclient.Configuration {
	configuration := openapiclient.NewConfiguration()
	configuration.Servers = openapiclient.ServerConfigurations{{URL: baseURL()}}
	return configuration
}
