package evs_test

import (
	openapiclient "evs"
)

// baseURL returns the base URL for the generated client (the client adds "/api/v1" to each
// request path itself).
func baseURL() string {
	return openapiclient.APIHost()
}

// newTestConfiguration returns a client configuration pointed at baseURL().
func newTestConfiguration() *openapiclient.Configuration {
	configuration := openapiclient.NewConfiguration()
	configuration.Servers = openapiclient.ServerConfigurations{{URL: baseURL()}}
	return configuration
}
