package ai.webscrape.sdk;

/**
 * A network-level failure that is not an HTTP error envelope: connection establishment
 * failed, DNS failed, the socket dropped, or the response body could not be read/parsed.
 * Only typed GET requests can retry connection-establishment failures.
 */
public class TransportException extends WebscrapeException {
    private static final long serialVersionUID = 1L;

    public TransportException(String message, Throwable cause) {
        super(message, cause);
    }
}
