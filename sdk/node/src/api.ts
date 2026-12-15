// Generated from openapi.yaml by codegen/generate.py.
import { requestRaw, type HttpConfig } from "./http";

function resourceId(value: string): string {
  if (!/^[a-zA-Z0-9_-]+$/.test(value)) throw new TypeError("Expected a resource ID");
  return value;
}

export class Api {
  constructor(private readonly config: HttpConfig) {}

  /** POST /scrape */
  scrape(body: Record<string, unknown>) {
    const path = `/scrape`;
    return requestRaw(this.config, "POST", path,
      body, false);
  }

  /** POST /smartscraper */
  smartscraper(body: Record<string, unknown>) {
    const path = `/smartscraper`;
    return requestRaw(this.config, "POST", path,
      body, false);
  }

  /** GET /smartbrowse/recipes */
  listSmartBrowseRecipes(limit?: number, offset?: number) {
    const path = `/smartbrowse/recipes`;
    const query = new URLSearchParams();
    if (limit !== undefined) query.set("limit", String(limit));
    if (offset !== undefined) query.set("offset", String(offset));
    return requestRaw(this.config, "GET", path + (query.toString() ? "?" + query : ""),
      undefined, false);
  }

  /** GET /smartbrowse/recipes/{id} */
  getSmartBrowseRecipe(id: string) {
    const path = `/smartbrowse/recipes/${resourceId(id)}`;
    return requestRaw(this.config, "GET", path,
      undefined, false);
  }

  /** GET /smartbrowse/recipes/{id}/runs */
  listSmartBrowseRuns(id: string, limit?: number, offset?: number) {
    const path = `/smartbrowse/recipes/${resourceId(id)}/runs`;
    const query = new URLSearchParams();
    if (limit !== undefined) query.set("limit", String(limit));
    if (offset !== undefined) query.set("offset", String(offset));
    return requestRaw(this.config, "GET", path + (query.toString() ? "?" + query : ""),
      undefined, false);
  }

  /** POST /smartbrowse/recipes/{id}/run */
  dispatchSmartBrowseRun(id: string, body?: Record<string, unknown>) {
    const path = `/smartbrowse/recipes/${resourceId(id)}/run`;
    return requestRaw(this.config, "POST", path,
      body, false);
  }

  /** GET /smartbrowse/runs/{id} */
  getSmartBrowseRun(id: string) {
    const path = `/smartbrowse/runs/${resourceId(id)}`;
    return requestRaw(this.config, "GET", path,
      undefined, false);
  }

  /** GET /smartbrowse/usage */
  getSmartBrowseUsage() {
    const path = `/smartbrowse/usage`;
    return requestRaw(this.config, "GET", path,
      undefined, false);
  }

  /** POST /browse/sessions */
  createBrowseSession(idempotency_key?: string, body?: Record<string, unknown>) {
    const path = `/browse/sessions`;
    return requestRaw(this.config, "POST", path,
      body, false, idempotency_key === undefined ? {} : { "Idempotency-Key": idempotency_key });
  }

  /** GET /browse/sessions */
  listBrowseSessions() {
    const path = `/browse/sessions`;
    return requestRaw(this.config, "GET", path,
      undefined, false);
  }

  /** GET /browse/sessions/{id} */
  getBrowseSession(id: string) {
    const path = `/browse/sessions/${resourceId(id)}`;
    return requestRaw(this.config, "GET", path,
      undefined, false);
  }

  /** DELETE /browse/sessions/{id} */
  closeBrowseSession(id: string, prefer?: string) {
    const path = `/browse/sessions/${resourceId(id)}`;
    return requestRaw(this.config, "DELETE", path,
      undefined, false, prefer === undefined ? {} : { "Prefer": prefer });
  }

  /** GET /browse/sessions/{id}/downloads */
  listBrowseDownloads(id: string) {
    const path = `/browse/sessions/${resourceId(id)}/downloads`;
    return requestRaw(this.config, "GET", path,
      undefined, false);
  }

  /** GET /browse/sessions/{id}/downloads/{download_id} */
  getBrowseDownload(id: string, download_id: string) {
    const path = `/browse/sessions/${resourceId(id)}/downloads/${resourceId(download_id)}`;
    return requestRaw(this.config, "GET", path,
      undefined, true);
  }

  /** POST /browse/sessions/{id}/connect */
  connectBrowseSession(id: string) {
    const path = `/browse/sessions/${resourceId(id)}/connect`;
    return requestRaw(this.config, "POST", path,
      undefined, false);
  }

  /** POST /browse/sessions/{id}/live */
  viewBrowseSession(id: string) {
    const path = `/browse/sessions/${resourceId(id)}/live`;
    return requestRaw(this.config, "POST", path,
      undefined, false);
  }

  /** GET /browse/sessions/{id}/recording */
  fetchBrowseRecording(id: string, format?: string, segment?: number) {
    const path = `/browse/sessions/${resourceId(id)}/recording`;
    const query = new URLSearchParams();
    if (format !== undefined) query.set("format", String(format));
    if (segment !== undefined) query.set("segment", String(segment));
    return requestRaw(this.config, "GET", path + (query.toString() ? "?" + query : ""),
      undefined, true);
  }

  /** GET /browse/usage */
  getBrowseUsage() {
    const path = `/browse/usage`;
    return requestRaw(this.config, "GET", path,
      undefined, false);
  }

  /** POST /browse/profiles */
  createBrowseProfile(body: Record<string, unknown>) {
    const path = `/browse/profiles`;
    return requestRaw(this.config, "POST", path,
      body, false);
  }

  /** GET /browse/profiles */
  listBrowseProfiles(limit?: number, offset?: number) {
    const path = `/browse/profiles`;
    const query = new URLSearchParams();
    if (limit !== undefined) query.set("limit", String(limit));
    if (offset !== undefined) query.set("offset", String(offset));
    return requestRaw(this.config, "GET", path + (query.toString() ? "?" + query : ""),
      undefined, false);
  }

  /** GET /browse/profiles/{id} */
  getBrowseProfile(id: string) {
    const path = `/browse/profiles/${resourceId(id)}`;
    return requestRaw(this.config, "GET", path,
      undefined, false);
  }

  /** DELETE /browse/profiles/{id} */
  deleteBrowseProfile(id: string) {
    const path = `/browse/profiles/${resourceId(id)}`;
    return requestRaw(this.config, "DELETE", path,
      undefined, false);
  }

  /** POST /browse/profiles/{id}/rollback */
  rollbackBrowseProfile(id: string, body: Record<string, unknown>) {
    const path = `/browse/profiles/${resourceId(id)}/rollback`;
    return requestRaw(this.config, "POST", path,
      body, false);
  }
}
