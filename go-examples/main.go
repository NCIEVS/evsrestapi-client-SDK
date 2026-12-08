package evs

import (
	"bytes"
	"fmt"
	"io/ioutil"
	"net/http"
	"os"
	"strings"
)

func ProcessData(url string) {
	resp, err := http.Get(url)
	if err != nil {
		fmt.Print("ERROR: ")
		fmt.Println(err)
		os.Exit(1)
	}
	if resp.StatusCode != 200 {
		fmt.Print("ERROR: ")
		fmt.Println(resp.Status)
		os.Exit(1)
	}

	body, err := ioutil.ReadAll(resp.Body)
	if err != nil {
		fmt.Print("ERROR: ")
		fmt.Println(err)
		os.Exit(1)
	}

	var sb = string(body)
	fmt.Println(sb + "\n")
}

func ProcessDataPost(url string, query string) {
	requestBody := bytes.NewBuffer([]byte(query))

	req, err := http.NewRequest("POST", url, requestBody)
	if err != nil {
		fmt.Println("ERROR:", err)
		os.Exit(1)
	}

	// Change Content-Type to match SPARQL
	req.Header.Set("Content-Type", "text/plain")
	req.Header.Set("Accept", "application/json")

	client := &http.Client{}
	resp, err := client.Do(req)
	if err != nil {
		fmt.Println("ERROR:", err)
		os.Exit(1)
	}
	defer resp.Body.Close()

	if resp.StatusCode != http.StatusOK {
		fmt.Println("ERROR:", resp.Status)
		os.Exit(1)
	}

	body, err := ioutil.ReadAll(resp.Body)
	if err != nil {
		fmt.Println("ERROR:", err)
		os.Exit(1)
	}

	fmt.Println(string(body) + "\n")
}

// DefaultAPIURL is used when API_URL is not set.
const DefaultAPIURL = "https://api-evsrest.nci.nih.gov"

// APIHost returns the API_URL environment variable (the same variable the curl and bash
// examples use, e.g. https://api-evsrest.nci.nih.gov), or DefaultAPIURL when it is not set,
// without a trailing "/" (a trailing "/api/v1" is tolerated and removed).
func APIHost() string {
	url := strings.TrimSpace(os.Getenv("API_URL"))
	if url == "" {
		url = DefaultAPIURL
	}
	url = strings.TrimRight(url, "/")
	return strings.TrimSuffix(url, "/api/v1")
}

// APIURL returns APIHost() + "/api/v1", the base for the raw HTTP examples.
func APIURL() string {
	return APIHost() + "/api/v1"
}

// NewConfigurationFromEnv returns NewConfiguration() pointed at APIHost(), so it uses API_URL
// (or production). The generated client adds "/api/v1" to each request path itself.
func NewConfigurationFromEnv() *Configuration {
	configuration := NewConfiguration()
	configuration.Servers = ServerConfigurations{{URL: APIHost()}}
	return configuration
}

func main() {
	// Hello world, the web server

	println("Hello EVSREST API Users!")

}
