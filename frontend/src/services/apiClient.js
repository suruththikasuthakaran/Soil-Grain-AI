import axios from 'axios';

/** Shared HTTP client for the prediction API. */
const apiClient = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL,
  timeout: Number(import.meta.env.VITE_API_TIMEOUT_MS) || 30000,
});

export default apiClient;
