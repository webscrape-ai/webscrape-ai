/**
 * The transport core: request building, timeout + abort handling, envelope
 * parsing, error mapping, and the retry loop. Both `Webscrape` and the
 * `SmartBrowse` namespace call {@link requestEnvelope} with a shared
 * {@link HttpConfig}, so they share the same retry policy.
 */

import {
  APIError,
  AuthenticationError,
  BadRequestError,
  ConflictError,
  EmailVerificationError,
  ForbiddenError,
  InsufficientCreditsError,
  NotFoundError,
  RateLimitError,
  ServerError,
  TimeoutError,
  TransportError,
  ValidationError,
  type ApiErrorInit,
} from "./errors";
import type { Envelope } from "./types";

export const DEFAULT_BASE_URL = "https://api.webscrape.ai/v1";
export const DEFAULT_TIMEOUT_MS = 180_000;
export const DEFAULT_MAX_RETRIES = 2;

/** Transient statuses for typed GET requests only. */
const RETRYABLE_STATUSES = new Set([429, 500, 502, 503]);

/** Connection failures eligible for typed GET retries. */
const RETRYABLE_CONNECT_CODES = new Set([
  "ECONNREFUSED",
  "ENOTFOUND",
  "EAI_AGAIN",
  "EHOSTUNREACH",
  "ENETUNREACH",
  "ETIMEDOUT",
  "ECONNTIMEDOUT",
  "UND_ERR_CONNECT_TIMEOUT",
]);

export type FetchImpl = typeof fetch;

export interface HttpConfig {
  apiKey: string;
  baseUrl: string;
  timeoutMs: number;
  maxRetries: number;
  fetchImpl: FetchImpl;
  userAgent: string;
}

/** Per-call options accepted by every method. */
export interface RequestOptions {
  /** An AbortSignal, combined with the client's per-request timeout. */
  signal?: AbortSignal;
}

export async function requestEnvelope<D>(
  cfg: HttpConfig,
  method: "GET" | "POST",
  path: string,
  body: unknown,
  options?: RequestOptions,
): Promise<Envelope<D>> {
  const url = cfg.baseUrl + path;
  const maxAttempts = method === "GET" ? Math.max(1, cfg.maxRetries + 1) : 1;

  for (let attempt = 1; ; attempt++) {
    let response: Response;
    try {
      response = await doFetch(cfg, method, url, body, options?.signal);
    } catch (err) {
      if (err instanceof TransportError && err.retryable && attempt < maxAttempts) {
        await sleep(backoffMs(attempt, undefined), options?.signal);
        continue;
      }
      throw err;
    }

    const headerRequestId = response.headers.get("x-request-id") ?? undefined;

    const rawText = await readBody(response, () => response.text());

    let json: unknown;
    if (rawText.length > 0) {
      try {
        json = JSON.parse(rawText);
      } catch {
        json = undefined;
      }
    }

    if (response.ok || response.status === 202) {
      return normalizeEnvelope<D>(response.status, json, headerRequestId, method === "POST" && path.endsWith("/run"));
    }

    const apiError = errorFromResponse(response.status, json, rawText, headerRequestId);
    if (RETRYABLE_STATUSES.has(response.status) && attempt < maxAttempts) {
      const retryAfter = parseRetryAfter(response.headers.get("retry-after"));
      // Larger setTimeout values wrap to a near-immediate retry in Node.
      if (retryAfter !== undefined && retryAfter > 2_147_483_647) throw apiError;
      await sleep(backoffMs(attempt, retryAfter), options?.signal);
      continue;
    }
    throw apiError;
  }
}

// A body failure after headers is an unknown outcome, even on HTTP 200.
async function readBody<T>(response: Response, read: () => Promise<T>): Promise<T> {
  try {
    return await read();
  } catch (cause) {
    throw new TransportError("Failed to read response body", {
      cause,
      requestId: response.headers.get("x-request-id") ?? undefined,
    });
  }
}

/** Return the wire response unchanged. Never replay a write on this path. */
export async function requestRaw<B extends boolean>(
  cfg: HttpConfig, method: "GET" | "POST" | "DELETE", path: string, body: unknown,
  binary: B, headers: Record<string, string> = {},
): Promise<B extends true ? Uint8Array : Record<string, unknown>> {
  if (binary) headers.Accept = "*/*";
  const response = await doFetch(cfg, method, cfg.baseUrl + path, body, undefined, headers);
  if (binary && response.ok) {
    return new Uint8Array(await readBody(response, () => response.arrayBuffer())) as B extends true ? Uint8Array : never;
  }
  const requestId = response.headers.get("x-request-id") ?? undefined;
  const text = await readBody(response, () => response.text());
  let json;
  try {
    json = JSON.parse(text);
  } catch {
    if (response.ok) throw new TransportError("Invalid JSON response", { requestId });
  }
  if (!response.ok || json?.status === "error") {
    throw errorFromResponse(response.status, json, text, requestId);
  }
  return json;
}

async function doFetch(
  cfg: HttpConfig,
  method: "GET" | "POST" | "DELETE",
  url: string,
  body: unknown,
  callSignal: AbortSignal | undefined,
  extra: Record<string, string> = {},
): Promise<Response> {
  const controller = new AbortController();
  let timedOut = false;
  const timer = setTimeout(() => {
    timedOut = true;
    controller.abort();
  }, cfg.timeoutMs);

  const onAbort = () => controller.abort();
  if (callSignal) {
    if (callSignal.aborted) controller.abort();
    else callSignal.addEventListener("abort", onAbort);
  }

  const headers: Record<string, string> = {
    "X-API-Key": cfg.apiKey,
    Accept: "application/json",
    ...extra,
    // Some non-Node fetch implementations forbid setting User-Agent and will
    // silently drop it — that is fine; we never depend on it being present.
    "User-Agent": cfg.userAgent,
  };
  let serializedBody: string | undefined;
  if (body !== undefined) {
    serializedBody = JSON.stringify(body);
    headers["Content-Type"] = "application/json";
  }

  const init: RequestInit = { method, headers, signal: controller.signal, redirect: "manual" };
  if (serializedBody !== undefined) init.body = serializedBody;

  try {
    return await cfg.fetchImpl(url, init);
  } catch (err) {
    if (timedOut) {
      throw new TimeoutError(`request timed out after ${cfg.timeoutMs}ms`);
    }
    if (callSignal?.aborted) {
      // Surface the caller's abort as-is (typically an AbortError DOMException).
      throw callSignal.reason ?? err;
    }
    throw new TransportError(transportMessage(err), {
      cause: err,
      retryable: method === "GET" && isRetryableConnectError(err),
    });
  } finally {
    clearTimeout(timer);
    if (callSignal) callSignal.removeEventListener("abort", onAbort);
  }
}

function normalizeEnvelope<D>(
  status: number,
  json: unknown,
  headerRequestId: string | undefined,
  dispatch: boolean,
): Envelope<D> {
  const obj = json && typeof json === "object" ? (json as Record<string, unknown>) : {};
  if (obj.status === "error" || obj.error != null) {
    throw errorFromResponse(status, json, "", headerRequestId);
  }

  const requestId = typeof obj.request_id === "string" && obj.request_id
    ? obj.request_id : headerRequestId;
  if (!obj.data || typeof obj.data !== "object" || Array.isArray(obj.data)) {
    throw new TransportError("Missing or invalid response data", { requestId });
  }
  const data = obj.data as D;
  if (dispatch && obj.status === "queued" && status === 202) {
    const runId = (obj.data as Record<string, unknown>).run_id;
    if (typeof runId !== "string" || !runId.trim()) {
      throw new TransportError("Missing dispatch run ID", { requestId });
    }
    return { status: "queued", request_id: requestId ?? "", data };
  }
  if (dispatch || obj.status !== "completed" || status !== 200 ||
      typeof obj.credits_used !== "number" || typeof obj.credits_remaining !== "number") {
    throw new TransportError("Invalid response envelope", { requestId });
  }
  return {
    status: "completed",
    request_id: requestId ?? "",
    credits_used: obj.credits_used,
    credits_remaining: obj.credits_remaining,
    data,
  };
}

/**
 * Maps an error HTTP response to the right {@link APIError} subtype. Handles the
 * standard envelope, the bare-401 `{ "error": "..." }` shape, and unknown codes.
 */
export function errorFromResponse(
  status: number,
  json: unknown,
  rawText: string,
  headerRequestId: string | undefined,
): APIError {
  let code: string | undefined;
  let message: string | undefined;
  let details: unknown;
  let requestId = headerRequestId;

  if (json && typeof json === "object") {
    const obj = json as Record<string, unknown>;
    const err = obj.error;
    if (err && typeof err === "object") {
      const e = err as Record<string, unknown>;
      if (typeof e.code === "string") code = e.code;
      if (typeof e.message === "string") message = e.message;
      details = e.details;
    } else if (typeof err === "string") {
      // Authentication failures may return a plain { "error": "<message>" }
      // body instead of the standard envelope; both shapes are handled.
      message = err;
    }
    if (typeof obj.request_id === "string" && obj.request_id) requestId = obj.request_id;
  }

  if (!code && status === 401) code = "unauthorized";
  if (!message) message = rawText.length > 0 ? rawText : `HTTP ${status}`;

  return apiErrorForCode({ status, code: code ?? "", message, details, requestId });
}

export function apiErrorForCode(init: ApiErrorInit): APIError {
  switch (init.code) {
    case "unauthorized":
      return new AuthenticationError(init);
    case "insufficient_credits":
      return new InsufficientCreditsError(init);
    case "email_verification_required":
      return new EmailVerificationError(init);
    case "forbidden":
      return new ForbiddenError(init);
    case "not_found":
      return new NotFoundError(init);
    case "conflict":
    case "account_deletion_pending":
      return new ConflictError(init);
    case "invalid_request":
      return new BadRequestError(init);
    case "validation_failed":
      return new ValidationError(init);
    case "rate_limited":
      return new RateLimitError(init);
    case "internal_error":
    case "service_unavailable":
      return new ServerError(init);
    default:
      return new APIError(init);
  }
}

function isRetryableConnectError(err: unknown): boolean {
  const candidate = err as { code?: unknown; cause?: { code?: unknown } } | null;
  if (!candidate) return false;
  if (typeof candidate.code === "string" && RETRYABLE_CONNECT_CODES.has(candidate.code)) {
    return true;
  }
  const causeCode = candidate.cause?.code;
  return typeof causeCode === "string" && RETRYABLE_CONNECT_CODES.has(causeCode);
}

function transportMessage(err: unknown): string {
  if (err && typeof err === "object" && typeof (err as { message?: unknown }).message === "string") {
    return (err as { message: string }).message;
  }
  return "network request failed";
}

/** Exponential backoff with full jitter, capped at 30s. Honors `Retry-After`. */
export function backoffMs(attempt: number, retryAfterMs: number | undefined): number {
  if (retryAfterMs !== undefined && retryAfterMs >= 0) return retryAfterMs;
  const cap = 30_000;
  const exponential = Math.min(cap, 1000 * 2 ** (attempt - 1));
  return Math.random() * exponential;
}

function parseRetryAfter(header: string | null): number | undefined {
  if (!header) return undefined;
  const seconds = Number(header);
  if (Number.isFinite(seconds) && seconds >= 0) return seconds * 1000;
  const date = Date.parse(header);
  if (!Number.isNaN(date)) return Math.max(0, date - Date.now());
  return undefined;
}

/** A cancellable sleep. Rejects with the signal's reason if aborted mid-wait. */
export function sleep(ms: number, signal?: AbortSignal): Promise<void> {
  if (ms <= 0) return Promise.resolve();
  return new Promise((resolve, reject) => {
    if (signal?.aborted) {
      reject(signal.reason ?? new Error("aborted"));
      return;
    }
    const cleanup = () => {
      clearTimeout(timer);
      signal?.removeEventListener("abort", onAbort);
    };
    const onAbort = () => {
      cleanup();
      reject(signal?.reason ?? new Error("aborted"));
    };
    const timer = setTimeout(() => {
      cleanup();
      resolve();
    }, ms);
    signal?.addEventListener("abort", onAbort);
  });
}
