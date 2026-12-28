//! Synchronous client, enabled by the `blocking` cargo feature. Mirrors the
//! async [`Client`](crate::Client) surface, wrapping `reqwest::blocking` and
//! using `std::thread::sleep` for backoff and the wait helper.

use std::sync::Arc;
use std::time::{Duration, Instant};

use reqwest::Method;
use serde::de::DeserializeOwned;
use serde_json::Value;

use crate::client::resolve_api_key;
use crate::error::{Error, Result};
use crate::request::{ScrapeRequest, SmartScraperRequest};
use crate::response::{
    Response, RunStatus, ScrapeData, SmartBrowseDispatch, SmartBrowseRun, SmartBrowseUsage,
    SmartScraperData, WaitOptions,
};
use crate::transport;
use crate::{user_agent, DEFAULT_BASE_URL};

const DEFAULT_TIMEOUT: Duration = Duration::from_secs(180);
const DEFAULT_MAX_RETRIES: u32 = 2;
const MAX_POLL_INTERVAL: Duration = Duration::from_secs(10);

struct Inner {
    http: reqwest::blocking::Client,
    base_url: String,
    api_key: String,
    user_agent: String,
    timeout: Duration,
    max_retries: u32,
}

/// Synchronous webscrape.ai API client. Cheap to [`Clone`].
#[derive(Clone)]
pub struct Client(Arc<Inner>);

impl Client {
    /// Construct a client with an explicit API key and default config.
    pub fn new(api_key: impl Into<String>) -> Result<Self> {
        Self::builder().api_key(api_key).build()
    }

    /// Construct a client reading `WEBSCRAPE_API_KEY` from the environment.
    pub fn from_env() -> Result<Self> {
        Self::builder().build()
    }

    /// Start a [`ClientBuilder`].
    pub fn builder() -> ClientBuilder {
        ClientBuilder::default()
    }

    /// Fetch a page as HTML, Markdown, links, images or a screenshot.
    pub fn scrape(&self, request: ScrapeRequest) -> Result<Response<ScrapeData>> {
        request.validate()?;
        let body = to_value(&request)?;
        self.0
            .execute(Method::POST, "/scrape".to_string(), Some(body))
    }

    /// LLM structured extraction returning JSON.
    pub fn smartscraper(&self, request: SmartScraperRequest) -> Result<Response<SmartScraperData>> {
        request.validate()?;
        let body = to_value(&request)?;
        self.0
            .execute(Method::POST, "/smartscraper".to_string(), Some(body))
    }

    /// Access the SmartBrowse namespace.
    pub fn smartbrowse(&self) -> SmartBrowse<'_> {
        SmartBrowse { client: self }
    }
}

impl std::fmt::Debug for Client {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        f.debug_struct("blocking::Client")
            .field("base_url", &self.0.base_url)
            .field("timeout", &self.0.timeout)
            .field("max_retries", &self.0.max_retries)
            .finish_non_exhaustive()
    }
}

include!("blocking_api.rs");

impl Inner {
    fn request(&self, method: Method, path: &str) -> reqwest::blocking::RequestBuilder {
        self.http
            .request(method, format!("{}{}", self.base_url, path))
            .header("X-API-Key", &self.api_key)
            .header(reqwest::header::USER_AGENT, &self.user_agent)
            .timeout(self.timeout)
    }

    fn read_bytes(&self, request: reqwest::blocking::RequestBuilder) -> Result<Vec<u8>> {
        let response = request.send().map_err(Error::Transport)?;
        let status = response.status();
        let id = transport::header_str(response.headers(), "x-request-id");
        let delay = transport::parse_retry_after(
            transport::header_str(response.headers(), "retry-after").as_deref(),
        );
        let bytes = response.bytes().map_err(|source| Error::ResponseBody {
            status: status.as_u16(),
            request_id: id.clone(),
            source,
        })?;
        if !status.is_success() {
            transport::process_response::<Value>(status.as_u16(), id, delay, &bytes)?;
        }
        Ok(bytes.to_vec())
    }

    fn execute<T: DeserializeOwned>(
        &self,
        method: Method,
        path: String,
        body: Option<Value>,
    ) -> Result<Response<T>> {
        self.execute_until(method, path, body, None)
    }

    fn execute_until<T: DeserializeOwned>(
        &self,
        method: Method,
        path: String,
        body: Option<Value>,
        deadline: Option<Instant>,
    ) -> Result<Response<T>> {
        let max_retries = if method == Method::GET {
            self.max_retries
        } else {
            0
        };
        let mut attempt = 0u32;

        loop {
            let mut rb = self
                .request(method.clone(), &path)
                .header(reqwest::header::ACCEPT, "application/json");
            if let Some(ref b) = body {
                rb = rb.json(b);
            }

            match rb.send() {
                Ok(resp) => {
                    let status = resp.status().as_u16();
                    let request_id_header = transport::header_str(resp.headers(), "x-request-id");
                    let retry_after = transport::parse_retry_after(
                        transport::header_str(resp.headers(), "retry-after").as_deref(),
                    );
                    let bytes = resp.bytes().map_err(|source| Error::ResponseBody {
                        status,
                        request_id: request_id_header.clone(),
                        source,
                    })?;

                    if transport::is_retryable_status(status)
                        && attempt < max_retries
                        && wait_before_retry(attempt + 1, retry_after, deadline)
                    {
                        attempt += 1;
                        continue;
                    }
                    return transport::process_response::<T>(
                        status,
                        request_id_header,
                        retry_after,
                        &bytes,
                    );
                }
                Err(e) => {
                    if e.is_timeout() {
                        return Err(Error::Timeout(self.timeout));
                    }
                    if transport::is_retryable_send_error(&e)
                        && attempt < max_retries
                        && wait_before_retry(attempt + 1, None, deadline)
                    {
                        attempt += 1;
                        continue;
                    }
                    return Err(Error::Transport(e));
                }
            }
        }
    }
}

fn wait_before_retry(
    attempt: u32,
    retry_after: Option<Duration>,
    deadline: Option<Instant>,
) -> bool {
    let delay = transport::backoff_delay(attempt, retry_after);
    if !transport::can_wait(delay, deadline) {
        return false;
    }
    std::thread::sleep(delay);
    transport::can_wait(Duration::ZERO, deadline)
}

/// The SmartBrowse method namespace, obtained via [`Client::smartbrowse`].
pub struct SmartBrowse<'a> {
    client: &'a Client,
}

impl SmartBrowse<'_> {
    /// Dispatch a recipe replay run.
    pub fn run(&self, recipe_id: &str) -> Result<Response<SmartBrowseDispatch>> {
        self.run_with_inputs(recipe_id, &std::collections::HashMap::new())
    }

    pub fn run_with_inputs(
        &self,
        recipe_id: &str,
        inputs: &std::collections::HashMap<String, String>,
    ) -> Result<Response<SmartBrowseDispatch>> {
        transport::validate_id(recipe_id)?;
        let path = format!("/smartbrowse/recipes/{recipe_id}/run");
        let body = (!inputs.is_empty()).then(|| serde_json::json!({"inputs": inputs}));
        self.client.0.execute(Method::POST, path, body)
    }

    /// Poll a run's current state.
    pub fn get_run(&self, run_id: &str) -> Result<Response<SmartBrowseRun>> {
        transport::validate_id(run_id)?;
        let path = format!("/smartbrowse/runs/{run_id}");
        self.client.0.execute(Method::GET, path, None)
    }

    /// Plan caps + rolling-30-day usage.
    pub fn usage(&self) -> Result<Response<SmartBrowseUsage>> {
        self.client
            .0
            .execute(Method::GET, "/smartbrowse/usage".to_string(), None)
    }

    /// Poll `run_id` until it reaches a terminal state (see the async
    /// [`wait_for_run`](crate::SmartBrowse::wait_for_run) for semantics).
    pub fn wait_for_run(
        &self,
        run_id: &str,
        opts: WaitOptions,
    ) -> Result<Response<SmartBrowseRun>> {
        let start = Instant::now();
        let mut interval = opts.poll_interval;
        let deadline = start.checked_add(opts.timeout);
        transport::validate_id(run_id)?;

        loop {
            let path = format!("/smartbrowse/runs/{run_id}");
            let resp: Response<SmartBrowseRun> =
                self.client
                    .0
                    .execute_until(Method::GET, path, None, deadline)?;
            match resp.data.run_status {
                RunStatus::Completed => return Ok(resp),
                RunStatus::Failed | RunStatus::Cancelled => {
                    return Err(Error::RunFailed { run: resp.data })
                }
                _ => {}
            }

            if start.elapsed() >= opts.timeout {
                return Err(Error::WaitTimeout { last: resp.data });
            }
            let remaining = opts.timeout.saturating_sub(start.elapsed());
            std::thread::sleep(interval.min(remaining));
            if start.elapsed() >= opts.timeout {
                return Err(Error::WaitTimeout { last: resp.data });
            }
            interval = interval.mul_f64(1.5).min(MAX_POLL_INTERVAL);
        }
    }

    /// [`run`](Self::run) followed by [`wait_for_run`](Self::wait_for_run).
    pub fn run_and_wait(
        &self,
        recipe_id: &str,
        opts: WaitOptions,
    ) -> Result<Response<SmartBrowseRun>> {
        let dispatch = self.run(recipe_id)?;
        self.wait_for_run(&dispatch.data.run_id, opts)
    }
}

fn to_value<T: serde::Serialize>(request: &T) -> Result<Value> {
    serde_json::to_value(request)
        .map_err(|e| Error::Decode(format!("failed to serialize request: {e}")))
}

/// Builder for the blocking [`Client`].
#[derive(Default)]
pub struct ClientBuilder {
    api_key: Option<String>,
    base_url: Option<String>,
    timeout: Option<Duration>,
    max_retries: Option<u32>,
    http_client: Option<reqwest::blocking::Client>,
}

impl ClientBuilder {
    /// Set the API key explicitly.
    pub fn api_key(mut self, api_key: impl Into<String>) -> Self {
        self.api_key = Some(api_key.into());
        self
    }

    /// Override the base URL.
    pub fn base_url(mut self, base_url: impl Into<String>) -> Self {
        self.base_url = Some(base_url.into());
        self
    }

    /// Set the per-request timeout (default 180s).
    pub fn timeout(mut self, timeout: Duration) -> Self {
        self.timeout = Some(timeout);
        self
    }

    /// Set the maximum number of typed GET retries (default 2; 0 disables).
    pub fn max_retries(mut self, max_retries: u32) -> Self {
        self.max_retries = Some(max_retries);
        self
    }

    /// Supply a preconfigured [`reqwest::blocking::Client`].
    pub fn http_client(mut self, http_client: reqwest::blocking::Client) -> Self {
        self.http_client = Some(http_client);
        self
    }

    /// Build the blocking [`Client`].
    pub fn build(self) -> Result<Client> {
        let api_key = resolve_api_key(self.api_key)?;
        let base_url = self
            .base_url
            .unwrap_or_else(|| DEFAULT_BASE_URL.to_string())
            .trim_end_matches('/')
            .to_string();
        let timeout = self.timeout.unwrap_or(DEFAULT_TIMEOUT);
        let max_retries = self.max_retries.unwrap_or(DEFAULT_MAX_RETRIES);
        let http = match self.http_client {
            Some(c) => c,
            None => reqwest::blocking::Client::builder()
                .redirect(reqwest::redirect::Policy::none())
                .retry(reqwest::retry::never())
                .build()
                .map_err(|e| Error::Config(format!("failed to build HTTP client: {e}")))?,
        };

        Ok(Client(Arc::new(Inner {
            http,
            base_url,
            api_key,
            user_agent: user_agent(),
            timeout,
            max_retries,
        })))
    }
}
