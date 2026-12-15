package webscrape

import (
	"context"
	"encoding/json"
	"fmt"
)

func (a *API) bytes(ctx context.Context, method, path string, payload []byte, headers map[string]string) ([]byte, error) {
	res, err := a.client.doAttempt(ctx, method, a.client.baseURL+path, payload, headers)
	if err != nil {
		return nil, err
	}
	if res.status < 200 || res.status >= 300 {
		return nil, parseAPIError(res.status, res.body, res.requestID)
	}
	return res.body, nil
}

func (a *API) json(ctx context.Context, method, path string, payload []byte, headers map[string]string) (map[string]any, error) {
	body, err := a.bytes(ctx, method, path, payload, headers)
	if err != nil {
		return nil, err
	}
	var result map[string]any
	if err := json.Unmarshal(body, &result); err != nil {
		return nil, fmt.Errorf("webscrape: decode response: %w", err)
	}
	return result, nil
}
