// Generated from openapi.yaml by codegen/generate.py.
pub struct Api<'a>(&'a Client);

impl Client {
    pub fn api(&self) -> Api<'_> {
        Api(self)
    }
}

impl Api<'_> {
    /// POST /scrape
    pub async fn scrape(&self, body: Value) -> Result<Value> {
        let path = "/scrape";
        let request = self.0.0.request(Method::POST, &path);
        let request = request.json(&body);
        let bytes = self.0.0.read_bytes(request).await?;
        serde_json::from_slice(&bytes).map_err(|e| Error::Decode(e.to_string()))
    }

    /// POST /smartscraper
    pub async fn smartscraper(&self, body: Value) -> Result<Value> {
        let path = "/smartscraper";
        let request = self.0.0.request(Method::POST, &path);
        let request = request.json(&body);
        let bytes = self.0.0.read_bytes(request).await?;
        serde_json::from_slice(&bytes).map_err(|e| Error::Decode(e.to_string()))
    }

    /// GET /smartbrowse/recipes
    pub async fn list_smart_browse_recipes(&self, limit: Option<i64>, offset: Option<i64>) -> Result<Value> {
        let path = "/smartbrowse/recipes";
        let request = self.0.0.request(Method::GET, &path);
        let request = request.query(&[("limit", limit)]);
        let request = request.query(&[("offset", offset)]);
        let bytes = self.0.0.read_bytes(request).await?;
        serde_json::from_slice(&bytes).map_err(|e| Error::Decode(e.to_string()))
    }

    /// GET /smartbrowse/recipes/{id}
    pub async fn get_smart_browse_recipe(&self, id: &str) -> Result<Value> {
        transport::validate_id(id)?;
        let path = format!("/smartbrowse/recipes/{id}");
        let request = self.0.0.request(Method::GET, &path);
        let bytes = self.0.0.read_bytes(request).await?;
        serde_json::from_slice(&bytes).map_err(|e| Error::Decode(e.to_string()))
    }

    /// GET /smartbrowse/recipes/{id}/runs
    pub async fn list_smart_browse_runs(&self, id: &str, limit: Option<i64>, offset: Option<i64>) -> Result<Value> {
        transport::validate_id(id)?;
        let path = format!("/smartbrowse/recipes/{id}/runs");
        let request = self.0.0.request(Method::GET, &path);
        let request = request.query(&[("limit", limit)]);
        let request = request.query(&[("offset", offset)]);
        let bytes = self.0.0.read_bytes(request).await?;
        serde_json::from_slice(&bytes).map_err(|e| Error::Decode(e.to_string()))
    }

    /// POST /smartbrowse/recipes/{id}/run
    pub async fn dispatch_smart_browse_run(&self, id: &str, body: Option<Value>) -> Result<Value> {
        transport::validate_id(id)?;
        let path = format!("/smartbrowse/recipes/{id}/run");
        let request = self.0.0.request(Method::POST, &path);
        let request = match body {
            Some(value) => request.json(&value),
            None => request,
        };
        let bytes = self.0.0.read_bytes(request).await?;
        serde_json::from_slice(&bytes).map_err(|e| Error::Decode(e.to_string()))
    }

    /// GET /smartbrowse/runs/{id}
    pub async fn get_smart_browse_run(&self, id: &str) -> Result<Value> {
        transport::validate_id(id)?;
        let path = format!("/smartbrowse/runs/{id}");
        let request = self.0.0.request(Method::GET, &path);
        let bytes = self.0.0.read_bytes(request).await?;
        serde_json::from_slice(&bytes).map_err(|e| Error::Decode(e.to_string()))
    }

    /// GET /smartbrowse/usage
    pub async fn get_smart_browse_usage(&self) -> Result<Value> {
        let path = "/smartbrowse/usage";
        let request = self.0.0.request(Method::GET, &path);
        let bytes = self.0.0.read_bytes(request).await?;
        serde_json::from_slice(&bytes).map_err(|e| Error::Decode(e.to_string()))
    }

    /// POST /browse/sessions
    pub async fn create_browse_session(&self, idempotency_key: Option<&str>, body: Option<Value>) -> Result<Value> {
        let path = "/browse/sessions";
        let request = self.0.0.request(Method::POST, &path);
        let request = match idempotency_key {
            Some(value) => request.header("Idempotency-Key", value),
            None => request,
        };
        let request = match body {
            Some(value) => request.json(&value),
            None => request,
        };
        let bytes = self.0.0.read_bytes(request).await?;
        serde_json::from_slice(&bytes).map_err(|e| Error::Decode(e.to_string()))
    }

    /// GET /browse/sessions
    pub async fn list_browse_sessions(&self) -> Result<Value> {
        let path = "/browse/sessions";
        let request = self.0.0.request(Method::GET, &path);
        let bytes = self.0.0.read_bytes(request).await?;
        serde_json::from_slice(&bytes).map_err(|e| Error::Decode(e.to_string()))
    }

    /// GET /browse/sessions/{id}
    pub async fn get_browse_session(&self, id: &str) -> Result<Value> {
        transport::validate_id(id)?;
        let path = format!("/browse/sessions/{id}");
        let request = self.0.0.request(Method::GET, &path);
        let bytes = self.0.0.read_bytes(request).await?;
        serde_json::from_slice(&bytes).map_err(|e| Error::Decode(e.to_string()))
    }

    /// DELETE /browse/sessions/{id}
    pub async fn close_browse_session(&self, id: &str, prefer: Option<&str>) -> Result<Value> {
        transport::validate_id(id)?;
        let path = format!("/browse/sessions/{id}");
        let request = self.0.0.request(Method::DELETE, &path);
        let request = match prefer {
            Some(value) => request.header("Prefer", value),
            None => request,
        };
        let bytes = self.0.0.read_bytes(request).await?;
        serde_json::from_slice(&bytes).map_err(|e| Error::Decode(e.to_string()))
    }

    /// GET /browse/sessions/{id}/downloads
    pub async fn list_browse_downloads(&self, id: &str) -> Result<Value> {
        transport::validate_id(id)?;
        let path = format!("/browse/sessions/{id}/downloads");
        let request = self.0.0.request(Method::GET, &path);
        let bytes = self.0.0.read_bytes(request).await?;
        serde_json::from_slice(&bytes).map_err(|e| Error::Decode(e.to_string()))
    }

    /// GET /browse/sessions/{id}/downloads/{download_id}
    pub async fn get_browse_download(&self, id: &str, download_id: &str) -> Result<Vec<u8>> {
        transport::validate_id(id)?;
        transport::validate_id(download_id)?;
        let path = format!("/browse/sessions/{id}/downloads/{download_id}");
        let request = self.0.0.request(Method::GET, &path);
        let bytes = self.0.0.read_bytes(request).await?;
        Ok(bytes)
    }

    /// POST /browse/sessions/{id}/connect
    pub async fn connect_browse_session(&self, id: &str) -> Result<Value> {
        transport::validate_id(id)?;
        let path = format!("/browse/sessions/{id}/connect");
        let request = self.0.0.request(Method::POST, &path);
        let bytes = self.0.0.read_bytes(request).await?;
        serde_json::from_slice(&bytes).map_err(|e| Error::Decode(e.to_string()))
    }

    /// POST /browse/sessions/{id}/live
    pub async fn view_browse_session(&self, id: &str) -> Result<Value> {
        transport::validate_id(id)?;
        let path = format!("/browse/sessions/{id}/live");
        let request = self.0.0.request(Method::POST, &path);
        let bytes = self.0.0.read_bytes(request).await?;
        serde_json::from_slice(&bytes).map_err(|e| Error::Decode(e.to_string()))
    }

    /// GET /browse/sessions/{id}/recording
    pub async fn fetch_browse_recording(&self, id: &str, format: Option<&str>, segment: Option<i64>) -> Result<Vec<u8>> {
        transport::validate_id(id)?;
        let path = format!("/browse/sessions/{id}/recording");
        let request = self.0.0.request(Method::GET, &path);
        let request = request.query(&[("format", format)]);
        let request = request.query(&[("segment", segment)]);
        let bytes = self.0.0.read_bytes(request).await?;
        Ok(bytes)
    }

    /// GET /browse/usage
    pub async fn get_browse_usage(&self) -> Result<Value> {
        let path = "/browse/usage";
        let request = self.0.0.request(Method::GET, &path);
        let bytes = self.0.0.read_bytes(request).await?;
        serde_json::from_slice(&bytes).map_err(|e| Error::Decode(e.to_string()))
    }

    /// POST /browse/profiles
    pub async fn create_browse_profile(&self, body: Value) -> Result<Value> {
        let path = "/browse/profiles";
        let request = self.0.0.request(Method::POST, &path);
        let request = request.json(&body);
        let bytes = self.0.0.read_bytes(request).await?;
        serde_json::from_slice(&bytes).map_err(|e| Error::Decode(e.to_string()))
    }

    /// GET /browse/profiles
    pub async fn list_browse_profiles(&self, limit: Option<i64>, offset: Option<i64>) -> Result<Value> {
        let path = "/browse/profiles";
        let request = self.0.0.request(Method::GET, &path);
        let request = request.query(&[("limit", limit)]);
        let request = request.query(&[("offset", offset)]);
        let bytes = self.0.0.read_bytes(request).await?;
        serde_json::from_slice(&bytes).map_err(|e| Error::Decode(e.to_string()))
    }

    /// GET /browse/profiles/{id}
    pub async fn get_browse_profile(&self, id: &str) -> Result<Value> {
        transport::validate_id(id)?;
        let path = format!("/browse/profiles/{id}");
        let request = self.0.0.request(Method::GET, &path);
        let bytes = self.0.0.read_bytes(request).await?;
        serde_json::from_slice(&bytes).map_err(|e| Error::Decode(e.to_string()))
    }

    /// DELETE /browse/profiles/{id}
    pub async fn delete_browse_profile(&self, id: &str) -> Result<Value> {
        transport::validate_id(id)?;
        let path = format!("/browse/profiles/{id}");
        let request = self.0.0.request(Method::DELETE, &path);
        let bytes = self.0.0.read_bytes(request).await?;
        serde_json::from_slice(&bytes).map_err(|e| Error::Decode(e.to_string()))
    }

    /// POST /browse/profiles/{id}/rollback
    pub async fn rollback_browse_profile(&self, id: &str, body: Value) -> Result<Value> {
        transport::validate_id(id)?;
        let path = format!("/browse/profiles/{id}/rollback");
        let request = self.0.0.request(Method::POST, &path);
        let request = request.json(&body);
        let bytes = self.0.0.read_bytes(request).await?;
        serde_json::from_slice(&bytes).map_err(|e| Error::Decode(e.to_string()))
    }

}
